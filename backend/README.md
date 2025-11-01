# StarTrade Backend API

AI-Powered Trading Bot Backend by **WebLabs**

## 🚀 Features

- ✅ **FastAPI** - Modern, fast web framework
- ✅ **MongoDB** - NoSQL database with Beanie ODM
- ✅ **JWT Authentication** - Secure user authentication
- ✅ **MT5 Integration** - Real-time trading data
- ✅ **User Management** - Registration, login, settings
- ✅ **Trade History** - Store and retrieve trades
- ✅ **Performance Analytics** - Win rate, profit factor, etc.
- ✅ **Bot Control** - Start/stop trading bot
- ✅ **Adaptive Parameters** - AI-learned trading params

## 📋 Requirements

- Python 3.10+
- MongoDB 6.0+
- MetaTrader 5

## 🔧 Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Setup MongoDB

**Option A: Local MongoDB**
```bash
# Install MongoDB Community Edition
# https://www.mongodb.com/try/download/community

# Start MongoDB
mongod --dbpath /path/to/data
```

**Option B: MongoDB Atlas (Cloud)**
- Create account at https://www.mongodb.com/cloud/atlas
- Create cluster
- Get connection string
- Update `MONGODB_URL` in `.env`

### 3. Configure Environment

```bash
# Copy example env file
cp env.example .env

# Edit .env with your settings
nano .env
```

**Important Settings:**
- `MONGODB_URL` - Your MongoDB connection string
- `JWT_SECRET_KEY` - Random secret key (generate with: `openssl rand -hex 32`)
- `MT5_*` - Default MT5 credentials (optional, users can set their own)

### 4. Run the Server

```bash
python main.py
```

The API will be available at:
- API: http://localhost:8000
- Docs (Swagger UI): http://localhost:8000/docs
- Redoc: http://localhost:8000/redoc

## 📚 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info

### Account & Settings
- `GET /api/account` - Get MT5 account info
- `POST /api/settings/mt5` - Update MT5 credentials
- `GET /api/settings/mt5` - Get MT5 settings
- `POST /api/settings/test-connection` - Test MT5 connection
- `POST /api/settings/risk` - Update risk settings
- `GET /api/settings/risk` - Get risk settings

### Trades
- `GET /api/trades/recent?limit=50` - Get recent trades
- `GET /api/trades/{symbol}?limit=50` - Get trades for symbol

### Performance
- `GET /api/performance/{symbol}?days=7` - Get performance stats

### Bot Control
- `GET /api/bot/status` - Get bot status
- `POST /api/bot/start` - Start trading bot
- `POST /api/bot/stop` - Stop trading bot
- `GET /api/adaptive-params` - Get adaptive parameters
- `POST /api/adaptive-params/update` - Update adaptive params

## 🔐 Authentication Flow

1. **Register User**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@weblabs.com",
    "username": "trader123",
    "password": "SecurePassword123"
  }'
```

2. **Login**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "trader123",
    "password": "SecurePassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

3. **Use Token for Authenticated Requests**
```bash
curl http://localhost:8000/api/account \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🗄️ Database Structure

### Users Collection
```json
{
  "_id": ObjectId,
  "email": "user@weblabs.com",
  "username": "trader123",
  "hashed_password": "...",
  "mt5_account": "702816",
  "mt5_server": "BlackBullMarkets-Demo",
  "mt5_password": "encrypted",
  "max_risk_per_trade": 0.75,
  "max_daily_loss": 8.0,
  "max_positions": 5,
  "min_confidence": 40.0,
  "subscription_tier": "free",
  "created_at": "2025-01-01T00:00:00"
}
```

### Trades Collection
```json
{
  "_id": ObjectId,
  "user_id": ObjectId,
  "symbol": "EURUSD",
  "direction": "BUY",
  "entry_price": 1.0950,
  "exit_price": 1.1000,
  "lot_size": 0.01,
  "profit_loss": 50.00,
  "stop_loss": 1.0900,
  "take_profit": 1.1000,
  "status": "CLOSED",
  "timestamp": "2025-01-01T12:00:00",
  "closed_at": "2025-01-01T13:00:00",
  "model_confidence": 0.75
}
```

## 🧪 Development

### Run with Auto-Reload
```bash
python main.py
```

### Test API
Visit http://localhost:8000/docs for interactive API documentation

### Check Health
```bash
curl http://localhost:8000/health
```

## 🚀 Production Deployment

### Security Checklist
- [ ] Change `JWT_SECRET_KEY` to secure random string
- [ ] Use HTTPS/SSL certificates
- [ ] Encrypt MT5 passwords in database
- [ ] Set strong MongoDB authentication
- [ ] Limit CORS origins to production domain
- [ ] Use environment variables (never commit `.env`)
- [ ] Enable rate limiting
- [ ] Setup monitoring and logging

### Recommended Stack
- **Server**: AWS EC2, DigitalOcean Droplet, or VPS
- **Database**: MongoDB Atlas (managed)
- **Reverse Proxy**: Nginx + Let's Encrypt SSL
- **Process Manager**: PM2 or systemd
- **Monitoring**: Sentry, Datadog

## 📝 TODO

- [ ] Encrypt MT5 passwords before storing
- [ ] Implement actual bot subprocess management
- [ ] Add rate limiting
- [ ] Add request logging
- [ ] Implement email verification
- [ ] Add password reset functionality
- [ ] WebSocket for real-time updates
- [ ] Admin panel endpoints
- [ ] Subscription/payment integration

## 💡 Tips

- Use Swagger UI at `/docs` for testing
- JWT tokens expire after 30 days (configurable)
- All timestamps are in UTC
- Prices stored with 5 decimal precision
- All monetary values in account currency

## 🆘 Support

For issues or questions:
- Email: support@weblabs.com
- GitHub: Create an issue

---

**© 2025 WebLabs. All rights reserved.**

