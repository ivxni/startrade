# StarTrade - System Architecture

## 📐 Architektur-Übersicht

```
┌─────────────────────────────────────────────────────────────┐
│                     Main Controller                          │
│                      (main.py)                               │
└──────────┬──────────────────────────────────────────────────┘
           │
    ┌──────┴──────┐
    │   Config    │
    │   Loader    │
    └──────┬──────┘
           │
┌──────────┴────────────────────────────────────────────────┐
│                                                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │   Data     │  │  Feature   │  │  ML Model  │           │
│  │ Collector  │─▶│ Engineer   │─▶│  Trainer   │           │
│  └────────────┘  └────────────┘  └────────────┘           │
│                                          │                  │
│                                          ▼                  │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │  Backtest  │◀─│    Risk    │  │   Trader   │           │
│  │   Engine   │  │  Manager   │◀─│  (Demo)    │           │
│  └────────────┘  └────────────┘  └────────────┘           │
│                                                              │
└──────────────────────────────────────────────────────────────┘
           │
    ┌──────┴──────┐
    │   Results   │
    │  & Logging  │
    └─────────────┘
```

## 🔧 Komponenten-Details

### 1. Data Collector (`data_collector.py`)
**Verantwortlichkeit:** Marktdaten sammeln

**Funktionen:**
- Download historischer Daten (Yahoo Finance)
- Datenvalidierung
- Speicherung als CSV
- Support für mehrere Symbole und Timeframes

**Input:** Symbol, Zeitraum, Interval
**Output:** OHLCV DataFrame

---

### 2. Feature Engineer (`feature_engineer.py`)
**Verantwortlichkeit:** Technische Indikatoren berechnen

**Berechnete Indikatoren:**
- Moving Averages (SMA, EMA)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- ATR (Average True Range)
- Stochastic Oscillator
- Momentum & ROC

**Input:** Raw OHLCV Data
**Output:** DataFrame mit 40+ Features

---

### 3. ML Model (`ml_model.py`)
**Verantwortlichkeit:** Machine Learning für Vorhersagen

**Unterstützte Modelle:**
- Random Forest Classifier
- Gradient Boosting Classifier
- (Erweiterbar für Neural Networks)

**Features:**
- Training mit Cross-Validation
- Feature Importance Analysis
- Model Persistence (Save/Load)
- Prediction mit Confidence Scores

**Input:** Features + Target
**Output:** Handelssignale (Buy/Sell/Hold)

---

### 4. Risk Manager (`risk_manager.py`)
**Verantwortlichkeit:** Risikomanagement

**Funktionen:**
- Position Sizing (basierend auf Risiko%)
- Stop Loss Berechnung (fixed oder ATR-basiert)
- Take Profit Berechnung (Risk/Reward Ratio)
- Trade Validation
- Korrelations-Check zwischen Positionen
- Daily Loss Limit
- Maximum Drawdown Protection

**Input:** Capital, Trade-Parameter
**Output:** Position Size, SL, TP

---

### 5. Backtester (`backtester.py`)
**Verantwortlichkeit:** Strategie-Testing auf historischen Daten

**Features:**
- Position Management (Open/Close)
- Stop Loss / Take Profit Ausführung
- Equity Curve Tracking
- Performance Metriken:
  - Win Rate
  - Profit Factor
  - Sharpe Ratio
  - Maximum Drawdown
  - Average Win/Loss

**Input:** Historical Data + Signals
**Output:** Performance Metrics + Equity Curve

---

### 6. Trader (`trader.py`)
**Verantwortlichkeit:** Trade Execution (Demo/Live)

**Demo Trader Features:**
- Simuliertes Trading ohne echtes Geld
- Position Management
- Real-time Signal Processing
- Integration mit Risk Manager
- Performance Tracking

**Input:** Real-time Data + ML Signals
**Output:** Executed Trades

---

### 7. Utils (`utils.py`)
**Verantwortlichkeit:** Hilfsfunktionen

**Komponenten:**
- TradingLogger: Logging-System
- ConfigLoader: YAML Config Management
- PerformanceTracker: Trade & Metric Tracking

---

## 📊 Datenfluss

### Training Pipeline

```
1. Raw Data
   └─▶ data_collector.download_forex_data()
        ↓
2. OHLCV DataFrame
   └─▶ feature_engineer.add_all_features()
        ↓
3. Features DataFrame
   └─▶ feature_engineer.create_target()
        ↓
4. Features + Target
   └─▶ ml_model.train()
        ↓
5. Trained Model
   └─▶ ml_model.save_model()
```

### Backtest Pipeline

```
1. Historical Data
   └─▶ feature_engineer.add_all_features()
        ↓
2. Features
   └─▶ ml_model.predict() / simple_strategy()
        ↓
3. Signals
   └─▶ backtester.run_backtest()
        ↓
4. Performance Results
   └─▶ Visualization + JSON Export
```

### Live Trading Pipeline

```
1. Real-time Data
   └─▶ collector.get_latest_data()
        ↓
2. OHLCV
   └─▶ feature_engineer.add_all_features()
        ↓
3. Features
   └─▶ ml_model.predict()
        ↓
4. Signal
   └─▶ risk_manager.validate_trade()
        ↓
5. Validated Signal
   └─▶ trader.process_signals()
        ↓
6. Position Opened/Closed
   └─▶ Performance Tracking
```

---

## 🔐 Sicherheitsarchitektur

### Risk Management Layers

```
Layer 1: Pre-Trade Validation
├─ Position Limit Check
├─ Daily Loss Limit Check
├─ Maximum Drawdown Check
└─ Trade Parameter Validation

Layer 2: Position Sizing
├─ Capital-based Calculation
├─ Stop Loss Distance
└─ Correlation Adjustment

Layer 3: During Trade
├─ Real-time Stop Loss Monitoring
├─ Take Profit Monitoring
└─ Equity Tracking

Layer 4: Post-Trade
├─ Performance Analysis
├─ Risk Metric Updates
└─ Logging & Reporting
```

---

## 📦 Datei-Organisation

```
startrade/
│
├── src/                        # Source code
│   ├── __init__.py
│   ├── data_collector.py       # Data acquisition
│   ├── feature_engineer.py     # Technical indicators
│   ├── ml_model.py             # ML models
│   ├── backtester.py           # Backtesting engine
│   ├── risk_manager.py         # Risk management
│   ├── trader.py               # Trade execution
│   └── utils.py                # Utilities
│
├── config/                     # Configuration
│   ├── config.yaml             # Main config
│   └── config.example.yaml     # Template
│
├── data/                       # Market data (CSV)
├── models/                     # Trained ML models (PKL)
├── logs/                       # Application logs
├── results/                    # Backtest results (JSON)
├── notebooks/                  # Analysis scripts
│
├── main.py                     # Main entry point
├── requirements.txt            # Python dependencies
├── setup.bat                   # Setup script
├── README.md                   # Project overview
├── USER_GUIDE.md               # User documentation
├── QUICKSTART.md               # Quick start guide
└── ARCHITECTURE.md             # This file
```

---

## 🔄 Erweiterbarkeit

### Neue Datenquellen hinzufügen

```python
# In data_collector.py
class DataCollector:
    def download_from_new_source(self, symbol, ...):
        # Implementierung für neue Quelle
        pass
```

### Neue Indikatoren hinzufügen

```python
# In feature_engineer.py
class FeatureEngineer:
    def calculate_new_indicator(self, df):
        # Berechnung des neuen Indikators
        return indicator_values
    
    def add_all_features(self, df):
        # Hinzufügen zur Feature-Pipeline
        df['new_indicator'] = self.calculate_new_indicator(df)
```

### Neue ML-Modelle hinzufügen

```python
# In ml_model.py
class MLTradingModel:
    def _create_model(self, model_type):
        if model_type == "new_model":
            return NewModelClassifier(...)
```

### Neue Broker-Integration

```python
# Neue Datei: src/broker_connector.py
class BrokerConnector:
    def connect(self):
        pass
    
    def place_order(self, order):
        pass
    
    def get_positions(self):
        pass
```

---

## 🎯 Design-Prinzipien

1. **Modularität**: Jede Komponente ist unabhängig testbar
2. **Konfigurierbarkeit**: Alles über YAML konfigurierbar
3. **Erweiterbarkeit**: Neue Features einfach hinzufügbar
4. **Sicherheit**: Mehrere Risk-Management Layer
5. **Transparenz**: Umfassendes Logging und Reporting
6. **Testbarkeit**: Demo-Modus für risikofreies Testen

---

## 🔍 Performance-Optimierung

### Aktueller Stand
- Pandas für Datenverarbeitung
- Sklearn für ML (effizient für mittlere Datenmengen)
- CSV für Datenspeicherung

### Mögliche Optimierungen
- **Große Datenmengen**: Wechsel zu Parquet statt CSV
- **Schnelleres Backtesting**: Vectorbt für vektorisierte Operationen
- **Real-time Performance**: Redis für Caching
- **Skalierung**: Ray für paralleles Training

---

## 📈 Future Roadmap

### Phase 1 (Aktuell - Basis-System)
- ✅ Daten-Download
- ✅ Feature Engineering
- ✅ ML Training
- ✅ Backtesting
- ✅ Demo Trading
- ✅ Risk Management

### Phase 2 (Erweiterungen)
- [ ] Live-Broker Integration (MT5, IB)
- [ ] Mehr ML-Modelle (LSTM, Transformer)
- [ ] Walk-Forward Optimization
- [ ] Multi-Symbol Portfolio Trading
- [ ] Web Dashboard

### Phase 3 (Advanced)
- [ ] Reinforcement Learning
- [ ] Sentiment Analysis Integration
- [ ] High-Frequency Trading Support
- [ ] Cloud Deployment
- [ ] Mobile App

---

*Dokumentation erstellt: Oktober 2024*
*Version: 1.0*

