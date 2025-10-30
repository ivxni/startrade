# 🚀 StarTrade Dashboard - Quick Start

Complete guide to get your Electron app running in **5 minutes**.

---

## ✅ Prerequisites

1. **Node.js 16+** installed
2. **Python backend** running (`api_server.py`)
3. **All dependencies** installed

---

## 📦 Step 1: Install Dependencies

```bash
cd electron-app
npm install
```

**This will install:**
- React 19
- Electron
- Axios
- SASS
- All other dependencies

---

## 🔧 Step 2: Start Python API

Open a **separate terminal**:

```bash
# From project root
cd ..
venv\Scripts\activate
python api_server.py
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Keep this running!** The Electron app needs this API.

---

## ⚡ Step 3: Start Electron App

Back in `electron-app/` folder:

```bash
npm run electron-dev
```

**This will:**
1. Start React dev server (localhost:3000)
2. Wait for React to be ready
3. Open Electron desktop window

**Wait ~10 seconds for React to compile...**

---

## 🎉 Step 4: You're Done!

You should now see:

```
┌─────────────────────────────────────┐
│ [Logo]                              │
│ StarTrade                           │
│ AI TRADING DASHBOARD                │
│                                     │
│ 📊 Dashboard      [ACTIVE]         │
│ 🤖 Bot Control                     │
│ ⚙️ Settings                        │
│                                     │
│ Balance: $476.29                   │
│ Equity: $469.05                    │
│ P&L: -$7.24                        │
│                                     │
│ [Recent Trades Table]              │
└─────────────────────────────────────┘
```

---

## 🎯 What You Can Do

### 1. Dashboard Tab
- View real-time account balance
- See P&L and equity
- Monitor performance by symbol
- Review recent trades

### 2. Bot Control Tab
- Start/Stop trading bot
- Select active symbols (EURUSD, GBPUSD, USDJPY)
- Set trading duration
- View adaptive AI parameters

### 3. Settings Tab
- Configure MT5 connection
- Adjust risk parameters
- Manage API keys

---

## 🔄 Auto-Updates

The dashboard updates automatically **every 5 seconds**:
- Account balance
- Recent trades
- Performance stats
- Bot status
- Adaptive parameters

---

## 🛠️ Troubleshooting

### ❌ "Cannot GET /"

**Cause**: React dev server is still compiling  
**Fix**: Wait 10-15 seconds, it will load

---

### ❌ "API not responding"

**Cause**: Python backend is not running  
**Fix**: Start `api_server.py` in separate terminal

```bash
venv\Scripts\activate
python api_server.py
```

---

### ❌ "Module not found: sass"

**Cause**: SASS not installed  
**Fix**: Install it

```bash
npm install sass
```

---

### ❌ "Port 3000 already in use"

**Cause**: React is already running  
**Fix**: Kill process or use different port

```bash
# Kill process on port 3000 (Windows)
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or use different port
set PORT=3001 && npm run electron-dev
```

---

## 📊 Testing the App

### Test 1: API Connection

Open browser: http://localhost:8000/docs

You should see FastAPI Swagger UI.

### Test 2: Account Data

```bash
curl http://localhost:8000/api/account
```

Should return account info JSON.

### Test 3: Recent Trades

```bash
curl http://localhost:8000/api/trades/recent?limit=5
```

Should return array of trades.

---

## 🎨 Customization

### Change Update Interval

In `Dashboard.jsx`:

```jsx
const UPDATE_INTERVAL = 10000; // 10 seconds instead of 5
```

### Change Trading Symbols

In `BotControls.jsx`:

```jsx
const [symbols] = useState(['EURUSD', 'XAUUSD', 'BTCUSD']);
```

### Change Theme Colors

In `styles/main.scss`:

```scss
$primary: #667eea;    // Your color
$secondary: #764ba2;  // Your color
```

---

## 📦 Build for Production

### Create .exe Installer

```bash
npm run electron-pack
```

**Output**: `dist/StarTrade Dashboard Setup 1.0.0.exe`

### Install & Run

1. Run the installer
2. Launch "StarTrade Dashboard" from Start Menu
3. Make sure Python backend is still running!

---

## 🚀 Next Steps

1. **Add TradingView Charts**
   - Install `lightweight-charts`
   - Create `Chart.jsx` component

2. **Add Notifications**
   - Use Electron's native notifications
   - Alert on trade execution

3. **Add Dark/Light Mode**
   - Create theme context
   - Toggle in settings

4. **Add Trade History Export**
   - Export to CSV/Excel
   - Filter by date/symbol

---

## 📞 Need Help?

Check the main README:
- API endpoints documentation
- Full project structure
- Code style guidelines

---

**Happy Trading! 🎉📈**

