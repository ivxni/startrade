# StarTrade - Complete Setup Guide

**AI-Powered Trading Bot by WebLabs**

## 📋 Table of Contents

1. [System Requirements](#system-requirements)
2. [MongoDB Setup](#mongodb-setup)
3. [Backend Setup](#backend-setup)
4. [Frontend Setup](#frontend-setup)
5. [Testing the Application](#testing-the-application)
6. [Troubleshooting](#troubleshooting)

---

## 🖥️ System Requirements

- **Python**: 3.10 or higher
- **Node.js**: 18.x or higher
- **MongoDB**: 6.0 or higher
- **MetaTrader 5**: Latest version
- **RAM**: 4GB minimum (8GB recommended)
- **OS**: Windows 10/11 (for MT5), macOS/Linux (backend only)

---

## 🗄️ MongoDB Setup

### Option A: Local MongoDB (Recommended for Development)

**Windows:**
1. Download MongoDB Community Server: https://www.mongodb.com/try/download/community
2. Install with default settings
3. MongoDB will run as a Windows Service automatically

**Verify Installation:**
```bash
# Open Command Prompt
mongo --version

# Or check if service is running
sc query MongoDB
```

### Option B: MongoDB Atlas (Cloud - Recommended for Production)

1. Create account: https://www.mongodb.com/cloud/atlas
2. Create a free cluster (M0 Sandbox)
3. Add your IP to whitelist (or allow from anywhere: 0.0.0.0/0)
4. Create database user
5. Get connection string: `mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/startrade`

---

## 🐍 Backend Setup

### Step 1: Navigate to Backend Directory
```bash
cd backend
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment
```bash
# Copy example env file
copy env.example .env   # Windows
# or
cp env.example .env     # macOS/Linux
```

Edit `.env` file:
```env
# For Local MongoDB
MONGODB_URL=mongodb://localhost:27017

# For MongoDB Atlas
MONGODB_URL=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/startrade

# Generate secure JWT secret
JWT_SECRET_KEY=your-super-secret-key-here  # Generate with: openssl rand -hex 32

# CORS (add your frontend URL)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Step 5: Start Backend Server
```bash
# Option 1: Direct run
python main.py

# Option 2: Use start script
# Windows
start.bat

# macOS/Linux
chmod +x start.sh
./start.sh
```

**Expected Output:**
```
╔═══════════════════════════════════════════╗
║   StarTrade API - WebLabs                ║
║   AI-Powered Trading Bot Backend         ║
╚═══════════════════════════════════════════╝

🔌 Connecting to MongoDB at mongodb://localhost:27017
✅ Connected to MongoDB!
🌐 Server: http://0.0.0.0:8000
📚 Docs: http://0.0.0.0:8000/docs
```

**Verify Backend:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs (Interactive API documentation)
- Health: http://localhost:8000/health

---

## ⚛️ Frontend Setup

### Step 1: Navigate to Frontend Directory
```bash
cd electron-app
```

### Step 2: Install Dependencies
```bash
npm install
```

### Step 3: Start Development Server
```bash
npm start
```

**Expected Output:**
```
Compiled successfully!

You can now view startrade-dashboard in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000
```

The Electron app will automatically open!

---

## 🧪 Testing the Application

### 1. Register a User

**Option A: Using Swagger UI**
1. Open http://localhost:8000/docs
2. Expand `POST /api/auth/register`
3. Click "Try it out"
4. Fill in:
```json
{
  "email": "trader@weblabs.com",
  "username": "trader123",
  "password": "SecurePass123"
}
```
5. Click "Execute"

**Option B: Using curl**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "trader@weblabs.com",
    "username": "trader123",
    "password": "SecurePass123"
  }'
```

### 2. Login

**Using Swagger UI:**
1. Expand `POST /api/auth/login`
2. Fill in username and password
3. Copy the `access_token` from response

**Using curl:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "trader123",
    "password": "SecurePass123"
  }'
```

Save the token: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

### 3. Test Protected Endpoints

**In Swagger UI:**
1. Click "Authorize" button (🔓 icon at top)
2. Paste your token
3. Click "Authorize"
4. Now you can test all endpoints!

**Using curl:**
```bash
# Get account info
curl http://localhost:8000/api/account \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 4. Configure MT5 Settings

1. In the Electron app, go to **Settings** tab
2. Fill in:
   - **Account Number**: Your MT5 account
   - **Server**: e.g., `BlackBullMarkets-Demo`
   - **Password**: Your MT5 password
3. Click "Test Connection"
4. Click "Save Settings"

### 5. Start Trading Bot

1. Go to **Bot Control** tab
2. Select symbols (EURUSD, GBPUSD, etc.)
3. Set trading duration (hours)
4. Click "Start Bot"

---

## 🐛 Troubleshooting

### Backend Issues

**Problem: "Failed to connect to MongoDB"**
```
Solution:
1. Check if MongoDB is running:
   - Windows: Services → MongoDB → Status: Running
   - macOS/Linux: sudo systemctl status mongod
2. Verify MONGODB_URL in .env
3. For Atlas: Check IP whitelist and credentials
```

**Problem: "Module not found" errors**
```
Solution:
pip install -r requirements.txt --force-reinstall
```

**Problem: "Port 8000 already in use"**
```
Solution:
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

### Frontend Issues

**Problem: "Cannot connect to backend"**
```
Solution:
1. Check if backend is running (http://localhost:8000/health)
2. Verify CORS settings in backend/.env
3. Check API_BASE_URL in electron-app/src/services/api.js
```

**Problem: "npm install fails"**
```
Solution:
1. Delete node_modules and package-lock.json
2. npm cache clean --force
3. npm install
```

### MT5 Integration Issues

**Problem: "Failed to initialize MT5"**
```
Solution:
1. Install MetaTrader 5
2. Open MT5 at least once
3. Login manually first
4. Check MT5 terminal is allowed in firewall
```

**Problem: "Invalid MT5 credentials"**
```
Solution:
1. Verify account number, password, server
2. Check if it's demo or live account
3. Try logging in manually in MT5 first
```

### MongoDB Issues

**Problem: "Connection timeout"**
```
Solution:
1. Check MongoDB service is running
2. For Atlas: Check network/IP whitelist
3. Verify connection string format
4. Test connection: mongo "YOUR_CONNECTION_STRING"
```

---

## 📊 Next Steps

### For Development:
- [ ] Test all API endpoints in Swagger UI
- [ ] Create sample trades in MongoDB
- [ ] Test bot start/stop functionality
- [ ] Configure MT5 with demo account
- [ ] Test all UI components

### For Production:
- [ ] Setup MongoDB Atlas
- [ ] Generate secure JWT secret
- [ ] Configure production CORS
- [ ] Setup SSL/HTTPS
- [ ] Deploy backend to server
- [ ] Build Electron app installer
- [ ] Setup monitoring and logging

---

## 🆘 Getting Help

**Documentation:**
- Backend API: http://localhost:8000/docs
- Frontend README: electron-app/README.md
- Backend README: backend/README.md

**Common Commands:**
```bash
# Backend
cd backend
python main.py

# Frontend
cd electron-app
npm start

# MongoDB
mongod --dbpath /path/to/data  # Start MongoDB
mongo                           # MongoDB shell
```

---

**© 2025 WebLabs. All rights reserved.**

**StarTrade** - AI-Powered Trading Bot

