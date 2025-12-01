# 📖 StarTrade - Installation & Setup Guide

**Welcome to StarTrade!** 🚀

This guide will walk you through installing and setting up your AI trading bot in **under 10 minutes**.

---

## 🎯 What You Need

Before you start, make sure you have:

1. ✅ **Windows 10 or 11** (64-bit)
2. ✅ **MetaTrader 5** (MT5) - Free download from any broker
3. ✅ **Stable Internet Connection**
4. ✅ **StarTrade License Key** (purchased from our website)
5. ✅ **Trading Account** (Demo or Live with €100+ balance)

---

## 📥 Step 1: Download & Install StarTrade

### **1.1 Download**
- Go to your Dashboard on our website
- Click **"Download StarTrade"**
- Save `StarTrade Setup 1.0.0.exe` to your Downloads folder

### **1.2 Install**
1. Double-click `StarTrade Setup 1.0.0.exe`
2. If Windows shows a warning, click **"More info"** → **"Run anyway"**
   - *This is normal for new software. We're working on code signing.*
3. Choose installation folder (default is fine: `C:\Program Files\StarTrade`)
4. Click **"Install"**
5. Wait 30 seconds
6. Click **"Finish"**

**✅ Done!** StarTrade is now installed.

---

## 🏦 Step 2: Setup MetaTrader 5 (MT5)

### **2.1 Download MT5**
If you don't have MT5 yet:
1. Visit your broker's website (e.g., IC Markets, XM, FTMO, etc.)
2. Download **MetaTrader 5** (not MT4!)
3. Install MT5

### **2.2 Create Account**
1. Open MT5
2. Go to **File → Open an Account**
3. Choose your broker
4. Select **Demo Account** (recommended for testing)
5. Fill in your details
6. **Save your credentials:**
   - Login (Account Number)
   - Password
   - Server (e.g., "ICMarkets-Demo", "XM-Demo")

### **2.3 Keep MT5 Running**
⚠️ **IMPORTANT:** MT5 must be running for the bot to work!
- Minimize MT5 (don't close it)
- The bot will connect to MT5 in the background

---

## 🔐 Step 3: Activate Your License

### **3.1 Register on Website**
1. Go to [YourWebsite.com]
2. Click **"Sign Up"**
3. Enter your email & password
4. Verify your email (check inbox/spam)

### **3.2 Purchase License**
1. Log in to your account
2. Go to **"Pricing"**
3. Choose a plan:
   - **Starter** (€9.99/week) - Basic features, restricted risk management
   - **Monthly** (€29.99/month) - Full features
   - **Yearly** (€199.99/year) - Best value, 2 months free
4. Complete payment via Stripe
5. Your license key will be shown on screen and sent via email

### **3.3 Activate in App**
1. Open **StarTrade** app
2. Click **"Settings"** tab
3. Scroll to **"License Management"**
4. Paste your license key
5. Click **"Activate"**
6. ✅ You'll see "License Active" with your tier

---

## ⚙️ Step 4: Configure Bot Settings

### **4.1 Enter MT5 Credentials**
1. In StarTrade, go to **"Settings"** tab
2. Under **"MetaTrader 5 Connection":**
   - **Account:** Your MT5 login number
   - **Password:** Your MT5 password
   - **Server:** Your MT5 server (e.g., "ICMarkets-Demo")
3. Click **"Save Settings"**
4. You should see **"✓ MT5 Connected"** in green

### **4.2 Set Risk Management**
Under **"Risk Management":**
- **Max Risk per Trade:** 0.5% - 2% (default: 0.75%)
  - *Lower = safer, higher = more aggressive*
- **Max Daily Loss:** 5% - 10% (default: 8%)
  - *Bot stops trading if this is reached*
- **Max Open Positions:** 3-5 (default: 4)
  - *How many trades can be open at once*
- **Min Confidence:** 55% - 65% (default: 60%)
  - *Only trade when AI is this confident*

💡 **Tip:** Keep defaults if you're new to trading!

**Note:** Starter license users cannot customize these settings.

---

## 🎮 Step 5: Start Trading

### **5.1 Select Trading Pairs**
1. Go to **"Bot Control"** tab
2. Click on the currency pairs you want to trade:
   - **EURUSD** - Most popular, tight spreads
   - **GBPUSD** - Volatile, more signals
   - **USDJPY** - Asian session favorite
   - **AUDUSD** - Good for beginners
   - **USDCAD** - Oil correlation
   - **NZDUSD** - Similar to AUD
   - **USDCHF** - Safe haven pair

💡 **Tip:** Start with 2-3 pairs if you're new!

### **5.2 Choose Trading Mode**
- **Signal Mode:** Bot shows you signals, you place trades manually
- **Auto-Trade Mode:** Bot places trades automatically ✅ (Recommended)

### **5.3 Start Bot**
1. Click the big green **"Start Bot"** button
2. Watch the console logs:
   ```
   ✓ Bot started successfully!
   ✓ Production models available!
   ✓ Position Manager active!
   ✓ News Filter active!
   🎯 Bot initialized successfully
   ```

### **5.4 Monitor Performance**
- **Console Logs:** Real-time bot activity
- **Open Trades:** See active positions
- **Daily Stats:** Win rate, profit, etc.

---

## 📊 Understanding the Bot

### **What Does It Do?**
The bot:
1. ✅ Analyzes markets using 223+ technical indicators
2. ✅ Uses AI models (60%+ accuracy) to predict price movement
3. ✅ Filters out trades during high-impact news events
4. ✅ Places trades with smart position sizing
5. ✅ Manages trades with trailing stops, breakeven, partial profits
6. ✅ Tracks performance and adjusts dynamically

### **When Will It Trade?**
- **High activity:** London session (8am-12pm GMT), New York session (1pm-5pm GMT)
- **Low activity:** Asian session (11pm-6am GMT), weekends
- **Never trades:** During major news events (NFP, FOMC, etc.)

💡 **Don't panic if you don't see trades immediately!** The bot is selective and only trades when it has high confidence.

### **Console Logs Explained**
- **🟢 SUCCESS:** Trade placed, target hit, etc.
- **🔵 INFO:** General information, market scans
- **🟡 WARNING:** Risk limits, news events, etc.
- **🔴 ERROR:** Connection issues, insufficient funds, etc.
- **⚪ HOLD:** AI decided not to trade (no clear trend)
- **⚪ SKIP:** Signal found but confidence too low

---

## ❓ Troubleshooting

### **"Bot won't start"**
- ✅ Make sure MT5 is running
- ✅ Check MT5 credentials in Settings
- ✅ Restart both MT5 and StarTrade

### **"Invalid MT5 credentials"**
- ✅ Server name must match exactly (e.g., "ICMarkets-Demo")
- ✅ Password is case-sensitive
- ✅ Try logging into MT5 first to confirm credentials work

### **"No signals found"**
- ✅ **Normal!** Market might be quiet (e.g., Asian session, weekends)
- ✅ Lower "Min Confidence" in Settings (try 55%)
- ✅ Select more trading pairs
- ✅ Wait for London/NY sessions (most active)

### **"License activation failed"**
- ✅ Check for typos in license key
- ✅ Make sure you're logged in with the same email
- ✅ Contact support if key is marked as used/expired

### **"Insufficient funds"**
- ✅ Your account balance is too low for the calculated lot size
- ✅ Minimum recommended: €100
- ✅ Lower "Max Risk per Trade" in Settings

### **"MT5 connection lost"**
- ✅ MT5 crashed or was closed - restart it
- ✅ Internet connection issue
- ✅ Check if MT5 server is online (broker maintenance?)

### **"Position Manager Error"**
- ✅ Bot can't modify open trades - check MT5 permissions
- ✅ Make sure you're not manually modifying bot trades

---

## 🛡️ Safety & Best Practices

### **Risk Management**
1. ✅ **Start with Demo:** Test for 1-2 weeks before going live
2. ✅ **Small Capital:** Don't risk money you can't afford to lose
3. ✅ **Low Risk:** Keep "Max Risk per Trade" at 0.5-1% when starting
4. ✅ **Monitor Daily:** Check bot performance every day
5. ✅ **Stop Loss:** Bot has automatic SL, but markets can gap

### **Security**
- ✅ All MT5 credentials are stored **locally** on your device (encrypted)
- ✅ We never see your MT5 password
- ✅ Bot runs 100% on your computer (not our servers)
- ✅ Your license key is tied to your email

### **Performance Tips**
1. ✅ Trade during high-volume sessions (London/NY)
2. ✅ Select 3-5 pairs for diversification
3. ✅ Use "Auto-Trade" mode for best results
4. ✅ Don't manually close bot trades (disrupts performance tracking)
5. ✅ Let the bot run 24/5 (Mon-Fri)

---

## 📞 Support

**Need help?**
- 📧 Email: support@yourdomain.com
- 💬 Discord: [Your Discord Link]
- 📚 Documentation: [Your Docs Link]
- 🎥 Video Tutorials: [Your YouTube Link]

**Response Time:** Usually within 24 hours

---

## 🎉 You're All Set!

**Checklist:**
- [x] StarTrade installed
- [x] MT5 setup and running
- [x] License activated
- [x] Settings configured
- [x] Bot started
- [x] Monitoring trades

**Now sit back and let the AI do the work!** 🚀📈

---

## 📈 Next Steps

1. **Join our Community:** Connect with other traders
2. **Read the Docs:** Learn advanced strategies
3. **Optimize Settings:** Fine-tune for your risk tolerance
4. **Scale Up:** After 2 weeks of profitable demo trading, consider going live

**Welcome to automated AI trading!** 💰

*StarTrade Team*

