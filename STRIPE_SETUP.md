# Stripe Integration Setup Guide

This guide will help you set up Stripe payment integration for StarTrade.

## Prerequisites

1. Stripe Account (use Test Mode for development)
2. Python `stripe` package installed: `pip install stripe`

## Step 1: Get Your Stripe API Keys

1. Go to [Stripe Dashboard](https://dashboard.stripe.com)
2. Navigate to **Developers** → **API keys**
3. Copy your **Publishable key** (starts with `pk_test_`)
4. Copy your **Secret key** (starts with `sk_test_`)

## Step 2: Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Stripe Configuration
STRIPE_SECRET_KEY=sk_test_your_secret_key_here
STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here
FRONTEND_URL=http://localhost:3001
```

## Step 3: Create Products in Stripe

### Currently Configured Product:
- **Product ID**: `prod_TPvRJ3ABgiK0ie`
- **Price ID**: `price_1ST5atQY0qxc3VwFSLhb53Pn`
- **Amount**: €45.00
- **Plan**: Starter (Weekly)

### To add more products:

1. Go to Stripe Dashboard → **Products**
2. Click **Add Product**
3. Fill in:
   - Name: "StarTrade Professional" or "StarTrade Enterprise"
   - Amount: Your price
   - Currency: EUR
4. Click **Save Product**
5. Copy the **Product ID** and **Price ID**
6. Update `backend/routers/payment.py` in the `valid_plans` dictionary

Example:
```python
("professional", "monthly"): {
    "name": "StarTrade Professional",
    "price": 139.00,
    "tier": "monthly",
    "product_id": "prod_XXX",  # Your Product ID
    "price_id": "price_XXX"     # Your Price ID
},
```

## Step 4: Set Up Webhook (for Production)

1. Go to Stripe Dashboard → **Developers** → **Webhooks**
2. Click **Add Endpoint**
3. Enter your webhook URL: `https://yourdomain.com/api/payment/webhook`
4. Select events to listen to:
   - `checkout.session.completed`
   - `checkout.session.expired`
5. Copy the **Webhook Signing Secret** (starts with `whsec_`)
6. Add it to your `.env` file as `STRIPE_WEBHOOK_SECRET`

## Step 5: Test the Integration

### Test Mode (No Stripe Keys Required)

If you don't set Stripe keys, the system will work in development mode:
- License keys are created immediately
- No actual payment processing
- Redirect to success page with license key

### Live Test Mode (Stripe Test Keys)

1. Set your Stripe test keys in `.env`
2. Restart the backend server
3. Go to `/dashboard/pricing` and select a plan
4. Click "Purchase Now"
5. You'll be redirected to Stripe Checkout
6. Use test card: `4242 4242 4242 4242`
   - Any future expiry date
   - Any 3-digit CVC
   - Any postal code
7. Complete the payment
8. You'll be redirected to the success page
9. Check your dashboard for the new license key

## Step 6: Testing Webhooks Locally

Use Stripe CLI to test webhooks locally:

```bash
# Install Stripe CLI
# https://stripe.com/docs/stripe-cli

# Login to Stripe
stripe login

# Forward webhooks to your local server
stripe listen --forward-to localhost:8000/api/payment/webhook

# This will give you a webhook signing secret (whsec_...)
# Add it to your .env file

# In another terminal, trigger a test payment
stripe trigger checkout.session.completed
```

## Common Issues

### Issue: "No module named 'stripe'"
**Solution**: Install stripe package: `pip install stripe`

### Issue: Webhook signature verification failed
**Solution**: Make sure your `STRIPE_WEBHOOK_SECRET` is correct and matches the endpoint in Stripe Dashboard

### Issue: Payment successful but no license created
**Solution**: Check backend logs for webhook errors. Make sure the webhook endpoint is accessible.

## Production Deployment

1. Switch to **Live Mode** in Stripe Dashboard
2. Get your **Live API Keys** (start with `pk_live_` and `sk_live_`)
3. Update your production environment variables
4. Set up webhook endpoint with your production domain
5. Test thoroughly before going live!

## Security Notes

- Never commit `.env` files to Git
- Never expose your Secret Key in frontend code
- Always verify webhook signatures
- Use HTTPS in production
- Implement rate limiting on payment endpoints

## Support

For issues with:
- Stripe Integration: [Stripe Support](https://support.stripe.com)
- StarTrade Backend: Check backend logs and FastAPI docs at `http://localhost:8000/docs`

