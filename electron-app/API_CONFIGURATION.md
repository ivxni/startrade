# 🌐 API Configuration - Electron App

This guide explains how to configure the Electron app to connect to different backend APIs (development vs. production).

---

## 📁 **Configuration Files**

### **`.env`** (Development)

Used when running the app locally:

```bash
npm run electron-dev
```

**Default content:**

```env
# Backend API URL (Development)
REACT_APP_API_URL=http://localhost:8000
```

---

### **`.env.production`** (Production)

Used when building the app for distribution:

```bash
npm run electron-pack
```

**Default content:**

```env
# Backend API URL (Production)
REACT_APP_API_URL=https://api.startrade.app
```

---

## 🔧 **How It Works**

### **1. Environment Variable**

The app reads `REACT_APP_API_URL` from the environment:

```javascript
// src/services/api.js
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

### **2. Automatic Selection**

- **Development mode** (`npm run electron-dev`):
  - Reads `.env`
  - Uses `http://localhost:8000`

- **Production build** (`npm run electron-pack`):
  - Reads `.env.production`
  - Uses `https://api.startrade.app`

---

## 🚀 **Usage**

### **Development (Local Backend)**

1. Ensure your backend is running:

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

2. Start Electron app:

```bash
cd electron-app
npm run electron-dev
```

The app connects to `http://localhost:8000` automatically.

---

### **Production (Deployed Backend)**

1. Ensure `.env.production` has the correct URL:

```env
REACT_APP_API_URL=https://api.startrade.app
```

2. Build the app:

```bash
npm run electron-pack
```

The built app will connect to `https://api.startrade.app`.

---

## 🔄 **Changing the API URL**

### **For Development:**

Edit `.env`:

```env
# Example: Using a different local port
REACT_APP_API_URL=http://localhost:8080

# Example: Using a staging server
REACT_APP_API_URL=https://staging-api.startrade.app
```

Then restart the app:

```bash
npm run electron-dev
```

---

### **For Production:**

Edit `.env.production`:

```env
# Example: Using a different production domain
REACT_APP_API_URL=https://prod-api.startrade.app
```

Then rebuild the app:

```bash
npm run electron-pack
```

---

## 🧪 **Testing Different Environments**

### **Test with Staging API:**

Create a temporary `.env.staging`:

```env
REACT_APP_API_URL=https://staging-api.startrade.app
```

Then run:

```bash
# Copy staging config to .env
cp .env.staging .env

# Start app
npm run electron-dev
```

---

## 🐛 **Troubleshooting**

### **App still connects to localhost after changing .env.production**

**Solution:** Rebuild the app:

```bash
npm run build
npm run electron-pack
```

The build process bakes the environment variables into the bundle.

---

### **"Network Error" or "Connection refused"**

**Possible causes:**

1. **Backend is not running**
   - Start your backend server
   - Check if it's accessible at the URL

2. **Wrong URL in .env**
   - Verify the URL is correct
   - Check for typos (http vs https, trailing slash, etc.)

3. **CORS issues** (if using web version)
   - Ensure backend allows requests from the frontend origin
   - Check `FRONTEND_URL` in backend `.env`

---

### **How to verify which URL the app is using?**

Open the Electron DevTools (Ctrl+Shift+I) and check the Console:

```
[API] Using API Base URL: http://localhost:8000
```

Or check Network tab for API requests.

---

## 🔒 **Security Notes**

### **✅ Safe to commit:**

- `.env` (contains localhost URL, no secrets)
- `.env.production` (contains public API URL, no secrets)

### **❌ Never commit:**

- `.env.local` (may contain secrets)
- `.env.development.local` (may contain secrets)
- API keys, tokens, passwords

**Note:** The backend API URL is **not a secret**. Users need to know it to connect!

---

## 📊 **Environment Variable Reference**

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `REACT_APP_API_URL` | Backend API base URL | `http://localhost:8000` | Yes |

**Naming convention:**

- React environment variables **must** start with `REACT_APP_`
- This prevents accidentally exposing backend-only secrets to the frontend

---

## 🎯 **Deployment Workflow**

### **1. Update Production URL**

Edit `.env.production`:

```env
REACT_APP_API_URL=https://api.startrade.app
```

### **2. Build the app**

```bash
npm run electron-pack
```

### **3. Test the installer**

```bash
cd dist
.\StarTrade Setup.exe
```

### **4. Verify connection**

- Open app
- Check DevTools Console for API URL
- Try logging in (should connect to production backend)

### **5. Distribute**

Upload `dist/StarTrade Setup.exe` to your distribution platform.

---

## 💡 **Advanced: Multiple Environments**

Create custom env files for different environments:

```bash
.env                    # Development (localhost)
.env.staging            # Staging server
.env.production         # Production server
.env.local              # Personal overrides (gitignored)
```

Use environment-specific builds:

```bash
# Staging build
cp .env.staging .env.production
npm run electron-pack

# Production build
cp .env.production.backup .env.production
npm run electron-pack
```

---

## 📝 **Summary**

✅ **Development:** Edit `.env` → Run `npm run electron-dev`  
✅ **Production:** Edit `.env.production` → Run `npm run electron-pack`  
✅ **Test:** Check DevTools Console for API URL  
✅ **Deploy:** Distribute the built installer  

---

## 🆘 **Need Help?**

If you're having issues with API connections:

1. Check the DevTools Console for the active API URL
2. Verify backend is running and accessible
3. Check CORS settings on backend
4. Ensure `.env.production` has the correct URL

---

© 2025 StarTrade AI - API Configuration Guide

