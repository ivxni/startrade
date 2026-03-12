# 🚀 StarTrade Electron App - Complete Setup Guide

This guide will walk you through setting up the Electron app with the integrated Python trading bot.

---

## ⚡ **Quick Start (5 Minutes)**

```powershell
# 1. Install Node dependencies
cd electron-app
npm install

# 2. Setup Python bot
.\setup-bot.bat

# 3. Start app in dev mode
npm run electron-dev
```

Done! The app should launch. 🎉

---

## 📋 **Prerequisites**

Before starting, ensure you have:

- ✅ **Windows OS** (required for MT5)
- ✅ **Python 3.11+** installed
  - Download: https://www.python.org/downloads/
  - ⚠️ Check "Add Python to PATH" during installation!
- ✅ **Node.js 16+** installed
  - Download: https://nodejs.org/
- ✅ **MetaTrader 5** installed
  - Download: https://www.metatrader5.com/
- ✅ **MT5 Demo Account** (for testing)
  - Create in MT5: File → Open Account

---

## 🔧 **Detailed Setup**

### **Step 1: Clone/Download Project**

```powershell
cd C:\Users\YourName\Desktop
# (Project should already be here)
cd startrade\electron-app
```

---

### **Step 2: Install Node Dependencies**

```powershell
npm install
```

This installs:
- React 19
- Electron
- SCSS support
- Axios for API calls
- FontAwesome icons

**Expected time:** 2-3 minutes

---

### **Step 3: Setup Python Bot**

```powershell
.\setup-bot.bat
```

This script will:
1. ✅ Check Python installation
2. ✅ Create virtual environment in `python-bot/venv`
3. ✅ Install dependencies (MetaTrader5, pandas, scikit-learn)
4. ✅ Prepare bot for use

**Expected time:** 3-5 minutes

**If you see errors:**

- **"Python is not installed"**
  - Install Python from https://www.python.org/downloads/
  - Restart terminal after installation

- **"Failed to install dependencies"**
  - Try: `python -m pip install --upgrade pip`
  - Then run `.\setup-bot.bat` again

---

### **Step 4: Start App in Development Mode**

```powershell
npm run electron-dev
```

This will:
1. Start React dev server (port 3000)
2. Wait for React to be ready
3. Launch Electron window

**Expected time:** 10-20 seconds

---

## 🎮 **Using the App**

### **1. Login**

- Use your StarTrade account credentials
- (Or register a new account)

### **2. Activate License**

- Go to Settings
- Enter your license key
- Click "Activate"

### **3. Configure MT5**

- Go to Settings
- Enter MT5 credentials:
  - Account number
  - Password
  - Server (e.g., "BrokerName-Demo")
- Click "Test Connection"

### **4. Start Trading Bot**

- Go to Bot Controls
- Select symbols (EURUSD, GBPUSD, etc.)
- Choose Auto-Trade or Signals Only
- Click "Start Bot"

The bot will:
- ✅ Connect to your MT5 account
- ✅ Scan markets every 30 seconds
- ✅ Generate AI signals
- ✅ Execute trades automatically (if Auto-Trade enabled)
- ✅ Show real-time logs

---

## 📦 **Building for Production**

### **Create Installer**

```powershell
npm run electron-pack
```

This creates:
- `dist/StarTrade Setup.exe` (installer)
- `dist/win-unpacked/` (portable version)

**Expected time:** 5-10 minutes

---

## 🔧 **Advanced Configuration**

### **API URL**

By default, the app connects to `http://localhost:8000` for backend API.

To change this, edit `src/services/api.js`:

```javascript
const API_BASE_URL = 'https://api.startrade.app'; // Production
```

### **Risk Settings**

Risk settings are stored in `localStorage`:

- `maxRisk`: Max risk per trade (%)
- `maxDailyLoss`: Max daily loss (%)
- `maxPositions`: Max open positions
- `minConfidence`: Min confidence threshold (%)

Edit these in Settings page.

---

## 🐛 **Troubleshooting**

### **App won't start**

```powershell
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
npm run electron-dev
```

### **Bot won't start**

- ✅ Check Python venv exists: `python-bot\venv\Scripts\python.exe`
- ✅ Reinstall: `.\setup-bot.bat`
- ✅ Check MT5 is running
- ✅ Verify MT5 credentials

### **"Python virtual environment not found"**

```powershell
cd python-bot
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### **"ModuleNotFoundError: No module named 'MetaTrader5'"**

```powershell
cd python-bot
.\venv\Scripts\activate
pip install MetaTrader5==5.0.5388
```

### **"Failed to initialize MT5"**

- ✅ Ensure MT5 is installed
- ✅ Check if MT5 is running (open MT5 app)
- ✅ Try restarting MT5
- ✅ Check credentials (account, password, server)

### **Bot logs not showing**

- Press `Ctrl+Shift+I` to open DevTools
- Check Console tab for errors
- Verify bot process is running in Task Manager

---

## 📁 **Project Structure**

```
electron-app/
│
├── public/
│   ├── electron.js          # Main process (spawns bot)
│   └── preload.js           # IPC bridge
│
├── src/
│   ├── components/
│   │   ├── Dashboard.jsx
│   │   ├── BotControls.jsx  # Bot UI
│   │   └── Settings.jsx
│   ├── services/
│   │   └── api.js           # API client
│   └── App.jsx
│
├── python-bot/              # Python trading bot
│   ├── bot_main.py          # Entry point
│   ├── trading_bot.py       # Core logic
│   ├── models/              # Data models
│   ├── venv/                # Python virtual env
│   └── requirements.txt
│
├── setup-bot.bat            # Bot setup script
└── package.json
```

---

## 🎯 **What's Next?**

1. ✅ Test bot with demo account
2. ✅ Monitor performance
3. ✅ Adjust risk settings
4. ✅ Add more symbols
5. ✅ Build production installer
6. ✅ Deploy to users!

---

## 📚 **Additional Resources**

- **Python Bot Documentation**: `python-bot/README.md`
- **Integration Guide**: `ELECTRON_BOT_SETUP.md`
- **General README**: `README.md`

---

## 🆘 **Support**

Need help? Contact us:

- 📧 Email: support@startrade.app
- 💬 Discord: [StarTrade Community]
- 📖 Docs: https://docs.startrade.app

---

© 2025 StarTrade AI - Trading Bot Platform

