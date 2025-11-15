# 🐍 Electron App - Python Bot Integration

This guide explains how the Python trading bot is integrated with the Electron app and how to set it up.

---

## 🎯 **Architecture Overview**

```
Electron App (Windows)
│
├── React Frontend (UI)
│   ├── Dashboard
│   ├── BotControls  ← User controls
│   └── Settings
│
├── Electron Main Process
│   ├── Window Management
│   ├── Python Bot Spawner  ← Starts/Stops bot
│   └── IPC Bridge  ← Communication
│
└── Python Bot (subprocess)
    ├── bot_main.py  ← Entry point
    ├── trading_bot.py  ← Core logic
    ├── MT5 Connection  ← Local MT5
    └── AI Models (.pkl)
```

---

## 🚀 **Quick Setup**

### **1. Install Prerequisites**

- ✅ **Python 3.11+** installed
- ✅ **Node.js 16+** installed
- ✅ **MetaTrader 5** installed on Windows

### **2. Run Setup Script**

```powershell
cd electron-app
.\setup-bot.bat
```

This will:
- Create Python virtual environment
- Install all dependencies (including MT5)
- Prepare the bot for use

### **3. Start Electron App**

```powershell
npm install
npm run electron-dev
```

---

## 🔄 **How It Works**

### **1. User Starts Bot from UI**

```javascript
// BotControls.jsx
const startBot = async () => {
  const config = {
    symbols: ['EURUSD', 'GBPUSD', 'USDJPY'],
    mt5Account: '12345678',
    mt5Password: 'password',
    mt5Server: 'BrokerName-Demo',
    maxRisk: 0.75,
    maxDailyLoss: 8.0,
    maxPositions: 5,
    minConfidence: 55.0
  };
  
  // Call Electron API (defined in preload.js)
  const result = await window.electron.botStart(config);
};
```

### **2. Electron Spawns Python Bot**

```javascript
// electron.js
ipcMain.handle('bot-start', async (event, config) => {
  // Spawn Python subprocess
  botProcess = spawn(pythonPath, [
    'bot_main.py',
    '--symbols', 'EURUSD,GBPUSD',
    '--account', config.mt5Account,
    '--password', config.mt5Password,
    '--server', config.mt5Server,
    // ... more args
  ]);
  
  // Capture stdout/stderr
  botProcess.stdout.on('data', (data) => {
    // Parse JSON logs from bot
    // Send to frontend via IPC
  });
});
```

### **3. Python Bot Runs Locally**

```python
# bot_main.py
async def main():
    # Initialize trading bot
    bot = TradingBot(
        mt5_account=args.account,
        mt5_password=args.password,
        mt5_server=args.server,
        symbols=['EURUSD', 'GBPUSD'],
        risk_settings={...}
    )
    
    # Main trading loop
    while True:
        signals = await bot.scan_for_signals()
        for signal in signals:
            await bot.place_trade(signal)
        await asyncio.sleep(30)
```

### **4. Bot Sends Logs to Frontend**

```python
# Bot outputs JSON logs
print(json.dumps({
    "timestamp": "2025-11-14T12:34:56Z",
    "level": "success",
    "message": "Trade placed: EURUSD BUY",
    "data": {"entry_price": 1.0850}
}))
```

```javascript
// Frontend receives logs in real-time
window.electron.onBotLog((log) => {
  console.log(log.message);
  // Display in UI
});
```

---

## 📂 **File Structure**

```
electron-app/
├── public/
│   ├── electron.js        # Main process (spawns bot)
│   └── preload.js         # IPC bridge
│
├── src/
│   ├── components/
│   │   ├── BotControls.jsx    # UI for bot control
│   │   └── Dashboard.jsx      # Shows bot status/logs
│   └── services/
│       └── api.js         # API client
│
└── python-bot/            # Python bot code
    ├── bot_main.py        # Entry point
    ├── trading_bot.py     # Core logic
    ├── trading_sessions.py
    ├── models/
    │   ├── trade.py
    │   └── user.py
    ├── requirements.txt
    └── venv/              # Python virtual environment
```

---

## 🔧 **Development Workflow**

### **Run in Development Mode**

```powershell
# Terminal 1: Start React dev server
cd electron-app
npm start

# Terminal 2: Start Electron
npm run electron-dev
```

This allows hot-reload for frontend changes.

### **Build for Production**

```powershell
npm run electron-pack
```

Creates `.exe` installer in `dist/` folder.

The packaged app will include:
- React build (static files)
- Python bot code
- Python virtual environment

---

## 🐛 **Troubleshooting**

### **"Python virtual environment not found!"**

```powershell
cd electron-app
.\setup-bot.bat
```

### **"ModuleNotFoundError: No module named 'MetaTrader5'"**

```powershell
cd python-bot
.\venv\Scripts\activate
pip install MetaTrader5==5.0.5388
```

### **"Failed to initialize MT5"**

- Ensure MetaTrader 5 is installed
- Check if MT5 is running
- Verify credentials (account, password, server)

### **Bot logs not showing**

- Open Electron DevTools (Ctrl+Shift+I)
- Check console for errors
- Verify bot process is running

---

## 📊 **API Reference**

### **Electron API (exposed to React)**

```javascript
// Start bot
await window.electron.botStart({
  symbols: ['EURUSD', 'GBPUSD'],
  mt5Account: '12345678',
  mt5Password: 'password',
  mt5Server: 'BrokerName-Demo',
  maxRisk: 0.75,
  maxDailyLoss: 8.0,
  maxPositions: 5,
  minConfidence: 55.0
});

// Stop bot
await window.electron.botStop();

// Get bot status
const status = await window.electron.botStatus();
// { running: true, pid: 12345 }

// Get bot logs
const logs = await window.electron.botLogs(100);

// Listen for real-time logs
const unsubscribe = window.electron.onBotLog((log) => {
  console.log(log.message);
});

// Cleanup when component unmounts
unsubscribe();
```

---

## 🔒 **Security Notes**

- ✅ **Local Execution**: Bot runs on user's PC, not on server
- ✅ **No API Credentials**: MT5 credentials stay local
- ✅ **Subprocess Isolation**: Bot runs as separate process
- ✅ **Context Isolation**: React can't access Node.js directly

---

## 📝 **Next Steps**

### **For Development:**

1. Edit Python bot code in `python-bot/`
2. Test changes locally
3. Copy updates to backend if needed

### **For Production:**

1. Test bot thoroughly in dev mode
2. Build Electron app: `npm run electron-pack`
3. Distribute `.exe` installer
4. Users run setup script on first launch

---

## 🎯 **Deployment Flow**

### **User Installation:**

```
1. Download StarTrade.exe
2. Run installer
3. Launch app
4. Run "Setup Bot" (first time only)
5. Enter MT5 credentials
6. Click "Start Bot"
7. Bot trades automatically!
```

---

## 🆘 **Support**

For issues or questions:
- Check logs in `electron-app/python-bot/logs/`
- Open Electron DevTools (Ctrl+Shift+I)
- Contact support@startrade.app

---

© 2025 StarTrade AI - Electron App Documentation

