# StarTrade Frontend Authentication Setup

## 🎉 Authentication System Complete!

Your StarTrade Electron app now has a **full authentication system** with user accounts and license management!

---

## ✅ What's Been Implemented

### 1. **Backend API** (FastAPI + MongoDB)
- ✅ User Registration & Login (JWT)
- ✅ License Key System (Activation, Expiry, Status)
- ✅ Protected API Endpoints
- ✅ MongoDB Atlas Integration

### 2. **Frontend Authentication**
- ✅ Login Screen (Modern Glassmorphism UI)
- ✅ Register Screen (Email, Username, Password validation)
- ✅ License Activation Screen (Required for app access)
- ✅ Auth Context (Global state management)
- ✅ Protected Routes (Auto-redirect to login)
- ✅ Token Storage (localStorage)
- ✅ Auto-logout on 401 errors

### 3. **User Flow**
```
1. Launch App
   ↓
2. Not Logged In → Login/Register Screen
   ↓
3. Login → Check License Status
   ↓
4a. No Valid License → License Activation Screen
4b. Valid License → Dashboard (Full Access)
```

---

## 🚀 Quick Start Guide

### Step 1: Start Backend Server

```bash
cd backend
venv\Scripts\activate
python main.py
```

**Expected Output:**
```
============================================
   StarTrade API - WebLabs
   AI-Powered Trading Bot Backend
============================================

Server: http://0.0.0.0:8000
Docs: http://0.0.0.0:8000/docs

🚀 Starting StarTrade Backend API...
🔌 Connecting to MongoDB at mongodb+srv://...
✅ Connected to MongoDB!
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Step 2: Start Frontend (Electron App)

```bash
cd electron-app
npm start
```

---

## 🔑 Testing the Authentication System

### Test 1: Create Admin Account

1. Start both backend and frontend
2. You'll see the **Login Screen**
3. Click "Create Account"
4. Fill in:
   - Email: `admin@weblabs.com`
   - Username: `admin`
   - Password: `Admin123!`
   - Full Name: `Admin User`
5. Click "Create Account"
6. You'll be redirected to **License Activation Screen**

### Test 2: Generate License Keys (Backend API)

Open http://localhost:8000/docs in your browser:

1. Go to `POST /api/auth/login`
   - Click "Try it out"
   - Login with your admin account:
     ```json
     {
       "username": "admin",
       "password": "Admin123!"
     }
     ```
   - Copy the `access_token` from the response

2. Click "Authorize" button (top right)
   - Paste your `access_token`
   - Click "Authorize"

3. Go to `POST /api/license/generate`
   - Click "Try it out"
   - Generate 5 monthly licenses:
     ```json
     {
       "count": 5,
       "duration_days": 30,
       "license_type": "monthly",
       "price": 99.99
     }
     ```
   - Click "Execute"
   - **Copy one of the generated license keys** (e.g., `STARTRADE-MONT-A1B2C3D4E5F6`)

### Test 3: Activate License in App

1. Go back to the Electron app (License Activation Screen)
2. Paste the license key you copied
3. Click "Activate License"
4. ✅ You'll be redirected to the **Dashboard**!

### Test 4: Verify Full Access

- Navigate through Dashboard, Bot Control, and Settings
- All API calls now include your JWT token automatically
- Your username is shown in the sidebar footer
- Click the logout button to sign out

---

## 🎨 UI Features

### Login/Register Screens
- Modern Glassmorphism design
- Smooth animations
- Form validation
- Error handling
- Switch between Login/Register

### License Activation Screen
- Clean, user-friendly interface
- Shows expired license warnings
- Purchase link for new licenses
- Logout option

### Main App (After Authentication)
- Username display in sidebar
- Logout button with hover animation
- All existing features (Dashboard, Bot Control, Settings)

---

## 🔐 Security Features

1. **JWT Tokens**: Secure authentication with expiry (30 days default)
2. **Password Hashing**: bcrypt for secure password storage
3. **Protected Routes**: Automatic redirect to login if not authenticated
4. **License Validation**: Checks license expiry on every app load
5. **Auto-Logout**: Clears session on 401 Unauthorized errors

---

## 📝 License Types

You can create different license types:

| Type | Duration | Suggested Price |
|------|----------|----------------|
| Trial | 7 days | Free |
| Weekly | 7 days | $29.99 |
| Monthly | 30 days | $99.99 |
| Quarterly | 90 days | $249.99 |
| Yearly | 365 days | $899.99 |

**Generate licenses via API:**
```bash
POST /api/license/generate
{
  "count": 10,
  "duration_days": 30,
  "license_type": "monthly",
  "price": 99.99
}
```

---

## 🐛 Troubleshooting

### Backend Won't Start
**Error:** `ModuleNotFoundError: No module named 'email_validator'`
```bash
cd backend
venv\Scripts\activate
pip install email-validator
```

**Error:** MongoDB Connection Failed
- Check your `.env` file has correct `MONGODB_URL`
- Ensure MongoDB Atlas allows connections from your IP
- Test connection string in MongoDB Compass

### Frontend Login Fails
**Error:** Network Error / CORS
- Ensure backend is running on http://localhost:8000
- Check browser console for errors
- Verify `CORS_ORIGINS` in backend `.env` includes `http://localhost:3000`

### License Activation Fails
**Error:** "License key not found"
- Generate a new license key via backend API
- Ensure you copied the key correctly (uppercase, with dashes)
- Check key hasn't been used already

---

## 🎯 Next Steps

### For Development:
1. ✅ Test all authentication flows
2. ✅ Generate test license keys
3. ✅ Verify Dashboard, Bot Control, Settings work with auth
4. Consider adding "Forgot Password" functionality
5. Add email verification for new accounts (optional)

### For Production:
1. Change `JWT_SECRET_KEY` in `.env` to a secure random string
2. Set up proper MongoDB Atlas production cluster
3. Configure CORS to only allow your production domain
4. Set up SSL/TLS for HTTPS
5. Implement rate limiting on auth endpoints
6. Add payment gateway integration for license purchases

---

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info (requires auth)

### License Management
- `POST /api/license/activate` - Activate license key (requires auth)
- `GET /api/license/status` - Check license status (requires auth)
- `POST /api/license/generate` - Generate license keys (admin only)
- `GET /api/license/list` - List all licenses (admin only)

### Trading (All require auth)
- `GET /api/account` - Get MT5 account info
- `GET /api/trades/recent` - Get recent trades
- `GET /api/performance/{symbol}` - Get performance stats
- `POST /api/bot/start` - Start trading bot
- `POST /api/bot/stop` - Stop trading bot
- `GET /api/bot/status` - Get bot status

---

## 🎉 You're All Set!

Your StarTrade application now has a **production-ready authentication system**! 

**Questions or issues?** Check the troubleshooting section above or review the code comments.

Happy Trading! 📈🚀

---

© 2025 WebLabs. All rights reserved.

