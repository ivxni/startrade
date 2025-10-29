# Advanced Concepts - Data Leakage, Overfitting & Walk-Forward

## ⚠️ Kritische Konzepte für erfolgreiches Algo-Trading

ChatGPT hat völlig recht: Die **größten Fallen** im Algo-Trading sind:
1. **Overfitting** (Modell lernt nur historische Zufälle)
2. **Data Leakage** (Zukunftsinformationen im Training)
3. **Regime-Wechsel** (Märkte ändern sich)

---

## 🔍 1. Data Leakage - Die gefährlichste Falle

### Was ist Data Leakage?

**Zukunftsinformationen gelangen ins Training** = unrealistisch gute Backtests, katastrophales Live-Trading!

### Häufige Fehler:

#### ❌ **Fehler 1: Future Data in Features**
```python
# FALSCH - verwendet ZUKÜNFTIGE Preise!
df['tomorrow_close'] = df['close'].shift(-1)  # Negative shift = Zukunft!
df['target'] = df['tomorrow_close'] > df['close']
```

#### ✅ **Richtig:**
```python
# Nur VERGANGENE Daten verwenden
df['yesterday_close'] = df['close'].shift(1)  # Positive shift = Vergangenheit
df['target'] = df['close'].shift(-1) > df['close']  # Target darf Zukunft sein
# Aber: Target NUR für Training, nie für Prediction!
```

#### ❌ **Fehler 2: Scaling mit gesamten Daten**
```python
# FALSCH - Test-Daten beeinflussen Scaler!
scaler.fit(X)  # Gesamter Datensatz
X_scaled = scaler.transform(X)
X_train, X_test = train_test_split(X_scaled)
```

#### ✅ **Richtig:**
```python
# Nur auf Training-Daten fitten
X_train, X_test = train_test_split(X)
scaler.fit(X_train)  # Nur Training!
X_train_scaled = scaler.transform(X_train)
X_test_scaled = scaler.transform(X_test)
```

#### ❌ **Fehler 3: Indikatoren über den ganzen Datensatz**
```python
# GEFÄHRLICH bei Rolling-Operationen
df['sma_50'] = df['close'].rolling(50).mean()
# Problem: Wenn nicht vorsichtig, können Rand-Effekte entstehen
```

### 🛡️ Schutz vor Data Leakage:

**Ich habe jetzt implementiert:** `DataLeakageDetector` in `src/advanced_validation.py`

```python
from advanced_validation import DataLeakageDetector

detector = DataLeakageDetector()

# Check for suspicious features
leakage = detector.check_future_data(df, feature_columns, target_column)

# Validate temporal order
detector.validate_temporal_order(df)
```

---

## 🚶 2. Walk-Forward Optimization - Realistische Tests

### Problem mit Standard Train/Test Split:

```
[========== Training ==========][== Test ==]
     Train einmal               Test einmal
     
❌ Unrealistisch! Im echten Trading:
   - Modell altert
   - Märkte ändern sich
   - Keine Netraining-Simulation
```

### Walk-Forward Lösung:

```
Window 1: [=== Train ===][Test]
Window 2:     [=== Train ===][Test]
Window 3:         [=== Train ===][Test]
Window 4:             [=== Train ===][Test]

✅ Realistisch!
   - Simuliert regelmäßiges Retraining
   - Testet auf ungesehenen Daten
   - Zeigt Model-Degradation
```

### Implementierung:

**Ich habe implementiert:** `WalkForwardOptimization` in `src/advanced_validation.py`

```python
from advanced_validation import WalkForwardOptimization

# Setup
wfo = WalkForwardOptimization(
    train_period_months=6,     # 6 Monate Training
    test_period_months=1,      # 1 Monat Test
    retrain_frequency_months=1 # Jeden Monat neu trainieren
)

# Run optimization
results = wfo.optimize(
    df=df_features,
    model_class=RandomForestClassifier,
    feature_columns=feature_cols,
    target_column='target'
)

# Analysiere Ergebnisse
print(f"Average Accuracy: {results['overall_metrics']['avg_accuracy']:.4f}")
print(f"Std Dev: {results['overall_metrics']['std_accuracy']:.4f}")
```

### Was du lernen kannst:

- **Model Stability**: Niedrige Std Dev = stabiles Modell
- **Degradation**: Performance sinkt über Zeit?
- **Retraining Impact**: Wie oft musst du neu trainieren?

---

## 🧹 3. Purged Cross-Validation

### Problem mit Standard K-Fold bei Zeitreihen:

```
Standard K-Fold:
[Train][Train][TEST][Train][Train]
              ↑
         Problem: Training-Daten
         VOR und NACH Test-Set!
         
❌ Temporal Leakage durch:
   - Serielle Korrelation
   - Überlappende Zeitfenster
```

### Purged K-Fold Lösung:

```
Purged K-Fold:
[Train][PURGE][TEST][EMBARGO][Train]
         ↑            ↑
      Entfernt    Wartezeit
      
✅ Verhindert Leakage durch:
   - Purge: Entfernt überlappende Daten
   - Embargo: Zeitpuffer nach Test
   - Respektiert zeitliche Reihenfolge
```

### Implementierung:

**Ich habe implementiert:** `PurgedKFold` in `src/advanced_validation.py`

```python
from advanced_validation import PurgedKFold

# Setup
pkf = PurgedKFold(
    n_splits=5,
    embargo_pct=0.01,  # 1% Embargo
    purge_pct=0.01     # 1% Purge
)

# Use with model
for train_idx, test_idx in pkf.split(X):
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
    
    model.fit(X_train, y_train)
    score = model.score(X_test, y_test)
```

---

## 📊 4. Overfitting vermeiden

### Anzeichen für Overfitting:

```python
Training Accuracy: 95%  ← Zu gut!
Test Accuracy: 52%      ← Realität

⚠️ Overfitting!
```

### Strategien gegen Overfitting:

#### 1. **Mehr Daten sammeln**
```python
# Statt 6 Monate
python main.py --mode collect --symbol EURUSD --period 2y

# Mehr Daten = bessere Generalisierung
```

#### 2. **Model Complexity reduzieren**
```python
# RandomForest mit weniger Parametern
RandomForestClassifier(
    n_estimators=50,      # Statt 100
    max_depth=5,          # Limit Depth
    min_samples_split=20, # Mehr Samples pro Split
    min_samples_leaf=10   # Mehr Samples pro Blatt
)
```

#### 3. **Feature Selection**
```python
from sklearn.feature_selection import SelectKBest, f_classif

# Nur beste K Features verwenden
selector = SelectKBest(f_classif, k=20)
X_selected = selector.fit_transform(X_train, y_train)
```

#### 4. **Regularization**
```python
from sklearn.linear_model import LogisticRegression

# L1/L2 Regularization
model = LogisticRegression(
    penalty='l2',
    C=0.1  # Stärkere Regularization
)
```

#### 5. **Walk-Forward + Purged CV verwenden!**
```python
# Kombiniere beide Techniken
wfo = WalkForwardOptimization(...)
pkf = PurgedKFold(...)

# In jedem Walk-Forward Window: Purged CV
for train_idx, test_idx in wfo.generate_windows(df):
    # Hier Purged CV auf dem Training-Fenster
    # ...
```

---

## 🔄 5. Regime-Wechsel Detection

### Was sind Regimes?

Märkte haben verschiedene "Phasen":
- **Trending**: Klare Auf-/Abwärtstrends
- **Range-Bound**: Seitwärtsbewegung
- **Volatile**: Hohe Schwankungen
- **Low Volatility**: Ruhige Phasen

**Problem:** Ein Modell, das in Trending-Markets funktioniert, versagt oft in Range-Markets!

### Simple Regime Detection:

```python
def detect_regime(df, window=50):
    """
    Einfache Regime-Detection basierend auf Volatilität und Trend
    """
    # Volatilität
    df['volatility'] = df['close'].pct_change().rolling(window).std()
    
    # Trend Strength (ADX-ähnlich)
    df['price_change'] = df['close'].diff(window)
    df['trend_strength'] = abs(df['price_change']) / df['close']
    
    # Regime Classification
    vol_threshold = df['volatility'].median()
    trend_threshold = df['trend_strength'].median()
    
    conditions = [
        (df['volatility'] > vol_threshold) & (df['trend_strength'] > trend_threshold),
        (df['volatility'] > vol_threshold) & (df['trend_strength'] <= trend_threshold),
        (df['volatility'] <= vol_threshold) & (df['trend_strength'] > trend_threshold),
        (df['volatility'] <= vol_threshold) & (df['trend_strength'] <= trend_threshold)
    ]
    
    regimes = ['volatile_trending', 'volatile_ranging', 'calm_trending', 'calm_ranging']
    
    df['regime'] = np.select(conditions, regimes, default='unknown')
    
    return df
```

### Verwendung:

```python
# Train separate models für verschiedene Regimes
df = detect_regime(df)

for regime in df['regime'].unique():
    regime_data = df[df['regime'] == regime]
    
    # Train model speziell für dieses Regime
    model_regime = train_model(regime_data)
    
    # Im Live-Trading: Detect current regime und wähle entsprechendes Modell
```

---

## 🎯 Empfohlener Workflow (Updated)

### Phase 1: Data & Features
```bash
# 1. Sammle GENUG Daten (mindestens 2 Jahre!)
python main.py --mode collect --symbol EURUSD --period 2y --interval 1h

# 2. Check for Data Leakage
python -c "
from advanced_validation import DataLeakageDetector
# ... check code
"
```

### Phase 2: Training mit Anti-Overfitting
```bash
# 3. Train mit Walk-Forward
python main.py --mode train --symbol EURUSD --use-walk-forward

# 4. Validate mit Purged CV
# (in Zukunft als Flag in main.py)
```

### Phase 3: Testing
```bash
# 5. Backtest auf Out-of-Sample Daten
python main.py --mode backtest --symbol EURUSD --model-path models/...

# 6. Analysiere Stabilität
# Check: Ist Performance ähnlich wie im Training?
```

### Phase 4: Demo Trading
```bash
# 7. Demo mit Retraining
python main.py --mode demo --symbol EURUSD --model-path models/... --retrain-daily

# 8. Monitor für Regime-Wechsel
# Falls Performance sinkt: Neues Regime? Retrain!
```

---

## 📝 Checkliste: Vermeide die größten Fehler

### ✅ Vor dem Training:
- [ ] Temporal order geprüft (Daten chronologisch sortiert)?
- [ ] Data Leakage Check durchgeführt?
- [ ] Genug Daten (mindestens 1-2 Jahre)?
- [ ] Features nur mit VERGANGENHEIT berechnet?

### ✅ Während Training:
- [ ] Walk-Forward Optimization verwendet?
- [ ] Purged Cross-Validation verwendet?
- [ ] Model Complexity angemessen?
- [ ] Regularization aktiviert?

### ✅ Nach Training:
- [ ] Train vs Test Accuracy ähnlich?
- [ ] Performance über Zeit stabil?
- [ ] Out-of-Sample Test durchgeführt?
- [ ] Regime-Analyse gemacht?

### ✅ Im Live-Trading:
- [ ] Zuerst auf DEMO!
- [ ] Regelmäßiges Retraining (weekly/monthly)?
- [ ] Performance-Monitoring?
- [ ] Stop-Loss immer aktiv?

---

## 🚀 Nächste Schritte

1. **Teste Walk-Forward:**
```bash
python src/advanced_validation.py
```

2. **Integriere in dein Training:**
```python
from advanced_validation import WalkForwardOptimization, PurgedKFold

# In ml_model.py verwenden
```

3. **Update main.py** mit neuen Flags:
```bash
python main.py --mode train --use-walk-forward --use-purged-cv
```

4. **Monitor Regime-Wechsel** während Demo-Trading

---

## 📚 Weiterführende Lektüre

- **"Advances in Financial Machine Learning"** von Marcos Lopez de Prado
  - Kapitel über Purged CV und Data Leakage
  
- **"Evidence-Based Technical Analysis"** von David Aronson
  - Data-Mining Bias vermeiden

- **"Machine Learning for Asset Managers"** von Marcos Lopez de Prado
  - Overfitting in Finance

---

**Fazit:** ChatGPT hat völlig recht - diese Konzepte sind KRITISCH! Ich habe sie jetzt implementiert. Nutze sie! 🎯

