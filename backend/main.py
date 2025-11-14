"""
StarTrade Backend API
FastAPI + MongoDB + JWT Authentication
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from database import connect_to_mongo, close_mongo_connection
from routers import account, trades, performance, bot, license, adaptive, settings as settings_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    print("🚀 Starting StarTrade Backend API...")
    await connect_to_mongo()
    yield
    # Shutdown
    print("🛑 Shutting down...")
    await close_mongo_connection()


# Create FastAPI app
app = FastAPI(
    title="StarTrade API",
    description="AI-Powered Trading Bot Backend by WebLabs",
    version="1.0.0",
    lifespan=lifespan,
)


# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers - MongoDB-based authentication
from routers import auth_mongo
app.include_router(auth_mongo.router)

# Bot license system (original) - for Desktop App
print(f"[ROUTER] Loading license router with prefix: {license.router.prefix}")
app.include_router(license.router)

# Website license management (MongoDB-based) - for Web Dashboard
from routers import licenses_mongo
print(f"[ROUTER] Loading licenses_mongo router with prefix: {licenses_mongo.router.prefix}")
app.include_router(licenses_mongo.router)

# Payment system (Stripe Integration)
from routers import payment
print(f"[ROUTER] Loading payment router with prefix: {payment.router.prefix}")
app.include_router(payment.router)

app.include_router(account.router)
app.include_router(settings_router.router)  # Settings router (MT5 connection test, risk settings)
app.include_router(trades.router)
app.include_router(performance.router)
app.include_router(bot.router)
app.include_router(adaptive.router)

# Contact form
from routers import contact
app.include_router(contact.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": "StarTrade API",
        "version": "1.0.0",
        "company": "WebLabs",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    print(f"""
    ============================================
       StarTrade API - WebLabs
       AI-Powered Trading Bot Backend
    ============================================
    
    Server: http://{settings.api_host}:{settings.api_port}
    Docs: http://{settings.api_host}:{settings.api_port}/docs
    Auth: JWT Token Based
    Database: MongoDB ({settings.mongodb_db_name})
    """)
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,  # Auto-reload on code changes
        log_level="warning",  # Only show warnings/errors, not every API request
    )

