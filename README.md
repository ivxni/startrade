# AI Trading Bot - StarTrade

Ein intelligentes, KI-gestütztes automatisches Trading-System für Forex und Day-Trading.

## 🎯 Projektziel

Entwicklung eines AI-gestützten Trading-Bots, der:
- Automatisch profitable Trading-Gelegenheiten identifiziert
- Machine Learning für Marktvorhersagen nutzt
- Risk-Management implementiert
- Zunächst auf Demo-Konten getestet wird

## 🏗️ Architektur

```
startrade/
├── data/                   # Marktdaten und historische Daten
├── models/                 # Trainierte ML-Modelle
├── logs/                   # Trading-Logs und Ergebnisse
├── config/                 # Konfigurationsdateien
├── src/
│   ├── data_collector.py   # Marktdaten sammeln
│   ├── feature_engineer.py # Technische Indikatoren
│   ├── ml_model.py         # AI/ML Modell
│   ├── backtester.py       # Backtest-Engine
│   ├── risk_manager.py     # Risk-Management
│   ├── trader.py           # Trading-Execution
│   └── utils.py            # Hilfsfunktionen
├── notebooks/              # Jupyter Notebooks für Analyse
├── tests/                  # Unit Tests
└── main.py                 # Hauptprogramm
```

## 📦 Installation

1. Virtual Environment erstellen:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

2. Dependencies installieren:
```bash
pip install -r requirements.txt
```

3. Konfiguration anpassen:
```bash
cp config/config.example.yaml config/config.yaml
# config.yaml mit deinen API-Keys bearbeiten
```

## 🚀 Nutzung

### Schritt 1: Daten sammeln
```bash
python main.py --mode collect --symbol EURUSD --period 1y
```

### Schritt 2: Modell trainieren
```bash
python main.py --mode train --symbol EURUSD
```

### Schritt 3: Backtesting
```bash
python main.py --mode backtest --symbol EURUSD
```

### Schritt 4: Demo-Trading
```bash
python main.py --mode demo --symbol EURUSD
```

## ⚠️ Wichtige Hinweise

- **IMMER** zuerst mit Demo-Konto testen!
- **Niemals** mehr Kapital riskieren, als du bereit bist zu verlieren
- Vergangene Performance garantiert keine zukünftigen Ergebnisse
- Trading mit Hebel birgt hohe Risiken

## 📊 Features

- ✅ Automatische Datensammlung
- ✅ Technische Indikatoren (RSI, MACD, Bollinger Bands, etc.)
- ✅ Machine Learning Vorhersagen
- ✅ Backtesting-Engine
- ✅ Risk-Management (Stop-Loss, Take-Profit)
- ✅ Position-Sizing
- ✅ Performance-Tracking

## 🔧 Unterstützte Broker

- MetaTrader 5 (Forex)
- Binance (Crypto)
- Interactive Brokers (via API)
- Weitere können hinzugefügt werden

## 📈 Performance-Metriken

Das System trackt:
- Win-Rate (Gewinn-Trades / Gesamt-Trades)
- Profit Factor
- Sharpe Ratio
- Maximum Drawdown
- Average Profit per Trade

## 🛠️ Entwicklung

Dieses Projekt befindet sich in aktiver Entwicklung. Features werden schrittweise hinzugefügt.

## 📝 Lizenz

Privates Projekt - Nur für persönlichen Gebrauch

