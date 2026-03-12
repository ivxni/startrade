# ⚡ StarTrade Dashboard

Modern AI Trading Dashboard built with **Electron + React + SCSS**

![StarTrade Logo](src/assets/img/Logo.png)

---

## 🎯 Features

- **Real-time Dashboard**: Live account stats, P&L, and performance metrics
- **Bot Control**: Start/stop trading bot, select symbols, adjust parameters
- **Adaptive AI**: View and manage AI-learned trading parameters
- **Modern UI**: Glassmorphism design with fluid animations
- **Desktop App**: Native Windows application with Electron

---

## 🛠️ Tech Stack

- **Frontend**: React 19, JSX, SCSS
- **Desktop**: Electron
- **API Client**: Axios
- **Charts**: Lightweight Charts (TradingView)
- **Build**: React Scripts + Electron Builder

---

## 🚀 Getting Started

### Prerequisites

- Node.js 16+ installed
- Python backend running (`api_server.py` on port 8000)

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run electron-dev

# Build for production
npm run electron-pack
```

---

## 📂 Project Structure

```
electron-app/
├── public/
│   ├── electron.js          # Electron main process
│   └── index.html
├── src/
│   ├── assets/
│   │   └── img/
│   │       └── Logo.png     # StarTrade Logo
│   ├── components/
│   │   ├── Dashboard.jsx    # Main dashboard view
│   │   ├── BotControls.jsx  # Bot control panel
│   │   └── Settings.jsx     # Settings page
│   ├── services/
│   │   └── api.js           # API client (Axios)
│   ├── styles/
│   │   ├── main.scss        # Global styles
│   │   ├── dashboard.scss   # Dashboard styles
│   │   ├── bot-controls.scss
│   │   └── settings.scss
│   ├── App.jsx              # Root component
│   └── index.js             # React entry point
├── package.json
└── README.md
```

---

## 🎨 Design System

### Colors

- **Primary**: `#667eea` (Purple Blue)
- **Secondary**: `#764ba2` (Dark Purple)
- **Success**: `#4ade80` (Green)
- **Danger**: `#ef4444` (Red)
- **Dark**: `#1a1a2e` (Background)
- **Text**: `#e4e4e7` (Light Gray)

### Typography

- **Font**: `-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto'`
- **Sizes**: 11px (small) → 24px (large)

---

## 🔌 API Endpoints

### Account
- `GET /api/account` - Get MT5 account info

### Trades
- `GET /api/trades/recent?limit=50` - Get recent trades
- `GET /api/trades/{symbol}` - Get trades by symbol

### Performance
- `GET /api/performance/{symbol}?days=7` - Get performance stats

### Bot Control
- `GET /api/bot/status` - Get bot status
- `POST /api/bot/start` - Start trading bot
- `POST /api/bot/stop` - Stop trading bot

### Adaptive Parameters
- `GET /api/adaptive-params` - Get all adaptive parameters
- `POST /api/adaptive-params/update` - Update parameters

---

## 🧪 Development

### Run in Dev Mode

```bash
npm run electron-dev
```

This will:
1. Start React dev server (localhost:3000)
2. Wait for React to be ready
3. Launch Electron window

### Build for Production

```bash
npm run electron-pack
```

Creates `.exe` installer in `dist/` folder.

---

## 📝 Code Style

- **Language**: English comments and documentation
- **Format**: Clean, readable, well-documented
- **Components**: Functional components with hooks
- **API**: Centralized in `services/api.js`
- **Styling**: SCSS with BEM-like naming

### Example Component

```jsx
import React, { useState, useEffect } from 'react';
import API from '../services/api';
import './MyComponent.scss';

/**
 * My Component
 * Description of what this component does
 */
const MyComponent = () => {
  const [data, setData] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  /**
   * Fetch data from API
   */
  const fetchData = async () => {
    try {
      const res = await API.Account.getAccountInfo();
      setData(res.data);
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  };

  return (
    <div className="my-component">
      {/* Your UI here */}
    </div>
  );
};

export default MyComponent;
```

---

## 🐛 Troubleshooting

### "Cannot GET /"
→ React dev server is still loading, wait 10 seconds

### "API not responding"
→ Ensure Python backend is running: `python api_server.py`

### "Module not found: sass"
→ Install SASS: `npm install sass`

---

## 📊 Performance

- **Update Interval**: 5 seconds (dashboard & bot status)
- **API Timeout**: 10 seconds
- **Bundle Size**: ~2MB (optimized)

---

## 🔒 Security

- API runs on localhost only
- No external connections (except API)
- Demo mode by default

---

## 📄 License

Proprietary - StarTrade AI Trading System

---

## 👨‍💻 Author

Built with ❤️ by the StarTrade Team

**Version**: 1.0.0  
**Status**: Demo Mode
