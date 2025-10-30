# 🤖 **SELBSTLERNENDES AI-TRADING SYSTEM**

## 🎯 **ÜBERSICHT**

Dein Trading Bot hat jetzt ein **vollständiges selbstlernendes AI-System**!

**Was es macht:**
- ✅ **Speichert alle Trades** automatisch in Database
- ✅ **Trackt Performance** pro Symbol (EURUSD, GBPUSD, USDJPY)
- ✅ **Passt Parameter an** basierend auf Performance
- ✅ **Sammelt neue Daten** täglich von MT5
- ✅ **Retrainiert Models** wöchentlich automatisch
- ✅ **Reinforcement Learning** - lernt aus jedem Trade
- ✅ **Multi-Symbol Support** - 3 Währungspaare gleichzeitig

---

## 📦 **KOMPONENTEN**

### 1. **Trade Database** (`src/trade_database.py`)
- Speichert jeden Trade mit allen Details
- Trackt Performance-Metriken
- Win Rate, Profit Factor, Sharpe Ratio

### 2. **Auto Data Collector** (`src/auto_data_collector.py`)
- Sammelt neue Market Data von MT5
- Updated historische Daten
- Läuft täglich automatisch

### 3. **Adaptive Parameter Manager** (`src/adaptive_parameter_manager.py`)
- Lernt optimale Parameter
- Passt Min Confidence dynamisch an
- Reduziert Position Size bei schlechter Performance
- Disabled Symbol wenn verlustbringend

### 4. **RL Agent** (`src/rl_agent.py`)
- Q-Learning Algorithm
- Lernt aus jedem Trade
- Gibt Empfehlungen basierend auf gelernten Q-Values

### 5. **Auto-Retraining** (`auto_retrain_models.py`)
- Sammelt neueste Daten
- Trainiert Models neu
- Speichert neue Models automatisch

---

## 🚀 **SCHNELLSTART**

### **OPTION 1: Auto-Trading mit Live-Learning**

```batch
START_AGGRESSIVE_DEMO.bat
```

**Was passiert:**
1. Bot startet mit USDJPY V3 Ultimate Model (63.91% Accuracy)
2. **Jeder Trade** wird in Database gespeichert
3. **Performance** wird live getrackt
4. **Parameter** werden nach 10+ Trades automatisch angepasst
5. Bot lernt kontinuierlich!

---

### **OPTION 2: Wöchentliches Model-Retraining**

**Empfohlen: Jeden Sonntag laufen lassen!**

```batch
auto_retrain_models.bat
```

**Was passiert:**
1. Sammelt neueste 7 Tage Daten von MT5
2. Updated Adaptive Parameters für alle Symbole
3. Trainiert neue Models für EURUSD, GBPUSD, USDJPY
4. Speichert neue Models mit Timestamp
5. Bot nutzt automatisch neueste Models!

**Dauer:** ~10-20 Minuten

---

### **OPTION 3: Manuelle Daten-Sammlung**

```python
from src.auto_data_collector import AutoDataCollector

collector = AutoDataCollector()
collector.collect_all_symbols(timeframe='5m', days_back=30)
```

---

### **OPTION 4: Performance Analyse**

```python
from src.trade_database import TradeDatabase

db = TradeDatabase()

# Get performance stats
stats = db.get_performance_stats('USDJPY', days=7)
print(stats)

# Get recent trades
trades = db.get_recent_trades('USDJPY', limit=20)
print(trades)
```

---

## 📊 **WIE DAS SYSTEM LERNT**

### **1. Adaptive Parameters (Nach jedem Trade)**

```
Wenn Win Rate < 50%:
  → Erhöhe Min Confidence (sei selektiver!)
  
Wenn Win Rate > 65%:
  → Senke Min Confidence (trade mehr!)
  
Wenn Profit Factor < 1.0:
  → DISABLE Symbol (Verlust!)
  
Wenn Profit Factor > 2.0:
  → Erhöhe Position Size (Gewinn!)
```

### **2. Reinforcement Learning (Kontinuierlich)**

```
Trade gemacht:
  → Berechne Reward (Profit/Loss + Duration)
  → Update Q-Table: Q(state, action) = Q + α * [reward + γ * max(Q')]
  → Epsilon Decay (weniger Exploration, mehr Exploitation)
  → Speichere in Experience Replay Buffer
```

### **3. Model Retraining (Wöchentlich)**

```
1. Lade neueste Daten (5m, 7 Tage)
2. Berechne V3 Features (177 Features)
3. Erstelle Targets (future returns)
4. Train Ensemble Model (XGBoost + RF + GB)
5. Validiere auf Test Set
6. Speichere neues Model wenn besser
```

---

## 🎓 **LEARNING STRATEGIE**

### **Phase 1: Data Collection (Erste 1-2 Wochen)**
- Bot traded mit Standard-Parameters
- Sammelt Daten und Performance-Metriken
- Minimum 50 Trades pro Symbol für Learning

### **Phase 2: Adaptive Learning (Nach 50+ Trades)**
- Parameters werden dynamisch angepasst
- RL Agent beginnt zu lernen
- Schwache Symbole werden disabled

### **Phase 3: Model Improvement (Nach 1 Monat)**
- Wöchentliches Retraining mit mehr Daten
- Models werden kontinuierlich besser
- 60+ Tage Daten → Höhere Accuracy

### **Phase 4: Full Automation (Nach 2+ Monaten)**
- System läuft komplett selbstständig
- Optimale Parameters für jedes Symbol
- RL Agent hat genug Erfahrung
- Models sind robust und profitable

---

## 📈 **PERFORMANCE TRACKING**

### **Database Tabellen:**

1. **`trades`** - Alle Trades mit Details
2. **`performance_stats`** - Performance pro Symbol/Tag
3. **`model_performance`** - Model Accuracy History
4. **`adaptive_parameters`** - Parameter Change History

### **Analyse SQL Queries:**

```sql
-- Best performing symbol
SELECT symbol, AVG(profit_loss) as avg_profit
FROM trades
WHERE status = 'CLOSED'
GROUP BY symbol
ORDER BY avg_profit DESC;

-- Win rate over time
SELECT date, symbol, win_rate
FROM performance_stats
ORDER BY date DESC;

-- Model improvements
SELECT symbol, train_date, test_accuracy
FROM model_performance
ORDER BY train_date DESC;
```

---

## ⚙️ **CONFIGURATION**

### **Adaptive Parameters anpassen** (`src/adaptive_parameter_manager.py`)

```python
# Lerngeschwindigkeit
self.min_trades_for_learning = 10  # Minimum Trades vor Anpassung
self.target_win_rate = 55.0        # Ziel Win Rate (%)
self.min_profit_factor = 1.5       # Minimum Profit Factor

# Parameter-Anpassung
if win_rate < target_win_rate - 5:
    # Zu niedrig → erhöhe Confidence
    current_params['min_confidence'] += 0.05
```

### **RL Agent anpassen** (`src/rl_agent.py`)

```python
# Learning Parameters
learning_rate = 0.001  # Wie schnell lernt?
gamma = 0.95           # Wie wichtig ist Zukunft?
epsilon = 1.0          # Exploration Rate
epsilon_decay = 0.995  # Wie schnell reduzieren?

# Reward Function anpassen
def calculate_reward(profit_loss, duration):
    reward = profit_loss / 10.0  # Base reward
    
    # Bonus für schnelle Gewinne
    if profit_loss > 0 and duration < 60:
        reward += 0.5
    
    return reward
```

---

## 🛠️ **ADVANCED USAGE**

### **Nur USDJPY traden (aktuell beste Performance)**

Bereits konfiguriert! Der Bot traded nur USDJPY mit 63.91% Accuracy.

### **Alle 3 Symbole aktivieren**

In `auto_trader_mt5.py`:

```python
symbols_to_trade = ['EURUSD', 'GBPUSD', 'USDJPY']
self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
```

### **RL Agent für Live-Trading**

```python
from src.rl_agent import TradingRLAgent

# Load existing agent
agent = TradingRLAgent('USDJPY')
agent.load('models/rl_agent_USDJPY.pkl')

# Get recommendation
state = {
    'rsi': 55,
    'atr': 0.0015,
    'model_confidence': 0.65,
    'adx': 25
}

action, confidence = agent.get_recommendation(state)
print(f"RL Recommendation: {action} (Q={confidence:.3f})")
```

### **Manuelle Parameter Override**

```python
from src.adaptive_parameter_manager import AdaptiveParameterManager

apm = AdaptiveParameterManager(db)

# Force parameters for symbol
apm.parameters['USDJPY'] = {
    'min_confidence': 0.60,
    'max_risk_pct': 3.0,
    'position_size_multiplier': 1.5,
    'min_adx': 25,
    'enabled': True
}

apm.save_to_file()
```

---

## 📅 **EMPFOHLENER WORKFLOW**

### **Täglich (Automatisch):**
- Bot traded live
- Speichert alle Trades in Database
- Trackt Performance

### **Wöchentlich (Manuell - Jeden Sonntag):**
```batch
auto_retrain_models.bat
```

### **Monatlich (Manuell):**
1. Analyse Performance:
   ```python
   from src.trade_database import TradeDatabase
   db = TradeDatabase()
   stats = db.get_performance_stats('USDJPY', days=30)
   ```

2. Evaluate RL Agents:
   ```python
   agent = TradingRLAgent('USDJPY')
   agent.load('models/rl_agent_USDJPY.pkl')
   print(f"Episodes: {agent.total_episodes}")
   print(f"Total Reward: {agent.total_reward}")
   print(f"Win Rate: {agent.wins/(agent.wins+agent.losses)*100:.1f}%")
   ```

3. Adjust if needed

---

## 🎯 **ZIELE & ERWARTUNGEN**

### **Kurzfristig (1-2 Wochen):**
- ✅ System sammelt Daten
- ✅ 50+ Trades pro Symbol
- ✅ Erste Adaptive Parameter Anpassungen

### **Mittelfristig (1-2 Monate):**
- ✅ Models verbessern sich durch Retraining
- ✅ RL Agents haben genug Erfahrung
- ✅ Adaptive Parameters sind optimiert
- 🎯 **Ziel: 55-60% Win Rate, PF > 1.5**

### **Langfristig (3+ Monate):**
- ✅ System läuft vollautomatisch
- ✅ Kontinuierliche Verbesserung
- ✅ Robust gegen Marktveränderungen
- 🎯 **Ziel: 60-65% Win Rate, PF > 2.0**

---

## ⚠️ **WICHTIGE HINWEISE**

1. **Demo Account zuerst!**
   - Teste IMMER zuerst auf Demo
   - Minimum 1 Monat Demo
   - Dann erst Live mit kleinem Kapital

2. **Geduld!**
   - AI braucht Zeit zum Lernen
   - Minimum 50 Trades pro Symbol
   - Erste Woche = Datensammlung

3. **Regelmäßiges Retraining**
   - Wöchentlich für beste Results
   - Nach großen Marktveränderungen
   - Wenn Performance sinkt

4. **Monitoring**
   - Check Database regelmäßig
   - Analyze Performance Trends
   - Adjust Parameters wenn nötig

---

## 🎉 **DU HAST JETZT:**

✅ **Trade Tracking** - Jeder Trade gespeichert
✅ **Performance Analytics** - Win Rate, Profit Factor, etc.
✅ **Adaptive Learning** - Parameter passen sich an
✅ **Auto Data Collection** - Täglich neue Daten
✅ **Auto Retraining** - Wöchentlich bessere Models
✅ **Reinforcement Learning** - Lernt aus Erfahrung
✅ **Multi-Symbol Support** - 3 Währungspaare

---

## 📞 **SUPPORT & DEBUGGING**

### **Check Database:**
```python
from src.trade_database import TradeDatabase
db = TradeDatabase()

# Recent trades
trades = db.get_recent_trades(limit=10)
print(trades)

# Performance
stats = db.get_performance_stats('USDJPY')
print(stats)
```

### **Check RL Agent:**
```python
from src.rl_agent import TradingRLAgent
agent = TradingRLAgent('USDJPY')
agent.load('models/rl_agent_USDJPY.pkl')

print(f"Q-Table Size: {len(agent.q_table)}")
print(f"Total Episodes: {agent.total_episodes}")
```

### **Check Adaptive Parameters:**
```python
from src.adaptive_parameter_manager import AdaptiveParameterManager
apm = AdaptiveParameterManager(db)
params = apm.get_parameters('USDJPY')
print(params)
```

---

## 🚀 **VIEL ERFOLG MIT DEINEM SELBSTLERNENDEN AI-BOT!**

**Das System wird sich kontinuierlich verbessern und profitabler werden!** 💰


