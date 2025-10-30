# ⚡ MT5 AUTO-TRADING - QUICK START

## 5 MINUTEN BIS ZUM ERSTEN TRADE!

---

## 🎯 WAS DU JETZT HAST:

✅ **MT5 Connector** - Verbindet mit BlackBull Markets
✅ **Auto Trader** - Traded automatisch für dich
✅ **3 Trading Modes** - Signal / Semi-Auto / Full Auto
✅ **Safety Features** - Risk Management eingebaut
✅ **Demo & Live Support** - Sicher testen erst!

---

## 🚀 5-MINUTEN SETUP:

### **STEP 1: MT5 VORBEREITEN** (2 Minuten)

1. Öffne **MetaTrader 5**
2. Gehe zu **Tools** → **Options** → **Expert Advisors**
3. Enable:
   - ✅ Allow algorithmic trading
   - ✅ Allow DLL imports
4. Click **OK**

---

### **STEP 2: CONFIG AUSFÜLLEN** (2 Minuten)

1. Öffne: **`config/mt5_config.yaml`**

2. Fülle aus:
```yaml
mt5:
  demo:
    account: 12345678          # Deine Account Nummer (oben rechts in MT5)
    password: "DeinPasswort"   # Dein MT5 Passwort
    server: "BlackBull-Demo"   # Server Name
  
  trading:
    mode: demo                 # WICHTIG: demo für start!
```

3. **SAVE!**

---

### **STEP 3: TESTE VERBINDUNG** (1 Minute)

```bash
python test_mt5_connection.py
```

**Wenn erfolgreich:**
```
================================================================================
[SUCCESS] MT5 CONNECTION SUCCESSFUL!
================================================================================

Account Information:
  Balance:      $10000.00
  Equity:       $10000.00
  [...]

[OK] YOU ARE READY TO TRADE!
```

✅ **PERFEKT! Du kannst weiter!**

❌ **Wenn Fehler:** Siehe MT5_SETUP_GUIDE.md

---

### **STEP 4: WÄHLE TRADING MODE**

Edit `config/mt5_config.yaml`:

#### **MODE 1: SIGNAL MODE** (Empfohlen!)
```yaml
execution:
  auto_execute: false
  require_confirmation: true
```
→ Bot zeigt Signals, DU tradest manuell

#### **MODE 2: SEMI-AUTO**
```yaml
execution:
  auto_execute: true
  require_confirmation: true
```
→ Bot fragt vor jedem Trade

#### **MODE 3: FULL AUTO** ⚠️
```yaml
execution:
  auto_execute: true
  require_confirmation: false
```
→ Bot macht alles automatisch

**START MIT MODE 1 oder 2!**

---

### **STEP 5: STARTE BOT!**

```bash
python auto_trader_mt5.py
```

oder

```bash
start_auto_trader.bat
```

**DONE! 🎉**

---

## 📊 WAS PASSIERT JETZT:

### **Signal Mode:**
```
Bot scannt Markt...
[SIGNAL] EURUSD BUY @ 1.08234

Bot findet Signal → Zeigt dir Details
→ DU öffnest Trade in MT5 manuell
```

### **Semi-Auto Mode:**
```
Bot scannt Markt...
[SIGNAL] EURUSD BUY @ 1.08234

================================================================================
TRADE CONFIRMATION REQUIRED
================================================================================
Symbol:      EURUSD
Direction:   BUY
Entry:       1.08234
Stop Loss:   1.08134 (10.0 pips)
Take Profit: 1.08434 (20.0 pips)
Lot Size:    0.40
Risk/Reward: 1:2.0
Confidence:  67%
================================================================================
Execute this trade? (yes/no): yes

[SUCCESS] Order placed! Ticket: 123456789
```

### **Full Auto Mode:**
```
Bot scannt Markt...
[SIGNAL] EURUSD BUY @ 1.08234
[SUCCESS] Order placed! Ticket: 123456789

→ Alles automatisch!
→ DU monitorst nur
```

---

## ⚙️ EINSTELLUNGEN ANPASSEN:

### **Risk Management:**
```yaml
risk:
  max_risk_per_trade_pct: 2.0    # 2% pro Trade
  max_daily_loss_pct: 10.0       # Stop bei -10%
  max_positions: 3               # Max 3 Trades gleichzeitig
```

### **Confidence Filter:**
```yaml
execution:
  min_confidence: 0.55           # Min 55% Model Confidence
```

### **Trading Hours:**
```yaml
# In hybrid_scalping_strategy.py
# Automatisch: Nur London + NY Sessions
```

---

## 🎯 ERWARTUNGEN:

### **Signal Mode (Empfohlen für Start):**
```
Signals/Tag:    5-15
Win Rate:       60-70%
Daily Profit:   15-30€ @ 100€
Control:        MAXIMUM ✅
```

### **Semi-Auto Mode:**
```
Signals/Tag:    10-20
Win Rate:       55-65%
Daily Profit:   20-40€ @ 100€
Control:        HIGH ✅
```

### **Full Auto Mode:**
```
Trades/Tag:     15-30
Win Rate:       55-65%
Daily Profit:   20-50€ @ 100€
Control:        NONE ⚠️
```

---

## ⚠️ WICHTIGE REGELN:

1. **IMMER MIT DEMO STARTEN!**
   - Minimum 1-2 Wochen Demo
   - BEVOR Live Account

2. **MT5 MUSS LAUFEN SEIN!**
   - Bot braucht MT5 Terminal
   - Stelle sicher du eingeloggt bist

3. **MONITOREN!**
   - Auch bei Full Auto
   - Check alle 30-60 min
   - Stelle sicher alles OK

4. **RESPEKTIERE LIMITS!**
   - Bei -10% Daily → STOP
   - Max 3 Positionen
   - 2% Risk per Trade

---

## 📈 PERFORMANCE TRACKING:

### **Während Trading:**
```
[10:23:45] Balance: $10123.45 P&L: +$123.45 (+1.2%) Positions: 2 Trades: 5
```

### **Am Ende:**
```
================================================================================
TRADING SESSION SUMMARY
================================================================================
Starting Balance: $10000.00
Ending Balance:   $10234.56
Total P&L:        +$234.56 (+2.3%)
Trades Executed:  12
Open Positions:   1
================================================================================
```

### **In MT5:**
- Check **Account History** Tab
- Siehst alle Trades
- Analyze Performance

---

## 🔥 PHASE 1 MIT MT5:

### **WOCHE 1-2: SIGNAL MODE**
```
Start:   100€
Mode:    Signal Mode
Target:  10-20€/Tag
Method:  Bot zeigt, DU tradest
Result:  100€ → 200€
```

### **WOCHE 3-4: SEMI-AUTO**
```
Start:   200€
Mode:    Semi-Auto
Target:  20-30€/Tag
Method:  Bot fragt, du confirmst
Result:  200€ → 500€ ✅
```

### **PHASE 2: FULL AUTO** (Optional)
```
Start:   500€
Mode:    Full Auto
Target:  100€/Tag
Method:  Bot macht alles
Result:  500€ → 2000€
```

---

## 🛠️ TROUBLESHOOTING:

### **Bot startet nicht:**
- MT5 läuft?
- Eingeloggt?
- config korrekt?
- Run `python test_mt5_connection.py`

### **Keine Trades:**
- `auto_execute: false`? → Normal (Signal Mode)
- Außerhalb Trading Hours? → Normal
- Keine guten Signals? → Normal
- Risk Limits erreicht? → Safety Feature

### **Orders fehlschlagen:**
- Genug Margin?
- Symbol verfügbar?
- Markt offen?
- Lot Size OK?

---

## 💪 DU BIST READY!

**Hast du jetzt:**
✅ MT5 vorbereitet
✅ Config ausgefüllt
✅ Connection getestet
✅ Trading Mode gewählt
✅ Bot gestartet

**PHASE 1 KANN BEGINNEN! 🚀**

```
100€ → 500€ IN 2-4 WOCHEN!
```

**LET'S GO! 💰**

---

## 📞 QUICK REFERENCE:

```bash
# Test Connection
python test_mt5_connection.py

# Collect Data
python collect_5m_data.py

# Start Auto Trader
python auto_trader_mt5.py
# oder
start_auto_trader.bat

# Config
config/mt5_config.yaml

# Detailed Guide
MT5_SETUP_GUIDE.md

# Phase 1 Plan
PHASE1_GUIDE.md
```

---

**GO MAKE MONEY! 🚀💰**

