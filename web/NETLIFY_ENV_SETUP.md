# Netlify Environment Variables Setup

To make the contact form work on Netlify, you need to set up the following environment variables in your Netlify dashboard:

## How to Set Environment Variables on Netlify

1. Go to your Netlify site dashboard
2. Navigate to **Site settings** > **Environment variables**
3. Click **Add a variable** and add each of the following:

## Required Environment Variables

### SMTP Configuration
- `SMTP_HOST` = `smtp.gmail.com` (or your SMTP provider)
- `SMTP_PORT` = `587`
- `SMTP_SECURE` = `false` (or `true` for port 465)
- `SMTP_USER` = `your-email@gmail.com` (the email that will send messages)
- `SMTP_PASS` = `your-app-password` (Gmail App Password, not your regular password)

### Site Configuration
- `SITE_NAME` = `StarTrade`
- `SITE_URL` = `https://startrade.ai`
- `CONTACT_EMAIL` = `support@startrade.ai` (where contact form messages will be sent)

## Gmail Setup (Recommended)

If using Gmail:
1. Enable 2-Factor Authentication on your Google Account
2. Go to https://myaccount.google.com/apppasswords
3. Create a new App Password for "Mail"
4. Use this 16-character password as `SMTP_PASS`

## Testing Locally

To test the contact form locally with Netlify Dev:

1. Install Netlify CLI globally:
   ```bash
   npm install -g netlify-cli
   ```

2. Create a `.env` file in the `web/netlify/functions` directory:
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_SECURE=false
   SMTP_USER=your-email@gmail.com
   SMTP_PASS=your-app-password
   SITE_NAME=StarTrade
   SITE_URL=http://localhost:3000
   CONTACT_EMAIL=support@startrade.ai
   ```

3. Run the dev server:
   ```bash
   cd web
   netlify dev
   ```

The contact form will now work with your local SMTP settings!

## Important Notes

- **Never commit** your `.env` file to Git
- Use **App Passwords** (not regular passwords) for Gmail
- After adding environment variables, **redeploy** your site for changes to take effect
- The contact form sends a confirmation email to the user automatically

