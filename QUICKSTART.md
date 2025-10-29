# ⚡ Quick Start Guide - StarTrade

Schnelleinstieg in 5 Minuten!

## 🚀 Setup

```bash
# 1. Virtual Environment
python -m venv venv
venv\Scripts\activate  # Windows

# 2. Dependencies installieren
pip install -r requirements.txt

# 3. Config bereits vorhanden (config/config.yaml)
```

## 📊 Kompletter Workflow

### Option 1: Mit Machine Learning (Empfohlen)

```bash
# Schritt 1: Daten sammeln (dauert ~2 Minuten)
python main.py --mode collect --symbol EURUSD --period 1y --interval 1h

# Schritt 2: Modell trainieren (dauert ~5 Minuten)
python main.py --mode train --symbol EURUSD --model-type random_forest

# Schritt 3: Backtest (dauert ~1 Minute)
# Ersetze YYYYMMDD_HHMMSS mit dem Timestamp vom Training
python main.py --mode backtest --symbol EURUSD --model-path models/EURUSD_random_forest_YYYYMMDD_HHMMSS.pkl

# Schritt 4: Demo Trading starten
python main.py --mode demo --symbol EURUSD --model-path models/EURUSD_random_forest_YYYYMMDD_HHMMSS.pkl --capital 10000
```

### Option 2: Mit einfacher RSI-Strategie (Zum Testen)

```bash
# Schritt 1: Daten sammeln
python main.py --mode collect --symbol EURUSD --period 6m --interval 1h

# Schritt 2: Backtest ohne Modell (verwendet RSI-Strategie)
python main.py --mode backtest --symbol EURUSD --capital 10000

# Schritt 3: Demo Trading ohne Modell
python main.py --mode demo --symbol EURUSD --capital 10000
```

## 📈 Was passiert im Demo-Trading?

- Bot checkt jede Minute neue Daten
- Berechnet Indikatoren (RSI, MACD, etc.)
- Generiert Handelssignale
- Führt Trades aus (simuliert!)
- Status wird alle 10 Minuten angezeigt

**Zum Beenden:** Drücke `Ctrl+C`

## 🎯 Erste Schritte nach dem Start

1. **Lass Demo-Trading 1-2 Wochen laufen**
2. **Analysiere die Results** in `results/`
3. **Checke die Logs** in `logs/`
4. **Optimiere Parameter** in `config/config.yaml`
5. **Trainiere neu** mit besseren Daten

## ⚙️ Wichtigste Config-Parameter

Bearbeite `config/config.yaml`:

```yaml
# Risiko pro Trade (2% ist gut für Anfang)
risk:
  max_risk_per_trade: 0.02
  
# Handelspaare
trading:
  symbols: [EURUSD, GBPUSD]
  
# ML-Modell
ml:
  model_type: random_forest  # oder gradient_boosting
```

## 📊 Performance-Check

Gute Werte nach Backtest:
- ✅ Win Rate: 50-65%
- ✅ Profit Factor: > 1.5
- ✅ Max Drawdown: < 20%

Wenn die Werte schlechter sind:
- Mehr Daten sammeln (2 Jahre statt 1 Jahr)
- Parameter in config.yaml anpassen
- Anderes Modell testen

## ❓ Probleme?

### "No data downloaded"
```bash
# Warte 2 Minuten und versuche erneut
python main.py --mode collect --symbol EURUSD --period 6m
```

### "Module not found"
```bash
pip install -r requirements.txt --upgrade
```

### "Model not found"
```bash
# Prüfe welche Modelle existieren
dir models\
# Verwende den korrekten Dateinamen
```

## 📚 Mehr Details?

Siehe **USER_GUIDE.md** für detaillierte Erklärungen!

## ⚠️ Wichtig!

- ✅ **IMMER** zuerst Demo-Trading
- ✅ **NIE** mehr als 2% pro Trade riskieren
- ✅ **NIEMALS** ohne Stop-Loss
- ✅ Mindestens 1-2 Monate testen vor echtem Geld

---

**Viel Erfolg! 🚀📈**

Bei Fragen: Lies die USER_GUIDE.md für detaillierte Infos!

