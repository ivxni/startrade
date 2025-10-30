# ⚡ **ELECTRON APP SETUP GUIDE**

## 🎯 **ÜBERSICHT**

Du hast jetzt:
- ✅ **FastAPI Backend** (`api_server.py`)
- ✅ **React Frontend** (in `electron-files/`)
- ✅ **Electron Wrapper** für Desktop App
- ✅ **Alle Components** (Dashboard, BotControls, Settings)
- ✅ **SCSS Styles** (modern, glassmorphism design)

---

## 🚀 **SCHNELLSTART (3 SCHRITTE)**

### **SCHRITT 1: React App erstellen**

```batch
setup_electron_app.bat
```

**Das macht:**
- Erstellt React App mit `create-react-app`
- Installiert Electron, electron-builder, etc.
- Installiert dependencies (axios, sass, lightweight-charts)

**Dauer:** ~5-10 Minuten (je nach Internet)

---

### **SCHRITT 2: Dateien kopieren**

```batch
copy_electron_files.bat
```

**Das macht:**
- Kopiert alle React Components nach `electron-app/src/`
- Kopiert `electron.js` nach `electron-app/public/`
- Kopiert SCSS Styles

**Wichtig:** Nach diesem Schritt musst du manuell das `package.json` anpassen!

**Öffne:** `electron-app/package.json`

**Füge hinzu/ändere:**
```json
{
  "main": "public/electron.js",
  "homepage": "./",
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "electron": "electron .",
    "electron-dev": "concurrently \"cross-env BROWSER=none npm start\" \"wait-on http://localhost:3000 && electron .\"",
    "electron-pack": "npm run build && electron-builder build --win"
  }
}
```

---

### **SCHRITT 3: Starten!**

#### **Terminal 1: API Server**
```batch
start_api_server.bat
```

**Output:**
```
🚀 STARTRADE API SERVER
📡 Running on: http://localhost:8000
📖 Docs: http://localhost:8000/docs
```

#### **Terminal 2: Electron App**
```batch
start_electron_dev.bat
```

**Output:**
```
Starting React Dev Server...
Compiled successfully!
Opening Electron window...
```

**Result:** Desktop App öffnet sich! 🎉

---

## 📁 **PROJECT STRUCTURE**

```
startrade/
├── src/                          # Python Backend (existing)
│   ├── trade_database.py
│   ├── auto_trader_mt5.py
│   └── ...
│
├── api_server.py                 # ✨ NEW: FastAPI Backend
├── start_api_server.bat          # ✨ NEW: Start API
│
├── electron-files/               # ✨ NEW: React Source Files
│   ├── electron.js               # Electron main process
│   ├── package.json              # Package config template
│   └── src/
│       ├── App.jsx               # Main App
│       ├── index.js              # Entry point
│       ├── components/
│       │   ├── Dashboard.jsx     # Dashboard view
│       │   ├── BotControls.jsx   # Bot control panel
│       │   └── Settings.jsx      # Settings panel
│       └── styles/
│           ├── main.scss         # Global styles
│           ├── dashboard.scss
│           ├── bot-controls.scss
│           └── settings.scss
│
├── electron-app/                 # ✨ NEW: Generated React App
│   ├── public/
│   │   ├── index.html
│   │   └── electron.js           # Copied from electron-files
│   ├── src/                      # Copied from electron-files
│   ├── package.json              # Modified
│   └── node_modules/             # npm install
│
├── setup_electron_app.bat        # ✨ NEW: Setup script
├── copy_electron_files.bat       # ✨ NEW: Copy files
└── start_electron_dev.bat        # ✨ NEW: Start dev mode
```

---

## 🎨 **WAS DU BEKOMMST**

### **Dashboard View**
- ✅ Live Balance/Equity/P&L
- ✅ Performance by Symbol (EURUSD, GBPUSD, USDJPY)
- ✅ Recent Trades Table
- ✅ Real-time Updates (every 5 seconds)

### **Bot Control View**
- ✅ Start/Stop Bot
- ✅ Symbol Selection (mit Auto-Disable Status)
- ✅ Duration Slider (1-24 hours)
- ✅ Adaptive Parameters Display
- ✅ Manual Parameter Update Button

### **Settings View**
- ✅ MT5 Connection Settings
- ✅ Risk Management (Risk %, Daily Loss, etc.)
- ✅ API Keys (FRED, NewsAPI)
- ✅ AI Settings (Adaptive Learning, RL, etc.)

---

## 🔧 **DEVELOPMENT**

### **API Endpoints**

```
GET  /                          # Health check
GET  /api/account               # MT5 account info
GET  /api/trades/recent         # Recent trades
GET  /api/trades/{symbol}       # Trades for symbol
GET  /api/performance/{symbol}  # Performance stats
GET  /api/adaptive-params       # All adaptive params
GET  /api/adaptive-params/{symbol}  # Symbol params
GET  /api/bot/status            # Bot status
POST /api/bot/start             # Start bot
POST /api/bot/stop              # Stop bot
POST /api/adaptive-params/update  # Update params
```

**API Docs:** http://localhost:8000/docs

### **React Components Anpassen**

```jsx
// electron-app/src/components/Dashboard.jsx
// Edit as you like!

import React from 'react';
import './dashboard.scss';

const Dashboard = () => {
  // Your code here
  return (
    <div className="dashboard">
      {/* Your UI */}
    </div>
  );
};
```

### **Styles Anpassen**

```scss
// electron-app/src/styles/main.scss
$primary: #667eea;  // Change colors here!
$secondary: #764ba2;

// Your custom styles...
```

---

## 📦 **BUILD FÜR PRODUCTION**

### **Schritt 1: Build React App**
```bash
cd electron-app
npm run build
```

### **Schritt 2: Build Electron .exe**
```bash
npm run electron-pack
```

**Output:** `electron-app/dist/StartTrade Dashboard Setup 1.0.0.exe`

**Größe:** ~150-200 MB

---

## 🎯 **FEATURES**

### **Aktuelle Features:**
- ✅ Modern Dark UI (Glassmorphism)
- ✅ Real-time Data Updates
- ✅ Dashboard mit Stats
- ✅ Bot Control Panel
- ✅ Settings Panel
- ✅ Responsive Design

### **Nächste Features (optional):**
- 📊 TradingView Charts (lightweight-charts)
- 📈 Equity Curve Chart
- 🔔 Desktop Notifications
- 📊 Advanced Analytics
- 🎨 Theme Switcher (Dark/Light)
- ⚙️ System Tray Integration

---

## 🐛 **TROUBLESHOOTING**

### **Problem: "Node.js is not installed"**
**Lösung:** Download & Install Node.js von https://nodejs.org/

### **Problem: "Failed to create React app"**
**Lösung:**
```bash
# Clear npm cache
npm cache clean --force

# Try again
npx create-react-app electron-app
```

### **Problem: "API Server not responding"**
**Lösung:** Stelle sicher dass `start_api_server.bat` läuft!

### **Problem: "Module not found: Can't resolve './styles/main.scss'"**
**Lösung:** Stelle sicher dass alle SCSS files kopiert wurden:
```bash
copy_electron_files.bat
```

### **Problem: "Electron window is blank"**
**Lösung:**
1. Check if React Dev Server is running (localhost:3000)
2. Open DevTools in Electron (F12)
3. Check console for errors

---

## 💡 **NÄCHSTE SCHRITTE**

### **1. Teste die App**
```batch
# Terminal 1
start_api_server.bat

# Terminal 2
start_electron_dev.bat
```

### **2. Customize UI**
- Ändere Farben in `electron-app/src/styles/main.scss`
- Passe Components an in `electron-app/src/components/`

### **3. Add Charts**
```bash
cd electron-app
npm install lightweight-charts

# Then use in component:
import { createChart } from 'lightweight-charts';
```

### **4. Build für Production**
```bash
cd electron-app
npm run electron-pack
```

---

## 🎉 **DU HAST JETZT:**

✅ **FastAPI Backend** (Python bleibt wie es ist!)
✅ **React Frontend** (JSX + SCSS wie du's magst!)
✅ **Electron Desktop App** (Moderne UI!)
✅ **Real-time Updates** (WebSocket ready!)
✅ **Ready to Customize** (Alles offen!)

---

## 📞 **SUPPORT**

### **API Docs:**
http://localhost:8000/docs

### **React Docs:**
https://react.dev/

### **Electron Docs:**
https://www.electronjs.org/

---

## 🚀 **QUICK COMMANDS**

```batch
# Setup (einmalig)
setup_electron_app.bat
copy_electron_files.bat

# Development (täglich)
start_api_server.bat          # Terminal 1
start_electron_dev.bat        # Terminal 2

# Build (für Distribution)
cd electron-app
npm run electron-pack
```

---

**LOS GEHT'S! VIEL ERFOLG MIT DER ELECTRON APP!** ⚡🚀


