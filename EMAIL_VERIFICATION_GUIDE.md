# 📧 Email Verification System - StarTrade

**Complete guide for email verification and license key management**

---

## 🎯 OVERVIEW

### New Features Implemented:

1. ✅ **Email Verification for Web Registration**
   - 3-step registration process
   - 6-digit verification code
   - 10-minute expiration
   - Protection against brute force (max 5 attempts)

2. ✅ **Electron App - Login Only**
   - Removed registration from desktop app
   - Users must register on website first
   - Cleaner, more secure desktop experience

3. ✅ **License Key Generator**
   - Python script to generate test keys
   - Automatic database integration
   - Multiple license types support

---

## 📝 WEB REGISTRATION FLOW

### Step 1: Enter Email
User enters their email address and clicks "Send Verification Code"

**Backend API:**
```
POST /api/auth/send-verification-code
Body: { "email": "user@example.com" }
```

**What happens:**
1. Checks if email already registered
2. Generates 6-digit code
3. Stores code with 10-minute expiration
4. Prints code to console (for development)
5. Returns success message

### Step 2: Verify Code
User enters the 6-digit code they received

**Backend API:**
```
POST /api/auth/verify-code
Body: { 
  "email": "user@example.com",
  "code": "123456"
}
```

**What happens:**
1. Validates code exists and not expired
2. Checks attempt count (max 5)
3. Verifies code matches
4. Marks email as verified
5. Returns success

### Step 3: Complete Registration
User enters name and password

**Backend API:**
```
POST /api/auth/register
Body: {
  "name": "John Doe",
  "email": "user@example.com",
  "password": "secure_password"
}
```

**What happens:**
1. Checks email was verified in step 2
2. Creates user account
3. Hashes password with bcrypt
4. Generates JWT token
5. Returns token and user data
6. Cleans up verification code

---

## 🖥️ ELECTRON APP - LOGIN ONLY

### What Changed:
- ❌ Removed Register component import
- ❌ Removed "Create Account" button
- ❌ Removed registration flow
- ✅ Added note: "Register on startrade.com"

### Login Flow:
```
1. User opens Electron App
2. Sees Login screen only
3. Enters credentials (from web registration)
4. Logs in successfully
5. (If no license) Shows License Activation screen
```

**Benefits:**
- More professional desktop app
- Forces users through web registration (for analytics, email collection)
- Centralized user management
- Easier to add email campaigns later

---

## 🔑 LICENSE KEY GENERATOR

### Basic Usage:

```bash
# Activate virtual environment
venv\Scripts\activate

# Generate 1 PRO license (365 days)
python generate_license_key.py

# Generate 10 TRIAL licenses (30 days)
python generate_license_key.py --type TRIAL --duration 30 --count 10

# Generate PREMIUM license (1 year)
python generate_license_key.py --type PREMIUM --duration 365

# List existing unused keys
python generate_license_key.py --list --unused
```

### License Types:

| Type | Duration | Typical Use |
|------|----------|-------------|
| TRIAL | 7-30 days | Free trial period |
| BASIC | 30-90 days | Basic subscription |
| PRO | 180-365 days | Professional plan |
| PREMIUM | 365+ days | Premium/lifetime |

### Script Features:
- ✅ Generates unique keys (STARTRADE-TYPE-XXXXXXXXXXXX)
- ✅ Saves to MongoDB automatically
- ✅ Creates text file with all generated keys
- ✅ Lists existing keys
- ✅ Shows usage statistics

### Output Example:
```
============================================================
GENERATING LICENSE KEYS
============================================================
Type: PRO
Duration: 365 days
Price: $0.0
Count: 3
============================================================

✅ Connected to MongoDB: startrade

[1/3] Generated: STARTRADE-PRO-A8F2K9L4X6B1
[2/3] Generated: STARTRADE-PRO-M3N7P5Q2R9T4
[3/3] Generated: STARTRADE-PRO-W1Y8Z3C6V5N2

============================================================
✅ ALL KEYS GENERATED SUCCESSFULLY!
============================================================

Generated Keys:
------------------------------------------------------------
  STARTRADE-PRO-A8F2K9L4X6B1
  STARTRADE-PRO-M3N7P5Q2R9T4
  STARTRADE-PRO-W1Y8Z3C6V5N2
------------------------------------------------------------

✅ Keys saved to file: license_keys_PRO_20251110_143022.txt
✅ Database connection closed
```

---

## 🚀 TESTING THE SYSTEM

### Test Email Verification (Web):

1. **Start Backend:**
```bash
cd backend
..\venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-reload
```

2. **Open Web Frontend:**
```bash
cd web
npm start
```

3. **Test Registration:**
   - Go to `/register` page
   - Enter email
   - Check backend console for verification code
   - Enter code
   - Complete registration
   - Should redirect to dashboard

### Test Electron Login:

1. **Create Test User** (via web or script)

2. **Generate License Key:**
```bash
python generate_license_key.py --type PRO
```

3. **Start Electron App:**
```bash
cd electron-app
npm start
```

4. **Login:**
   - Enter credentials
   - Should see License Activation screen
   - Enter generated license key
   - Should activate and show dashboard

---

## 🔐 SECURITY FEATURES

### Email Verification:
- ✅ 6-digit codes (1 million combinations)
- ✅ 10-minute expiration
- ✅ Max 5 attempts (brute force protection)
- ✅ Codes deleted after successful verification
- ✅ Codes deleted after expiration

### Password Security:
- ✅ Minimum 8 characters
- ✅ Bcrypt hashing (cost factor 12)
- ✅ No plain-text storage
- ✅ JWT tokens for authentication

### License Keys:
- ✅ Cryptographically secure generation (secrets module)
- ✅ Unique 12-character codes
- ✅ Type-prefixed for easy identification
- ✅ One-time use only
- ✅ Expiration tracking

---

## 📊 DATABASE STRUCTURE

### Users (JSON File):
```json
{
  "id": "user_1_1731249600",
  "name": "John Doe",
  "email": "john@example.com",
  "password": "$2b$12$...", // bcrypt hash
  "created_at": "2024-11-10T14:00:00",
  "email_verified": true,
  "licenses": []
}
```

### Verification Codes (JSON File):
```json
{
  "john@example.com": {
    "code": "123456",
    "expires_at": "2024-11-10T14:10:00",
    "attempts": 0,
    "verified": true
  }
}
```

### License Keys (MongoDB):
```javascript
{
  _id: ObjectId(...),
  license_key: "STARTRADE-PRO-A8F2K9L4X6B1",
  license_type: "PRO",
  duration_days: 365,
  price: 0.0,
  is_used: false,
  used_by_user_id: null,
  used_at: null,
  created_at: ISODate("2024-11-10T14:00:00Z")
}
```

---

## 🛠️ CONFIGURATION

### Backend Environment (.env):
```env
# Email Settings (for production)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@startrade.com

# Or use SendGrid
SENDGRID_API_KEY=your-sendgrid-api-key

# JWT
JWT_SECRET_KEY=your-very-secret-key-here

# MongoDB
MONGODB_URL=mongodb+srv://...
MONGODB_DB_NAME=startrade
```

### Email Provider Integration:

**Option 1: SendGrid** (Recommended for production)
```python
# In backend/routers/auth.py - send_verification_email()
import sendgrid
from sendgrid.helpers.mail import Mail

def send_verification_email(email: str, code: str):
    sg = sendgrid.SendGridAPIClient(api_key=os.getenv('SENDGRID_API_KEY'))
    message = Mail(
        from_email='noreply@startrade.com',
        to_emails=email,
        subject='Verify your StarTrade email',
        html_content=f'''
        <h1>Welcome to StarTrade!</h1>
        <p>Your verification code is: <strong>{code}</strong></p>
        <p>This code expires in 10 minutes.</p>
        '''
    )
    sg.send(message)
```

**Option 2: SMTP** (Gmail, Office365, etc.)
```python
import smtplib
from email.mime.text import MIMEText

def send_verification_email(email: str, code: str):
    msg = MIMEText(f'Your verification code: {code}')
    msg['Subject'] = 'Verify your StarTrade email'
    msg['From'] = os.getenv('SMTP_FROM')
    msg['To'] = email
    
    with smtplib.SMTP(os.getenv('SMTP_HOST'), int(os.getenv('SMTP_PORT'))) as server:
        server.starttls()
        server.login(os.getenv('SMTP_USER'), os.getenv('SMTP_PASSWORD'))
        server.send_message(msg)
```

---

## 🐛 TROUBLESHOOTING

### Issue: Verification code not received
**Solution:** Check backend console - codes are printed there for development.

### Issue: "Email already registered"
**Solution:** Email is already in use. Try different email or use login.

### Issue: "Code expired"
**Solution:** Request new code. Codes expire after 10 minutes.

### Issue: "Too many failed attempts"
**Solution:** Request new code. Max 5 attempts per code.

### Issue: License key not found in database
**Solution:** Run script again or check MongoDB connection.

### Issue: Electron app won't accept login
**Solution:** Make sure user was created via web registration first.

---

## 📈 NEXT STEPS

### For Production:

1. **Enable Real Email Sending:**
   - Set up SendGrid or SMTP
   - Update `send_verification_email()` function
   - Add professional email templates

2. **Add Email Notifications:**
   - Welcome email after registration
   - License activation confirmation
   - Password reset emails

3. **Enhance Security:**
   - Rate limiting on registration endpoint
   - CAPTCHA for registration
   - Email verification reminder emails

4. **Analytics:**
   - Track registration conversion rate
   - Monitor verification code usage
   - License activation tracking

---

## 📞 SUPPORT

If you encounter issues:
1. Check backend logs: `backend/logs/`
2. Verify MongoDB connection
3. Test email service separately
4. Check firewall/antivirus settings

---

**✅ EMAIL VERIFICATION SYSTEM IS NOW LIVE!**

- Web: Full registration with email verification
- Electron: Login only
- License Keys: Easy generation for testing

Register users → Generate keys → Activate → Trade! 🚀

