# 🔧 DEVELOPMENT - StarTrade Developer Documentation

**Complete technical documentation for developers and AI assistants**

---

## 📋 TABLE OF CONTENTS

1. [Architecture Overview](#architecture-overview)
2. [Production System](#production-system)
3. [Backend API](#backend-api)
4. [Data Collection](#data-collection)
5. [Feature Engineering](#feature-engineering)
6. [Machine Learning Pipeline](#machine-learning-pipeline)
7. [Trading Bot Logic](#trading-bot-logic)
8. [Database Schema](#database-schema)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

---

## 🏗️ ARCHITECTURE OVERVIEW

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                       FRONTEND LAYER                        │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  Electron App    │         │   Web Interface  │          │
│  │  (Desktop UI)    │         │   (Optional)     │          │
│  └────────┬─────────┘         └────────┬─────────┘          │
│           │                            │                     │
│           └────────────┬───────────────┘                     │
└────────────────────────┼─────────────────────────────────────┘
                         │ REST API
┌────────────────────────┼─────────────────────────────────────┐
│                  BACKEND LAYER (FastAPI)                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              trading_bot.py                          │   │
│  │  ┌────────────┐  ┌─────────────┐  ┌──────────────┐  │   │
│  │  │ Production │  │  Hybrid     │  │    Risk      │  │   │
│  │  │   Models   │  │  Strategy   │  │  Management  │  │   │
│  │  │  (Primary) │  │ (Fallback)  │  │              │  │   │
│  │  └─────┬──────┘  └──────┬──────┘  └──────┬───────┘  │   │
│  └────────┼─────────────────┼────────────────┼──────────┘   │
│           │                 │                │               │
│  ┌────────▼─────────────────▼────────────────▼──────────┐   │
│  │           bot_manager.py (Bot Lifecycle)             │   │
│  └──────────────────────────┬───────────────────────────┘   │
│                             │                                │
│  ┌──────────────────────────▼───────────────────────────┐   │
│  │    Routers (auth, bot, settings, trading, health)    │   │
│  └───────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────┘
                         │
┌────────────────────────┼─────────────────────────────────────┐
│                  DATA LAYER                                  │
│  ┌──────────────┐  ┌─────────────┐  ┌───────────────────┐   │
│  │   MongoDB    │  │  MetaTrader │  │  Production       │   │
│  │   (User,     │  │      5      │  │  Models           │   │
│  │   Trades)    │  │  (Market    │  │  (Trained ML)     │   │
│  └──────────────┘  │   Data)     │  └───────────────────┘   │
│                    └─────────────┘                           │
└──────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Electron + React | Desktop Application |
| **Backend** | FastAPI + Python 3.11 | REST API Server |
| **Database** | MongoDB Atlas | User & Trade Data |
| **ML Framework** | XGBoost, scikit-learn | Machine Learning |
| **Market Data** | MetaTrader 5 API | Real-time Forex Data |
| **Indicators** | ta library | Technical Analysis |

---

## 🎯 PRODUCTION SYSTEM

### Core Files (DO NOT DELETE!)

```python
# 1. production_model_loader.py
# Purpose: Loads trained ML models for prediction
# Used by: backend/trading_bot.py
# Key Class: ProductionModelLoader

# 2. production_feature_engineer.py
# Purpose: Creates 223 features from market data
# Used by: backend/trading_bot.py, TRAIN_PRODUCTION_MODELS.py
# Key Class: ProductionFeatureEngineer

# 3. production_data_collector.py
# Purpose: Collects data from MT5, Yahoo Finance, etc.
# Used by: TRAIN_PRODUCTION_MODELS.py
# Key Class: ProductionDataCollector

# 4. pandas_ta_compat.py
# Purpose: Compatibility layer for technical indicators
# Used by: production_feature_engineer.py
# Key Class: PandasTACompat
```

### Training Pipeline

```bash
# Run: python TRAIN_PRODUCTION_MODELS.py

# Pipeline Steps:
1. Data Collection (production_data_collector.py)
   └─> Fetches MT5 data (1h, 4h, daily)
   └─> Collects macro data, news, sentiment
   └─> Saves to data/production/{SYMBOL}/

2. Feature Engineering (production_feature_engineer.py)
   └─> Creates 223 features per datapoint
   └─> Includes technical, momentum, volume, volatility
   └─> Adds multi-timeframe features

3. Model Training
   └─> Trains 3 models: XGBoost, Random Forest, Gradient Boosting
   └─> Hyperparameter optimization with Optuna
   └─> Cross-validation for robustness

4. Model Selection
   └─> Selects best model based on validation score
   └─> Saves to models/production/{SYMBOL}/
   └─> Creates training_results.json

5. Model Persistence
   └─> Saves: best_model.pkl, scaler.pkl, feature_names.pkl
   └─> Format: pickle (for sklearn/xgboost compatibility)
```

### Model Directory Structure

```
models/production/
├── training_results.json          # Best model per symbol
├── training_summary.json          # Training metrics
│
└── {SYMBOL}/                      # Per-symbol models
    ├── xgboost_model.pkl          # XGBoost model
    ├── random_forest_model.pkl    # Random Forest model
    ├── gradient_boosting_model.pkl # Gradient Boosting model
    ├── scaler.pkl                 # Feature scaler
    └── feature_names.pkl          # List of 223 feature names
```

---

## 🔌 BACKEND API

### Main Entry Point

```python
# backend/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, bot, settings, trading, health

app = FastAPI(title="StarTrade API", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api/auth")
app.include_router(bot.router, prefix="/api/bot")
app.include_router(settings.router, prefix="/api/settings")
app.include_router(trading.router, prefix="/api/trading")
app.include_router(health.router, prefix="/api/health")
```

### API Endpoints

#### Authentication
```
POST   /api/auth/register      # Register new user
POST   /api/auth/login         # Login
POST   /api/auth/logout        # Logout
GET    /api/auth/me            # Get current user
```

#### Bot Control
```
POST   /api/bot/start          # Start trading bot
POST   /api/bot/stop           # Stop trading bot
GET    /api/bot/status         # Get bot status
POST   /api/bot/paper-trading  # Enable/disable paper trading
```

#### Settings
```
GET    /api/settings           # Get user settings
PUT    /api/settings           # Update settings
POST   /api/settings/mt5       # Configure MT5 connection
```

#### Trading
```
GET    /api/trading/positions  # Get open positions
GET    /api/trading/history    # Get trade history
GET    /api/trading/performance # Get performance metrics
POST   /api/trading/close      # Close position
```

#### Health
```
GET    /api/health             # Health check
GET    /api/health/models      # Check model availability
```

### Authentication Flow

```python
# JWT-based authentication
# 1. User registers/logs in
# 2. Server generates JWT token
# 3. Client includes token in Authorization header
# 4. Server validates token on each request

# Token structure:
{
  "sub": "user_id",
  "email": "user@example.com",
  "exp": 1699999999  # Expiration timestamp
}
```

---

## 📊 DATA COLLECTION

### Data Sources

```python
# production_data_collector.py

class ProductionDataCollector:
    def __init__(self):
        self.mt5 = MT5Connector()          # MetaTrader 5
        self.yahoo = YahooDataCollector()  # Yahoo Finance
        self.news = NewsCollector()        # News Sentiment
        self.macro = MacroCollector()      # Economic Data
        
    def collect_all(self, symbol, timeframes):
        """
        Collects all data types for a symbol
        
        Data Types:
        1. Market Data (OHLCV) - from MT5
        2. Technical Indicators - calculated
        3. Macro Data - from FRED, Yahoo
        4. News Sentiment - from news APIs
        5. Economic Calendar - upcoming events
        """
```

### MT5 Data Collection

```python
# Historical periods based on timeframe
TIMEFRAME_PERIODS = {
    '1m': 30,      # 30 days (most brokers)
    '5m': 180,     # 6 months
    '15m': 365,    # 1 year
    '1h': 1095,    # 3 years
    '4h': 1095,    # 3 years
    '1d': 1095,    # 3 years
}

# Why different periods?
# - Lower timeframes (1m, 5m) have limited history on most brokers
# - Higher timeframes (1h, 4h, daily) have full 3-year history
# - Prevents "No data available" warnings
```

### Data Storage

```
data/production/{SYMBOL}/
├── {SYMBOL}_{timeframe}_market.csv   # OHLCV data
├── macro/
│   ├── USD_DXY.csv                   # Dollar Index
│   ├── ^VIX.csv                      # Volatility Index
│   └── ...
├── news/
│   └── sentiment.json                # News sentiment scores
└── calendar/
    └── events.json                   # Economic events
```

---

## 🔬 FEATURE ENGINEERING

### Feature Categories (223 Total)

```python
# production_feature_engineer.py

class ProductionFeatureEngineer:
    def create_all_features(self, df):
        """
        Creates 223 features from OHLCV data
        """
        
        # 1. Technical Indicators (50 features)
        - SMA (5, 10, 20, 50, 200 periods)
        - EMA (5, 10, 20, 50, 200 periods)
        - RSI (14, 21 periods)
        - MACD (12, 26, 9)
        - Bollinger Bands (20, 2 std)
        - ATR (14 periods)
        - ADX (14 periods)
        - Stochastic (14, 3, 3)
        - CCI (20 periods)
        - Williams %R (14 periods)
        - ROC (10 periods)
        - MFI (14 periods)
        
        # 2. Price Patterns (20 features)
        - Support/Resistance levels
        - Fibonacci retracements
        - Pivot points
        - Higher highs/lows
        - Lower highs/lows
        
        # 3. Volume Features (15 features)
        - Volume SMA
        - Volume trends
        - OBV (On-Balance Volume)
        - Volume-Weighted prices
        
        # 4. Volatility Features (15 features)
        - ATR ratios
        - Bollinger Band width
        - Price ranges
        - High-Low spreads
        
        # 5. Momentum Features (20 features)
        - Rate of Change (ROC)
        - Momentum indicators
        - Acceleration
        - Velocity
        
        # 6. Multi-Timeframe Features (30 features)
        - Higher timeframe trends
        - Cross-timeframe momentum
        - Timeframe alignment
        
        # 7. Statistical Features (20 features)
        - Rolling mean/std
        - Z-scores
        - Percentile ranks
        - Correlations
        
        # 8. Time-Based Features (10 features)
        - Hour of day
        - Day of week
        - Month
        - Quarter
        - Trading session (Asia/Europe/US)
        
        # 9. Macro Features (15 features)
        - Dollar Index (DXY)
        - VIX (Volatility)
        - Interest rates
        - GDP growth
        
        # 10. Sentiment Features (10 features)
        - News sentiment scores
        - Social media sentiment
        
        # 11. Calendar Features (8 features)
        - Days to next event
        - Event importance
        - Previous event impact
        
        # 12. Intermarket Features (10 features)
        - Correlations with other pairs
        - Cross-market momentum
        
        return df  # Returns DataFrame with 223 new columns
```

### Feature Importance

```python
# After training, check which features matter most:
# models/production/{SYMBOL}/feature_importance.json

# Top 20 features typically are:
1. Close price moving averages (SMA_20, EMA_50)
2. RSI (Relative Strength Index)
3. MACD indicators
4. ATR (Average True Range)
5. Bollinger Band positions
6. Volume indicators
7. Support/Resistance distances
8. Higher timeframe trends
9. Volatility measures
10. Momentum indicators
```

---

## 🤖 MACHINE LEARNING PIPELINE

### Model Architecture

```python
# 3 Models per Symbol (21 total models)

1. XGBoost Classifier
   - Gradient boosting trees
   - Best for: Non-linear patterns, feature interactions
   - Hyperparameters: max_depth, learning_rate, n_estimators
   
2. Random Forest Classifier
   - Ensemble of decision trees
   - Best for: Robust predictions, handling outliers
   - Hyperparameters: n_estimators, max_depth, min_samples_split
   
3. Gradient Boosting Classifier
   - Sequential boosting
   - Best for: High accuracy, feature importance
   - Hyperparameters: n_estimators, learning_rate, max_depth
```

### Training Process

```python
# TRAIN_PRODUCTION_MODELS.py

# 1. Data Preparation
X = df[feature_columns]  # 223 features
y = df['target']         # BUY (1) / SELL (-1) / HOLD (0)

# 2. Train-Test Split (80/20)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# 3. Feature Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 4. Hyperparameter Optimization (Optuna)
study = optuna.create_study(direction='maximize')
study.optimize(objective, n_trials=100)
best_params = study.best_params

# 5. Train Final Model
model = XGBClassifier(**best_params)
model.fit(X_train_scaled, y_train)

# 6. Evaluate
y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted')
recall = recall_score(y_test, y_pred, average='weighted')

# 7. Save Model
joblib.dump(model, 'models/production/{SYMBOL}/xgboost_model.pkl')
joblib.dump(scaler, 'models/production/{SYMBOL}/scaler.pkl')
```

### Prediction Pipeline

```python
# backend/trading_bot.py

def _get_production_signal(self, symbol, market_data):
    """
    Uses production models for trading signals
    """
    
    # 1. Load model
    model_info = self.model_loader.load_symbol(symbol)
    model = model_info['model']
    scaler = model_info['scaler']
    feature_names = model_info['feature_names']
    
    # 2. Create features
    features_df = self.feature_engineer.create_all_features(market_data)
    X = features_df[feature_names].iloc[-1:].values  # Latest data
    
    # 3. Scale features
    X_scaled = scaler.transform(X)
    
    # 4. Predict
    prediction = model.predict(X_scaled)[0]        # Class: 1, 0, -1
    confidence = model.predict_proba(X_scaled)[0]  # Probabilities
    
    # 5. Map to action
    action_map = {
        1: 'BUY',
        0: 'HOLD',
        -1: 'SELL'
    }
    
    return {
        'action': action_map[prediction],
        'confidence': float(max(confidence)),
        'symbol': symbol
    }
```

---

## 🎮 TRADING BOT LOGIC

### Bot Initialization

```python
# backend/trading_bot.py

class TradingBot:
    def __init__(self):
        # Priority 1: Load production models
        self._init_production_models()
        
        # Priority 2: Fallback to hybrid strategy
        if not self.production_models_available:
            self._init_advanced_bot()
        
        # Initialize MT5, risk manager, etc.
        self.mt5 = MT5Connector()
        self.risk_manager = RiskManager()
```

### Trading Flow

```
1. Market Scan (every 60 seconds)
   └─> Fetch latest OHLCV data from MT5
   
2. Signal Generation
   ├─> Try: Production Model Prediction
   │   ├─> Load model, scaler, features
   │   ├─> Create 223 features
   │   ├─> Predict: BUY/SELL/HOLD + confidence
   │   └─> If confidence > 0.7, proceed
   │
   └─> Fallback: Hybrid Scalping Strategy
       ├─> Technical indicators (RSI, MACD, BB)
       ├─> Support/Resistance
       └─> Generate signal
   
3. Risk Management
   ├─> Calculate position size (1-2% of capital)
   ├─> Set Stop-Loss (1.5-2.0% from entry)
   ├─> Set Take-Profit (2-3x risk/reward)
   └─> Check max positions limit
   
4. Order Execution
   ├─> Validate signal against filters
   ├─> Check account balance
   ├─> Place order via MT5
   └─> Log trade to database
   
5. Position Monitoring
   ├─> Check Stop-Loss/Take-Profit
   ├─> Trailing stop adjustment
   └─> Close on exit signal
```

### 3-Stage Fallback System

```python
# 1. Production Models (Primary)
if self.production_models_available:
    signal = self._get_production_signal(symbol, data)
    
# 2. Hybrid Strategy (Fallback 1)
elif self.hybrid_strategy:
    signal = self.hybrid_strategy.analyze(symbol, data)
    
# 3. Simple Strategy (Fallback 2)
else:
    signal = self._simple_technical_analysis(symbol, data)
```

---

## 💾 DATABASE SCHEMA

### MongoDB Collections

```javascript
// 1. users
{
  _id: ObjectId,
  email: String,
  password_hash: String,
  created_at: DateTime,
  is_active: Boolean,
  subscription_tier: String,  // "free", "basic", "pro"
  settings: {
    risk_level: String,       // "low", "medium", "high"
    max_positions: Number,
    position_size_pct: Number,
    symbols: [String],
    paper_trading: Boolean
  }
}

// 2. trades
{
  _id: ObjectId,
  user_id: ObjectId,
  symbol: String,
  action: String,            // "BUY", "SELL"
  entry_price: Number,
  exit_price: Number,
  quantity: Number,
  stop_loss: Number,
  take_profit: Number,
  entry_time: DateTime,
  exit_time: DateTime,
  profit_loss: Number,
  profit_loss_pct: Number,
  status: String,            // "open", "closed", "cancelled"
  strategy: String,          // "production_ml", "hybrid", "simple"
  confidence: Number,        // ML prediction confidence
  timeframe: String
}

// 3. bot_status
{
  _id: ObjectId,
  user_id: ObjectId,
  is_running: Boolean,
  paper_trading: Boolean,
  start_time: DateTime,
  stop_time: DateTime,
  total_trades: Number,
  winning_trades: Number,
  losing_trades: Number,
  total_profit_loss: Number,
  current_positions: [ObjectId]  // refs to trades
}

// 4. performance_metrics
{
  _id: ObjectId,
  user_id: ObjectId,
  date: Date,
  total_return: Number,
  win_rate: Number,
  sharpe_ratio: Number,
  max_drawdown: Number,
  avg_win: Number,
  avg_loss: Number,
  profit_factor: Number,
  trades_count: Number,
  by_symbol: {
    "EURUSD": { win_rate: 0.67, trades: 45, ... },
    "GBPUSD": { win_rate: 0.63, trades: 38, ... },
    ...
  }
}
```

---

## 🚀 DEPLOYMENT

### Production Checklist

```bash
# 1. Server Requirements
- CPU: 4+ cores
- RAM: 8+ GB
- Storage: 50+ GB SSD
- OS: Ubuntu 20.04+ / Windows Server

# 2. Install Dependencies
apt update
apt install python3.11 python3.11-venv
apt install nodejs npm
apt install mongodb  # or use MongoDB Atlas

# 3. Clone & Setup
git clone [repo]
cd startrade
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd backend && pip install -r requirements.txt

# 4. Configure Environment
cp backend/.env.example backend/.env
# Edit .env with production values

# 5. Test Models
python TEST_PRODUCTION_MODELS.py

# 6. Start Backend (Production)
cd backend
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -

# 7. Setup Reverse Proxy (Nginx)
server {
    listen 80;
    server_name api.yourdomain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# 8. Setup SSL (Let's Encrypt)
certbot --nginx -d api.yourdomain.com

# 9. Setup Systemd Service
[Unit]
Description=StarTrade API
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/startrade/backend
Environment="PATH=/var/www/startrade/venv/bin"
ExecStart=/var/www/startrade/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

[Install]
WantedBy=multi-user.target
```

### Docker Deployment (Optional)

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=${MONGODB_URL}
      - JWT_SECRET_KEY=${JWT_SECRET_KEY}
    volumes:
      - ./models:/app/models
      
  mongodb:
    image: mongo:6
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

volumes:
  mongo_data:
```

---

## 🔧 TROUBLESHOOTING

### Common Issues

#### 1. Models Not Loading
```python
# Error: FileNotFoundError: models/production/{SYMBOL}/xgboost_model.pkl

# Solution:
# 1. Check if models exist
python TEST_PRODUCTION_MODELS.py

# 2. If missing, retrain
python TRAIN_PRODUCTION_MODELS.py

# 3. Verify model files
ls -la models/production/EURUSD/
```

#### 2. Feature Count Mismatch
```python
# Error: X has 220 features but model expects 223

# Cause: Model trained with old feature set

# Solution:
# 1. Retrain all models
python TRAIN_PRODUCTION_MODELS.py

# 2. Or: Update feature_names.pkl to match
```

#### 3. MT5 Connection Failed
```python
# Error: MetaTrader5 not initialized

# Solution:
# 1. Check MT5 is running
# 2. Check Python version (must be 3.8-3.11!)
python --version  # Should show 3.11.x

# 3. Reinstall MetaTrader5
pip uninstall MetaTrader5
pip install MetaTrader5
```

#### 4. MongoDB Connection Timeout
```python
# Error: ServerSelectionTimeoutError

# Solution:
# 1. Check MongoDB is running
systemctl status mongodb

# 2. Check connection string in .env
MONGODB_URL=mongodb://localhost:27017/startrade

# 3. For Atlas, whitelist IP address
```

#### 5. High Memory Usage
```python
# Issue: Python process using 8+ GB RAM

# Cause: All 21 models loaded at once

# Solution:
# Implement lazy loading in production_model_loader.py
# Only load model when needed, unload after use
```

---

## 📚 Code Reference

### Import Paths

```python
# Production System
from production_model_loader import ProductionModelLoader
from production_feature_engineer import ProductionFeatureEngineer
from production_data_collector import ProductionDataCollector

# Backend
from backend.trading_bot import TradingBot
from backend.bot_manager import BotManager
from backend.database import get_database
from backend.config import get_settings

# SRC Modules
from src.hybrid_scalping_strategy import HybridScalpingStrategy
from src.mt5_connector import MT5Connector
from src.risk_manager import RiskManager
from src.backtester import Backtester
```

### Configuration

```python
# backend/config.py
class Settings(BaseSettings):
    # MongoDB
    MONGODB_URL: str
    MONGODB_DB_NAME: str = "startrade"
    
    # JWT
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:5173"]
    
    # Trading
    DEFAULT_RISK_PER_TRADE: float = 0.02  # 2%
    MAX_POSITIONS: int = 3
    
    class Config:
        env_file = ".env"
```

---

## 🎓 LEARNING RESOURCES

### Key Algorithms

1. **XGBoost** - Gradient Boosting Decision Trees
   - Paper: "XGBoost: A Scalable Tree Boosting System"
   - Use: Primary ML model for trading signals

2. **Random Forest** - Ensemble Learning
   - Use: Fallback model, feature importance

3. **Optuna** - Hyperparameter Optimization
   - Use: Finding best model parameters

### Trading Concepts

1. **Risk Management**
   - Position Sizing: Kelly Criterion, Fixed Percentage
   - Stop Loss: ATR-based, Percentage-based
   - Take Profit: Risk-Reward Ratios

2. **Technical Analysis**
   - Trend: Moving Averages, ADX
   - Momentum: RSI, MACD, Stochastic
   - Volatility: Bollinger Bands, ATR
   - Volume: OBV, MFI

3. **Machine Learning for Trading**
   - Feature Engineering
   - Time Series Cross-Validation
   - Walk-Forward Optimization
   - Overfitting Prevention

---

## 📝 CHANGELOG

### Version 1.0.0 (Current)
- ✅ Production ML models (XGBoost, RF, GB)
- ✅ 223-feature engineering pipeline
- ✅ FastAPI backend with JWT auth
- ✅ MongoDB integration
- ✅ MT5 real-time trading
- ✅ Electron desktop app
- ✅ 3-stage fallback system
- ✅ Risk management system
- ✅ Paper trading mode

### Future Roadmap
- [ ] Deep Learning models (LSTM, Transformer)
- [ ] Sentiment analysis from social media
- [ ] Multi-broker support (Interactive Brokers, etc.)
- [ ] Mobile app (iOS, Android)
- [ ] Cloud deployment automation
- [ ] Advanced backtesting engine
- [ ] Portfolio optimization
- [ ] Copy trading system

---

## 👥 CONTRIBUTING

If you're an AI assistant or developer working on this project:

1. **Before Making Changes**
   - Read this entire document
   - Check `PROJECT_CLEANUP_PLAN.md` for what files are important
   - Test backend before and after changes

2. **File Modification Rules**
   - NEVER modify `models/production/` (trained models!)
   - NEVER delete production Python files (see Architecture)
   - ALWAYS test after modifying `trading_bot.py`
   - ALWAYS update feature count if changing `production_feature_engineer.py`

3. **Testing Checklist**
   ```bash
   # After any changes:
   python TEST_PRODUCTION_MODELS.py
   python test_backend_integration.py
   cd backend && python -m pytest
   ```

4. **Documentation Updates**
   - Update this file for technical changes
   - Update README.md for user-facing changes
   - Add inline comments for complex logic

---

## 📞 SUPPORT

For developers:
- Check GitHub Issues
- Read API docs at `/docs` endpoint
- Review test files in project root

For system architecture questions:
- This document
- `PROJECT_CLEANUP_PLAN.md`
- Code comments in `backend/trading_bot.py`

---

**Last Updated**: 2024-11-10
**Version**: 1.0.0
**Maintainer**: WebLabs

