"""
Payment Router - Stripe Integration for License Purchases
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import secrets
import string
import stripe

from models.user import User
from models.license import License
from routers.auth_mongo import get_current_user
from config import settings

router = APIRouter(prefix="/api/payment", tags=["payment"])

# Initialize Stripe
stripe.api_key = settings.stripe_secret_key


class CheckoutRequest(BaseModel):
    plan_id: str  # starter, professional, enterprise
    billing_cycle: str  # weekly, monthly, yearly


def generate_license_key(tier: str) -> str:
    """Generate a unique license key"""
    prefix = "STARTRADE"
    
    tier_codes = {
        "starter": "STAR",
        "monthly": "MNTH",
        "yearly": "YEAR"
    }
    
    tier_code = tier_codes.get(tier, "UNKN")
    random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
    
    # Format: STARTRADE-TIER-XXXXXXXXXXXX
    return f"{prefix}-{tier_code}-{random_part}"


async def activate_subscription_for_user(user_email: str, plan_id: str, billing_cycle: str, stripe_session_id: Optional[str] = None, stripe_subscription_id: Optional[str] = None) -> dict:
    """
    Activate subscription directly for user after successful payment
    No license keys needed - user gets instant access
    """
    
    # Map plan_id and billing_cycle to license_tier and duration
    tier_mapping = {
        ("starter", "weekly"): ("starter", 7, 45.00),
        ("professional", "monthly"): ("monthly", 30, 139.00),
        ("enterprise", "yearly"): ("yearly", 365, 1199.00),
    }
    
    key = (plan_id, billing_cycle)
    if key not in tier_mapping:
        raise HTTPException(status_code=400, detail="Invalid plan configuration")
    
    license_tier, duration_days, price = tier_mapping[key]
    
    # Get user
    user = await User.find_one(User.email == user_email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Calculate new expiry date
    now = datetime.utcnow()
    
    # Check if this is an upgrade, downgrade, or same-tier renewal
    is_upgrade = False
    is_downgrade = False
    old_stripe_subscription_id = None
    
    if user.license_tier and user.license_tier != license_tier:
        # Different tier = upgrade or downgrade
        tier_hierarchy = {"starter": 1, "monthly": 2, "yearly": 3, "none": 0}
        current_tier_level = tier_hierarchy.get(user.license_tier, 0)
        new_tier_level = tier_hierarchy.get(license_tier, 0)
        is_upgrade = new_tier_level > current_tier_level
        is_downgrade = new_tier_level < current_tier_level
        
        # Get the old subscription ID from purchase history (most recent)
        if (is_upgrade or is_downgrade) and user.purchased_licenses:
            for purchase in reversed(user.purchased_licenses):
                if purchase.get('stripe_subscription_id'):
                    old_stripe_subscription_id = purchase['stripe_subscription_id']
                    break
    
    # Determine new expiry date
    if is_upgrade:
        # On upgrade: Start fresh from now (no carry-over of remaining days)
        new_expiry = now + timedelta(days=duration_days)
        print(f"[PAYMENT] ⬆️ Upgrade detected: {user.license_tier} → {license_tier}. Starting fresh.")
        
        # Cancel old Stripe subscription immediately
        if old_stripe_subscription_id and settings.stripe_secret_key:
            try:
                stripe.Subscription.modify(
                    old_stripe_subscription_id,
                    cancel_at_period_end=False  # Cancel immediately
                )
                stripe.Subscription.delete(old_stripe_subscription_id)
                print(f"[PAYMENT] ✅ Cancelled old subscription immediately: {old_stripe_subscription_id}")
            except stripe.error.StripeError as e:
                print(f"[PAYMENT] ⚠️ Failed to cancel old subscription: {e}")
    elif is_downgrade:
        # On downgrade: Keep current tier active until expiry, then switch to new tier
        if user.license_expires_at and user.license_expires_at > now:
            # Schedule new subscription to start after current one expires
            new_expiry = user.license_expires_at + timedelta(days=duration_days)
            print(f"[PAYMENT] ⬇️ Downgrade detected: {user.license_tier} → {license_tier}.")
            print(f"[PAYMENT] Current tier ({user.license_tier}) remains active until {user.license_expires_at}")
            print(f"[PAYMENT] New tier ({license_tier}) will activate on {user.license_expires_at}")
            
            # Cancel old subscription at period end (not immediately)
            if old_stripe_subscription_id and settings.stripe_secret_key:
                try:
                    stripe.Subscription.modify(
                        old_stripe_subscription_id,
                        cancel_at_period_end=True  # Cancel at end of billing period
                    )
                    print(f"[PAYMENT] ✅ Scheduled cancellation of old subscription at period end: {old_stripe_subscription_id}")
                except stripe.error.StripeError as e:
                    print(f"[PAYMENT] ⚠️ Failed to schedule cancellation: {e}")
            
            # DON'T update license_tier yet - keep current tier active
            # Store pending downgrade info
            if not hasattr(user, 'pending_tier_change'):
                user.pending_tier_change = None
            user.pending_tier_change = {
                "new_tier": license_tier,
                "effective_date": user.license_expires_at,
                "purchased_at": now
            }
        else:
            # Current license already expired, apply downgrade immediately
            new_expiry = now + timedelta(days=duration_days)
            print(f"[PAYMENT] ⬇️ Downgrade applied immediately (current license expired)")
    elif user.license_tier == license_tier and user.license_expires_at and user.license_expires_at > now:
        # Same tier renewal: Add to existing time
        new_expiry = user.license_expires_at + timedelta(days=duration_days)
        print(f"[PAYMENT] 🔄 Renewal: Adding {duration_days} days to existing subscription.")
    else:
        # New subscription or expired: Start fresh
        new_expiry = now + timedelta(days=duration_days)
    
    # Update user subscription directly
    user.license_active = True
    user.license_expires_at = new_expiry
    
    # Only update tier if NOT a pending downgrade
    if not is_downgrade or not (user.license_expires_at and user.license_expires_at > now):
        user.license_tier = license_tier
    # else: Keep current tier active until it expires
    
    user.updated_at = now
    
    # Mark starter as purchased if applicable
    if license_tier == "starter":
        user.has_purchased_starter = True
    
    # Add to purchase history for record keeping
    if not user.purchased_licenses:
        user.purchased_licenses = []
    
    user.purchased_licenses.append({
        "tier": license_tier,
        "price": price,
        "purchased_at": now,
        "expires_at": new_expiry,
        "duration_days": duration_days,
        "stripe_session_id": stripe_session_id,
        "stripe_subscription_id": stripe_subscription_id  # Store for future cancellation on upgrade
    })
    
    await user.save()
    
    print(f"[PAYMENT] ✅ Subscription activated for {user_email}: {license_tier} ({duration_days} days)")
    
    return {
        "user_email": user_email,
        "tier": license_tier,
        "expires_at": new_expiry,
        "duration_days": duration_days,
        "price": price
    }


@router.post("/create-checkout-session")
async def create_checkout_session(
    request: CheckoutRequest,
    current_user_dict: dict = Depends(get_current_user)
):
    """
    Create a Stripe checkout session for license purchase
    """
    try:
        # Get user
        user = await User.find_one(User.email == current_user_dict["email"])
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Validate plan and map to Stripe Product IDs
        valid_plans = {
            ("starter", "weekly"): {
                "name": "StarTrade Starter",
                "price": 45.00,
                "tier": "starter",
                "product_id": "prod_TPxMo6MDBoUAzw",
                "price_id": "price_1ST7RxHLpreM8cS3OlJcyEXM"
            },
            ("professional", "monthly"): {
                 "name": "StarTrade Professional",
                 "price": 139.00,
                 "tier": "monthly",
                 "product_id": "prod_TPxTZAJVRpHYjl",
                 "price_id": "price_1ST7YPHLpreM8cS3szpe7mfq"
            },
            ("enterprise", "yearly"): {
                 "name": "StarTrade Enterprise",
                 "price": 1199.00,
                 "tier": "yearly",
                 "product_id": "prod_TPxXZVog78juDB",
                 "price_id": "price_1ST7c0HLpreM8cS3fmWjoMuS"
            },
        }
        
        plan_key = (request.plan_id, request.billing_cycle)
        if plan_key not in valid_plans:
            raise HTTPException(status_code=400, detail="Invalid plan configuration")
        
        plan_info = valid_plans[plan_key]
        
        # Check if user can purchase this plan
        # Rule: Starter can only be purchased once and not after monthly/yearly
        if plan_info["tier"] == "starter":
            if user.has_purchased_starter:
                raise HTTPException(
                    status_code=400,
                    detail="Starter license can only be purchased once per account"
                )
            if user.license_tier in ["monthly", "yearly"]:
                raise HTTPException(
                    status_code=400,
                    detail="Starter license is only available for new users"
                )
        
        # Create Stripe checkout session
        if settings.stripe_secret_key:
            # Determine if this is a one-time payment or subscription
            is_starter = plan_info["tier"] == "starter"
            
            # Find or create Stripe customer (only needed for subscriptions)
            if not is_starter:
                customers = stripe.Customer.list(email=user.email, limit=1)
                
                if customers.data:
                    customer_id = customers.data[0].id
                else:
                    # Create new customer
                    customer = stripe.Customer.create(
                        email=user.email,
                        name=user.username,
                        metadata={
                            'user_id': str(user.id),
                            'license_tier': plan_info["tier"]
                        }
                    )
                    customer_id = customer.id
            
            # Build session config based on plan type
            session_config = {
                'payment_method_types': ['card', 'paypal', 'klarna'],
                'line_items': [{
                    'price': plan_info["price_id"],
                    'quantity': 1,
                }],
                'success_url': f'{settings.frontend_url}/payment/success?session_id={{CHECKOUT_SESSION_ID}}',
                'cancel_url': f'{settings.frontend_url}/payment/cancel',
                'metadata': {
                    'user_id': str(user.id),
                    'user_email': user.email,
                    'plan_id': request.plan_id,
                    'billing_cycle': request.billing_cycle,
                    'tier': plan_info["tier"]
                }
            }
            
            if is_starter:
                # Starter: One-time payment (no subscription)
                session_config['mode'] = 'payment'
                session_config['customer_email'] = user.email
            else:
                # Professional/Enterprise: Recurring subscription
                session_config['mode'] = 'subscription'
                session_config['customer'] = customer_id
                session_config['subscription_data'] = {
                    'metadata': {
                        'user_id': str(user.id),
                        'user_email': user.email,
                        'tier': plan_info["tier"]
                    }
                }
            
            session = stripe.checkout.Session.create(**session_config)
            
            return {
                "sessionId": session.id,
                "url": session.url
            }
        else:
            # Development mode - no Stripe key configured
            # Activate subscription immediately for testing
            dev_session_id = "dev_session_" + secrets.token_urlsafe(16)
            dev_subscription_id = "dev_sub_" + secrets.token_urlsafe(16) if not is_starter else None
            
            subscription_info = await activate_subscription_for_user(
                user.email,
                request.plan_id,
                request.billing_cycle,
                stripe_session_id=dev_session_id,
                stripe_subscription_id=dev_subscription_id
            )
            
            return {
                "sessionId": subscription_info.get("stripe_session_id", "dev_session"),
                "url": f"{settings.frontend_url}/payment/success?tier={subscription_info['tier']}&plan={plan_info['name']}",
                "dev_mode": True,
                "subscription": subscription_info
            }
        
    except stripe.error.StripeError as e:
        print(f"[PAYMENT] Stripe error: {e}")
        raise HTTPException(status_code=400, detail=f"Payment error: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        print(f"[PAYMENT] Error creating checkout session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """
    Handle Stripe webhook events (payment success, etc.)
    This is called by Stripe after successful payment
    """
    if not settings.stripe_webhook_secret:
        return {"status": "development_mode"}
    
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError as e:
        print(f"[WEBHOOK] Invalid payload: {e}")
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        print(f"[WEBHOOK] Invalid signature: {e}")
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        print(f"[WEBHOOK] Payment successful for session: {session['id']}")
        
        # Get metadata
        user_email = session['metadata']['user_email']
        plan_id = session['metadata']['plan_id']
        billing_cycle = session['metadata']['billing_cycle']
        
        # Get Stripe subscription ID if this is a subscription (not one-time payment)
        stripe_subscription_id = session.get('subscription')  # This is the Stripe Subscription ID
        
        try:
            # Activate subscription directly for user
            subscription_info = await activate_subscription_for_user(
                user_email, 
                plan_id, 
                billing_cycle,
                stripe_session_id=session['id'],
                stripe_subscription_id=stripe_subscription_id
            )
            
            print(f"[WEBHOOK] ✅ Subscription activated for {user_email}: {subscription_info['tier']}")
            print(f"[WEBHOOK] Expires: {subscription_info['expires_at']}")
            if stripe_subscription_id:
                print(f"[WEBHOOK] Stripe Subscription ID: {stripe_subscription_id}")
            
        except Exception as e:
            print(f"[WEBHOOK] ❌ Error activating subscription: {e}")
    
    elif event['type'] == 'checkout.session.expired':
        print(f"[WEBHOOK] Checkout session expired: {event['data']['object']['id']}")
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        user_email = subscription['metadata'].get('user_email')
        
        if user_email:
            print(f"[WEBHOOK] Subscription updated for {user_email}")
            # Handle subscription updates (plan changes, etc.)
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        user_email = subscription['metadata'].get('user_email')
        
        if user_email:
            print(f"[WEBHOOK] Subscription cancelled for {user_email}")
            
            try:
                # Deactivate user's license
                user = await User.find_one(User.email == user_email)
                if user:
                    user.license_active = False
                    await user.save()
                    print(f"[WEBHOOK] ✅ License deactivated for {user_email}")
            except Exception as e:
                print(f"[WEBHOOK] ❌ Error deactivating license: {e}")
    
    elif event['type'] == 'invoice.payment_succeeded':
        invoice = event['data']['object']
        customer_id = invoice['customer']
        
        # Get customer to find user email
        try:
            customer = stripe.Customer.retrieve(customer_id)
            user_email = customer.email
            
            print(f"[WEBHOOK] Payment succeeded for {user_email}")
            # Subscription is automatically renewed by Stripe
            
        except Exception as e:
            print(f"[WEBHOOK] ❌ Error processing invoice payment: {e}")
    
    elif event['type'] == 'invoice.payment_failed':
        invoice = event['data']['object']
        customer_id = invoice['customer']
        
        try:
            customer = stripe.Customer.retrieve(customer_id)
            user_email = customer.email
            
            print(f"[WEBHOOK] ⚠️ Payment failed for {user_email}")
            # Optionally: Send email notification about failed payment
            
        except Exception as e:
            print(f"[WEBHOOK] ❌ Error processing failed payment: {e}")
    
    return {"status": "success"}


@router.get("/session-status/{session_id}")
async def get_session_status(
    session_id: str,
    current_user_dict: dict = Depends(get_current_user)
):
    """
    Get the status of a checkout session
    """
    try:
        if settings.stripe_secret_key and not session_id.startswith("dev_session_"):
            # Fetch from Stripe
            session = stripe.checkout.Session.retrieve(session_id)
            return {
                "status": session.payment_status,
                "payment_status": session.payment_status,
                "customer_email": session.customer_details.email if session.customer_details else None
            }
        else:
            # Development mode
            if session_id.startswith("dev_session_"):
                return {
                    "status": "paid",
                    "payment_status": "paid"
                }
            
        raise HTTPException(status_code=404, detail="Session not found")
        
    except stripe.error.StripeError as e:
        print(f"[PAYMENT] Stripe error retrieving session: {e}")
        raise HTTPException(status_code=400, detail=f"Error retrieving session: {str(e)}")
    except Exception as e:
        print(f"[PAYMENT] Error retrieving session status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-portal-session")
async def create_portal_session(
    current_user_dict: dict = Depends(get_current_user)
):
    """
    Create a Stripe Customer Portal session for subscription management
    This allows users to manage their subscription (cancel, update payment method, etc.)
    """
    try:
        # Get user
        user = await User.find_one(User.email == current_user_dict["email"])
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check if user has an active subscription
        if not user.license_active:
            raise HTTPException(
                status_code=400, 
                detail="No active subscription to manage"
            )
        
        if settings.stripe_secret_key:
            # Find or create Stripe customer
            # Search for existing customer by email
            customers = stripe.Customer.list(email=user.email, limit=1)
            
            if customers.data:
                customer_id = customers.data[0].id
            else:
                # Create new customer if not exists
                customer = stripe.Customer.create(
                    email=user.email,
                    name=user.username,
                    metadata={
                        'user_id': str(user.id),
                        'license_tier': user.license_tier
                    }
                )
                customer_id = customer.id
            
            # Create portal session
            portal_session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=f'{settings.frontend_url}/dashboard',
            )
            
            return {
                "url": portal_session.url
            }
        else:
            # Development mode - return mock portal URL
            return {
                "url": f"{settings.frontend_url}/dashboard?dev_portal=true",
                "dev_mode": True,
                "message": "Development mode - Stripe Customer Portal not available"
            }
        
    except stripe.error.StripeError as e:
        print(f"[PAYMENT] Stripe error creating portal session: {e}")
        raise HTTPException(status_code=400, detail=f"Error creating portal session: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        print(f"[PAYMENT] Error creating portal session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

