# 🚀 INSTALLATION AUF NEUEM GERÄT

## ✅ VOLLSTÄNDIGE SETUP-ANLEITUNG

### 📋 VORAUSSETZUNGEN

1. **Python 3.11** (WICHTIG: 3.11, nicht 3.12+!)
   - Download: https://www.python.org/downloads/release/python-3119/
   - Bei Installation: ✅ "Add Python to PATH" aktivieren

2. **MetaTrader 5**
   - Download: https://www.metatrader5.com/

3. **MongoDB** (für Backend)
   - Local: https://www.mongodb.com/try/download/community
   - Cloud (empfohlen): https://www.mongodb.com/cloud/atlas (kostenlos)

4. **Git** (optional, zum Clonen)
   - Download: https://git-scm.com/

---

## 📦 SCHRITT 1: PROJEKT ÜBERTRAGEN

### Option A: Von GitHub/Git
```bash
git clone <dein-repo-url>
cd startrade
```

### Option B: Manuell kopieren
- Kopiere den kompletten `startrade` Ordner auf das neue Gerät
- Wichtig: Kopiere auch `data/production` und `models/production`!

---

## 🐍 SCHRITT 2: PYTHON UMGEBUNG EINRICHTEN

### 1. Virtual Environment erstellen
```bash
# Im startrade Hauptverzeichnis:
python -m venv venv

# Oder wenn mehrere Python Versionen installiert sind:
py -3.11 -m venv venv
```

### 2. Virtual Environment aktivieren
```bash
# Windows CMD:
venv\Scripts\activate

# Windows PowerShell:
venv\Scripts\Activate.ps1

# Linux/Mac:
source venv/bin/activate
```

### 3. Dependencies installieren
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Falls Fehler auftreten:**
```bash
# Einzeln installieren:
pip install numpy pandas scikit-learn xgboost
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install MetaTrader5 yfinance ta optuna
pip install fastapi uvicorn motor beanie python-jose passlib python-multipart
```

---

## 📊 SCHRITT 3: DATEN & MODELLE ÜBERPRÜFEN

### Prüfe ob vorhanden:
```bash
# Models (WICHTIG!)
dir models\production

# Sollte 7 Ordner zeigen:
# - EURUSD
# - GBPUSD  
# - USDJPY
# - AUDUSD
# - USDCAD
# - NZDUSD
# - USDCHF

# Jeder Ordner sollte enthalten:
# - xgboost.pkl
# - random_forest.pkl
# - gradient_boosting.pkl
# - scaler.pkl
# - feature_names.pkl
# - training_results.json
```

### Falls Modelle fehlen:
```bash
# Neue Modelle trainieren (dauert 3-4 Stunden):
START_TRAINING.bat
```

---

## 🗄️ SCHRITT 4: BACKEND SETUP

### 1. MongoDB einrichten

**Option A: MongoDB Atlas (Cloud - empfohlen)**
1. Gehe zu https://www.mongodb.com/cloud/atlas
2. Erstelle kostenlosen Account
3. Erstelle neuen Cluster (M0 Free Tier)
4. Erstelle Database User
5. Kopiere Connection String

**Option B: Lokale MongoDB**
```bash
# MongoDB installieren und starten
mongod --dbpath C:\data\db
```

### 2. Backend Konfiguration

Erstelle `backend\.env`:
```env
# MongoDB
MONGODB_URL=mongodb://localhost:27017
# ODER für Atlas:
# MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB_NAME=startrade

# JWT Secret (generiere mit: openssl rand -hex 32)
JWT_SECRET_KEY=dein_sehr_geheimer_key_hier

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# CORS (für Frontend)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# MT5 Defaults (optional)
MT5_SERVER=
MT5_ACCOUNT=
MT5_PASSWORD=
```

### 3. Backend testen
```bash
cd backend
python main.py
```

Backend läuft auf: http://localhost:8000
API Docs: http://localhost:8000/docs

---

## 🤖 SCHRITT 5: BOT INSTALLATION TESTEN

### 1. Test ob Production Models laden
```bash
# Im Hauptverzeichnis (startrade):
venv\Scripts\python.exe production_model_loader.py
```

**Erwartete Ausgabe:**
```
INFO:__main__:Loading EURUSD - Best model: xgboost (60.41%)
INFO:__main__:   [OK] Loaded xgboost with pickle
INFO:__main__:   [OK] Loaded scaler
INFO:__main__:   [OK] Loaded 223 features
...
[SUMMARY] Loaded 7/7 models successfully
```

### 2. Backend mit Production Models testen
```bash
cd backend
python -c "from trading_bot import TradingBot; print('Bot import successful!')"
```

**Sollte zeigen:**
```
[OK] Production models available!
Bot import successful!
```

---

## 🎨 SCHRITT 6: FRONTEND SETUP (Optional)

Falls du auch das Frontend nutzt:

### 1. Node.js installieren
- Download: https://nodejs.org/ (LTS Version)

### 2. Frontend Dependencies
```bash
cd frontend
npm install
```

### 3. Frontend Konfiguration
Erstelle `frontend\.env`:
```env
VITE_API_URL=http://localhost:8000
```

### 4. Frontend starten
```bash
npm run dev
```

Frontend läuft auf: http://localhost:5173

---

## ✅ SCHRITT 7: KOMPLETTER TEST

### 1. Modelle testen
```bash
venv\Scripts\python.exe TEST_PRODUCTION_MODELS.py
```

### 2. Backtest durchführen
```bash
venv\Scripts\python.exe BACKTEST_PRODUCTION_MODELS.py --symbol EURUSD
```

### 3. Backend starten
```bash
cd backend
python main.py
```

### 4. In neuem Terminal: Trading Bot via API testen
```bash
# Test API Health
curl http://localhost:8000/health

# Registriere User (über /docs Interface)
# Starte Bot über Frontend oder API
```

---

## 📁 VERZEICHNISSTRUKTUR (Was du kopieren musst)

```
startrade/
├── venv/                      # NICHT kopieren (neu erstellen!)
├── backend/                   # ✅ KOPIEREN
│   ├── main.py
│   ├── trading_bot.py        # ✅ Enthält Production Models Integration
│   ├── bot_manager.py
│   ├── routers/
│   ├── models/
│   └── .env                  # ✅ NEU ERSTELLEN auf neuem Gerät
├── models/                    # ✅ UNBEDINGT KOPIEREN!
│   └── production/           
│       ├── EURUSD/           # ✅ Alle trainierte Modelle
│       ├── GBPUSD/
│       ├── USDJPY/
│       ├── AUDUSD/
│       ├── USDCAD/
│       ├── NZDUSD/
│       ├── USDCHF/
│       └── training_summary.json
├── data/                      # ✅ OPTIONAL (kann neu gesammelt werden)
│   └── production/
├── src/                       # ✅ KOPIEREN
├── production_model_loader.py # ✅ KOPIEREN
├── production_feature_engineer.py # ✅ KOPIEREN
├── production_data_collector.py # ✅ KOPIEREN
├── pandas_ta_compat.py       # ✅ KOPIEREN
├── TRAIN_PRODUCTION_MODELS.py # ✅ KOPIEREN
├── TEST_PRODUCTION_MODELS.py # ✅ KOPIEREN
├── BACKTEST_PRODUCTION_MODELS.py # ✅ KOPIEREN
├── requirements.txt          # ✅ KOPIEREN
└── README.md                 # ✅ KOPIEREN
```

---

## 🔍 FEHLERBEHEBUNG

### Problem: "ModuleNotFoundError"
```bash
# Virtual Environment aktivieren!
venv\Scripts\activate

# Dependencies neu installieren
pip install -r requirements.txt
```

### Problem: "MetaTrader5 not found"
```bash
# Python 3.11 verwenden!
python --version  # Sollte 3.11.x zeigen

# Falls 3.14+: Python 3.11 installieren
py -3.11 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Problem: "MongoDB connection failed"
```bash
# MongoDB läuft nicht
# Windows: MongoDB als Service starten
net start MongoDB

# Oder MongoDB Atlas nutzen (Cloud)
```

### Problem: "Models not loading"
```bash
# Prüfe ob Modelle existieren
dir models\production\EURUSD

# Falls nicht: Von altem Gerät kopieren
# Oder neu trainieren mit:
START_TRAINING.bat
```

---

## 🎯 QUICK START ZUSAMMENFASSUNG

```bash
# 1. Python 3.11 installieren
# 2. Projekt kopieren/clonen

# 3. Virtual Environment
python -m venv venv
venv\Scripts\activate

# 4. Dependencies
pip install -r requirements.txt

# 5. Backend .env erstellen
cd backend
# .env Datei erstellen (siehe oben)

# 6. Test
cd ..
venv\Scripts\python.exe TEST_PRODUCTION_MODELS.py

# 7. Backend starten
cd backend
python main.py

# 8. Frontend starten (optional, neues Terminal)
cd frontend
npm install
npm run dev
```

---

## 📞 SUPPORT

Bei Problemen prüfe:
1. Python Version: `python --version` (sollte 3.11.x sein)
2. Virtual Environment aktiviert? (siehe `(venv)` im Terminal)
3. Alle Dateien kopiert? (besonders `models/production/`)
4. MongoDB läuft? (oder Connection String korrekt?)
5. Backend `.env` Datei existiert?

**WICHTIG:** Die Production Models im `models/production/` Ordner sind essentiell!
Ohne sie muss das Training neu durchgeführt werden (3-4 Stunden).

---

## 🎉 ERFOLG!

Wenn alles funktioniert solltest du sehen:

**Backend Start:**
```
[OK] Production models available!
[PRODUCTION] INITIALIZING PRODUCTION MODELS
INFO:__main__:Loading EURUSD - Best model: xgboost (60.41%)
...
[SUMMARY] Loaded 7/7 models successfully
[SUCCESS] PRODUCTION BOT READY!
   - 7 production models loaded
   - Using Production Feature Engineering (223 features)
   - Average accuracy: 59.8%
```

**Du bist ready für Live Trading! 🚀**

