# 🔌 MT5 AUTO-TRADING SETUP GUIDE

## BlackBull Markets + Python Bot Integration

---

## 📋 WAS DU BRAUCHST:

1. ✅ **MetaTrader 5** installiert auf deinem PC
2. ✅ **BlackBull Markets Account** (Demo oder Live)
3. ✅ **Python Bot** (schon fertig!)
4. ✅ **5 Minuten Zeit** für Setup

---

## 🚀 SCHRITT-FÜR-SCHRITT SETUP:

### **SCHRITT 1: MT5 ALGORITHMIC TRADING AKTIVIEREN**

1. Öffne **MetaTrader 5**
2. Gehe zu **Tools** → **Options** (oder drücke `Ctrl+O`)
3. Klicke auf **Expert Advisors** Tab
4. **Aktiviere folgende Optionen:**
   - ✅ **Allow algorithmic trading**
   - ✅ **Allow DLL imports**
   - ✅ **Allow WebRequest for listed URL**
5. Klicke **OK**

**Warum?** Python Bot braucht Erlaubnis um Trades zu platzieren!

---

### **SCHRITT 2: FINDE DEINE ACCOUNT DETAILS**

#### **Account Number:**
- Oben rechts in MT5 siehst du deine **Account Nummer**
- Beispiel: `12345678`

#### **Server Name:**
- Rechts-Klick auf Account oben rechts
- Wähle **Properties** oder **Login to Trade Account**
- Siehst du **Server Name**
- BlackBull Demo: `BlackBull-Demo`
- BlackBull Live: `BlackBull-Live` (oder ähnlich)

#### **Password:**
- Dein MT5 Login Passwort
- Das Passwort das du nutzt um dich einzuloggen

---

### **SCHRITT 3: KONFIGURIERE DEN BOT**

1. Öffne die Datei: **`config/mt5_config.yaml`**

2. Fülle deine Details ein:

```yaml
mt5:
  # DEMO ACCOUNT (zum Testen)
  demo:
    account: 12345678               # DEINE Account Nummer
    password: "DeinPasswort123"     # DEIN Passwort
    server: "BlackBull-Demo"        # Server Name
  
  # Trading Settings
  trading:
    mode: demo    # ← WICHTIG: 'demo' für Demo-Account!
```

3. **Speichern!**

---

### **SCHRITT 4: TESTE DIE VERBINDUNG**

#### **Test Script:**

Erstelle `test_mt5_connection.py`:
```python
import sys
sys.path.append('src')
from mt5_connector import MT5Connector
import yaml

# Load config
with open('config/mt5_config.yaml', 'r') as f:
    config = yaml.safe_load(f)

mode = config['mt5']['trading']['mode']
mt5_config = config['mt5'][mode]

# Test connection
mt5 = MT5Connector(
    account=mt5_config['account'],
    password=mt5_config['password'],
    server=mt5_config['server'],
    demo=(mode == 'demo')
)

if mt5.connect():
    print("✅ CONNECTION SUCCESSFUL!")
    print(f"Balance: ${mt5.get_account_info()['balance']:.2f}")
    mt5.disconnect()
else:
    print("❌ CONNECTION FAILED!")
```

#### **Ausführen:**
```bash
python test_mt5_connection.py
```

#### **Wenn erfolgreich siehst du:**
```
================================================================================
CONNECTED TO MT5 (DEMO ACCOUNT)
================================================================================
Account: 12345678
Server: BlackBull-Demo
Name: Your Name
Balance: $10000.00
Equity: $10000.00
Leverage: 1:500
Currency: USD
================================================================================
✅ CONNECTION SUCCESSFUL!
Balance: $10000.00
```

---

### **SCHRITT 5: STARTE DEN AUTO-TRADER**

```bash
python auto_trader_mt5.py
```

oder

```bash
start_auto_trader.bat
```

---

## ⚙️ AUTO-TRADER EINSTELLUNGEN

### **In `config/mt5_config.yaml`:**

#### **1. AUTO-EXECUTE**
```yaml
execution:
  auto_execute: false     # false = Nur Signale zeigen
                          # true = Automatisch traden
```

**Empfehlung:** Start mit `false`!

---

#### **2. CONFIRMATION**
```yaml
execution:
  require_confirmation: true  # true = Frag vor jedem Trade
                              # false = Trade automatisch
```

**Empfehlung:** Start mit `true`!

---

#### **3. RISK MANAGEMENT**
```yaml
risk:
  max_risk_per_trade_pct: 2.0    # Max 2% pro Trade
  max_daily_loss_pct: 10.0       # Stop bei -10% daily
  max_positions: 3               # Max 3 Positionen gleichzeitig
```

---

## 🎯 TRADING MODI:

### **MODE 1: SIGNAL MODE** (Empfohlen für Start!)
```yaml
execution:
  auto_execute: false
  require_confirmation: true
```

**Was passiert:**
- Bot scannt Markt
- ZEIGT dir Signals
- DU tradest MANUELL in MT5

**Perfekt für:**
- Phase 1 (100€ → 500€)
- Learning
- Maximum Control

---

### **MODE 2: SEMI-AUTO MODE**
```yaml
execution:
  auto_execute: true
  require_confirmation: true
```

**Was passiert:**
- Bot findet Signals
- FRAGT dich vor jedem Trade
- Wenn du "yes" sagst → Trade wird platziert
- Du siehst alle Details

**Perfekt für:**
- Wenn du Bot vertraust
- Aber Kontrolle willst
- Phase 1-2

---

### **MODE 3: FULL AUTO MODE** ⚠️
```yaml
execution:
  auto_execute: true
  require_confirmation: false
```

**Was passiert:**
- Bot macht ALLES automatisch
- Findet Signals
- Placed Orders
- Managed Positions
- OHNE zu fragen

**NUR für:**
- Wenn du System gut kennst
- Nach 50+ erfolgreichen Trades
- Phase 2+
- ⚠️ **SEHR RISKANT!**

---

## 🔒 SAFETY FEATURES:

Der Bot hat eingebaute Safety Features:

### **1. Daily Loss Limit:**
```
Stop bei -10% Daily Loss
→ Bot stoppt automatisch
```

### **2. Max Positions:**
```
Max 3 Positionen gleichzeitig
→ Verhindert Overtrading
```

### **3. Risk per Trade:**
```
Max 2% Capital Risk pro Trade
→ Lot Size automatisch berechnet
```

### **4. Magic Number:**
```
Bot Trades haben eindeutige ID
→ Du kannst auch manuell traden
→ Bot touched nur seine eigenen Trades
```

---

## 📊 BOT OUTPUT:

### **Während Trading:**
```
[10:23:45] Balance: $10123.45 P&L: +$123.45 (+1.2%) Positions: 2 Trades: 5
```

### **Bei Signal (mit Confirmation):**
```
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
Execute this trade? (yes/no): 
```

Du tippst `yes` oder `no`!

---

## 🛠️ TROUBLESHOOTING:

### **Problem: "Failed to connect to MT5"**

**Lösungen:**
1. ✅ Ist MT5 **GESTARTET**?
2. ✅ Bist du **EINGELOGGT**?
3. ✅ Ist **Algorithmic Trading** enabled?
4. ✅ Stimmen **Account Details** in config?
5. ✅ Ist **Server Name** korrekt?

---

### **Problem: "Failed to place order"**

**Lösungen:**
1. ✅ Ist **Symbol** verfügbar? (Chart öffnen)
2. ✅ Ist **Markt offen**? (Forex: Mo-Fr)
3. ✅ Genug **Margin** frei?
4. ✅ **Lot Size** nicht zu groß?

---

### **Problem: Bot macht keine Trades**

**Gründe:**
1. `auto_execute: false` → Normal! Nur Signals
2. `require_confirmation: true` → Du musst bestätigen
3. Keine guten Signals gefunden → Normal!
4. Außerhalb Trading-Hours → Normal!
5. Risk Limits erreicht → Safety Feature!

---

## 📈 PERFORMANCE TRACKING:

### **Am Ende jeder Session:**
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
- Gehe zu **Account History** Tab
- Siehst alle Trades
- Check Profit/Loss
- Analyze Performance

---

## 🎯 EMPFOHLENER WORKFLOW:

### **TAG 1-3: TESTING**
```
1. Mode: Signal Mode (auto_execute: false)
2. Bot zeigt Signals
3. DU tradest MANUELL in MT5
4. Lerne wie Bot denkt
5. Build Confidence
```

### **TAG 4-7: SEMI-AUTO**
```
1. Mode: Semi-Auto (confirmation: true)
2. Bot fragt vor jedem Trade
3. Du sagst yes/no
4. Schneller als manuell
5. Immer noch Kontrolle
```

### **WOCHE 2+: CONSIDER FULL AUTO**
```
1. Mode: Full Auto (NUR wenn Zahlen gut sind!)
2. Bot macht alles
3. DU monitorst nur
4. Kann schneller skalieren
5. ⚠️ ABER: Mehr Risiko!
```

---

## ⚠️ WICHTIGE REGELN:

### **1. IMMER MIT DEMO STARTEN!**
```
Minimum 1-2 Wochen Demo Trading
BEVOR Live Account!
```

### **2. KLEIN ANFANGEN**
```
Start mit kleinen Lot Sizes
Auch wenn du mehr Capital hast
Erst testen!
```

### **3. MONITOREN**
```
Auch bei Full Auto:
Check alle 30-60 Minuten
Stelle sicher alles läuft
```

### **4. STOP LOSS IMMER**
```
Bot setzt automatisch SL
ABER: Check in MT5 ob da ist!
Sicherheit geht vor!
```

### **5. DAILY LIMITS RESPEKTIEREN**
```
Bei -10% → STOP für heute
Nicht weitermachen
Analyze was schief lief
```

---

## 🚀 QUICK START CHECKLIST:

- [ ] MT5 installiert und läuft
- [ ] Algorithmic Trading enabled in MT5
- [ ] Account Details in `config/mt5_config.yaml`
- [ ] `mode: demo` gesetzt
- [ ] `auto_execute: false` für Start
- [ ] `require_confirmation: true` für Safety
- [ ] Test connection successful
- [ ] 5m Daten gesammelt (`python collect_5m_data.py`)
- [ ] Bot gestartet (`python auto_trader_mt5.py`)
- [ ] MT5 läuft im Hintergrund
- [ ] Monitoring aktiv

---

## 💪 DU BIST READY!

**Jetzt hast du:**
✅ MT5 Integration
✅ Auto-Trading Bot
✅ 3 verschiedene Modi
✅ Safety Features
✅ Complete Control

**Phase 1 kann beginnen!**

```bash
# START:
python auto_trader_mt5.py

# oder
start_auto_trader.bat
```

**100€ → 500€ LET'S GO! 🚀**

---

## 📞 SUPPORT:

Bei Problemen:
1. Check diese Anleitung nochmal
2. Lies Error Messages genau
3. Check `logs/auto_trader.log`
4. Test connection script zuerst
5. Stelle sicher MT5 läuft

**Du schaffst das! 💪**

