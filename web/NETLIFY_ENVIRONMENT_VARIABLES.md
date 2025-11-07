# Netlify Environment Variables - StarTrade

## 📋 Required Environment Variables

Copy these environment variables to your Netlify dashboard:
**Site settings** > **Environment variables** > **Add a variable**

---

## 🔧 SMTP Configuration (Email/Contact Form)

### `SMTP_HOST`
```
smtp.gmail.com
```
- **Description:** SMTP server hostname
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes

---

### `SMTP_PORT`
```
587
```
- **Description:** SMTP server port (587 for TLS)
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes

---

### `SMTP_SECURE`
```
false
```
- **Description:** Use SSL/TLS (false for port 587, true for port 465)
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes

---

### `SMTP_USER`
```
your-email@gmail.com
```
- **Description:** SMTP authentication username (your Gmail address)
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes
- **⚠️ IMPORTANT:** Replace with your actual Gmail address

---

### `SMTP_PASS`
```
your-gmail-app-password
```
- **Description:** SMTP authentication password (Gmail App Password)
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes
- **⚠️ IMPORTANT:** Use Gmail App Password, NOT your regular password!
- **How to get:** https://myaccount.google.com/apppasswords

---

## 🌐 Site Configuration

### `SITE_NAME`
```
StarTrade
```
- **Description:** Site name used in emails
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes

---

### `SITE_URL`
```
https://startrade.ai
```
- **Description:** Production site URL
- **Scope:** Production
- **Different values per deploy context:**
  - **Production:** `https://startrade.ai`
  - **Deploy Previews:** `https://deploy-preview-[id]--startrade.netlify.app`
  - **Branch deploys:** `https://[branch]--startrade.netlify.app`

---

### `CONTACT_EMAIL`
```
support@startrade.ai
```
- **Description:** Email address where contact form submissions are sent
- **Scope:** All scopes
- **Same value in all deploy contexts:** ✅ Yes
- **⚠️ IMPORTANT:** Replace with your actual support email

---

## 📝 Quick Setup Guide

### 1. Go to Netlify Dashboard
```
https://app.netlify.com
→ Your Site
→ Site settings
→ Environment variables
→ Add a variable
```

### 2. Add Each Variable
For each variable above:
1. Click **"Add a variable"** or **"Add single variable"**
2. Enter **Key** (e.g., `SMTP_HOST`)
3. Enter **Value** (e.g., `smtp.gmail.com`)
4. Select **Scopes:**
   - ✅ Production
   - ✅ Deploy Previews
   - ✅ Branch deploys
   - ✅ Local development (Netlify CLI)
5. Select **"Same value in all deploy contexts"** (for most variables)
6. Click **"Create variable"**

### 3. Gmail App Password Setup

#### Step 1: Enable 2-Factor Authentication
1. Go to https://myaccount.google.com/security
2. Enable 2-Step Verification

#### Step 2: Create App Password
1. Go to https://myaccount.google.com/apppasswords
2. Select app: **Mail**
3. Select device: **Other (Custom name)**
4. Enter name: **StarTrade Netlify**
5. Click **Generate**
6. Copy the 16-character password
7. Use this as `SMTP_PASS` value

---

## ✅ Verification Checklist

After adding all variables, verify:

- [ ] `SMTP_HOST` = `smtp.gmail.com`
- [ ] `SMTP_PORT` = `587`
- [ ] `SMTP_SECURE` = `false`
- [ ] `SMTP_USER` = Your Gmail address
- [ ] `SMTP_PASS` = Your Gmail App Password (16 characters)
- [ ] `SITE_NAME` = `StarTrade`
- [ ] `SITE_URL` = Your production URL
- [ ] `CONTACT_EMAIL` = Your support email
- [ ] All variables have correct scopes selected
- [ ] Redeploy site after adding variables

---

## 🧪 Testing Contact Form

### Local Testing (Netlify CLI)
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Create .env file in web/netlify/functions/
cd web/netlify/functions
echo "SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_SECURE=false
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
SITE_NAME=StarTrade
SITE_URL=http://localhost:8888
CONTACT_EMAIL=support@startrade.ai" > .env

# Run Netlify Dev
cd ../..
netlify dev
```

### Production Testing
1. Deploy to Netlify
2. Navigate to contact form
3. Submit a test message
4. Check:
   - [ ] Email received at `CONTACT_EMAIL`
   - [ ] Confirmation email received by submitter
   - [ ] No errors in Netlify Functions logs

---

## 🔒 Security Notes

### ⚠️ NEVER commit these to Git:
- `.env` files
- Environment variable values
- Gmail passwords
- App passwords

### ✅ Always use:
- Gmail App Passwords (not regular password)
- Environment variables (never hardcode)
- Netlify's secure variable storage

---

## 📊 Variable Summary Table

| Variable | Value Example | Required | Scope |
|----------|--------------|----------|-------|
| `SMTP_HOST` | `smtp.gmail.com` | ✅ Yes | All |
| `SMTP_PORT` | `587` | ✅ Yes | All |
| `SMTP_SECURE` | `false` | ✅ Yes | All |
| `SMTP_USER` | `your@gmail.com` | ✅ Yes | All |
| `SMTP_PASS` | `abcd efgh ijkl mnop` | ✅ Yes | All |
| `SITE_NAME` | `StarTrade` | ✅ Yes | All |
| `SITE_URL` | `https://startrade.ai` | ✅ Yes | Production |
| `CONTACT_EMAIL` | `support@startrade.ai` | ✅ Yes | All |

---

## 🚀 Deployment Steps

### After Adding Variables:

1. **Trigger Redeploy:**
   ```
   Netlify Dashboard
   → Deploys
   → Trigger deploy
   → Deploy site
   ```

2. **Check Functions Log:**
   ```
   Netlify Dashboard
   → Functions
   → contact
   → View logs
   ```

3. **Test Contact Form:**
   - Visit your site
   - Go to contact section
   - Submit test message
   - Verify emails received

---

## 🐛 Troubleshooting

### Contact Form Not Working?

1. **Check Environment Variables:**
   - All 8 variables added?
   - No typos in variable names?
   - Correct values?

2. **Check Function Logs:**
   ```
   Netlify Dashboard → Functions → contact → Logs
   ```

3. **Common Issues:**
   - **"Invalid login":** Wrong `SMTP_USER` or `SMTP_PASS`
   - **"No transport configured":** Missing SMTP variables
   - **"Connection timeout":** Wrong `SMTP_HOST` or `SMTP_PORT`
   - **No email received:** Wrong `CONTACT_EMAIL`

4. **Gmail App Password:**
   - Must have 2FA enabled
   - Use app password (16 chars), not regular password
   - No spaces in the password

---

## 📞 Support

If you encounter issues:
1. Check Netlify Functions logs
2. Verify all environment variables
3. Test with Netlify CLI locally first
4. Check Gmail security settings

---

## 🎉 You're Done!

Once all variables are added and the site is redeployed, your contact form will work automatically!

**Test it:**
1. Visit your site
2. Scroll to contact section
3. Fill out the form
4. Submit
5. Check for confirmation email
6. Check support inbox for notification

---

**Last Updated:** $(date)
**Version:** 1.0
**Project:** StarTrade AI Trading Bot

