# 🚀 StarTrade - Build & Release Guide

## ⚠️ WICHTIG: Windows-Only!
**StarTrade funktioniert NUR auf Windows** weil MetaTrader 5 nur auf Windows läuft!
- ✅ Windows 10/11: FUNKTIONIERT
- ❌ macOS: NICHT UNTERSTÜTZT (MT5 nicht verfügbar)
- ❌ Linux: NICHT UNTERSTÜTZT (MT5 nicht verfügbar)

**Mac User:** Können Windows VPS mieten und remote zugreifen.

---

## 📦 BUILD PROZESS

### **1. Vorbereitung**

```bash
# 1. Navigate to electron-app
cd electron-app

# 2. Install dependencies (if not done)
npm install

# 3. Build React App
npm run build
```

### **2. Python Dependencies vorbereiten**

**WICHTIG:** Das `venv` Verzeichnis darf NICHT ins Build!

```bash
# Checke dass venv im .gitignore ist
echo python-bot/venv/ >> .gitignore

# Dependencies Liste checken
cat python-bot/requirements.txt
```

**User müssen diese Dependencies selbst installieren nach dem Download!**

### **3. Electron App builden**

```bash
# Build Windows Installer (.exe)
npm run electron-pack
```

**Output:**
```
electron-app/dist/
  ├── StarTrade Setup 1.0.0.exe  ← INSTALLER
  ├── win-unpacked/               ← PORTABLE VERSION
  └── builder-debug.yml
```

---

## 📤 DEPLOYMENT AUF VSERVER

### **Option 1: Direct Download (EINFACH)** ⭐

**Auf deinem vServer:**

```bash
# 1. Upload to vServer
scp "StarTrade Setup 1.0.0.exe" root@your-server:/var/www/startrade/downloads/

# 2. Set permissions
chmod 644 /var/www/startrade/downloads/StarTrade-Setup-1.0.0.exe

# 3. Create download link
# Frontend download button zeigt auf:
https://yourdomain.com/downloads/StarTrade-Setup-1.0.0.exe
```

**Im Web Dashboard:**
```javascript
// Download Link im Dashboard
const downloadUrl = "https://yourdomain.com/downloads/StarTrade-Setup-1.0.0.exe";
```

---

### **Option 2: Backend Download Route (PROFESSIONELL)** ⭐⭐

**Backend Route für versioned downloads:**

```python
# backend/routers/download.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import os

router = APIRouter(prefix="/api/downloads", tags=["downloads"])

DOWNLOAD_DIR = "/var/www/startrade/downloads"

@router.get("/latest")
async def download_latest():
    """Download latest version"""
    file_path = os.path.join(DOWNLOAD_DIR, "StarTrade-Setup-1.0.0.exe")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        filename="StarTrade-Setup.exe",
        media_type="application/octet-stream"
    )

@router.get("/version/{version}")
async def download_version(version: str):
    """Download specific version"""
    file_path = os.path.join(DOWNLOAD_DIR, f"StarTrade-Setup-{version}.exe")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Version not found")
    
    return FileResponse(
        path=file_path,
        filename=f"StarTrade-Setup-{version}.exe",
        media_type="application/octet-stream"
    )
```

**Frontend:**
```javascript
const handleDownload = async () => {
  window.location.href = `${API_URL}/api/downloads/latest`;
};
```

---

### **Option 3: CDN (FÜR VIELE DOWNLOADS)**

```bash
# Upload to DigitalOcean Spaces / AWS S3
aws s3 cp "StarTrade Setup 1.0.0.exe" s3://startrade-releases/
aws s3 cp --acl public-read

# CDN Link
https://startrade-releases.fra1.digitaloceanspaces.com/StarTrade-Setup-1.0.0.exe
```

---

## 📋 USER INSTALLATION PROZESS

**Nach Download müssen User:**

### **1. Python 3.11 installieren**
- Download: https://www.python.org/downloads/
- ✅ "Add Python to PATH" checken!

### **2. MetaTrader 5 installieren**
- Download: https://www.metatrader5.com/
- Broker Account erstellen (Demo reicht zum Testen!)

### **3. Python Dependencies installieren**

```bash
# In StarTrade App Ordner:
cd "C:\Program Files\StarTrade\resources\app\python-bot"

# Virtual Environment erstellen
python -m venv venv

# Aktivieren
venv\Scripts\activate

# Dependencies installieren
pip install -r requirements.txt
```

### **4. StarTrade App starten**
- Doppelklick auf StarTrade.exe
- License Key eingeben
- MT5 Credentials einstellen
- Bot starten! 🚀

---

## 🎯 EMPFEHLUNG FÜR DEPLOYMENT:

### **BESTE METHODE: Backend Download Route** ⭐

**Warum:**
- ✅ Version Control (track downloads)
- ✅ Analytics (wer downloaded wann)
- ✅ Update System (später: auto-update notification)
- ✅ Professionell

**Setup:**
```bash
# 1. Ordner auf vServer erstellen
ssh root@your-server
mkdir -p /var/www/startrade/downloads
chmod 755 /var/www/startrade/downloads

# 2. Build hochladen
scp "electron-app/dist/StarTrade Setup 1.0.0.exe" root@your-server:/var/www/startrade/downloads/

# 3. Backend Route hinzufügen (siehe oben)
```

---

## ⚠️ WICHTIG: USER SETUP DOCUMENTATION

**Du brauchst eine Setup-Anleitung für User!** 

Willst du dass ich eine **Installation Guide** für deine User erstelle?
- PDF oder Web-Seite
- Mit Screenshots
- Step-by-step: Python, MT5, App Setup, License

**Soll ich das machen?** 😊
