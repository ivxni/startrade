"""
MT5 Connector for BlackBull Markets
Handles connection, order execution, and position management
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from utils import TradingLogger


class MT5Connector:
    """
    MetaTrader 5 Connection Manager
    
    Handles all MT5 operations:
    - Connect/Disconnect
    - Place Orders (Market, Pending)
    - Manage Positions (Close, Modify)
    - Get Account Info
    - Get Market Data
    """
    
    def __init__(self, account: int, password: str, server: str, demo: bool = True):
        """
        Initialize MT5 Connector
        
        Args:
            account: MT5 account number
            password: MT5 account password
            server: MT5 server (e.g., 'BlackBull-Demo' or 'BlackBull-Live')
            demo: True for demo account, False for live (SAFETY!)
        """
        self.logger = TradingLogger("mt5_connector").get_logger()
        
        self.account = account
        self.password = password
        self.server = server
        self.demo = demo
        self.connected = False
        
        # Safety settings
        self.max_slippage = 20  # Max 2 pips slippage
        self.magic_number = 123456  # Unique identifier for bot trades
        
        if not demo:
            self.logger.warning("="*80)
            self.logger.warning("⚠️⚠️⚠️ LIVE ACCOUNT MODE ACTIVE! ⚠️⚠️⚠️")
            self.logger.warning("⚠️⚠️⚠️ TRADING WITH REAL MONEY! ⚠️⚠️⚠️")
            self.logger.warning("="*80)
    
    def connect(self) -> bool:
        """
        Connect to MT5 terminal
        
        Returns:
            True if successful, False otherwise
        """
        # Initialize MT5
        if not mt5.initialize():
            self.logger.error("MT5 initialize() failed")
            self.logger.error(f"Error: {mt5.last_error()}")
            return False
        
        self.logger.info("MT5 initialized successfully")
        
        # Login to account
        authorized = mt5.login(self.account, password=self.password, server=self.server)
        
        if not authorized:
            self.logger.error("Failed to connect to account")
            self.logger.error(f"Error: {mt5.last_error()}")
            mt5.shutdown()
            return False
        
        self.connected = True
        
        # Get account info
        account_info = mt5.account_info()
        if account_info is None:
            self.logger.error("Failed to get account info")
            return False
        
        account_type = "DEMO" if self.demo else "LIVE"
        
        self.logger.info("="*80)
        self.logger.info(f"CONNECTED TO MT5 ({account_type} ACCOUNT)")
        self.logger.info("="*80)
        self.logger.info(f"Account: {self.account}")
        self.logger.info(f"Server: {self.server}")
        self.logger.info(f"Name: {account_info.name}")
        self.logger.info(f"Balance: ${account_info.balance:.2f}")
        self.logger.info(f"Equity: ${account_info.equity:.2f}")
        self.logger.info(f"Leverage: 1:{account_info.leverage}")
        self.logger.info(f"Currency: {account_info.currency}")
        self.logger.info("="*80)
        
        return True
    
    def disconnect(self):
        """Disconnect from MT5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            self.logger.info("Disconnected from MT5")
    
    def get_account_info(self) -> Optional[Dict]:
        """
        Get current account information
        
        Returns:
            Dictionary with account info or None
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        account_info = mt5.account_info()
        if account_info is None:
            return None
        
        return {
            'balance': account_info.balance,
            'equity': account_info.equity,
            'margin': account_info.margin,
            'free_margin': account_info.margin_free,
            'margin_level': account_info.margin_level,
            'profit': account_info.profit,
            'leverage': account_info.leverage
        }
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict]:
        """
        Get symbol information
        
        Args:
            symbol: Symbol name (e.g., 'EURUSD')
            
        Returns:
            Dictionary with symbol info or None
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Select symbol
        if not mt5.symbol_select(symbol, True):
            self.logger.error(f"Failed to select symbol {symbol}")
            return None
        
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            self.logger.error(f"Failed to get symbol info for {symbol}")
            return None
        
        return {
            'name': symbol_info.name,
            'bid': symbol_info.bid,
            'ask': symbol_info.ask,
            'spread': symbol_info.spread,
            'point': symbol_info.point,
            'digits': symbol_info.digits,
            'volume_min': symbol_info.volume_min,
            'volume_max': symbol_info.volume_max,
            'volume_step': symbol_info.volume_step,
            'trade_mode': symbol_info.trade_mode
        }
    
    def get_ohlc_data(self, symbol: str, timeframe: str = '5m', bars: int = 200) -> Optional[pd.DataFrame]:
        """
        Get OHLC data from MT5
        
        Args:
            symbol: Symbol name (e.g., 'EURUSD')
            timeframe: Timeframe ('1m', '5m', '15m', '1h', '4h', '1d')
            bars: Number of bars to fetch
            
        Returns:
            DataFrame with OHLC data or None
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Map timeframe string to MT5 constant
        timeframe_map = {
            '1m': mt5.TIMEFRAME_M1,
            '5m': mt5.TIMEFRAME_M5,
            '15m': mt5.TIMEFRAME_M15,
            '30m': mt5.TIMEFRAME_M30,
            '1h': mt5.TIMEFRAME_H1,
            '4h': mt5.TIMEFRAME_H4,
            '1d': mt5.TIMEFRAME_D1
        }
        
        if timeframe not in timeframe_map:
            self.logger.error(f"Invalid timeframe: {timeframe}")
            return None
        
        mt5_timeframe = timeframe_map[timeframe]
        
        # Get rates
        rates = mt5.copy_rates_from_pos(symbol, mt5_timeframe, 0, bars)
        
        if rates is None or len(rates) == 0:
            self.logger.error(f"Failed to get rates for {symbol}")
            self.logger.error(f"MT5 Error: {mt5.last_error()}")
            return None
        
        # Convert to DataFrame
        df = pd.DataFrame(rates)
        
        # Convert time to datetime
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        df.index.name = 'timestamp'
        
        # Rename columns to match our standard format
        df.rename(columns={
            'open': 'open',
            'high': 'high',
            'low': 'low',
            'close': 'close',
            'tick_volume': 'volume'
        }, inplace=True)
        
        # Keep only OHLCV columns
        df = df[['open', 'high', 'low', 'close', 'volume']]
        
        self.logger.debug(f"Fetched {len(df)} bars for {symbol} ({timeframe})")
        
        return df
    
    def calculate_lot_size(
        self,
        symbol: str,
        risk_amount: float,
        stop_loss_pips: float
    ) -> float:
        """
        Calculate position size based on risk
        
        Args:
            symbol: Symbol name
            risk_amount: Amount to risk in account currency
            stop_loss_pips: Stop loss distance in pips
            
        Returns:
            Lot size
        """
        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            return 0.01  # Minimum lot
        
        # For forex: 1 lot = 100,000 units
        # 1 pip = 0.0001 for most pairs (0.001 for JPY pairs)
        pip_value = 10.0  # For 1 standard lot
        
        # Calculate lot size
        lot_size = risk_amount / (stop_loss_pips * pip_value)
        
        # Round to volume step
        volume_step = symbol_info['volume_step']
        lot_size = round(lot_size / volume_step) * volume_step
        
        # Clamp to min/max
        lot_size = max(symbol_info['volume_min'], lot_size)
        lot_size = min(symbol_info['volume_max'], lot_size)
        
        return lot_size
    
    def place_order(
        self,
        symbol: str,
        order_type: str,  # 'buy' or 'sell'
        volume: float,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
        comment: str = "AI Bot"
    ) -> Optional[int]:
        """
        Place market order
        
        Args:
            symbol: Symbol name (e.g., 'EURUSD')
            order_type: 'buy' or 'sell'
            volume: Lot size
            stop_loss: Stop loss price (optional)
            take_profit: Take profit price (optional)
            comment: Order comment
            
        Returns:
            Order ticket number if successful, None otherwise
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return None
        
        # Get symbol info
        symbol_info = self.get_symbol_info(symbol)
        if symbol_info is None:
            return None
        
        # Determine order type
        if order_type.lower() == 'buy':
            order_type_mt5 = mt5.ORDER_TYPE_BUY
            price = symbol_info['ask']
        else:
            order_type_mt5 = mt5.ORDER_TYPE_SELL
            price = symbol_info['bid']
        
        # Prepare request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type_mt5,
            "price": price,
            "deviation": self.max_slippage,
            "magic": self.magic_number,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Add SL/TP if provided
        if stop_loss is not None:
            request["sl"] = stop_loss
        if take_profit is not None:
            request["tp"] = take_profit
        
        # Log trade
        self.logger.info("="*80)
        self.logger.info(f"PLACING ORDER: {order_type.upper()} {symbol}")
        self.logger.info(f"Volume: {volume} lots")
        self.logger.info(f"Price: {price:.5f}")
        if stop_loss:
            self.logger.info(f"Stop Loss: {stop_loss:.5f}")
        if take_profit:
            self.logger.info(f"Take Profit: {take_profit:.5f}")
        self.logger.info("="*80)
        
        # Send order
        result = mt5.order_send(request)
        
        if result is None:
            self.logger.error("Order send failed - no result")
            return None
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Order failed: {result.comment}")
            self.logger.error(f"Retcode: {result.retcode}")
            return None
        
        self.logger.info(f"[SUCCESS] Order placed! Ticket: {result.order}")
        self.logger.info(f"Volume: {result.volume} lots @ {result.price:.5f}")
        
        return result.order
    
    def close_position(self, ticket: int) -> bool:
        """
        Close position by ticket
        
        Args:
            ticket: Position ticket number
            
        Returns:
            True if successful, False otherwise
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return False
        
        # Get position
        position = mt5.positions_get(ticket=ticket)
        if position is None or len(position) == 0:
            self.logger.error(f"Position {ticket} not found")
            return False
        
        position = position[0]
        
        # Determine close type (opposite of open)
        if position.type == mt5.ORDER_TYPE_BUY:
            close_type = mt5.ORDER_TYPE_SELL
            price = mt5.symbol_info_tick(position.symbol).bid
        else:
            close_type = mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(position.symbol).ask
        
        # Prepare close request
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": position.symbol,
            "volume": position.volume,
            "type": close_type,
            "position": ticket,
            "price": price,
            "deviation": self.max_slippage,
            "magic": self.magic_number,
            "comment": "AI Bot Close",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        self.logger.info(f"Closing position {ticket}...")
        
        # Send close order
        result = mt5.order_send(request)
        
        if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
            self.logger.error(f"Failed to close position {ticket}")
            if result:
                self.logger.error(f"Retcode: {result.retcode}, Comment: {result.comment}")
            return False
        
        self.logger.info(f"[SUCCESS] Position {ticket} closed @ {result.price:.5f}")
        return True
    
    def get_positions(self) -> List[Dict]:
        """
        Get all open positions
        
        Returns:
            List of position dictionaries
        """
        if not self.connected:
            self.logger.error("Not connected to MT5")
            return []
        
        positions = mt5.positions_get()
        if positions is None:
            return []
        
        result = []
        for pos in positions:
            # Only get positions opened by this bot (magic number)
            if pos.magic == self.magic_number:
                result.append({
                    'ticket': pos.ticket,
                    'symbol': pos.symbol,
                    'type': 'BUY' if pos.type == mt5.ORDER_TYPE_BUY else 'SELL',
                    'volume': pos.volume,
                    'open_price': pos.price_open,
                    'current_price': pos.price_current,
                    'sl': pos.sl,
                    'tp': pos.tp,
                    'profit': pos.profit,
                    'open_time': datetime.fromtimestamp(pos.time)
                })
        
        return result
    
    def modify_position(
        self,
        ticket: int,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> bool:
        """
        Modify position SL/TP
        
        Args:
            ticket: Position ticket
            stop_loss: New stop loss (None = no change)
            take_profit: New take profit (None = no change)
            
        Returns:
            True if successful
        """
        if not self.connected:
            return False
        
        position = mt5.positions_get(ticket=ticket)
        if position is None or len(position) == 0:
            return False
        
        position = position[0]
        
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": position.symbol,
            "position": ticket,
            "sl": stop_loss if stop_loss else position.sl,
            "tp": take_profit if take_profit else position.tp,
        }
        
        result = mt5.order_send(request)
        
        if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:
            return False
        
        self.logger.info(f"Position {ticket} modified - SL: {stop_loss}, TP: {take_profit}")
        return True


if __name__ == "__main__":
    print("="*80)
    print("MT5 CONNECTOR FOR BLACKBULL MARKETS")
    print("="*80)
    print("\nFeatures:")
    print("  [X] Connect to MT5 terminal")
    print("  [X] Place market orders")
    print("  [X] Manage positions")
    print("  [X] Auto calculate lot sizes")
    print("  [X] Get account & market data")
    print("  [X] Demo & Live account support")
    print("\nUsage:")
    print("  from mt5_connector import MT5Connector")
    print("  mt5 = MT5Connector(account, password, server, demo=True)")
    print("  mt5.connect()")
    print("="*80)

