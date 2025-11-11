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

from models.user import User
from models.license import License
from routers.auth_mongo import get_current_user

router = APIRouter(prefix="/api/payment", tags=["payment"])

# Stripe would be imported here in production
# import stripe
# stripe.api_key = os.getenv("STRIPE_SECRET_KEY")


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


async def create_license_for_user(user_email: str, plan_id: str, billing_cycle: str) -> License:
    """Create a new license after successful payment"""
    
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
    
    # Generate unique license key
    license_key = generate_license_key(license_tier)
    
    # Create license document
    license_doc = License(
        license_key=license_key,
        duration_days=duration_days,
        license_tier=license_tier,
        price=price,
        is_used=False,
        created_at=datetime.utcnow()
    )
    
    await license_doc.insert()
    
    return license_doc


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
        
        # Validate plan
        valid_plans = {
            ("starter", "weekly"): {"name": "Starter", "price": 45.00, "tier": "starter"},
            ("professional", "monthly"): {"name": "Professional", "price": 139.00, "tier": "monthly"},
            ("enterprise", "yearly"): {"name": "Enterprise", "price": 1199.00, "tier": "yearly"},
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
        
        # In production, create actual Stripe session
        # session = stripe.checkout.Session.create(
        #     payment_method_types=['card'],
        #     line_items=[{
        #         'price_data': {
        #             'currency': 'eur',
        #             'product_data': {
        #                 'name': f'{plan_info["name"]} Plan',
        #             },
        #             'unit_amount': int(plan_info["price"] * 100),  # Convert to cents
        #         },
        #         'quantity': 1,
        #     }],
        #     mode='payment',
        #     success_url=f'{FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}',
        #     cancel_url=f'{FRONTEND_URL}/payment/cancel',
        #     metadata={
        #         'user_id': str(user.id),
        #         'user_email': user.email,
        #         'plan_id': request.plan_id,
        #         'billing_cycle': request.billing_cycle,
        #         'tier': plan_info["tier"]
        #     }
        # )
        # return {"sessionId": session.id, "url": session.url}
        
        # For development/testing - simulate successful payment
        # Create license immediately
        license_doc = await create_license_for_user(
            user.email,
            request.plan_id,
            request.billing_cycle
        )
        
        # Return mock session
        return {
            "sessionId": "dev_session_" + secrets.token_urlsafe(16),
            "url": f"http://localhost:3001/payment/success?license_key={license_doc.license_key}&plan={plan_info['name']}",
            "dev_mode": True,
            "license_key": license_doc.license_key
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[PAYMENT] Error creating checkout session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """
    Handle Stripe webhook events (payment success, etc.)
    This would be called by Stripe after successful payment
    """
    # In production:
    # payload = await request.body()
    # sig_header = request.headers.get('stripe-signature')
    # 
    # try:
    #     event = stripe.Webhook.construct_event(
    #         payload, sig_header, STRIPE_WEBHOOK_SECRET
    #     )
    # except ValueError as e:
    #     raise HTTPException(status_code=400, detail="Invalid payload")
    # except stripe.error.SignatureVerificationError as e:
    #     raise HTTPException(status_code=400, detail="Invalid signature")
    # 
    # # Handle the event
    # if event['type'] == 'checkout.session.completed':
    #     session = event['data']['object']
    #     
    #     # Get metadata
    #     user_email = session['metadata']['user_email']
    #     plan_id = session['metadata']['plan_id']
    #     billing_cycle = session['metadata']['billing_cycle']
    #     
    #     # Create license
    #     license_doc = await create_license_for_user(user_email, plan_id, billing_cycle)
    #     
    #     # Optionally: Send email with license key
    #     # send_license_email(user_email, license_doc.license_key)
    # 
    # return {"status": "success"}
    
    return {"status": "development_mode"}


@router.get("/session-status/{session_id}")
async def get_session_status(
    session_id: str,
    current_user_dict: dict = Depends(get_current_user)
):
    """
    Get the status of a checkout session
    """
    # In production, fetch from Stripe:
    # session = stripe.checkout.Session.retrieve(session_id)
    # return {
    #     "status": session.payment_status,
    #     "customer_email": session.customer_details.email
    # }
    
    # For development
    if session_id.startswith("dev_session_"):
        return {
            "status": "paid",
            "payment_status": "paid"
        }
    
    raise HTTPException(status_code=404, detail="Session not found")

