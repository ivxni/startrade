# 🌍 24/7 TRADING SYSTEM

**Created:** 2025-10-30  
**Status:** ✅ READY

---

## 🎯 **ÜBERBLICK**

Dein Trading Bot ist jetzt für **24/7 Trading** konfiguriert!

### **5 Symbole für komplette Marktabdeckung:**
1. **EURUSD** 🇪🇺 → Europa + US Sessions
2. **GBPUSD** 🇬🇧 → London + NY Sessions  
3. **USDJPY** 🇯🇵 → Tokyo + NY Sessions
4. **XAUUSD** 🥇 → **GOLD - 24h aktiv!**
5. **AUDUSD** 🇦🇺 → Sydney + Tokyo Sessions

---

## ⏰ **TRADING ZEITEN (UTC)**

### **00:00 - 07:00** (Asien)
- ✅ USDJPY (Tokyo Session)
- ✅ AUDUSD (Sydney Session)
- ✅ XAUUSD (Gold - immer aktiv)

### **07:00 - 16:00** (Europa)
- ✅ EURUSD (London Session)
- ✅ GBPUSD (London Session)
- ✅ XAUUSD (Gold - peak time!)
- ✅ AUDUSD (Ende Sydney)

### **13:00 - 22:00** (US)
- ✅ EURUSD (NY Session)
- ✅ GBPUSD (NY Session)
- ✅ USDJPY (NY Session)
- ✅ XAUUSD (Gold - peak time!)

### **22:00 - 24:00** (Spät)
- ✅ AUDUSD (Sydney öffnet)
- ✅ XAUUSD (Gold - immer aktiv)

---

## 🚀 **SETUP & START**

### **SCHRITT 1: Models trainieren**

```bash
# Alle Models auf einmal trainieren (30-40 Min)
train_gold_audusd.bat
```

**Oder einzeln:**
```bash
# Gold
python train_v3_ultimate.py XAUUSD

# Aussie Dollar
python train_v3_ultimate.py AUDUSD
```

### **SCHRITT 2: MT5 Symbole prüfen**

Öffne MT5 und stelle sicher, dass alle Symbole verfügbar sind:
- ✅ EURUSD
- ✅ GBPUSD
- ✅ USDJPY
- ✅ XAUUSD (oder XAU/USD oder GOLD)
- ✅ AUDUSD

**Wichtig:** Bei manchen Brokern heißt Gold anders:
- `XAUUSD` (Standard)
- `XAU/USD` (Alternative)
- `GOLD` (Manche Broker)

Falls anders benannt, pass `auto_trader_mt5.py` Zeile 84 an!

### **SCHRITT 3: Bot starten**

```bash
python auto_trader_mt5.py
```

Der Bot wird automatisch:
- ✅ Alle 5 Models laden
- ✅ MT5 verbinden
- ✅ Jede Minute nach Signalen scannen
- ✅ Trades zur richtigen Zeit platzieren

---

## 📊 **ERWARTUNGEN**

### **Trades pro Tag:**
- **EURUSD:** 1-3 Trades
- **GBPUSD:** 1-3 Trades
- **USDJPY:** 1-2 Trades
- **XAUUSD:** 2-5 Trades (höchste Volatilität!)
- **AUDUSD:** 1-2 Trades

**Total:** ~6-15 Trades pro Tag (verteilt über 24h)

### **Beste Zeiten:**
1. **07:00-09:00 UTC** → London Open (EUR, GBP, GOLD)
2. **13:00-16:00 UTC** → NY Open (Alle Paare aktiv!)
3. **00:00-02:00 UTC** → Tokyo Open (JPY, AUD, GOLD)

---

## ⚙️ **KONFIGURATION**

### **Risk Management**
```yaml
# config/trading_hours_24_7.yaml
risk_management:
  max_concurrent_trades: 5    # Max 5 offene Trades
  max_trades_per_symbol: 1    # Max 1 Trade pro Symbol
  max_daily_trades: 15        # Max 15 Trades/Tag
  max_exposure_pct: 10.0      # Max 10% Account Risk
```

### **Handelszeiten anpassen**
Du kannst die Zeiten in `config/trading_hours_24_7.yaml` anpassen:

```yaml
XAUUSD:
  sessions:
    - name: "US Session"
      start: "13:00"
      end: "22:00"
      priority: "high"  # high, medium, low
```

---

## 🎯 **WARUM GOLD?**

### **1. VOLATILITÄT**
- EUR/USD: ~50-80 pips/day
- **GOLD: ~500-1000 pips/day** 🔥

### **2. LIQUIDITÄT**
- 2. meistgehandeltes Asset (nach EUR/USD)
- Enge Spreads auch nachts
- Funktioniert 24/5 (Mo-Fr)

### **3. V3 FEATURES PERFEKT**
- ✅ Inverse DXY Korrelation
- ✅ VIX Korrelation (Risk-Off!)
- ✅ Bonds Korrelation
- ✅ SPX Korrelation

**= Deine V3 Features sind Gold-optimiert!** 🎯

---

## 🔧 **TROUBLESHOOTING**

### **"Symbol XAUUSD nicht gefunden"**
**Problem:** Broker nennt Gold anders

**Lösung:** Prüfe MT5 und ändere Symbol-Name:
```python
# auto_trader_mt5.py Zeile 84
symbols_to_trade = ['EURUSD', 'GBPUSD', 'USDJPY', 'GOLD', 'AUDUSD']
#                                                    ^^^^
#                                            Dein Broker-Name
```

### **"No model found for XAUUSD"**
**Problem:** Model noch nicht trainiert

**Lösung:**
```bash
python train_v3_ultimate.py XAUUSD
```

### **"Keine Trades bei AUDUSD"**
**Normal!** AUDUSD tradet nur nachts (22:00-08:00 UTC).  
Warte bis zur richtigen Zeit!

---

## 📈 **MONITORING**

### **Bot Status prüfen:**
```bash
# Logs anschauen
tail -f logs/auto_trader.log

# Oder Windows:
type logs\auto_trader.log
```

### **Performance tracking:**
```bash
# Trade Database anschauen
python -c "from trade_database import TradeDatabase; db = TradeDatabase(); print(db.get_performance_stats())"
```

---

## 🎉 **NEXT STEPS**

1. ✅ Models trainieren (`train_gold_audusd.bat`)
2. ✅ Bot starten (`python auto_trader_mt5.py`)
3. ✅ 24h laufen lassen
4. ✅ Performance monitoren
5. ✅ Nach 1 Woche: Stats analysieren!

---

## 💡 **TIPS**

### **Für maximale Trades:**
- Lasse Bot 24h laufen (VPS empfohlen!)
- Nutze DEMO für erste Woche
- Monitor Gold besonders (höchste Activity!)

### **Für beste Performance:**
- Trade nur während "high priority" Zeiten
- Vermeide Sonntag 22:00-23:00 (Market Open = Gaps!)
- Vermeide Freitag 21:00-22:00 (Market Close = Spreads!)

---

## 🚀 **LOS GEHT'S!**

```bash
# 1. Models trainieren
train_gold_audusd.bat

# 2. Bot starten
python auto_trader_mt5.py

# 3. Profit! 💰
```

---

**STATUS:** ✅ READY FOR 24/7 TRADING!

**Fragen?** Check die Logs: `logs/auto_trader.log`

