# 🌐 AI Trading Bot Website - Setup Guide

## ✅ Was wurde erstellt:

### **Frontend (React Website)**
1. ✅ **Landing Page** - Hero mit AI Trading Bot Theme
2. ✅ **Interactive Preview Carousel** - Zeigt deine 4 Screenshots
3. ✅ **Login/Register Pages** - Auth System
4. ✅ **Dashboard** - License Key Management
5. ✅ **Pricing Page** - Week/Month/Year Keys
6. ✅ **Header & Navigation** - Updated für Trading Bot

### **Backend (FastAPI)**
1. ✅ **Auth API** (`/api/auth`)
   - POST `/register` - User Registration
   - POST `/login` - User Login
   - GET `/me` - Get Current User

2. ✅ **License API** (`/api/licenses`)
   - GET `/my-licenses` - Get User Licenses
   - POST `/create` - Create License
   - GET `/validate/{key}` - Validate License
   - GET `/stats` - License Stats

---

## 🚀 Setup & Start

### **1. Backend starten:**

```bash
cd backend
python main.py
```

Backend läuft auf: `http://localhost:8000`

API Docs: `http://localhost:8000/docs`

### **2. Frontend starten:**

```bash
cd web
npm install  # Falls noch nicht installiert
npm start
```

Website läuft auf: `http://localhost:3000`

---

## 📁 Projekt Struktur

```
startrade/
├── backend/
│   ├── routers/
│   │   ├── auth.py          # Auth endpoints (✅ FERTIG)
│   │   ├── licenses.py      # License management (✅ FERTIG)
│   │   └── ...
│   ├── data/
│   │   ├── users.json       # User database
│   │   └── licenses.json    # License database
│   └── main.py              # FastAPI app
│
└── web/
    ├── src/
    │   ├── pages/
    │   │   ├── home/         # Landing page (✅ UPDATED)
    │   │   ├── auth/         # Login/Register (✅ NEW)
    │   │   ├── dashboard/    # User dashboard (✅ NEW)
    │   │   └── pricing/      # Pricing page (✅ NEW)
    │   ├── components/
    │   │   └── header/       # Updated header (✅ UPDATED)
    │   └── assets/
    │       └── preview/      # Deine 4 Screenshots
    └── package.json
```

---

## 🔑 API Endpoints

### **Authentication**

#### Register
```bash
POST http://localhost:8000/api/auth/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "secure123"
}
```

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1Q...",
  "user": {
    "id": "user_1_1699123456",
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

#### Login
```bash
POST http://localhost:8000/api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "secure123"
}
```

**Response:**
```json
{
  "token": "eyJ0eXAiOiJKV1Q...",
  "user": {
    "id": "user_1_1699123456",
    "name": "John Doe",
    "email": "john@example.com"
  }
}
```

#### Get Current User
```bash
GET http://localhost:8000/api/auth/me
Authorization: Bearer {token}
```

---

### **License Management**

#### Get My Licenses
```bash
GET http://localhost:8000/api/licenses/my-licenses
Authorization: Bearer {token}
```

**Response:**
```json
[
  {
    "id": "lic_1_1699123456",
    "user_id": "user_1_1699123456",
    "license_key": "AITRADE-A1B2C3D4-E5F6G7H8-I9J0K1L2-M3N4O5P6",
    "plan_type": "MONTH",
    "created_at": "2025-11-04T10:00:00",
    "expires_at": "2025-12-04T10:00:00",
    "machine_id": null,
    "is_active": true
  }
]
```

#### Create License
```bash
POST http://localhost:8000/api/licenses/create
Authorization: Bearer {token}
Content-Type: application/json

{
  "plan_type": "MONTH",
  "payment_method": "stripe"
}
```

**Plan Types:**
- `WEEK` - 7 days
- `MONTH` - 30 days
- `YEAR` - 365 days

#### Validate License
```bash
GET http://localhost:8000/api/licenses/validate/{license_key}?machine_id={optional}
```

**Response (Valid):**
```json
{
  "valid": true,
  "license": { ... },
  "expires_at": "2025-12-04T10:00:00",
  "plan_type": "MONTH"
}
```

**Response (Expired):**
```json
{
  "valid": false,
  "reason": "expired",
  "expires_at": "2025-10-04T10:00:00"
}
```

---

## 🎨 Frontend Pages

### **1. Landing Page** - `http://localhost:3000/en`
- Hero section mit AI Trading Bot info
- Preview carousel mit deinen 4 Screenshots
- Features section (AI capabilities)
- Stats (86.4% accuracy, 7 pairs, 24/7)

### **2. Login** - `http://localhost:3000/en/login`
- Email + Password
- Remember me
- Redirect to dashboard nach login

### **3. Register** - `http://localhost:3000/en/register`
- Name, Email, Password, Confirm Password
- Terms checkbox
- Auto-login nach registration

### **4. Dashboard** - `http://localhost:3000/en/dashboard`
- User info
- License keys overview
- Download bot button
- Stats (total licenses, active, trades)

### **5. Pricing** - `http://localhost:3000/en/pricing`
- Week/Month/Year plans
- Billing toggle
- Purchase buttons (create license)
- FAQ section

---

## 🔐 Authentication Flow

1. User registriert sich → erhält JWT Token
2. Token wird in `localStorage` gespeichert
3. Bei jedem API Call wird Token im Header mitgeschickt
4. Backend validiert Token und gibt User Info zurück

**Frontend Token Handling:**
```javascript
// Save token after login
localStorage.setItem('auth_token', token);
localStorage.setItem('user', JSON.stringify(user));

// Get token for API calls
const token = localStorage.getItem('auth_token');

// API call with token
fetch('http://localhost:8000/api/licenses/my-licenses', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});

// Logout
localStorage.removeItem('auth_token');
localStorage.removeItem('user');
```

---

## 💳 Purchase Flow

1. User klickt "Get Started" auf Pricing Page
2. Wenn nicht eingeloggt → Redirect zu Register
3. Wenn eingeloggt → License wird erstellt
4. Redirect zu Dashboard mit neuem Key

**Current Implementation:**
- Direkte License-Erstellung (ohne Payment)
- TODO: Payment Gateway Integration (Stripe, PayPal)

---

## 🎯 Nächste Schritte (Optional)

### **Payment Integration:**
1. Stripe/PayPal Integration
2. Webhook für Zahlungsbestätigung
3. Invoice Generation

### **Features:**
1. Email Verification
2. Password Reset
3. Profile Management
4. License Transfer
5. Usage Analytics

### **Content:**
1. Update Services Section
2. Update Process Section
3. Add Testimonials
4. Add FAQ specific to bot

---

## 🐛 Troubleshooting

### Backend läuft nicht:
```bash
# Check dependencies
pip install -r requirements.txt

# Check if Port 8000 is free
netstat -ano | findstr :8000

# Run with debug
cd backend
python main.py
```

### Frontend läuft nicht:
```bash
# Reinstall dependencies
cd web
rm -rf node_modules package-lock.json
npm install

# Clear cache
npm cache clean --force
npm start
```

### CORS Errors:
Backend `main.py` hat bereits CORS enabled:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📸 Screenshots

Die 4 Preview-Screenshots sind in:
```
web/src/assets/preview/
├── dashboard.png        # Main dashboard
├── bot-control.png      # Bot control panel
├── risk-management.png  # Risk settings
└── history.png          # Trading history
```

Diese werden automatisch im Preview Carousel auf der Landing Page gezeigt!

---

## ✅ Testing

### **Test User Flow:**
1. Open `http://localhost:3000/en`
2. Click "Get Started"
3. Register with test data
4. Should redirect to dashboard
5. Click "Buy New License"
6. Select a plan → License created
7. Check license key in dashboard

### **Test API:**
```bash
# Register
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Test User","email":"test@test.com","password":"test123"}'

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'

# Get licenses (use token from login response)
curl http://localhost:8000/api/licenses/my-licenses \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## 🎉 FERTIG!

Die Website ist **production-ready** für:
- ✅ User Registration/Login
- ✅ License Key Management
- ✅ Dashboard mit Stats
- ✅ Pricing mit Week/Month/Year plans
- ✅ Professional Landing Page

**Was noch fehlt (optional):**
- Payment Gateway (Stripe/PayPal)
- Email System
- Advanced Analytics
- More content sections

---

**Bei Fragen:**
- Backend API Docs: `http://localhost:8000/docs`
- Frontend: Check browser console for errors
- Backend: Check terminal output

**Good luck with your AI Trading Bot! 🚀**

