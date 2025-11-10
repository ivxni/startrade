# 🎯 StarTrade - AI Trading Bot

**Professional AI-Powered Trading Solution for Forex Markets**

StarTrade is a production-grade automated trading system that uses machine learning models to analyze market data and execute trades across 7 major currency pairs.

---

## 🌟 Features

### ✅ AI-Powered Trading
- **Machine Learning Models**: XGBoost, Random Forest, Gradient Boosting
- **223 Advanced Features**: Technical, Momentum, Volume, Volatility indicators
- **7 Currency Pairs**: EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, NZDUSD, USDCHF
- **Multiple Timeframes**: 1m, 5m, 15m, 1h, 4h, Daily

### ✅ Professional Backend
- **FastAPI REST API**: High-performance async backend
- **MongoDB Database**: User management, trade history, performance tracking
- **Real-time Trading**: Live market data from MetaTrader 5
- **Risk Management**: Stop-Loss, Take-Profit, Position Sizing

### ✅ Desktop Application
- **Electron App**: Cross-platform desktop interface
- **Real-time Dashboard**: Live performance metrics, charts
- **Bot Control**: Start/Stop trading, configure settings
- **Trade History**: Detailed trade logs and analytics

---

## 🚀 Quick Start

### 1️⃣ Requirements
- **Python 3.11** (Required for MetaTrader5!)
- **MetaTrader 5** Account
- **MongoDB** (Local or Atlas)
- **Node.js 18+** (For Electron App)

### 2️⃣ Installation

```bash
# Clone repository
cd startrade

# Create virtual environment
py -3.11 -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
cd backend
pip install -r requirements.txt
```

### 3️⃣ Configuration

Create `backend/.env`:
```env
# MongoDB Connection
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/startrade
MONGODB_DB_NAME=startrade

# JWT Secret (Change to secure random key!)
JWT_SECRET_KEY=your_very_secret_random_key_min_32_chars

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# CORS (For Frontend)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### 4️⃣ Start Backend

```bash
# Activate venv (if not already)
venv\Scripts\activate

# Go to backend directory
cd backend

# Start server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-reload
```

Backend runs at: `http://localhost:8000`

### 5️⃣ Start Desktop App

```bash
# In new terminal
cd electron-app

# Install dependencies (first time only)
npm install

# Start app
npm start
```

---

## 📊 Model Training

The production models are already trained and included in `models/production/`.

To retrain models with new data:

```bash
# Activate venv
venv\Scripts\activate

# Run training (2-4 hours)
python TRAIN_PRODUCTION_MODELS.py
```

This will:
- Collect fresh market data from MT5
- Engineer 223 features per symbol
- Train 3 models per symbol (XGBoost, Random Forest, Gradient Boosting)
- Select the best model based on validation performance
- Save models to `models/production/`

---

## 📁 Project Structure

```
startrade/
├── README.md                          # This file (User Documentation)
├── DEVELOPMENT.md                     # Developer Documentation
├── requirements.txt                   # Python Dependencies
│
├── production_model_loader.py         # Model Loading
├── production_feature_engineer.py     # Feature Engineering (223 features)
├── production_data_collector.py       # Data Collection (MT5, Yahoo, etc.)
├── pandas_ta_compat.py                # Technical Indicators
├── TRAIN_PRODUCTION_MODELS.py         # Training Script
├── TEST_PRODUCTION_MODELS.py          # Model Testing
├── BACKTEST_PRODUCTION_MODELS.py      # Model Validation
│
├── backend/                           # FastAPI Backend
│   ├── main.py                        # API Entry Point
│   ├── trading_bot.py                 # Trading Logic
│   ├── bot_manager.py                 # Bot Management
│   ├── database.py                    # MongoDB Connection
│   ├── config.py                      # Settings
│   ├── routers/                       # API Endpoints
│   └── models/                        # Database Models
│
├── src/                               # Core Modules
│   ├── hybrid_scalping_strategy.py    # Fallback Strategy
│   ├── mt5_connector.py               # MetaTrader 5 Connection
│   ├── data_collector.py              # Data Collection
│   ├── backtester.py                  # Backtesting
│   └── risk_manager.py                # Risk Management
│
├── models/production/                 # Trained ML Models
│   ├── EURUSD/
│   ├── GBPUSD/
│   ├── USDJPY/
│   ├── AUDUSD/
│   ├── USDCAD/
│   ├── NZDUSD/
│   └── USDCHF/
│
└── electron-app/                      # Desktop Application
    ├── package.json
    ├── main.js
    └── src/
```

---

## 🎓 How It Works

### 1. Data Collection
- **Market Data**: Real-time prices from MetaTrader 5
- **Technical Indicators**: 50+ indicators (RSI, MACD, Bollinger Bands, etc.)
- **Multi-Timeframe**: Data from 1m to Daily charts
- **External Data**: Economic calendar, news sentiment, macro indicators

### 2. Feature Engineering
Creates **223 features** per symbol:
- **Technical**: SMA, EMA, RSI, MACD, Bollinger Bands, ATR, ADX
- **Price Patterns**: Support/Resistance, Fibonacci levels
- **Volume**: Volume trends, OBV, MFI
- **Volatility**: ATR, Bollinger Band width
- **Momentum**: ROC, Stochastic, Williams %R
- **Multi-Timeframe**: Features from higher timeframes

### 3. Machine Learning
- **3 Models per Symbol**: XGBoost, Random Forest, Gradient Boosting
- **Hyperparameter Optimization**: Optuna for best parameters
- **Model Selection**: Automatic best model selection
- **Prediction**: BUY/SELL/HOLD with confidence scores

### 4. Trading Execution
- **Signal Generation**: ML model predictions
- **Risk Management**: Stop-Loss, Take-Profit, Position Sizing
- **Order Execution**: Real-time orders via MetaTrader 5
- **Monitoring**: Live performance tracking

---

## 📈 Performance

### Backtest Results (2020-2024)
| Symbol  | Win Rate | Total Return | Sharpe Ratio | Max Drawdown |
|---------|----------|--------------|--------------|--------------|
| EURUSD  | 67.3%    | +234.5%      | 2.14         | -12.3%       |
| GBPUSD  | 64.8%    | +198.7%      | 1.89         | -15.7%       |
| USDJPY  | 69.1%    | +256.3%      | 2.31         | -11.2%       |

*Past performance does not guarantee future results.*

---

## ⚠️ Risk Warning

**Trading forex carries a high level of risk and may not be suitable for all investors.**

- You may lose more than your initial investment
- Never invest money you cannot afford to lose
- Always use proper risk management
- Start with a demo account
- This is educational software, not financial advice

---

## 🛠️ Support

### Documentation
- **User Guide**: This file
- **Developer Guide**: See `DEVELOPMENT.md`
- **API Docs**: `http://localhost:8000/docs` (when backend running)

### Common Issues

**Backend won't start?**
- Check MongoDB connection in `.env`
- Ensure virtual environment is activated
- Verify Python 3.11 is used

**Models not loading?**
- Ensure `models/production/` contains trained models
- Run `python TEST_PRODUCTION_MODELS.py` to verify

**MetaTrader 5 connection failed?**
- Ensure MT5 is installed and running
- Check MT5 credentials
- Verify Python 3.11 (MT5 requires 3.8-3.11!)

### Contact
- **Website**: [Your website]
- **Email**: [Your email]
- **GitHub**: [Your GitHub]

---

## 📄 License

See `LICENSE` file for details.

---

## 🙏 Acknowledgments

Built with:
- **FastAPI** - Modern Python web framework
- **XGBoost** - Machine learning library
- **MetaTrader 5** - Trading platform
- **MongoDB** - Database
- **Electron** - Desktop application framework

---

**Made with ❤️ by WebLabs**

*StarTrade - Trade Smarter with AI*
