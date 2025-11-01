"""
Bot Manager
Manages trading bot lifecycle for each user
"""
import asyncio
import MetaTrader5 as mt5
from datetime import datetime
from typing import Dict, Optional
from models import User, Trade
from beanie import PydanticObjectId
from trading_bot import TradingBot


class BotInstance:
    """Single bot instance for a user"""
    
    def __init__(self, user_id: str, user: User, mt5_credentials: dict, symbols: list, hours: int, auto_execute: bool):
        self.user_id = user_id
        self.user = user
        self.is_running = False
        self.task: Optional[asyncio.Task] = None
        self.symbols = symbols
        self.hours = hours
        self.auto_execute = auto_execute
        self.mt5_credentials = mt5_credentials
        
        # Initialize trading bot with user settings
        risk_settings = {
            'max_risk_per_trade': user.max_risk_per_trade,
            'max_daily_loss': user.max_daily_loss,
            'max_positions': user.max_positions,
            'min_confidence': user.min_confidence
        }
        
        self.trading_bot = TradingBot(
            user_id=user_id,
            mt5_account=mt5_credentials.account,
            mt5_password=mt5_credentials.password,
            mt5_server=mt5_credentials.server,
            risk_settings=risk_settings
        )
        
    async def start(self):
        """Start the trading bot"""
        if self.is_running:
            return {"success": False, "message": "Bot is already running"}
        
        # Initialize MT5
        if not mt5.initialize():
            return {"success": False, "message": "Failed to initialize MT5"}
        
        # Login to MT5 with credentials from frontend
        try:
            authorized = mt5.login(
                int(self.mt5_credentials.account),
                password=self.mt5_credentials.password,
                server=self.mt5_credentials.server
            )
            
            if not authorized:
                mt5.shutdown()
                return {"success": False, "message": "Failed to login to MT5"}
            
            # Start bot task
            self.is_running = True
            self.task = asyncio.create_task(self._run_bot())
            
            return {"success": True, "message": "Bot started successfully"}
            
        except Exception as e:
            mt5.shutdown()
            return {"success": False, "message": f"Error starting bot: {str(e)}"}
    
    async def stop(self):
        """Stop the trading bot"""
        if not self.is_running:
            return {"success": False, "message": "Bot is not running"}
        
        self.is_running = False
        
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        mt5.shutdown()
        
        return {"success": True, "message": "Bot stopped successfully"}
    
    async def _run_bot(self):
        """Main bot loop"""
        print(f"🤖 Bot started for user {self.user.username}")
        
        try:
            while self.is_running:
                # Scan for signals
                signals = await self._scan_for_signals()
                
                if signals:
                    print(f"📊 Found {len(signals)} signal(s)")
                    
                    for signal in signals:
                        # Place trade
                        trade_result = await self._place_trade(signal)
                        
                        if trade_result:
                            # Save trade to database
                            await self._save_trade(trade_result)
                
                # Wait 30 seconds before next scan
                await asyncio.sleep(30)
                
        except asyncio.CancelledError:
            print(f"🛑 Bot stopped for user {self.user.username}")
            raise
        except Exception as e:
            print(f"❌ Bot error for user {self.user.username}: {e}")
            self.is_running = False
    
    async def _scan_for_signals(self):
        """Scan markets for trading signals"""
        return await self.trading_bot.scan_for_signals()
    
    async def _place_trade(self, signal):
        """Place a trade based on signal"""
        return await self.trading_bot.place_trade(signal)
    
    async def _save_trade(self, trade_data):
        """Save trade to MongoDB"""
        trade = Trade(
            user_id=PydanticObjectId(self.user_id),
            symbol=trade_data['symbol'],
            direction=trade_data['direction'],
            volume=trade_data['volume'],
            entry_price=trade_data['entry_price'],
            stop_loss=trade_data.get('stop_loss'),
            take_profit=trade_data.get('take_profit'),
            status='OPEN',
            timestamp=datetime.utcnow()
        )
        
        await trade.insert()
        print(f"💾 Trade saved to database: {trade_data['symbol']} {trade_data['direction']}")


class BotManager:
    """Manages all bot instances"""
    
    def __init__(self):
        self.bots: Dict[str, BotInstance] = {}
    
    async def start_bot(self, user: User, mt5_credentials: dict, symbols: list, hours: int, auto_execute: bool) -> dict:
        """
        Start bot for user
        NOTE: MT5 credentials come from frontend (localStorage), not stored in DB!
        """
        user_id = str(user.id)
        
        # Check if bot already exists
        if user_id in self.bots:
            bot = self.bots[user_id]
            if bot.is_running:
                return {"success": False, "message": "Bot is already running"}
            else:
                # Remove old bot instance
                del self.bots[user_id]
        
        # Create new bot instance with credentials from frontend
        bot = BotInstance(user_id, user, mt5_credentials, symbols, hours, auto_execute)
        self.bots[user_id] = bot
        
        # Start bot
        result = await bot.start()
        
        if not result['success']:
            del self.bots[user_id]
        
        return result
    
    async def stop_bot(self, user: User) -> dict:
        """Stop bot for user"""
        user_id = str(user.id)
        
        if user_id not in self.bots:
            return {"success": False, "message": "Bot is not running"}
        
        bot = self.bots[user_id]
        result = await bot.stop()
        
        # Remove bot instance
        del self.bots[user_id]
        
        return result
    
    def get_status(self, user: User) -> dict:
        """Get bot status for user"""
        user_id = str(user.id)
        
        if user_id in self.bots:
            bot = self.bots[user_id]
            return {
                "running": bot.is_running,
                "symbols": bot.symbols,
                "message": "Bot is running" if bot.is_running else "Bot is stopped"
            }
        else:
            return {
                "running": False,
                "symbols": [],
                "message": "Bot is not running"
            }


# Global bot manager instance
bot_manager = BotManager()

