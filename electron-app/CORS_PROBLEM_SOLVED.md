# 🔴 CORS Problem - GELÖST!

## 🎯 **Problem:**

```
Access to XMLHttpRequest at 'https://api.startrade.app/api/auth/login' 
from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Ursache:** Das Production Backend erlaubt nur Requests von `https://startrade.app`, aber deine Electron App läuft auf `http://localhost:3000` (Development).

---

## ✅ **LÖSUNG 1: Lokalen Backend verwenden (EMPFOHLEN)**

**Das ist der normale Development Workflow:**

### **Schritt 1: `.env` auf lokalen Backend ändern**

```powershell
cd C:\Users\angel\Desktop\startrade\electron-app
notepad .env
```

**Ändere zu:**

```env
# Backend API URL (Development)
REACT_APP_API_URL=http://localhost:8000
```

---

### **Schritt 2: Lokalen Backend starten**

```powershell
# Neues Terminal
cd C:\Users\angel\Desktop\startrade\backend
..\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend läuft jetzt auf `http://localhost:8000` ✅

---

### **Schritt 3: Electron App starten**

```powershell
# Neues Terminal
cd C:\Users\angel\Desktop\startrade\electron-app
npm run electron-dev
```

**Jetzt funktioniert es!** ✅

---

## ✅ **LÖSUNG 2: Production Backend mit CORS anpassen**

**Wenn du WIRKLICH gegen Production Backend entwickeln willst:**

### **Auf dem vServer:**

```bash
ssh root@DEINE_SERVER_IP
cd /opt/startrade/backend
nano .env
```

**Füge `http://localhost:3000` zu `CORS_ORIGINS` hinzu:**

```env
# CORS Origins (comma-separated)
CORS_ORIGINS=https://startrade.app,https://www.startrade.app,http://localhost:3000,http://localhost:3001
```

**Backend neu starten:**

```bash
sudo systemctl restart startrade-backend
```

**Jetzt sollte es funktionieren!** ✅

---

## 🎯 **Empfohlener Workflow:**

### **Während Development (auf deinem PC):**

```
1. Lokalen Backend starten (Port 8000)
2. Electron App (.env): REACT_APP_API_URL=http://localhost:8000
3. Entwickeln & Testen
```

**Vorteile:**
- ✅ Schnelle Entwicklung
- ✅ Keine CORS Probleme
- ✅ Kann Backend Code ändern und sofort testen
- ✅ Kein Internet nötig

---

### **Für Production Build:**

```
1. .env.production: REACT_APP_API_URL=https://api.startrade.app
2. npm run electron-pack
3. Installer verteilen
```

**User's App verbindet dann automatisch zu Production API!** ✅

---

## 🔍 **Wie du es jetzt einrichten solltest:**

### **1. Lokalen Backend starten:**

```powershell
# Terminal 1: Backend
cd C:\Users\angel\Desktop\startrade\backend
..\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Check ob Backend läuft:**
```powershell
# Neues Terminal
curl http://localhost:8000/docs
```

Sollte die FastAPI Docs zeigen!

---

### **2. Electron App .env anpassen:**

```powershell
cd C:\Users\angel\Desktop\startrade\electron-app

# Erstelle/bearbeite .env
@"
# StarTrade Electron App - Development Environment

# Backend API URL (Development) - Use LOCAL backend!
REACT_APP_API_URL=http://localhost:8000

# Note: This file is for local development only
# For production builds, use .env.production
"@ | Out-File -FilePath .env -Encoding utf8
```

---

### **3. Electron App starten:**

```powershell
# Terminal 2: Electron App
cd C:\Users\angel\Desktop\startrade\electron-app
npm run electron-dev
```

---

### **4. Verifizieren:**

1. App startet
2. DevTools öffnen (`Ctrl+Shift+I`)
3. Console zeigt:
   ```
   [AUTH] Using API Base URL: http://localhost:8000
   [API] Using API Base URL: http://localhost:8000
   ```
4. Login funktioniert! ✅

---

## 📋 **Zusammenfassung:**

| Modus | Backend | Electron .env | CORS Problem? |
|-------|---------|---------------|---------------|
| **Development** | Local (8000) | `http://localhost:8000` | ❌ Nein |
| **Production Build** | Production | `https://api.startrade.app` | ❌ Nein* |

*User's gebaute App verbindet direkt zu Production API (kein localhost involved)

---

## 🎯 **Quick Fix JETZT:**

```powershell
# 1. Backend starten
cd C:\Users\angel\Desktop\startrade\backend
..\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# 2. In NEUEM Terminal: .env ändern
cd C:\Users\angel\Desktop\startrade\electron-app
@"
REACT_APP_API_URL=http://localhost:8000
"@ | Out-File -FilePath .env -Encoding utf8

# 3. App neu starten (falls läuft, Ctrl+C drücken)
npm run electron-dev
```

**Fertig!** 🎉

---

## ⚠️ **WICHTIG:**

- **`.env`** = Development (localhost)
- **`.env.production`** = Production (api.startrade.app)

**Die gebaute App (nach `npm run electron-pack`) verwendet automatisch `.env.production` und verbindet zu deinem Production Backend!**

---

## 🐛 **Falls immer noch Probleme:**

### **Backend läuft nicht?**

```powershell
cd backend
..\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### **Port 8000 schon belegt?**

```powershell
# Finde was auf Port 8000 läuft
netstat -ano | findstr :8000

# Töte den Prozess (PID aus obigem Command)
taskkill /PID <PID> /F
```

### **MongoDB läuft nicht?**

```powershell
# MongoDB starten
net start MongoDB

# Oder als Service
mongod --dbpath C:\data\db
```

---

**Problem gelöst! Jetzt kannst du entwickeln! 🚀**

---

© 2025 StarTrade AI - CORS Problem Solved

