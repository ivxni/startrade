# App Icon Setup

## 📱 So fügst du dein Logo als App Icon hinzu:

### 1. Icon Dateien erstellen

Du brauchst dein Logo in 3 Formaten:

#### Windows (.ico)
- Benötigt: `icon.ico` (256x256px empfohlen)
- Online Converter: https://convertio.co/png-ico/
- Speichere als: `electron-app/public/icon.ico`

#### macOS (.icns)
- Benötigt: `icon.icns` 
- Online Converter: https://cloudconvert.com/png-to-icns
- Speichere als: `electron-app/public/icon.icns`

#### Linux (.png)
- Benötigt: `icon.png` (512x512px empfohlen)
- Einfach dein bestehendes Logo kopieren
- Speichere als: `electron-app/public/icon.png`

---

### 2. Schnell-Setup (nur Windows)

Wenn du nur für Windows entwickelst:

1. Kopiere `src/assets/img/logo.png` zu `public/icon.png`
2. Konvertiere es zu `.ico` mit: https://convertio.co/png-ico/
3. Speichere als `public/icon.ico`
4. Fertig! ✅

---

### 3. Testen

**Im Development:**
```bash
npm run electron-dev
```
- Das Taskbar Icon sollte jetzt dein Logo zeigen

**Build erstellen:**
```bash
npm run electron-pack
```
- Die `.exe` Datei wird dein Icon haben
- Installation wird dein Icon nutzen

---

### 4. Icon Größen Empfehlung

| Platform | Format | Größe |
|----------|--------|-------|
| Windows  | .ico   | 256x256px |
| macOS    | .icns  | 512x512px |
| Linux    | .png   | 512x512px |

---

## ✅ Fertig!

Sobald die Icon-Dateien in `public/` liegen, wird Electron sie automatisch nutzen.

Kein Neustart nötig - einfach das Electron Fenster schließen und neu öffnen!

