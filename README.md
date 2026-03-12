# StarTrade AI

An AI-powered forex trading system that combines machine learning models with technical analysis to generate and execute trading signals across major currency pairs. The platform includes a desktop application (Electron), a web dashboard, a FastAPI backend, and a Python-based trading engine connected to MetaTrader 5.

## Preview

<p align="center">
  <img src="web/src/assets/preview/dashboard.png" width="400" alt="Dashboard" />
  <img src="web/src/assets/preview/bot-control.png" width="400" alt="Bot Control" />
</p>
<p align="center">
  <img src="web/src/assets/preview/risk-management.png" width="400" alt="Risk Management" />
  <img src="web/src/assets/preview/history.png" width="400" alt="Trade History" />
</p>

## Architecture

```
StarTrade/
├── backend/                 # FastAPI REST API
│   ├── routers/             # Auth, bot control, trades, payments, licenses
│   ├── models/              # User, License, Trade schemas
│   ├── services/            # Email, bot management
│   └── trading_bot.py       # Live trading engine (MT5 integration)
│
├── electron-app/            # Desktop application
│   ├── src/                 # React UI (dashboard, settings, bot control)
│   └── python-bot/          # Embedded Python trading bot
│       ├── trading_bot.py   # Core trading logic + MT5 connector
│       ├── production_*.py  # Feature engineering, model loading
│       └── models/          # Trained XGBoost models per currency pair
│
├── web/                     # Marketing website (React)
│   └── src/pages/           # Landing, pricing, auth, docs, legal
│
├── src/                     # ML training pipeline
│   ├── feature_engineer.py  # 60+ technical/macro features
│   ├── ml_model.py          # XGBoost training with walk-forward validation
│   ├── backtester.py        # Historical strategy backtesting
│   ├── data_collector.py    # Market data from yFinance, FRED, MT5
│   └── risk_manager.py      # Position sizing, drawdown limits
│
├── models/                  # Trained production models + feature configs
└── data/                    # Market data cache (OHLCV, macro, news)
```

## How It Works

1. **Data collection** -- Pulls OHLCV data from yFinance/MT5 plus macroeconomic indicators from FRED (interest rates, GDP, CPI, unemployment)

2. **Feature engineering** -- Computes 60+ features per candle: RSI, MACD, Bollinger Bands, EMA crossovers, Stochastic, ADX, ATR, candlestick patterns, multi-timeframe signals, cross-pair correlations, trading session flags, and market regime detection

3. **Model training** -- XGBoost classifiers trained per currency pair using walk-forward validation (30-day train / 7-day test windows) to prevent overfitting

4. **Signal generation** -- In live mode, the bot scans active pairs every candle, runs features through the trained model, and generates BUY/SELL/HOLD signals above a configurable confidence threshold

5. **Execution** -- Signals are executed on MetaTrader 5 with ATR-based dynamic stop-loss, trailing stops, and position sizing based on account equity and per-trade risk limits

6. **Monitoring** -- The Electron desktop app and web dashboard show real-time P&L, open positions, trade history, risk metrics, and bot status

## Tech Stack

| Layer | Technology |
|-------|------------|
| ML Pipeline | Python, XGBoost, scikit-learn, pandas, NumPy |
| Trading Engine | MetaTrader5 (Python API), pandas-ta |
| Backend API | FastAPI, MongoDB (Motor), JWT, Stripe |
| Desktop App | Electron, React, Vite |
| Website | React, Tailwind CSS, i18next, Framer Motion |
| Data Sources | yFinance, FRED API, MetaTrader 5 |

## Key Features

- **Walk-forward validated ML models** -- Trained per pair with rolling windows to avoid lookahead bias
- **Multi-asset correlation analysis** -- Cross-pair signals (e.g., EURUSD movement informing GBPUSD predictions)
- **Dynamic risk management** -- ATR-based stop-loss, trailing stops, daily loss limits, maximum drawdown protection
- **Trading session awareness** -- Only trades during active market sessions (London, New York, Tokyo)
- **Adaptive parameters** -- Bot adjusts confidence thresholds based on recent performance
- **License and subscription system** -- Stripe integration with tiered access (Starter, Monthly, Yearly)
- **Email verification** -- SMTP-based account verification flow

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- MetaTrader 5 (Windows)
- MongoDB

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Configure MongoDB, JWT, Stripe, SMTP credentials

python -m uvicorn main:app --reload --port 8000
```

### Desktop App

```bash
cd electron-app
npm install
npm run dev
```

### Training Models

```bash
pip install -r requirements.txt
python TRAIN_PRODUCTION_MODELS.py
python BACKTEST_PRODUCTION_MODELS.py
```

## Configuration

Trading parameters, risk limits, ML settings, and indicator config are defined in `electron-app/src/assets/img/config.yaml`. API keys and secrets must be set via environment variables (see `backend/.env.example`).

## License

MIT License. See `LICENSE` for details.
