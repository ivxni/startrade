# StarTrade - Build Anleitung

## 📦 Windows EXE erstellen

### Voraussetzungen
- Node.js installiert
- Alle Dependencies installiert: `npm install`

### Build-Prozess

#### 1. **Entwicklung testen:**
```bash
npm run electron-dev
```
Startet React Dev Server + Electron für Testing

#### 2. **Production Build erstellen:**
```bash
npm run electron-pack
```

Dies führt folgende Schritte aus:
1. Erstellt optimierten React Build (`npm run build`)
2. Packt Electron App mit `electron-builder`
3. Erstellt Windows Installer (NSIS)

### 📁 Output Location

Nach dem Build findest du die fertige App hier:
```
electron-app/dist/
├── StarTrade Setup 1.0.0.exe    ← Installer für Windows
├── win-unpacked/                ← Entpackte App (portable)
│   └── StarTrade.exe            ← Direkt ausführbar
```

### 🎯 Installation

**Option 1: Installer verwenden**
- Doppelklick auf `StarTrade Setup 1.0.0.exe`
- Installiert die App im Programme-Ordner
- Erstellt Desktop-Verknüpfung
- Fügt zur Startmenü hinzu

**Option 2: Portable Version**
- Nutze `win-unpacked/StarTrade.exe`
- Keine Installation nötig
- Kann auf USB-Stick genutzt werden

### 🖼️ App Icon

Das App-Icon wird automatisch aus `public/icon.ico` verwendet.
- Bereits konfiguriert in `package.json`
- Zeigt dein Custom Logo in:
  - Windows Taskbar
  - Desktop-Verknüpfung
  - Window Title Bar
  - Installer

### ⚙️ Build-Konfiguration

Die Build-Settings in `package.json`:
```json
"build": {
  "appId": "com.weblabs.startrade",
  "productName": "StarTrade",
  "copyright": "Copyright © 2025 WebLabs",
  "win": {
    "target": ["nsis"],
    "icon": "public/icon.ico"
  }
}
```

### 🚀 Weitere Build-Optionen

**Nur Build ohne Packaging:**
```bash
npm run build
```

**Andere Plattformen:**
```bash
# macOS (benötigt macOS)
electron-builder build --mac

# Linux
electron-builder build --linux
```

### 📝 Hinweise

1. **Erste Build dauert länger** (Dependencies werden gecached)
2. **Antivirus könnte Build blockieren** (temporär deaktivieren)
3. **Icon muss .ico Format sein** (bereits vorhanden)
4. **Installer ist nicht signiert** (Windows zeigt SmartScreen Warnung)

### 🔒 Code Signing (Optional)

Für Production-Release ohne Windows Warnung:
```json
"win": {
  "certificateFile": "path/to/cert.pfx",
  "certificatePassword": "password"
}
```

### ✅ Checkliste vor Release

- [ ] `npm run electron-dev` → App funktioniert
- [ ] Backend läuft (`python backend/main.py`)
- [ ] MT5 Credentials konfiguriert
- [ ] License System getestet
- [ ] `npm run electron-pack` → Build erfolgreich
- [ ] Installer getestet auf frischem Windows PC

---

## 🎉 Fertig!

Deine `StarTrade Setup 1.0.0.exe` ist bereit zum Verteilen! 🚀

