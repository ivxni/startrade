# 🚀 Netlify Setup - Visual Step-by-Step Guide

## 📋 Table of Contents
1. [Gmail App Password Setup](#gmail-app-password-setup)
2. [Netlify Environment Variables](#netlify-environment-variables)
3. [Deploy & Test](#deploy--test)

---

## 🔐 Gmail App Password Setup

### Step 1: Enable 2-Factor Authentication

```
┌─────────────────────────────────────────┐
│  Go to Google Account Security         │
│  https://myaccount.google.com/security  │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Find "2-Step Verification"             │
│  Click "Get Started"                    │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Follow the setup wizard                │
│  ✓ Verify phone number                  │
│  ✓ Complete setup                       │
└─────────────────────────────────────────┘
```

### Step 2: Create App Password

```
┌─────────────────────────────────────────┐
│  Go to App Passwords                    │
│  https://myaccount.google.com/apppasswords│
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Select app dropdown:                   │
│  └─ Choose "Mail"                       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Select device dropdown:                │
│  └─ Choose "Other (Custom name)"        │
│  └─ Enter: "StarTrade Netlify"          │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Click "Generate"                       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  ✅ Copy the 16-character password      │
│  Example: abcd efgh ijkl mnop           │
│  (without spaces when entering)         │
└─────────────────────────────────────────┘
```

---

## 🌐 Netlify Environment Variables

### Step 1: Go to Netlify Dashboard

```
┌─────────────────────────────────────────┐
│  1. Open https://app.netlify.com        │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  2. Select your StarTrade site          │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  3. Go to "Site settings"               │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  4. Click "Environment variables"       │
│     (in left sidebar)                   │
└─────────────────────────────────────────┘
```

### Step 2: Add Variables

For EACH of the 8 variables below, repeat this process:

```
┌─────────────────────────────────────────┐
│  Click "Add a variable" or              │
│  "Add single variable"                  │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Fill in the form:                      │
│                                         │
│  Key: [VARIABLE_NAME]                   │
│  Value: [VARIABLE_VALUE]                │
│                                         │
│  Scopes (check all 4):                  │
│  ☑ Production                           │
│  ☑ Deploy Previews                      │
│  ☑ Branch deploys                       │
│  ☑ Local development                    │
│                                         │
│  Options:                               │
│  ☑ Same value in all deploy contexts   │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Click "Create variable"                │
└─────────────────────────────────────────┘
```

---

## 📝 Variables to Add

### Variable 1: SMTP_HOST
```
┌──────────────────────────────────┐
│ Key:   SMTP_HOST                 │
│ Value: smtp.gmail.com            │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
└──────────────────────────────────┘
```

### Variable 2: SMTP_PORT
```
┌──────────────────────────────────┐
│ Key:   SMTP_PORT                 │
│ Value: 587                       │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
└──────────────────────────────────┘
```

### Variable 3: SMTP_SECURE
```
┌──────────────────────────────────┐
│ Key:   SMTP_SECURE               │
│ Value: false                     │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
└──────────────────────────────────┘
```

### Variable 4: SMTP_USER
```
┌──────────────────────────────────┐
│ Key:   SMTP_USER                 │
│ Value: your-email@gmail.com      │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
│                                  │
│ ⚠️ REPLACE with YOUR email!      │
└──────────────────────────────────┘
```

### Variable 5: SMTP_PASS
```
┌──────────────────────────────────┐
│ Key:   SMTP_PASS                 │
│ Value: abcdefghijklmnop          │
│        (your 16-char app pass)   │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
│                                  │
│ ⚠️ Use App Password from Gmail!  │
│ ⚠️ NOT your regular password!    │
└──────────────────────────────────┘
```

### Variable 6: SITE_NAME
```
┌──────────────────────────────────┐
│ Key:   SITE_NAME                 │
│ Value: StarTrade                 │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
└──────────────────────────────────┘
```

### Variable 7: SITE_URL
```
┌──────────────────────────────────┐
│ Key:   SITE_URL                  │
│ Value: https://startrade.ai      │
│ Scopes: Production only          │
│ Same value: No (per context)     │
│                                  │
│ ⚠️ REPLACE with YOUR domain!     │
└──────────────────────────────────┘
```

### Variable 8: CONTACT_EMAIL
```
┌──────────────────────────────────┐
│ Key:   CONTACT_EMAIL             │
│ Value: support@startrade.ai      │
│ Scopes: All ✓                    │
│ Same value: Yes ✓                │
│                                  │
│ ⚠️ REPLACE with YOUR email!      │
└──────────────────────────────────┘
```

---

## ✅ Verification

After adding all 8 variables, your list should look like:

```
┌────────────────────────────────────────────────────┐
│ Environment Variables (8)                          │
├────────────────────────────────────────────────────┤
│ ✓ SMTP_HOST         smtp.gmail.com                │
│ ✓ SMTP_PORT         587                           │
│ ✓ SMTP_SECURE       false                         │
│ ✓ SMTP_USER         your@gmail.com               │
│ ✓ SMTP_PASS         ••••••••••••••                │
│ ✓ SITE_NAME         StarTrade                     │
│ ✓ SITE_URL          https://startrade.ai          │
│ ✓ CONTACT_EMAIL     support@startrade.ai          │
└────────────────────────────────────────────────────┘
```

---

## 🚀 Deploy & Test

### Step 1: Trigger Deploy

```
┌─────────────────────────────────────────┐
│  Go to Deploys tab                      │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Click "Trigger deploy"                 │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Select "Deploy site"                   │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  ⏳ Wait for deployment to complete     │
│  Status: ● Published                    │
└─────────────────────────────────────────┘
```

### Step 2: Test Contact Form

```
┌─────────────────────────────────────────┐
│  1. Visit your deployed site            │
│     https://startrade.ai                │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  2. Scroll to Contact section           │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  3. Fill out the form:                  │
│     Name: Test User                     │
│     Email: your-test@email.com          │
│     Topic: General Inquiry              │
│     Message: Testing contact form       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  4. Click "Send Message"                │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  5. Check for success alert:            │
│     ✅ Message sent successfully!       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  6. Verify emails:                      │
│     ✓ Confirmation to sender            │
│     ✓ Notification to support inbox     │
└─────────────────────────────────────────┘
```

### Step 3: Check Function Logs (if issues)

```
┌─────────────────────────────────────────┐
│  Go to Functions tab                    │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Click on "contact" function            │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  View logs for errors or success        │
└─────────────────────────────────────────┘
```

---

## 🐛 Troubleshooting

### ❌ Error: "Invalid login"
```
Problem: Wrong email or app password
Solution:
  1. Verify SMTP_USER = correct Gmail
  2. Verify SMTP_PASS = App Password (16 chars)
  3. Re-generate app password if needed
```

### ❌ Error: "No transport configured"
```
Problem: Missing SMTP variables
Solution:
  1. Check all 4 SMTP_* variables are added
  2. Redeploy site
```

### ❌ Error: "Connection timeout"
```
Problem: Wrong SMTP server or port
Solution:
  1. Verify SMTP_HOST = smtp.gmail.com
  2. Verify SMTP_PORT = 587
  3. Verify SMTP_SECURE = false
```

### ❌ No emails received
```
Problem: Wrong contact email or spam filter
Solution:
  1. Check CONTACT_EMAIL is correct
  2. Check spam folder
  3. Check Gmail sent folder
```

---

## 📋 Quick Checklist

Before going live:

```
Setup:
□ Gmail 2FA enabled
□ Gmail App Password created (16 chars)
□ All 8 variables added to Netlify
□ All scopes selected for each variable
□ Site redeployed after adding variables

Testing:
□ Contact form submitted successfully
□ Success alert appeared
□ Confirmation email received
□ Notification email received at CONTACT_EMAIL
□ No errors in function logs

Production:
□ Custom domain configured
□ SITE_URL updated with custom domain
□ SSL certificate active
□ Contact form tested on live site
```

---

## 🎉 You're Done!

Your StarTrade contact form is now fully functional!

**Next Steps:**
1. Monitor function logs for first few days
2. Set up email filters for contact submissions
3. Configure auto-reply templates (optional)

---

**Need Help?**
- Check function logs in Netlify
- Verify all 8 environment variables
- Test locally with `netlify dev`
- Review Gmail security settings

---

**Last Updated:** 2025-01-07
**Version:** 1.0
**Project:** StarTrade AI Trading Bot

