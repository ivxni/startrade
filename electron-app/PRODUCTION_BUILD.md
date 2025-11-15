# 🏭 Production Build Guide - Electron App

Complete guide to building and distributing the StarTrade Electron app for production.

---

## 📋 **Prerequisites**

Before building for production, ensure:

- ✅ Backend is deployed and accessible (e.g., `https://api.startrade.app`)
- ✅ Python bot is tested and working
- ✅ All features are tested in development mode
- ✅ `.env.production` has the correct API URL

---

## 🚀 **Step-by-Step Build Process**

### **Step 1: Configure Production API URL**

Edit `electron-app/.env.production`:

```env
# Backend API URL (Production)
REACT_APP_API_URL=https://api.startrade.app
```

**Important:** Use `https://` for production!

---

### **Step 2: Clean Previous Builds**

```powershell
cd electron-app

# Remove old build artifacts
rm -rf build
rm -rf dist

# Optional: Clean node_modules (if having issues)
# rm -rf node_modules
# npm install
```

---

### **Step 3: Build React App**

```powershell
npm run build
```

This creates an optimized production build in the `build/` folder.

**Expected output:**

```
Creating an optimized production build...
Compiled successfully.

File sizes after gzip:

  200 KB  build/static/js/main.abc123.js
  50 KB   build/static/css/main.xyz789.css

The build folder is ready to be deployed.
```

**Time:** ~1-2 minutes

---

### **Step 4: Verify Build Configuration**

Check that the build uses the correct API URL:

```powershell
# Search for API URL in build files
Select-String -Path "build\static\js\*.js" -Pattern "api.startrade.app"
```

You should see the production URL in the output.

---

### **Step 5: Build Electron Installer**

```powershell
npm run electron-pack
```

This creates:
- `dist/StarTrade Setup.exe` - NSIS installer
- `dist/win-unpacked/` - Portable version (no installer)

**Expected output:**

```
• electron-builder  version=24.6.4
• loaded configuration  file=package.json
• building        target=nsis arch=x64
• packaging       platform=win32 arch=x64 electron=27.0.0
• building block map  blockMapFile=dist\StarTrade-Setup-1.0.0.exe.blockmap
• building        target=win-unpacked
```

**Time:** ~5-10 minutes (first build), ~2-3 minutes (subsequent builds)

---

### **Step 6: Test the Installer**

```powershell
# Run the installer
.\dist\StarTrade Setup.exe
```

**Test checklist:**

- ✅ App installs without errors
- ✅ App launches successfully
- ✅ Login works (connects to production API)
- ✅ Dashboard loads data
- ✅ Bot controls are functional
- ✅ Python bot can be started (after setup)

---

### **Step 7: Test Python Bot Setup**

In the installed app:

1. Navigate to installation directory (e.g., `C:\Users\YourName\AppData\Local\Programs\StarTrade\`)
2. Run setup script:

```powershell
cd resources\python-bot
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Or use the setup script if included:

```powershell
.\setup-bot.bat
```

---

## 📦 **Distribution**

### **Files to Distribute**

#### **Option 1: Installer (Recommended)**

Distribute: `dist/StarTrade Setup.exe`

**Pros:**
- Professional installer experience
- Creates desktop shortcut
- Adds to Windows Programs list
- Auto-updates (if configured)

**Size:** ~200-300 MB

---

#### **Option 2: Portable Version**

Zip the `dist/win-unpacked/` folder and distribute.

**Pros:**
- No installation required
- Can run from USB drive
- Easier for testing

**Cons:**
- No auto-updates
- Users must manually create shortcuts

---

### **Upload Options**

1. **Your Own Server/CDN**
   ```
   https://downloads.startrade.app/StarTrade-Setup-1.0.0.exe
   ```

2. **GitHub Releases**
   - Tag a release (e.g., `v1.0.0`)
   - Upload installer as asset
   - Users download from GitHub

3. **Cloud Storage**
   - Google Drive (public link)
   - Dropbox
   - OneDrive

---

## 🔐 **Code Signing (Optional but Recommended)**

Without code signing, Windows SmartScreen will show a warning.

### **Get a Code Signing Certificate**

1. Purchase from DigiCert, Sectigo, or similar (~$100-300/year)
2. Or use a free EV certificate (more expensive but better reputation)

### **Configure in `package.json`**

```json
{
  "build": {
    "win": {
      "certificateFile": "path/to/certificate.pfx",
      "certificatePassword": "YOUR_PASSWORD"
    }
  }
}
```

**Note:** Keep your certificate secure! Don't commit it to Git.

---

## 🔄 **Auto-Updates (Optional)**

Use `electron-updater` for automatic updates:

### **1. Install dependency**

```bash
npm install electron-updater
```

### **2. Configure in `package.json`**

```json
{
  "build": {
    "publish": [
      {
        "provider": "github",
        "owner": "your-username",
        "repo": "startrade"
      }
    ]
  }
}
```

### **3. Add update code in `electron.js`**

```javascript
const { autoUpdater } = require('electron-updater');

app.whenReady().then(() => {
  // Check for updates on startup
  autoUpdater.checkForUpdatesAndNotify();
});
```

---

## 📊 **Build Optimization**

### **Reduce Bundle Size**

1. **Remove unused dependencies:**

```bash
npm prune --production
```

2. **Optimize images:**
   - Use WebP format
   - Compress with TinyPNG

3. **Code splitting:**
   - React lazy loading
   - Dynamic imports

---

### **Faster Builds**

1. **Use incremental builds:**
   - Don't delete `build/` between builds

2. **Cache node_modules:**
   - Don't reinstall unless dependencies changed

3. **Skip source maps in production:**

Edit `package.json`:

```json
{
  "scripts": {
    "build": "GENERATE_SOURCEMAP=false react-scripts build"
  }
}
```

---

## 🐛 **Troubleshooting**

### **Build fails with "Out of memory"**

**Solution:** Increase Node memory:

```bash
$env:NODE_OPTIONS="--max-old-space-size=4096"
npm run build
```

---

### **Installer shows "Windows protected your PC"**

**Cause:** App is not code-signed.

**Solutions:**

1. **Code sign the app** (recommended)
2. **Tell users:** Click "More info" → "Run anyway"
3. **Build reputation:** More downloads = fewer warnings over time

---

### **App crashes on startup**

**Debug:**

1. Open installed app's console: `Ctrl+Shift+I`
2. Check for errors
3. Verify API URL is correct
4. Check if backend is accessible

---

### **Bot won't start after installation**

**Cause:** Python venv not set up.

**Solution:** Include `setup-bot.bat` in installer and prompt user to run it.

---

## 📝 **Version Management**

### **Update Version Number**

Edit `package.json`:

```json
{
  "version": "1.0.1"
}
```

This updates:
- Installer filename
- App version displayed in About
- Windows Program version

---

### **Versioning Scheme**

Use Semantic Versioning (SemVer):

```
MAJOR.MINOR.PATCH

1.0.0 - Initial release
1.0.1 - Bug fixes
1.1.0 - New features
2.0.0 - Breaking changes
```

---

## ✅ **Production Checklist**

Before releasing:

- [ ] API URL points to production backend
- [ ] All features tested in production build
- [ ] Python bot setup works
- [ ] Installer tested on clean Windows machine
- [ ] Version number updated
- [ ] Release notes prepared
- [ ] Code signed (if possible)
- [ ] Auto-update configured (if desired)
- [ ] Distribution method prepared

---

## 🎯 **Release Process**

### **1. Prepare Release**

```bash
# Update version
npm version patch  # or minor, or major

# Commit changes
git add .
git commit -m "Release v1.0.1"
git tag v1.0.1
git push origin main --tags
```

---

### **2. Build**

```bash
npm run electron-pack
```

---

### **3. Test**

- Install on clean machine
- Test all features
- Verify API connection

---

### **4. Distribute**

- Upload installer
- Create release notes
- Announce to users

---

## 📚 **Resources**

- **Electron Builder Docs**: https://www.electron.build/
- **Code Signing Guide**: https://www.electron.build/code-signing
- **Auto-Update Guide**: https://www.electron.build/auto-update

---

© 2025 StarTrade AI - Production Build Guide

