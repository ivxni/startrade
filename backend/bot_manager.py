"""
Bot Manager
Manages trading bot lifecycle for each user
NOTE: This is designed to run on Windows (with MT5) in the Electron app, not on the server!
"""
import asyncio
from datetime import datetime
from typing import Dict, Optional
from models import User, Trade
from beanie import PydanticObjectId
from trading_bot import TradingBot

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 not available (not on Windows). Bot manager will not function.")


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
        self.logs = []  # Store bot logs for frontend
        self.max_logs = 100  # Keep last 100 logs
        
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
            risk_settings=risk_settings,
            symbols=symbols  # CRITICAL: Pass selected symbols from frontend!
        )
    
    def add_log(self, message: str, level: str = "info"):
        """Add a log entry for frontend console"""
        from datetime import datetime
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message
        }
        self.logs.append(log_entry)
        
        # Keep only last max_logs entries
        if len(self.logs) > self.max_logs:
            self.logs = self.logs[-self.max_logs:]
    
    def get_logs(self, limit: int = 50) -> list:
        """Get recent logs for frontend"""
        return self.logs[-limit:]
        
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
        
        # DON'T shutdown MT5 - keep connection alive for Dashboard!
        # mt5.shutdown()
        
        stop_msg = "Bot stopped successfully (MT5 connection kept alive)"
        self.add_log(f"🛑 {stop_msg}", "warning")
        
        return {"success": True, "message": stop_msg}
    
    def get_mt5_history(self, days: int = 7) -> list:
        """
        Get trade history from MT5 (using bot's existing connection)
        This works even while bot is running - NO MT5 CONFLICT!
        """
        from datetime import datetime, timedelta
        
        try:
            # Check if MT5 is initialized and connected (silent check)
            terminal_info = mt5.terminal_info()
            if not terminal_info:
                # Try to initialize MT5 (silent)
                if not mt5.initialize():
                    return []
                
                # Try to login
                authorized = mt5.login(
                    int(self.mt5_credentials.account),
                    password=self.mt5_credentials.password,
                    server=self.mt5_credentials.server
                )
                
                if not authorized:
                    return []
            
            # Get deals history (CLOSED trades only!)
            # Add 1 day to end date to ensure we catch all recent trades (timezone issues)
            from_date = datetime.now() - timedelta(days=days)
            to_date = datetime.now() + timedelta(days=1)
            
            # Fetch deals and positions (silent)
            deals = mt5.history_deals_get(from_date, to_date)
            positions = mt5.positions_get()
            
            # Convert to list of dicts (GROUP by order to avoid duplicates!)
            trades_dict = {}  # Use dict to avoid duplicates: {order_id: trade_data}
            
            # First, add OPEN positions
            if positions:
                for pos in positions:
                    pos_time = datetime.fromtimestamp(pos.time)
                    order_id = pos.ticket
                    trades_dict[f"open_{order_id}"] = {
                        "ticket": pos.ticket,
                        "order": pos.ticket,
                        "symbol": pos.symbol,
                        "direction": "BUY" if pos.type == mt5.POSITION_TYPE_BUY else "SELL",
                        "volume": pos.volume,
                        "price": pos.price_open,
                        "profit": pos.profit,
                        "commission": 0,
                        "swap": pos.swap,
                        "timestamp": pos_time.isoformat(),
                        "comment": pos.comment,
                        "entry_type": "ENTRY"  # Open positions are always ENTRY
                    }
            
            # Then add CLOSED deals (group by order_id to avoid showing ENTRY and EXIT separately)
            if deals:
                # Group deals by order
                order_deals = {}
                for deal in deals:
                    if deal.entry == mt5.DEAL_ENTRY_IN or deal.entry == mt5.DEAL_ENTRY_OUT:
                        order_id = deal.order
                        if order_id not in order_deals:
                            order_deals[order_id] = []
                        order_deals[order_id].append(deal)
                
                # For each order, show only ONE entry (the EXIT deal if exists, otherwise ENTRY)
                for order_id, order_deal_list in order_deals.items():
                    # Find exit deal (if exists)
                    exit_deal = None
                    entry_deal = None
                    
                    for deal in order_deal_list:
                        if deal.entry == mt5.DEAL_ENTRY_OUT:
                            exit_deal = deal
                        elif deal.entry == mt5.DEAL_ENTRY_IN:
                            entry_deal = deal
                    
                    # Use exit deal if available (shows final P&L), otherwise entry deal
                    best_deal = exit_deal if exit_deal else entry_deal
                    
                    if best_deal:
                        deal_time = datetime.fromtimestamp(best_deal.time)
                        trades_dict[f"closed_{order_id}"] = {
                            "ticket": best_deal.ticket,
                            "order": best_deal.order,
                            "symbol": best_deal.symbol,
                            "direction": "BUY" if best_deal.type == mt5.DEAL_TYPE_BUY else "SELL",
                            "volume": best_deal.volume,
                            "price": best_deal.price,
                            "profit": best_deal.profit,
                            "commission": best_deal.commission,
                            "swap": best_deal.swap,
                            "timestamp": deal_time.isoformat(),
                            "comment": best_deal.comment,
                            "entry_type": "EXIT" if exit_deal else "ENTRY"
                        }
            
            # Convert dict to list
            trades_list = list(trades_dict.values())
            
            # CRITICAL: Remove duplicates based on order ID + entry_type
            # MT5 creates multiple deals per order, we want only 1 entry per trade
            seen_trades = set()
            unique_trades = []
            
            for trade in trades_list:
                # Create unique key: order_id + entry_type
                trade_key = (trade["order"], trade["entry_type"])
                
                if trade_key not in seen_trades:
                    seen_trades.add(trade_key)
                    unique_trades.append(trade)
            
            # Sort by timestamp (newest first)
            unique_trades.sort(key=lambda x: x["timestamp"], reverse=True)
            
            # Limit to most recent 100 trades
            return unique_trades[:100]
            
        except Exception as e:
            print(f"❌ Error fetching MT5 history from bot: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    async def _run_bot(self):
        """Main bot loop"""
        start_msg = f"🤖 Bot started for user {self.user.username}"
        print(start_msg)
        self.add_log(start_msg, "success")
        self.add_log(f"📊 Trading ONLY {len(self.symbols)} selected symbols: {', '.join(self.symbols)}", "success")
        self.add_log(f"⏱️ Running for {self.hours} hours", "info")
        print(f"✅ Active symbols: {self.symbols}")  # Debug print
        
        scan_count = 0
        try:
            while self.is_running:
                scan_count += 1
                self.add_log(f"🔍 Scan #{scan_count} - Checking markets...", "info")
                
                # 1. Update closed trades (AI LEARNING!)
                await self._update_closed_trades()
                
                # 2. Scan for signals
                signals = await self._scan_for_signals()
                
                if signals:
                    msg = f"📊 Found {len(signals)} trading signal(s)!"
                    print(msg)
                    self.add_log(msg, "success")
                    
                    for signal in signals:
                        symbol = signal['symbol']
                        direction = signal['direction']
                        confidence = signal.get('confidence', 0) * 100
                        
                        signal_msg = f"💡 Signal: {symbol} {direction} (Confidence: {confidence:.1f}%)"
                        print(signal_msg)
                        self.add_log(signal_msg, "info")
                        
                        # Place trade
                        trade_result = await self._place_trade(signal)
                        
                        if trade_result:
                            # Save trade to database
                            await self._save_trade(trade_result)
                            success_msg = f"✅ Trade placed: {symbol} {direction} @ {trade_result['entry_price']:.5f}"
                            print(success_msg)
                            self.add_log(success_msg, "success")
                        else:
                            skip_msg = f"⚠️ Trade skipped (risk management)"
                            print(skip_msg)
                            self.add_log(skip_msg, "warning")
                else:
                    no_signal_msg = f"✓ No signals found (markets not optimal)"
                    self.add_log(no_signal_msg, "info")
                
                # Wait 30 seconds before next scan
                self.add_log("⏳ Waiting 30s for next scan...", "info")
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
            lot_size=trade_data['volume'],  # Add lot_size field
            entry_price=trade_data['entry_price'],
            stop_loss=trade_data.get('stop_loss'),
            take_profit=trade_data.get('take_profit'),
            mt5_ticket=trade_data.get('mt5_ticket'),
            model_confidence=trade_data.get('model_confidence'),
            status='OPEN',
            timestamp=datetime.utcnow()
        )
        
        await trade.insert()
        print(f"💾 Trade saved to database: {trade_data['symbol']} {trade_data['direction']}")
    
    async def _update_closed_trades(self):
        """
        Check open trades and update them if they're closed in MT5
        This is critical for AI LEARNING - tracks which trades won/lost!
        """
        # Get all open trades for this user
        open_trades = await Trade.find(
            Trade.user_id == PydanticObjectId(self.user_id),
            Trade.status == "OPEN"
        ).to_list()
        
        if not open_trades:
            return
        
        # Check each trade in MT5
        for trade in open_trades:
            if not trade.mt5_ticket:
                continue
            
            # Check if position still exists in MT5
            position = mt5.positions_get(ticket=trade.mt5_ticket)
            
            if not position:
                # Position is closed! Get the deal history to find exit
                deals = mt5.history_deals_get(ticket=trade.mt5_ticket)
                
                if deals and len(deals) > 0:
                    # Find the exit deal
                    exit_deal = None
                    for deal in deals:
                        if deal.entry == mt5.DEAL_ENTRY_OUT:
                            exit_deal = deal
                            break
                    
                    if exit_deal:
                        # Update trade with exit info
                        trade.status = "CLOSED"
                        trade.exit_price = exit_deal.price
                        trade.profit_loss = exit_deal.profit
                        trade.profit_loss_pct = (exit_deal.profit / (trade.entry_price * trade.lot_size * 100000)) * 100 if trade.lot_size else 0
                        trade.closed_at = datetime.fromtimestamp(exit_deal.time)
                        
                        await trade.save()
                        
                        result_emoji = "✅" if exit_deal.profit > 0 else "❌"
                        print(f"{result_emoji} Trade closed: {trade.symbol} {trade.direction} | P&L: ${exit_deal.profit:.2f} | AI LEARNING UPDATED!")
                    else:
                        # No exit deal found, mark as closed anyway
                        trade.status = "CLOSED"
                        trade.closed_at = datetime.utcnow()
                        await trade.save()
                        print(f"⚠️ Trade closed (no exit deal): {trade.symbol}")


class BotManager:
    """Manages all bot instances"""
    
    def __init__(self):
        self.bots: Dict[str, BotInstance] = {}
    
    async def start_bot(self, user, mt5_credentials: dict, symbols: list, hours: int, auto_execute: bool) -> dict:
        """
        Start bot for user (user can be User object or dict from auth_mongo)
        NOTE: MT5 credentials come from frontend (localStorage), not stored in DB!
        """
        # Handle both User object and dict from auth_mongo
        user_id = str(user.id) if hasattr(user, 'id') else str(user["id"])
        
        # Get full user object from MongoDB if we only have a dict
        if not hasattr(user, 'max_risk_per_trade'):
            from models.user import User as UserModel
            user = await UserModel.get(user_id)
            if not user:
                return {"success": False, "message": "User not found"}
        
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
    
    async def stop_bot(self, user) -> dict:
        """Stop bot for user (user can be User object or dict from auth_mongo)"""
        # Handle both User object and dict from auth_mongo
        user_id = str(user.id) if hasattr(user, 'id') else str(user["id"])
        
        if user_id not in self.bots:
            return {"success": False, "message": "Bot is not running"}
        
        bot = self.bots[user_id]
        result = await bot.stop()
        
        # Remove bot instance
        del self.bots[user_id]
        
        return result
    
    def get_status(self, user) -> dict:
        """Get bot status for user (user can be User object or dict)"""
        # Handle both User object and dict from auth_mongo
        user_id = str(user.id) if hasattr(user, 'id') else str(user["id"])
        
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
    
    def get_mt5_history(self, user: User, days: int = 7) -> dict:
        """
        Get MT5 trade history from bot's connection (works even while bot is running!)
        """
        # Handle both User object and dict from auth_mongo
        user_id = str(user.id) if hasattr(user, 'id') else str(user["id"])
        
        if user_id not in self.bots:
            return {"success": False, "message": "No bot instance found"}
        
        bot = self.bots[user_id]
        
        if not bot.is_running:
            return {"success": False, "message": "Bot is not running"}
        
        # Get trades from bot's MT5 connection (silent)
        trades = bot.get_mt5_history(days)
        
        return {
            "success": True,
            "total_trades": len(trades),
            "days": days,
            "trades": trades
        }
    
    def get_bot_logs(self, user: User, limit: int = 50) -> dict:
        """Get bot console logs"""
        # Handle both User object and dict from auth_mongo
        user_id = str(user.id) if hasattr(user, 'id') else str(user["id"])
        
        if user_id not in self.bots:
            return {"success": False, "logs": []}
        
        bot = self.bots[user_id]
        logs = bot.get_logs(limit)
        
        return {
            "success": True,
            "logs": logs
        }


# Global bot manager instance
bot_manager = BotManager()

