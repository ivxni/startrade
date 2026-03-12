# 🐍 StarTrade Python Trading Bot

This folder contains the Python trading bot that runs locally on the user's Windows PC.

---

## 📦 **Setup**

### **1. Create Virtual Environment**

```powershell
cd electron-app\python-bot
python -m venv venv
.\venv\Scripts\activate
```

### **2. Install Dependencies**

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 🚀 **Usage**

The bot is automatically started by Electron. You don't need to run it manually.

### **Manual Testing (Optional)**

```powershell
python bot_main.py --symbols EURUSD,GBPUSD,USDJPY --account YOUR_MT5_ACCOUNT --password YOUR_MT5_PASSWORD --server YOUR_MT5_SERVER
```

---

## 📂 **Files**

| File | Description |
|------|-------------|
| `bot_main.py` | Entry point for the bot |
| `trading_bot.py` | Core trading logic |
| `trading_sessions.py` | Trading session management |
| `models/` | Data models (Trade, User, etc.) |
| `requirements.txt` | Python dependencies |

---

## 🔧 **Configuration**

Bot settings are passed via command-line arguments from Electron:

- `--symbols`: Trading symbols (comma-separated)
- `--account`: MT5 account number
- `--password`: MT5 password
- `--server`: MT5 server
- `--max-risk`: Max risk per trade (%)
- `--max-daily-loss`: Max daily loss (%)
- `--max-positions`: Max open positions
- `--min-confidence`: Min confidence threshold (%)

---

## 📊 **Output Format**

The bot outputs JSON-formatted logs to stdout, which Electron captures:

```json
{
  "timestamp": "2025-11-14T12:34:56.789Z",
  "level": "info",
  "message": "Trade placed successfully",
  "data": {
    "symbol": "EURUSD",
    "direction": "BUY",
    "entry_price": 1.0850
  }
}
```

---

## ⚠️ **Important Notes**

- **Windows Only**: MT5 only works on Windows
- **Local Execution**: Bot runs on user's PC, not on server
- **MT5 Required**: MetaTrader 5 must be installed
- **Admin Rights**: May require admin rights for MT5 connection

---

## 🐛 **Troubleshooting**

### "ModuleNotFoundError: No module named 'MetaTrader5'"

```powershell
pip install MetaTrader5==5.0.5388
```

### "Failed to initialize MT5"

- Ensure MetaTrader 5 is installed
- Check if MT5 is running
- Verify account credentials

### "Import Error: trading_bot"

```powershell
# Make sure you're in the python-bot directory
cd electron-app\python-bot
```

---

## 📝 **Development**

When updating the bot:

1. Edit files in `backend/` (main project)
2. Copy changes to `electron-app/python-bot/`
3. Test in Electron app

---

© 2025 StarTrade AI - Trading Bot

