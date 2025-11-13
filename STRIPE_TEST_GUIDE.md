# Stripe Payment Integration - Test Guide

## ✅ Your Stripe Configuration

**Product ID**: `prod_TPvRJ3ABgiK0ie`  
**Price ID**: `price_1ST5atQY0qxc3VwFSLhb53Pn`  
**Publishable Key**: `pk_test_51SHW90QY0qxc3VwFpKak3HlvRLR1ZkHDde5jytX745W11KAbQVl0XFrBPYkgsB0m1nT09rKoG8yyCU03vkgwf4W700x9WXF4yi`  
**Payment Link**: https://buy.stripe.com/test_9B600l85Z1b26N86yzebu00

## 🚀 Quick Setup

### Step 1: Create `.env` File

Create `backend/.env` with your Stripe keys:

```env
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=startrade

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=43200

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:3001,http://localhost:8000

# Stripe Configuration (Test Mode)
STRIPE_SECRET_KEY=sk_test_YOUR_SECRET_KEY_HERE
STRIPE_PUBLISHABLE_KEY=pk_test_51SHW90QY0qxc3VwFpKak3HlvRLR1ZkHDde5jytX745W11KAbQVl0XFrBPYkgsB0m1nT09rKoG8yyCU03vkgwf4W700x9WXF4yi
STRIPE_WEBHOOK_SECRET=
FRONTEND_URL=http://localhost:3001
```

**⚠️ Important**: Replace `sk_test_YOUR_SECRET_KEY_HERE` with your actual Secret Key from the Stripe Dashboard!

### Step 2: Get Your Secret Key

1. Go to: https://dashboard.stripe.com/test/apikeys
2. Click "Reveal test key" under **Secret key**
3. Copy the key (starts with `sk_test_...`)
4. Paste it in your `.env` file

## 🧪 Testing the Integration

### Option 1: Test via StarTrade Dashboard (Recommended)

1. **Start Backend**:
   ```bash
   cd backend
   python main.py
   ```

2. **Start Frontend**:
   ```bash
   cd web
   npm start
   ```

3. **Test Purchase Flow**:
   - Login to your StarTrade account
   - Go to: http://localhost:3001/dashboard/pricing
   - Click on "Starter Plan"
   - Click "Purchase Now" (€45.00)
   - You'll be redirected to Stripe Checkout
   - Use test card: `4242 4242 4242 4242`
     - Expiry: Any future date (e.g., 12/25)
     - CVC: Any 3 digits (e.g., 123)
     - Postal code: Any (e.g., 12345)
   - Click "Pay"
   - You'll be redirected to Success Page
   - License key will be created automatically

4. **Verify License**:
   - Go to: http://localhost:3001/dashboard
   - Check "License History" section
   - Your new license key should appear there
   - Redeem the key to activate it

### Option 2: Test via Direct Payment Link

Use your Stripe payment link directly: https://buy.stripe.com/test_9B600l85Z1b26N86yzebu00

**Note**: This will process the payment, but won't automatically create a license in StarTrade. You'll need to manually create the license via the webhook or backend.

## 🎯 Test Cards

Stripe provides various test cards for different scenarios:

### Successful Payments
- **Visa**: `4242 4242 4242 4242`
- **Mastercard**: `5555 5555 5555 4444`
- **Amex**: `3782 822463 10005`

### Failed Payments
- **Declined**: `4000 0000 0000 0002`
- **Insufficient funds**: `4000 0000 0000 9995`

### 3D Secure Authentication
- **Required**: `4000 0027 6000 3184`
- **Optional**: `4000 0025 0000 3155`

More test cards: https://stripe.com/docs/testing

## 🔍 Debugging

### Check Backend Logs

```bash
cd backend
python main.py
```

Look for:
- `[PAYMENT] Error creating checkout session:` → Check Stripe keys
- `[WEBHOOK] Payment successful for session:` → Webhook working
- `[WEBHOOK] License created:` → License created successfully

### Check Stripe Dashboard

1. Go to: https://dashboard.stripe.com/test/payments
2. You should see all test payments
3. Click on a payment to see details
4. Check "Events & logs" for webhook status

### Common Issues

#### "Payment error: No API key provided"
**Solution**: Add your Secret Key to `.env` and restart backend

#### "Invalid API Key"
**Solution**: Make sure you're using the **test key** (starts with `sk_test_`)

#### Payment successful but no license created
**Solution**: 
- Check if webhook is configured (for production)
- In test mode, license should be created via webhook automatically
- Check backend logs for errors

## 🔐 Webhook Setup (Optional for Local Testing)

Webhooks work automatically in production, but for local testing:

1. Install Stripe CLI: https://stripe.com/docs/stripe-cli
2. Run:
   ```bash
   stripe listen --forward-to localhost:8000/api/payment/webhook
   ```
3. Copy the webhook signing secret (starts with `whsec_`)
4. Add it to your `.env`:
   ```env
   STRIPE_WEBHOOK_SECRET=whsec_your_secret_here
   ```

## ✅ Success Checklist

- [ ] `.env` file created with Stripe keys
- [ ] Backend started without errors
- [ ] Frontend started successfully
- [ ] Can access Stripe Checkout from pricing page
- [ ] Test payment with `4242 4242 4242 4242` successful
- [ ] Redirected to Success Page after payment
- [ ] License key visible in Dashboard
- [ ] Can redeem license key
- [ ] License activated successfully

## 📞 Support

**Stripe Test Dashboard**: https://dashboard.stripe.com/test/dashboard  
**Stripe Docs**: https://stripe.com/docs  
**StarTrade Backend API**: http://localhost:8000/docs (when running)

---

## 🎉 Next Steps After Testing

Once everything works in test mode:

1. **For Production**:
   - Switch to Live Mode in Stripe
   - Get Live API Keys
   - Update `.env` with live keys
   - Configure webhook endpoint for production domain
   - Test with small real payment first

2. **Add More Plans**:
   - Create Professional and Enterprise products in Stripe
   - Update `backend/routers/payment.py` with new Product/Price IDs
   - Test each plan

3. **Email Notifications**:
   - Integrate email service (SendGrid, Mailgun, etc.)
   - Send license keys via email after purchase
   - Send payment receipts

Viel Erfolg! 🚀

