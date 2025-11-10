# 🚀 BACKEND START ANLEITUNG

## ✅ WAS DU BEREITS HAST:

- [x] Python 3.11
- [x] Virtual Environment
- [x] Backend Dependencies installiert
- [x] `.env` Datei erstellt
- [x] Production Models trainiert

## ❌ WAS NOCH FEHLT:

- [ ] **MongoDB** (Database)

---

## 🗄️ MONGODB SETUP

### **OPTION A: MongoDB Atlas (Cloud) - 3 MINUTEN ⭐ EMPFOHLEN**

**Warum?** Kostenlos, kein Setup, sofort ready

**Schritte:**

1. **Registrierung:**
   - https://www.mongodb.com/cloud/atlas/register
   - Email bestätigen

2. **Cluster erstellen:**
   - "Build a Database"
   - Wähle: **M0 FREE**
   - Provider: AWS
   - Region: Frankfurt (eu-central-1)
   - Cluster Name: `startrade`
   - CREATE

3. **Database User:**
   - Security → Database Access → ADD NEW DATABASE USER
   - Username: `startrade_user`
   - Password: `<generiere starkes Password>`
   - Database User Privileges: Read and write to any database
   - ADD USER

4. **Network Access:**
   - Security → Network Access → ADD IP ADDRESS
   - Wähle: "ALLOW ACCESS FROM ANYWHERE"
   - IP: `0.0.0.0/0`
   - CONFIRM

5. **Connection String holen:**
   - Database → Connect → Drivers
   - Driver: Python, Version: 3.12 or later
   - Kopiere String (sieht aus wie):
     ```
     mongodb+srv://startrade_user:<password>@startrade.xxxxx.mongodb.net/?retryWrites=true&w=majority
     ```
   - **WICHTIG:** Ersetze `<password>` mit deinem echten Password!

6. **`.env` Datei updaten:**
   ```bash
   # backend\.env
   # Ersetze diese Zeile:
   MONGODB_URL=mongodb+srv://startrade_user:DEIN_PASSWORD@startrade.xxxxx.mongodb.net/startrade?retryWrites=true&w=majority
   ```

---

### **OPTION B: Lokale MongoDB - 10 MINUTEN**

**Warum?** Für Production, volle Kontrolle

**Schritte:**

1. **Download:**
   - https://www.mongodb.com/try/download/community
   - Windows → MSI Installer

2. **Installation:**
   - Complete Setup
   - Install MongoDB as a Service: ✅ JA
   - Service Name: MongoDB
   - Data Directory: C:\Program Files\MongoDB\Server\7.0\data
   - Log Directory: C:\Program Files\MongoDB\Server\7.0\log

3. **MongoDB starten:**
   ```bash
   # Sollte automatisch als Service laufen
   net start MongoDB
   
   # Falls nicht:
   "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath "C:\Program Files\MongoDB\Server\7.0\data"
   ```

4. **Testen:**
   ```bash
   # MongoDB Shell starten
   "C:\Program Files\MongoDB\Server\7.0\bin\mongosh.exe"
   
   # Sollte verbinden
   ```

5. **`.env` ist bereits richtig:**
   ```
   MONGODB_URL=mongodb://localhost:27017
   ```

---

## 🚀 BACKEND STARTEN

Nachdem MongoDB läuft:

```bash
cd C:\Users\angel\Desktop\startrade\backend

# Backend starten
..\venv\Scripts\python.exe main.py
```

**Erwartete Ausgabe:**
```
============================================
   StarTrade API - WebLabs
   AI-Powered Trading Bot Backend
============================================

Server: http://0.0.0.0:8000
Docs: http://0.0.0.0:8000/docs
...

🚀 Starting StarTrade Backend API...
[OK] Advanced Hybrid Scalping Strategy loaded!
[OK] Production models available!
INFO:     Started server process [12345]
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## ✅ TESTEN

### Test 1: Health Check
```bash
curl http://localhost:8000/health
```

**Erwartung:**
```json
{"status":"healthy"}
```

### Test 2: API Docs
Öffne Browser:
```
http://localhost:8000/docs
```

Sollte Swagger UI zeigen!

### Test 3: Production Models
Im Backend Output sollte stehen:
```
[PRODUCTION] INITIALIZING PRODUCTION MODELS
...
[SUMMARY] Loaded 7/7 models successfully
```

---

## 🐛 FEHLERSUCHE

### Fehler: "Connection refused" beim Start
**Problem:** MongoDB läuft nicht
**Lösung:**
```bash
# Check MongoDB Service
net start MongoDB

# Oder MongoDB Atlas URL prüfen
```

### Fehler: "Authentication failed"
**Problem:** Falsches Password in MongoDB URL
**Lösung:**
- Prüfe Password in `.env`
- MongoDB Atlas: User neu erstellen

### Fehler: "Production models not available"
**Problem:** Model Dateien fehlen
**Lösung:**
```bash
# Test Model Loader
venv\Scripts\python.exe production_model_loader.py

# Falls Fehler: Modelle neu trainieren
START_TRAINING.bat
```

---

## 🎉 SUCCESS!

Wenn Backend läuft siehst du:

1. **Terminal:**
   ```
   INFO: Uvicorn running on http://0.0.0.0:8000
   ```

2. **Browser (http://localhost:8000/docs):**
   - Swagger UI mit allen Endpoints

3. **Health Check funktioniert:**
   ```json
   {"status":"healthy"}
   ```

**Du bist ready! 🚀**

---

## 📝 ZUSAMMENFASSUNG

### Was du gemacht hast:
1. ✅ Python 3.11 installiert
2. ✅ Virtual Environment erstellt
3. ✅ Dependencies installiert (Haupt + Backend)
4. ✅ Production Models trainiert
5. ✅ Backend `.env` konfiguriert
6. ✅ MongoDB eingerichtet (Atlas oder lokal)
7. ✅ Backend gestartet

### Nächste Schritte:
- [ ] Frontend starten (optional)
- [ ] User registrieren
- [ ] MT5 Credentials eingeben
- [ ] Bot starten
- [ ] Trading! 💰

**Happy Trading! 🎊**

