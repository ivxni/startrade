# StarTrade - Benutzeranleitung

## 🎯 Willkommen beim AI Trading Bot!

Diese Anleitung hilft dir, das System Schritt für Schritt einzurichten und zu nutzen.

---

## 📋 Voraussetzungen

1. **Python 3.8 oder höher** installiert
2. **Grundlegende Kenntnisse** in Trading (du hast ja 6 Jahre Erfahrung! 👍)
3. **Demo-Konto** bei einem Broker (z.B. MetaTrader 5 Demo)

---

## 🚀 Installation - Schritt für Schritt

### Schritt 1: Virtual Environment erstellen

```bash
# Virtual Environment erstellen
python -m venv venv

# Aktivieren (Windows)
venv\Scripts\activate

# Aktivieren (Linux/Mac)
source venv/bin/activate
```

### Schritt 2: Dependencies installieren

```bash
pip install -r requirements.txt
```

**Hinweis zu TA-Lib:**
Falls `ta-lib-python` Probleme macht, kannst du alternativ nur `pandas-ta` verwenden:
```bash
pip install pandas-ta
```

### Schritt 3: Konfiguration einrichten

```bash
# Kopiere die Beispiel-Konfiguration
copy config\config.example.yaml config\config.yaml

# Öffne config.yaml und passe die Einstellungen an
```

**Wichtige Einstellungen in config.yaml:**
- `trading.mode`: Immer auf `demo` lassen!
- `trading.symbols`: Welche Währungspaare du handeln möchtest
- `risk.max_risk_per_trade`: Risiko pro Trade (Standard: 2%)
- `ml.model_type`: Welches ML-Modell verwendet werden soll

---

## 📚 Workflow - Kompletter Ablauf

### Phase 1: Daten sammeln

```bash
# Daten für die letzten 6 Monate herunterladen
python main.py --mode collect --symbol EURUSD --period 6m

# Oder mehrere Symbole auf einmal
python main.py --mode collect --symbols EURUSD GBPUSD USDJPY --period 1y
```

**Was passiert hier?**
- Historische Marktdaten werden von Yahoo Finance heruntergeladen
- Daten werden im `data/` Ordner gespeichert
- Format: OHLCV (Open, High, Low, Close, Volume)

---

### Phase 2: Modell trainieren

```bash
# Modell trainieren mit EURUSD Daten
python main.py --mode train --symbol EURUSD

# Mit spezifischem Modell-Typ
python main.py --mode train --symbol EURUSD --model-type random_forest
```

**Was passiert hier?**
1. Historische Daten werden geladen
2. Technische Indikatoren werden berechnet (RSI, MACD, Bollinger Bands, etc.)
3. Features werden erstellt
4. Machine Learning Modell wird trainiert
5. Modell wird im `models/` Ordner gespeichert

**Erwarte folgende Metriken:**
- **Test Accuracy**: Sollte über 50% sein (besser wäre 55-60%)
- **Win Rate im Backtest**: Realistische Erwartung: 50-65%
- **Profit Factor**: Sollte über 1.5 sein

---

### Phase 3: Backtest durchführen

```bash
# Backtest mit trainiertem Modell
python main.py --mode backtest --symbol EURUSD --model-path models/EURUSD_random_forest_YYYYMMDD_HHMMSS.pkl

# Oder einfacher Backtest mit RSI-Strategie (ohne Modell)
python main.py --mode backtest --symbol EURUSD
```

**Was passiert hier?**
- Das Modell wird auf historischen Daten getestet
- Alle Trades werden simuliert
- Performance-Metriken werden berechnet
- Equity Curve wird geplottet
- Ergebnisse werden in `results/` gespeichert

**Wichtige Metriken zu beachten:**
- **Win Rate**: Prozentsatz gewonnener Trades
- **Profit Factor**: Verhältnis Gewinne zu Verlusten
- **Max Drawdown**: Größter Kapitalrückgang
- **Sharpe Ratio**: Risiko-adjustierte Rendite

---

### Phase 4: Demo Trading starten

```bash
# Demo-Trading mit trainiertem Modell
python main.py --mode demo --symbol EURUSD --model-path models/EURUSD_random_forest_YYYYMMDD_HHMMSS.pkl --capital 10000

# Oder mit einfacher Strategie (ohne Modell)
python main.py --mode demo --symbol EURUSD --capital 10000
```

**Was passiert hier?**
- Bot holt sich aktuelle Marktdaten
- Berechnet Indikatoren
- Generiert Handelssignale mit dem ML-Modell
- Führt Trades aus (simuliert, kein echtes Geld!)
- Updated Positionen und checkt Stop-Loss / Take-Profit
- Läuft kontinuierlich bis du Ctrl+C drückst

**Während Demo-Trading läuft:**
- Status wird alle 10 Iterationen angezeigt
- Alle Trades werden geloggt
- Performance wird getrackt

**Zum Beenden:**
- Drücke `Ctrl+C`
- Alle offenen Positionen werden geschlossen
- Finale Performance wird angezeigt
- Ergebnisse werden gespeichert

---

## 🎓 Beispiel: Kompletter Workflow

```bash
# 1. Umgebung aktivieren
venv\Scripts\activate

# 2. Daten für 1 Jahr sammeln
python main.py --mode collect --symbol EURUSD --period 1y --interval 1h

# 3. Modell trainieren
python main.py --mode train --symbol EURUSD --model-type random_forest

# 4. Backtest durchführen (verwende den Output-Pfad vom Training)
python main.py --mode backtest --symbol EURUSD --model-path models/EURUSD_random_forest_20241029_120000.pkl

# 5. Wenn Backtest gut aussieht -> Demo-Trading
python main.py --mode demo --symbol EURUSD --model-path models/EURUSD_random_forest_20241029_120000.pkl --capital 10000
```

---

## ⚙️ Konfiguration verstehen

### Trading-Einstellungen

```yaml
trading:
  mode: demo  # IMMER auf demo lassen!
  symbols: [EURUSD, GBPUSD]  # Deine Handelspaare
  timeframe: H1  # Zeitrahmen (M1, M5, M15, H1, H4, D1)
  initial_capital: 10000.0  # Startkapital
  max_positions: 3  # Maximale gleichzeitige Positionen
```

### Risk Management

```yaml
risk:
  max_risk_per_trade: 0.02  # 2% pro Trade riskieren
  stop_loss_pips: 20  # Stop Loss in Pips
  take_profit_pips: 40  # Take Profit in Pips
  risk_reward_ratio: 2.0  # 1:2 Risk/Reward
  max_daily_loss: 0.05  # Max 5% Verlust pro Tag
  max_drawdown: 0.15  # Max 15% Drawdown
```

**💡 Empfehlungen:**
- Beginne mit 1-2% Risiko pro Trade
- Risk/Reward Ratio mindestens 1:2
- Nie mehr als 5% pro Tag verlieren

### Machine Learning

```yaml
ml:
  model_type: random_forest  # oder gradient_boosting
  lookback_period: 100  # Wie viele Bars zurückschauen
  prediction_threshold: 0.6  # Mindest-Konfidenz für Signal
  retrain_frequency: weekly  # Wie oft neu trainieren
```

**💡 Modell-Auswahl:**
- **Random Forest**: Robust, gute Balance, empfohlen für Anfang
- **Gradient Boosting**: Kann bessere Performance haben, aber overfitting-anfällig

---

## 📊 Indikatoren erklärt

Das System berechnet automatisch diese technischen Indikatoren:

1. **RSI (Relative Strength Index)**
   - Zeigt überkaufte/überverkaufte Bedingungen
   - Werte über 70: Überkauft
   - Werte unter 30: Überverkauft

2. **MACD (Moving Average Convergence Divergence)**
   - Zeigt Trend-Momentum
   - MACD über Signal: Bullish
   - MACD unter Signal: Bearish

3. **Bollinger Bands**
   - Zeigt Volatilität und mögliche Ausbrüche
   - Preis an oberem Band: Möglicherweise überkauft
   - Preis an unterem Band: Möglicherweise überverkauft

4. **EMA (Exponential Moving Average)**
   - Zeigt Trend-Richtung
   - Mehrere EMAs für verschiedene Zeiträume

5. **ATR (Average True Range)**
   - Misst Volatilität
   - Wird für dynamische Stop-Loss Berechnung verwendet

6. **Stochastic Oscillator**
   - Zeigt Momentum
   - Ähnlich wie RSI

---

## 📈 Performance bewerten

### Gute Metriken (Backtest):
- ✅ Win Rate: 50-65%
- ✅ Profit Factor: > 1.5
- ✅ Sharpe Ratio: > 1.0
- ✅ Max Drawdown: < 20%
- ✅ Durchschnittlicher Gewinn > Durchschnittlicher Verlust

### Warnsignale:
- ⚠️ Win Rate > 80% (Wahrscheinlich Overfitting)
- ⚠️ Sehr wenige Trades (< 30 im Backtest)
- ⚠️ Max Drawdown > 30%
- ⚠️ Profit Factor < 1.2

---

## 🔧 Tipps & Tricks

### 1. Modell-Verbesserung
```bash
# Mehr Daten = besseres Modell
python main.py --mode collect --symbol EURUSD --period 2y

# Verschiedene Modelle testen
python main.py --mode train --symbol EURUSD --model-type random_forest
python main.py --mode train --symbol EURUSD --model-type gradient_boosting
```

### 2. Mehrere Symbole handeln
```yaml
# In config.yaml:
trading:
  symbols:
    - EURUSD
    - GBPUSD
    - USDJPY
```

### 3. Parameter optimieren
- Passe `lookback_period` an (50-200)
- Teste verschiedene `risk_reward_ratio` Werte (1.5-3.0)
- Experimentiere mit `stop_loss_pips` und `take_profit_pips`

### 4. Logs überprüfen
```bash
# Logs befinden sich in logs/
# Öffne z.B.:
notepad logs/ml_model_20241029.log
```

---

## ⚠️ Wichtige Warnungen

### NIEMALS:
- ❌ Direkt mit echtem Geld starten ohne ausgiebiges Demo-Testing
- ❌ Mehr als 2% pro Trade riskieren
- ❌ Ohne Stop-Loss handeln
- ❌ Emotional handeln (lass die AI arbeiten!)
- ❌ Ein Modell ohne Backtest verwenden

### IMMER:
- ✅ Zuerst mit Demo-Konto testen (mindestens 1-2 Monate)
- ✅ Backtest auf verschiedenen Zeiträumen durchführen
- ✅ Risiko-Management Regeln befolgen
- ✅ Ergebnisse tracken und analysieren
- ✅ Bei Zweifeln: Nicht handeln!

---

## 🐛 Troubleshooting

### Problem: "No data downloaded"
**Lösung:** Yahoo Finance hat manchmal Limits. Warte ein paar Minuten und versuche es erneut.

### Problem: "Model not trained"
**Lösung:** Du musst zuerst das Modell trainieren mit `--mode train`

### Problem: "Not enough data for indicators"
**Lösung:** Lade mehr historische Daten herunter (mindestens 3-6 Monate)

### Problem: Schlechte Backtest-Performance
**Lösung:** 
- Mehr/bessere Daten sammeln
- Parameter in config.yaml anpassen
- Andere Modell-Typen testen
- Längeren Zeitraum testen

### Problem: Import-Fehler
**Lösung:**
```bash
# Reinstalliere dependencies
pip install -r requirements.txt --upgrade
```

---

## 📞 Weiterführende Schritte

### Nach erfolgreichem Demo-Trading:
1. **Analysiere die Ergebnisse** (mindestens 50-100 Trades)
2. **Optimiere Parameter** basierend auf Performance
3. **Teste auf verschiedenen Märkten** (verschiedene Währungspaare)
4. **Dokumentiere deine Strategie**
5. **Erst dann**: Erwäge echtes Geld (start KLEIN!)

### Erweiterte Features (für später):
- Integration mit echten Broker-APIs (MetaTrader 5, Interactive Brokers)
- Mehrere Strategien gleichzeitig laufen lassen
- Portfolio-Diversifikation
- Walk-Forward Optimization
- Deep Learning Modelle (LSTM, Transformer)

---

## 📚 Zusätzliche Ressourcen

- **Logs**: `logs/` - Alle Aktivitäten werden geloggt
- **Results**: `results/` - Backtest und Trading Ergebnisse
- **Models**: `models/` - Trainierte ML-Modelle
- **Data**: `data/` - Heruntergeladene Marktdaten

---

## ✨ Viel Erfolg!

Trading ist ein Marathon, kein Sprint. Sei geduldig, lerne aus den Ergebnissen, und verbessere kontinuierlich dein System.

**Die 70-90% Win-Rate ist ein ambitioniertes Ziel** - fange mit realistischen 55-60% an und arbeite dich hoch. Selbst professionelle Trader haben oft nur 50-60% Win-Rate, aber sie gewinnen durch gutes Risk-Management!

**Denk dran:** Die AI ist ein Tool, das dir hilft - aber du behältst die Kontrolle und Verantwortung!

---

*Happy Trading! 🚀📈*

