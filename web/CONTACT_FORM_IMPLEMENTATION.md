# Contact Form Implementation - StarTrade

## ✅ What Was Done

### 1. Contact Form in HomeNew.jsx
- ✅ Added form state management (name, email, topic, message)
- ✅ Implemented `handleContactSubmit` function
- ✅ Connected form fields to state with `value` and `onChange`
- ✅ Added loading state with "Sending..." button text
- ✅ Form validation and error handling
- ✅ Success/error alerts for user feedback
- ✅ Automatic form reset after successful submission

### 2. Netlify Function
- ✅ Contact function already exists at `netlify/functions/contact.js`
- ✅ Uses nodemailer to send emails
- ✅ Sends 2 emails:
  1. Notification to `CONTACT_EMAIL` with the message
  2. Confirmation to the user who submitted the form
- ✅ Full validation (required fields, email format)
- ✅ CORS headers for cross-origin requests

### 3. Netlify Configuration
- ✅ Created `netlify.toml` with:
  - Build settings (command, publish directory)
  - Functions directory configuration
  - Redirects for SPA routing
  - Security headers
- ✅ Updated `netlify/functions/package.json` for StarTrade

### 4. Documentation
- ✅ `NETLIFY_ENV_SETUP.md` - Complete environment variables setup guide
- ✅ Updated `README.md` with Netlify deployment instructions
- ✅ `test-contact-form.html` - Local testing page for the contact form

### 5. Footer Update
- ✅ Removed Twitter, LinkedIn, YouTube, Telegram from footer
- ✅ Kept only TikTok with link to `@startrade.ai`

## 🚀 How to Deploy

### Production (Netlify)

1. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Add Netlify contact form integration"
   git push
   ```

2. **Connect to Netlify:**
   - Go to https://app.netlify.com
   - Click "Add new site" > "Import an existing project"
   - Select your GitHub repository
   - Configure build settings:
     - Build command: `npm run build`
     - Publish directory: `build`
     - Functions directory: `netlify/functions`

3. **Add Environment Variables:**
   - Go to Site settings > Environment variables
   - Add all variables from `NETLIFY_ENV_SETUP.md`
   - Redeploy the site

### Local Testing (Netlify Dev)

1. **Install Netlify CLI:**
   ```bash
   npm install -g netlify-cli
   ```

2. **Create `.env` file in `netlify/functions/`:**
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_SECURE=false
   SMTP_USER=your-email@gmail.com
   SMTP_PASS=your-app-password
   SITE_NAME=StarTrade
   SITE_URL=http://localhost:8888
   CONTACT_EMAIL=support@startrade.ai
   ```

3. **Run Netlify Dev:**
   ```bash
   cd web
   netlify dev
   ```

4. **Test the form:**
   - Open http://localhost:8888/test-contact-form.html
   - Or use the contact form in the main site

## 📧 Email Setup (Gmail)

1. Enable 2-Factor Authentication on your Google Account
2. Go to https://myaccount.google.com/apppasswords
3. Create a new App Password for "Mail"
4. Use this 16-character password as `SMTP_PASS`
5. Never use your regular Gmail password!

## 🧪 Testing

### Test Page
Open `test-contact-form.html` in your browser (requires `netlify dev` running):
```bash
cd web
netlify dev
# Open http://localhost:8888/test-contact-form.html
```

### Manual Test
1. Fill out the contact form on the homepage
2. Submit and wait for confirmation alert
3. Check that:
   - Alert shows success message
   - Form fields are cleared
   - You receive a confirmation email
   - Support receives the notification email

## 🔧 Troubleshooting

### "Failed to send message"
- Check that all environment variables are set correctly
- Verify SMTP credentials (especially App Password for Gmail)
- Check Netlify Functions logs for detailed error messages

### "Network error"
- Ensure `netlify dev` is running for local testing
- Check that the Netlify Function is deployed (for production)
- Verify CORS settings in the function

### No emails received
- Check spam folder
- Verify `CONTACT_EMAIL` is set correctly
- Test SMTP credentials with a simple nodemailer script
- Check Netlify Functions logs for errors

## 📝 Form Flow

1. User fills out contact form on homepage
2. Clicks "Send Message" button
3. `handleContactSubmit` is called
4. Form data is sent to `/.netlify/functions/contact`
5. Netlify Function validates data
6. Two emails are sent via SMTP:
   - Notification to support team
   - Confirmation to user
7. Success response returned to frontend
8. User sees success alert
9. Form is reset

## 🎯 Features

- ✅ Full form validation
- ✅ Loading states with disabled button
- ✅ Error handling with user-friendly messages
- ✅ Automatic email confirmations
- ✅ Professional HTML email templates
- ✅ Reply-To header for easy responses
- ✅ Security headers and CORS
- ✅ Works with any SMTP provider
- ✅ Easy to test locally with Netlify Dev

---

**Contact form is now fully integrated and ready for production! 🚀**

