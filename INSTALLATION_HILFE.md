# 🔧 Installation Hilfe - Python 3.13 Problem

## ⚠️ Problem: Du hast Python 3.13

Python 3.13 ist zu neu! Viele Data Science Packages sind noch nicht kompatibel.

---

## ✅ Lösung 1: Vereinfachte Installation (EMPFOHLEN)

Ich habe die `requirements.txt` bereits angepasst. Versuche:

```bash
# Lösche altes Virtual Environment
rmdir /s /q venv

# Nutze Fix-Script
fix_install.bat
```

Das Script:
- Löscht altes venv
- Erstellt neues venv
- Installiert nur Python 3.13 kompatible Packages
- Überspringt TensorFlow (brauchen wir nicht zwingend)

---

## ✅ Lösung 2: Python 3.11 installieren (BESTE Lösung)

Falls Lösung 1 nicht funktioniert:

### Schritt 1: Python 3.11 herunterladen
https://www.python.org/downloads/release/python-31110/

**Windows 64-bit:** 
→ "Windows installer (64-bit)" downloaden

### Schritt 2: Installieren
- ✅ "Add Python 3.11 to PATH" aktivieren
- ✅ "Install for all users" (optional)

### Schritt 3: Prüfen welche Python Version
```bash
# Liste alle Python Installationen
py -0

# Sollte zeigen:
# -3.13
# -3.11  ← Das wollen wir nutzen!
```

### Schritt 4: Virtual Environment mit Python 3.11
```bash
# Lösche altes venv
rmdir /s /q venv

# Erstelle venv mit Python 3.11
py -3.11 -m venv venv

# Aktiviere
venv\Scripts\activate

# Installiere original requirements
pip install -r requirements_original.txt
```

---

## 🆘 Falls beide Lösungen nicht funktionieren:

### Option A: Minimale Installation (funktioniert sicher)

Erstelle `requirements_minimal.txt`:
```txt
numpy
pandas
scikit-learn
yfinance
matplotlib
seaborn
pyyaml
joblib
requests
```

Dann:
```bash
pip install -r requirements_minimal.txt
```

### Option B: Einzeln installieren

```bash
# Aktiviere venv
venv\Scripts\activate

# Core (MUSS funktionieren)
pip install numpy pandas scikit-learn

# Trading Data
pip install yfinance

# Visualisierung
pip install matplotlib seaborn

# Utils
pip install pyyaml joblib requests

# Optional (können fehlschlagen, kein Problem)
pip install xgboost
pip install pandas-ta
pip install backtrader
```

---

## ✅ Wie erkenne ich, dass es funktioniert?

### Test 1: Core Packages
```bash
python -c "import pandas; import numpy; import sklearn; print('OK')"
```

Sollte ausgeben: `OK`

### Test 2: Trading System starten
```bash
python main.py --mode collect --symbol EURUSD --period 7d
```

Sollte Daten downloaden!

---

## 📋 Welche Packages sind kritisch?

### ✅ MUSS funktionieren (System läuft nicht ohne):
- numpy
- pandas
- scikit-learn
- yfinance
- pyyaml

### ⚠️ SOLLTE funktionieren (wichtig aber nicht kritisch):
- matplotlib (für Charts)
- joblib (für Model Speicherung)

### ℹ️ Optional (nett zu haben):
- xgboost (bessere ML Models)
- pandas-ta (mehr Indikatoren)
- tensorflow (nicht nötig!)
- backtrader (haben eigenes Backtest System)

---

## 🎯 Empfohlener Ablauf JETZT:

### Versuch 1: Fix Script
```bash
fix_install.bat
```

### Versuch 2: Falls Fehler, dann minimal
```bash
venv\Scripts\activate
pip install numpy pandas scikit-learn yfinance matplotlib pyyaml joblib
```

### Versuch 3: Falls immer noch Fehler
→ Installiere Python 3.11 (siehe oben)

---

## 💡 Nach erfolgreicher Installation:

```bash
# Test ob System läuft
python main.py --mode collect --symbol EURUSD --period 7d

# Falls das funktioniert → Alles OK! ✓
```

Dann weiter mit:
```bash
erste_schritte.bat
```

---

## 🔍 Debug Tipps

### Check Python Version:
```bash
python --version
```

### Check welche Packages installiert sind:
```bash
pip list
```

### Check ob ein bestimmtes Package funktioniert:
```bash
python -c "import pandas; print(pandas.__version__)"
```

### Pip Cache leeren (falls Probleme):
```bash
pip cache purge
```

---

## ✨ Zusammenfassung

**Schnellste Lösung:**
1. Führe aus: `fix_install.bat`
2. Falls Fehler: Installiere Python 3.11
3. Dann: `setup.bat` oder `erste_schritte.bat`

**Das System funktioniert auch ohne:**
- TensorFlow / Keras
- xgboost (verwenden wir Random Forest)
- pandas-ta (haben eigene Indikatoren)

**Hauptsache diese funktionieren:**
- numpy, pandas, scikit-learn, yfinance ← DAS ist das Minimum!

---

Viel Erfolg! 🚀

