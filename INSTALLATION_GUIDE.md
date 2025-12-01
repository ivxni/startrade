# StarTrade Bot - Installation & Setup Guide
**Version:** 2.0  
**Datum:** 30. November 2025

---

## 🚀 QUICK START

### 1. Python Dependencies installieren

```bash
cd electron-app/python-bot
pip install -r requirements.txt
```

**Wichtig:** Wenn `pandas-ta` Fehler macht, nutze alternative Installation:

```bash
pip install pandas-ta --no-cache-dir
# oder
pip install git+https://github.com/twopirllc/pandas-ta.git
```

### 2. Verifiziere Installation

```bash
python -c "import MetaTrader5; import pandas; import requests; print('OK')"
```

Sollte ausgeben: `OK`

### 3. Bot testen

```bash
# In electron-app Verzeichnis
npm start
```

---

## 📦 DEPENDENCIES ERKLÄRT

| Package | Version | Zweck |
|---------|---------|-------|
| **MetaTrader5** | >=5.0.44 | MT5 Trading Platform API |
| **pandas** | >=2.0.0 | Data manipulation |
| **numpy** | >=1.24.0 | Numerical computing |
| **scikit-learn** | >=1.3.0 | ML Models (XGBoost, RF) |
| **joblib** | >=1.3.0 | Model loading |
| **requests** | >=2.31.0 | HTTP requests (News API) |
| **beautifulsoup4** | >=4.12.0 | HTML parsing |
| **pandas-ta** | >=0.3.14b | Technical Analysis |
| **lxml** | >=4.9.0 | XML parsing (pandas-ta dependency) |

---

## ⚠️ TROUBLESHOOTING

### Problem 1: `No module named 'pandas_ta_compat'`

**Lösung:**
```bash
pip install pandas-ta
```

Wenn das nicht funktioniert:
```bash
# Alternative: Direkt von GitHub
pip install git+https://github.com/twopirllc/pandas-ta.git
```

### Problem 2: `No module named 'requests'`

**Lösung:**
```bash
pip install requests beautifulsoup4
```

### Problem 3: UnicodeEncodeError (Emojis)

**Status:** ✅ FIXED (Alle Emojis entfernt aus bot_main.py)

### Problem 4: `pandas-ta` Installation schlägt fehl

**Lösung 1:** TA-Lib manuell installieren (Windows)
```bash
# Download TA-Lib wheel from:
# https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib

pip install TA_Lib‑0.4.28‑cp311‑cp311‑win_amd64.whl
pip install pandas-ta
```

**Lösung 2:** Ohne pandas-ta (Fallback)
```python
# Bot funktioniert auch ohne pandas-ta!
# Production Feature Engineer hat Fallback-Code
```

### Problem 5: MetaTrader5 Installation

**Windows:**
```bash
pip install MetaTrader5
```

**Wichtig:** MT5 Terminal muss installiert sein!
- Download: https://www.metatrader5.com/en/download

---

## 🔧 VIRTUAL ENVIRONMENT (Empfohlen)

### Windows:
```bash
cd electron-app/python-bot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Verifiziere venv:
```bash
# Sollte venv Python zeigen
where python
# Output: C:\...\electron-app\python-bot\venv\Scripts\python.exe
```

---

## ✅ SYSTEM REQUIREMENTS

### Minimal:
- **OS:** Windows 10/11 (MT5 nur Windows!)
- **Python:** 3.11+ (3.11.0 empfohlen)
- **RAM:** 4 GB
- **Disk:** 2 GB frei

### Empfohlen:
- **OS:** Windows 11
- **Python:** 3.11.6
- **RAM:** 8 GB
- **Disk:** 5 GB frei
- **CPU:** Intel i5 oder besser

---

## 📝 NACH INSTALLATION

### 1. Teste alle Module:

```python
# test_imports.py
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
import sklearn
import joblib
import requests
from bs4 import BeautifulSoup

try:
    import pandas_ta as ta
    print("pandas-ta: OK")
except:
    print("pandas-ta: NOT AVAILABLE (Fallback wird genutzt)")

print("All critical modules: OK")
```

### 2. Teste MT5 Connection:

```python
# test_mt5.py
import MetaTrader5 as mt5

if mt5.initialize():
    print("MT5 initialized: OK")
    print(f"MT5 Version: {mt5.version()}")
    mt5.shutdown()
else:
    print("MT5 failed - Ist MT5 Terminal installiert?")
```

### 3. Teste Bot Start:

```bash
# In Electron App
cd electron-app
npm start

# Schaue auf Console Output:
# [OK] Production models available! ✅
# [OK] Position Manager available! ✅
# [OK] News Filter available! ✅
```

---

## 🚀 READY TO TRADE!

Wenn alle Tests OK sind:

1. ✅ Öffne Electron App
2. ✅ Gehe zu Settings
3. ✅ Trage MT5 Credentials ein
4. ✅ Wähle Trading Pairs
5. ✅ Klick "Start Bot"

**Erwarteter Output:**
```
[PRODUCTION] PRODUCTION BOT READY!
   - 7 production models loaded
   - Using Production Feature Engineering (223 features)
   - Average accuracy: 60.4%
[OK] Position Manager initialized - Trade Management ACTIVE!
[OK] News Filter initialized - High-Impact News Protection ACTIVE!
Position Manager running in background
Scan #1 - Checking markets...
```

---

## 📞 SUPPORT

Wenn Probleme auftreten:

1. Check `requirements.txt` - alle installiert?
2. Check Python Version: `python --version` (sollte 3.11+)
3. Check MT5 Terminal installiert?
4. Check venv aktiviert?

**Häufige Fehler:**
- ❌ Python 3.9 oder älter → Upgrade zu 3.11
- ❌ Kein MT5 Terminal → Download & Install
- ❌ Falsche pip (system vs venv) → venv aktivieren
- ❌ Firewall blockt requests → Allow Python

---

**Status:** ✅ READY  
**Letzte Änderung:** 30.11.2025  
**Bot Version:** 2.0

