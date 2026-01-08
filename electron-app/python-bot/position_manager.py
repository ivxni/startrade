"""
Position Manager
================
Monitors and manages open positions with:
- Trailing Stop Loss
- Breakeven Move
- Partial Profit Taking
- Reversal Exit
"""

import MetaTrader5 as mt5
from datetime import datetime
from typing import Dict, List, Optional
import asyncio
import json


class PositionManager:
    """
    Manages open positions with advanced trade management
    """
    
    def __init__(self, trading_bot):
        """
        Args:
            trading_bot: Reference to TradingBot instance
        """
        self.bot = trading_bot
        self.managed_positions = {}  # {ticket: position_info}
        self.is_running = False
        
        # Trade Management Settings (User-configurable)
        # OPTIMIZED FOR PROFIT RECOVERY (Secure wins, allow volatility)
        self.breakeven_trigger_pips = 8.0   # Move SL to BE at +8 pips (was 10) -> SAFER
        self.trailing_trigger_pips = 10.0   # Start trailing at +10 pips (was 12) -> BANK PROFIT SOONER
        self.trailing_distance_pips = 4.0   # Trail 4 pips behind (was 5) -> TIGHTER LOCK
        
        self.partial_close_enabled = True
        # AGGRESSIVE PROFIT BANKING: Close half at +10 pips (was 12)
        # Reason: "Bad trades" often go +8..+10 and then reverse. We must bank CASH.
        self.partial_close_pips = 10.0      
        self.partial_close_percent = 0.5    # Close 50%
        
        self.reversal_exit_enabled = True
        self.time_exit_enabled = True       # NEW: Close if stagnant
        self.max_hold_time_minutes = 60     # Close after 60 mins if weak profit

        
        print("[POSITION MANAGER] Initialized")
        print(f"   Breakeven: +{self.breakeven_trigger_pips} pips")
        print(f"   Trailing: +{self.trailing_trigger_pips} pips (distance: {self.trailing_distance_pips})")
        print(f"   Partial Close: {self.partial_close_percent*100:.0f}% at +{self.partial_close_pips} pips")
    
    def print_json_log(self, level: str, message: str, data: dict = None):
        """Print JSON-formatted log for Electron"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
        }
        if data:
            log_entry["data"] = data
        print(json.dumps(log_entry), flush=True)
    
    async def start(self):
        """Start position monitoring loop"""
        self.is_running = True
        self.print_json_log("info", "[TARGET] Position Manager started")
        
        while self.is_running:
            try:
                await self.monitor_positions()
                await asyncio.sleep(5)  # Check every 5 seconds
            except Exception as e:
                print(f"[POSITION MANAGER] Error: {e}")
                await asyncio.sleep(10)
    
    def stop(self):
        """Stop position monitoring"""
        self.is_running = False
        self.print_json_log("info", "[STOP] Position Manager stopped")
    
    async def monitor_positions(self):
        """Monitor all open positions and apply trade management"""
        positions = mt5.positions_get()
        
        if not positions:
            return
        
        for position in positions:
            try:
                # Only manage positions from our bot (check magic number or comment)
                if position.magic != 123456:
                    continue
                
                await self.manage_position(position)
                
            except Exception as e:
                print(f"[POSITION MANAGER] Error managing position {position.ticket}: {e}")
    
    async def manage_position(self, position):
        """Apply trade management rules to a position"""
        ticket = position.ticket
        symbol = position.symbol
        position_type = "BUY" if position.type == mt5.ORDER_TYPE_BUY else "SELL"
        
        # Calculate duration
        open_time = datetime.fromtimestamp(position.time)
        duration_minutes = (datetime.now() - open_time).total_seconds() / 60
        
        # Get current price
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return
        
        current_price = tick.bid if position_type == "SELL" else tick.ask
        entry_price = position.price_open
        current_sl = position.sl
        current_tp = position.tp
        volume = position.volume
        
        # Calculate pip size
        if 'JPY' in symbol:
            pip_size = 0.01
        elif 'XAU' in symbol or 'GOLD' in symbol:
            pip_size = 0.1
        else:
            pip_size = 0.0001
        
        # Calculate GROSS profit in pips (pure price movement)
        if position_type == "BUY":
            gross_profit_pips = (current_price - entry_price) / pip_size
        else:
            gross_profit_pips = (entry_price - current_price) / pip_size
            
        # Calculate SPREAD in pips
        spread_pips = abs(tick.ask - tick.bid) / pip_size
        
        # Calculate NET profit in pips (Gross - Spread cost estimate)
        # Conservative: Assume we pay spread on exit too
        profit_pips = gross_profit_pips - (spread_pips * 0.5) 
        
        # Initialize tracking if new position
        if ticket not in self.managed_positions:
            self.managed_positions[ticket] = {
                'entry_price': entry_price,
                'initial_volume': volume,
                'breakeven_moved': False,
                'trailing_active': False,
                'partial_closed': False,
                'highest_profit_pips': profit_pips
            }
            self.print_json_log("info", f"[STATS] Now managing {symbol} {position_type}", {
                "ticket": ticket,
                "entry": entry_price,
                "volume": volume
            })
        
        pos_info = self.managed_positions[ticket]
        
        # Update highest profit
        if profit_pips > pos_info['highest_profit_pips']:
            pos_info['highest_profit_pips'] = profit_pips
        
        # === 1. BREAKEVEN MOVE ===
        if not pos_info['breakeven_moved'] and profit_pips >= self.breakeven_trigger_pips:
            new_sl = entry_price  # Move SL to entry (breakeven)
            
            if self._modify_position(ticket, new_sl, current_tp):
                pos_info['breakeven_moved'] = True
                self.print_json_log("success", f"[BREAKEVEN] BREAKEVEN: {symbol} SL moved to entry", {
                    "ticket": ticket,
                    "profit_pips": round(profit_pips, 1),
                    "new_sl": new_sl
                })
        
        # === 2. PARTIAL CLOSE ===
        if (self.partial_close_enabled and 
            not pos_info['partial_closed'] and 
            profit_pips >= self.partial_close_pips and
            volume > mt5.symbol_info(symbol).volume_min):
            
            close_volume = round(volume * self.partial_close_percent, 2)
            close_volume = max(mt5.symbol_info(symbol).volume_min, close_volume)
            
            if close_volume < volume:  # Ensure we're not closing full position
                if self._partial_close(ticket, close_volume, symbol, position_type):
                    pos_info['partial_closed'] = True
                    pos_info['initial_volume'] = volume - close_volume
                    
                    self.print_json_log("success", f"[PROFIT] PARTIAL CLOSE: {symbol} closed {self.partial_close_percent*100:.0f}%", {
                        "ticket": ticket,
                        "closed_volume": close_volume,
                        "remaining_volume": volume - close_volume,
                        "profit_pips": round(profit_pips, 1)
                    })
        
        # === 3. TRAILING STOP LOSS ===
        if profit_pips >= self.trailing_trigger_pips:
            if not pos_info['trailing_active']:
                pos_info['trailing_active'] = True
                self.print_json_log("info", f"[TARGET] TRAILING ACTIVATED: {symbol}", {
                    "ticket": ticket,
                    "profit_pips": round(profit_pips, 1)
                })
            
            # Calculate new trailing SL
            if position_type == "BUY":
                new_sl = current_price - (self.trailing_distance_pips * pip_size)
            else:
                new_sl = current_price + (self.trailing_distance_pips * pip_size)
            
            # Only move SL if it's better than current
            if position_type == "BUY":
                if new_sl > current_sl:
                    if self._modify_position(ticket, new_sl, current_tp):
                        self.print_json_log("info", f"[TRAILING] TRAILING: {symbol} SL updated", {
                            "ticket": ticket,
                            "profit_pips": round(profit_pips, 1),
                            "new_sl": round(new_sl, 5),
                            "distance": round((current_price - new_sl) / pip_size, 1)
                        })
            else:
                if new_sl < current_sl or current_sl == 0:
                    if self._modify_position(ticket, new_sl, current_tp):
                        self.print_json_log("info", f"[TRAILING] TRAILING: {symbol} SL updated", {
                            "ticket": ticket,
                            "profit_pips": round(profit_pips, 1),
                            "new_sl": round(new_sl, 5),
                            "distance": round((new_sl - current_price) / pip_size, 1)
                        })
        
        # === 4. REVERSAL EXIT ===
        # IMPROVED: Always check for reversal signals (not just when in profit)
        # But only if trade has been open for at least 2 minutes (avoid instant flip)
        if self.reversal_exit_enabled and duration_minutes >= 2:
            # Check if AI signal reversed
            try:
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 500)
                if rates is not None and len(rates) >= 200:
                    import pandas as pd
                    df = pd.DataFrame(rates)
                    df['time'] = pd.to_datetime(df['time'], unit='s')
                    
                    # Add volume column if missing
                    if 'tick_volume' in df.columns:
                        df['volume'] = df['tick_volume']
                    elif 'real_volume' in df.columns:
                        df['volume'] = df['real_volume']
                    else:
                        df['volume'] = 0
                    
                    # Get signal from Production Models
                    if self.bot.production_loader and self.bot.production_engineer:
                        # Normalize symbol for model lookup
                        model_symbol = self.bot._normalize_symbol(symbol)
                        signal_data = self.bot._get_production_signal(df, model_symbol)
                        
                        if signal_data:
                            signal_action = signal_data.get('action')
                            signal_confidence = signal_data.get('confidence', 0)
                            
                            # If signal reversed direction with decent confidence (>55%), close position
                            if signal_confidence >= 0.55:
                                if (position_type == "BUY" and signal_action == "SELL") or \
                                   (position_type == "SELL" and signal_action == "BUY"):
                                    
                                    if self._close_position(ticket, symbol, position_type):
                                        status = "PROFIT" if profit_pips > 0 else "LOSS CUT"
                                        self.print_json_log("warning", f"[REVERSAL] {status}: {symbol} signal reversed to {signal_action}", {
                                            "ticket": ticket,
                                            "old_direction": position_type,
                                            "new_signal": signal_action,
                                            "confidence": f"{signal_confidence*100:.1f}%",
                                            "profit_pips": round(profit_pips, 1)
                                        })
                                        
                                        # Remove from managed positions
                                        if ticket in self.managed_positions:
                                            del self.managed_positions[ticket]
                                        
                                        return  # Exit early, position closed
            except Exception as e:
                pass  # Silently fail reversal check, not critical

        # === 5. TIME-BASED EXIT (Stagnation Killer) ===
        if self.time_exit_enabled and duration_minutes > self.max_hold_time_minutes:
            # If trade is slightly profitable but stuck for 1 hour -> CLOSE IT
            if profit_pips > 2.0:
                 if self._close_position(ticket, symbol, position_type):
                    self.print_json_log("success", f"[TIME EXIT] Closing stagnant trade: {symbol}", {
                        "ticket": ticket,
                        "duration": round(duration_minutes, 0),
                        "profit_pips": round(profit_pips, 1)
                    })
                    if ticket in self.managed_positions:
                        del self.managed_positions[ticket]
                    return
    
    def _modify_position(self, ticket: int, new_sl: float, new_tp: float) -> bool:
        """Modify position SL/TP"""
        try:
            request = {
                "action": mt5.TRADE_ACTION_SLTP,
                "position": ticket,
                "sl": new_sl,
                "tp": new_tp
            }
            
            result = mt5.order_send(request)
            
            if result is None:
                return False
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"[POSITION MANAGER] Failed to modify {ticket}: {result.retcode} - {result.comment}")
                return False
            
            return True
            
        except Exception as e:
            print(f"[POSITION MANAGER] Error modifying {ticket}: {e}")
            return False
    
    def _partial_close(self, ticket: int, volume: float, symbol: str, position_type: str) -> bool:
        """Partially close a position"""
        try:
            # Get current position
            position = None
            for pos in mt5.positions_get():
                if pos.ticket == ticket:
                    position = pos
                    break
            
            if position is None:
                return False
            
            # Create close request
            order_type = mt5.ORDER_TYPE_SELL if position_type == "BUY" else mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).bid if position_type == "BUY" else mt5.symbol_info_tick(symbol).ask
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 123456,
                "comment": f"Partial Close",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result is None:
                return False
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"[POSITION MANAGER] Failed to partial close {ticket}: {result.retcode}")
                return False
            
            return True
            
        except Exception as e:
            print(f"[POSITION MANAGER] Error partial closing {ticket}: {e}")
            return False
    
    def _close_position(self, ticket: int, symbol: str, position_type: str) -> bool:
        """Fully close a position"""
        try:
            # Get current position
            position = None
            for pos in mt5.positions_get():
                if pos.ticket == ticket:
                    position = pos
                    break
            
            if position is None:
                return False
            
            # Create close request
            order_type = mt5.ORDER_TYPE_SELL if position_type == "BUY" else mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(symbol).bid if position_type == "BUY" else mt5.symbol_info_tick(symbol).ask
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": position.volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": 20,
                "magic": 123456,
                "comment": f"Reversal Exit",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result is None:
                return False
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"[POSITION MANAGER] Failed to close {ticket}: {result.retcode}")
                return False
            
            return True
            
        except Exception as e:
            print(f"[POSITION MANAGER] Error closing {ticket}: {e}")
            return False

