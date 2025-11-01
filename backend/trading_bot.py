"""
Trading Bot Core Logic
Simplified version integrated with backend
"""
import asyncio
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import pickle
import os


class TradingBot:
    """Core trading bot logic"""
    
    def __init__(self, user_id: str, mt5_account: str, mt5_password: str, mt5_server: str, risk_settings: dict):
        self.user_id = user_id
        self.mt5_account = mt5_account
        self.mt5_password = mt5_password
        self.mt5_server = mt5_server
        
        # Risk settings from user
        self.max_risk_per_trade = risk_settings.get('max_risk_per_trade', 0.75)
        self.max_daily_loss = risk_settings.get('max_daily_loss', 8.0)
        self.max_positions = risk_settings.get('max_positions', 5)
        self.min_confidence = risk_settings.get('min_confidence', 40.0)
        
        # Trading symbols
        self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']
        
        # Load models
        self.models = {}
        self._load_models()
    
    def _load_models(self):
        """Load ML models for each symbol"""
        models_dir = '../models'  # Relative to backend folder
        
        for symbol in self.symbols:
            # Find V3 Ultimate model
            v3_files = [f for f in os.listdir(models_dir) 
                       if f.startswith(symbol) and 'ultimate_v3' in f.lower() and f.endswith('.pkl')]
            
            if v3_files:
                latest_model = sorted(v3_files)[-1]
                model_path = os.path.join(models_dir, latest_model)
                
                try:
                    with open(model_path, 'rb') as f:
                        self.models[symbol] = pickle.load(f)
                    print(f"✅ Loaded model for {symbol}: {latest_model}")
                except Exception as e:
                    print(f"⚠️  Could not load model for {symbol}: {e}")
    
    async def scan_for_signals(self) -> List[Dict]:
        """
        Scan all symbols for trading signals
        Simplified version - returns basic signals
        """
        signals = []
        
        for symbol in self.symbols:
            try:
                # Get current market data
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 100)
                
                if rates is None or len(rates) < 50:
                    continue
                
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                # Calculate basic indicators
                df['sma_20'] = df['close'].rolling(20).mean()
                df['sma_50'] = df['close'].rolling(50).mean()
                df['rsi'] = self._calculate_rsi(df['close'], 14)
                
                # Simple signal logic (can be enhanced with ML models)
                current_price = df['close'].iloc[-1]
                sma_20 = df['sma_20'].iloc[-1]
                sma_50 = df['sma_50'].iloc[-1]
                rsi = df['rsi'].iloc[-1]
                
                # Buy signal: SMA 20 crosses above SMA 50, RSI < 70
                if sma_20 > sma_50 and rsi < 70:
                    signal = self._create_buy_signal(symbol, current_price, df)
                    if signal:
                        signals.append(signal)
                
                # Sell signal: SMA 20 crosses below SMA 50, RSI > 30
                elif sma_20 < sma_50 and rsi > 30:
                    signal = self._create_sell_signal(symbol, current_price, df)
                    if signal:
                        signals.append(signal)
                
            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue
        
        return signals
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _create_buy_signal(self, symbol: str, current_price: float, df: pd.DataFrame) -> Optional[Dict]:
        """Create BUY signal"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # Calculate SL and TP
        sl = current_price - (2 * atr)
        tp = current_price + (3 * atr)
        
        # Calculate position size
        lot_size = self._calculate_lot_size(symbol, current_price, sl)
        
        if lot_size == 0:
            return None
        
        return {
            'symbol': symbol,
            'direction': 'BUY',
            'entry_price': current_price,
            'stop_loss': sl,
            'take_profit': tp,
            'lot_size': lot_size,
            'confidence': 0.65,  # Default confidence
            'timestamp': datetime.utcnow()
        }
    
    def _create_sell_signal(self, symbol: str, current_price: float, df: pd.DataFrame) -> Optional[Dict]:
        """Create SELL signal"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # Calculate SL and TP
        sl = current_price + (2 * atr)
        tp = current_price - (3 * atr)
        
        # Calculate position size
        lot_size = self._calculate_lot_size(symbol, current_price, sl)
        
        if lot_size == 0:
            return None
        
        return {
            'symbol': symbol,
            'direction': 'SELL',
            'entry_price': current_price,
            'stop_loss': sl,
            'take_profit': tp,
            'lot_size': lot_size,
            'confidence': 0.65,
            'timestamp': datetime.utcnow()
        }
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]
        
        return atr if not pd.isna(atr) else 0.0
    
    def _calculate_lot_size(self, symbol: str, entry_price: float, sl_price: float) -> float:
        """Calculate lot size based on risk management"""
        account_info = mt5.account_info()
        
        if account_info is None:
            return 0.01  # Default minimum
        
        balance = account_info.balance
        risk_amount = balance * (self.max_risk_per_trade / 100.0)
        
        # Get symbol info
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            return 0.01
        
        # Calculate pip value
        point = symbol_info.point
        pip_value = point * 10  # Standard pip value
        
        # Calculate SL distance in pips
        sl_distance = abs(entry_price - sl_price) / pip_value
        
        if sl_distance == 0:
            return 0.01
        
        # Calculate lot size
        lot_size = risk_amount / (sl_distance * pip_value * symbol_info.trade_contract_size)
        
        # Round to valid lot size
        lot_size = round(lot_size, 2)
        
        # Min/Max lot size
        lot_size = max(symbol_info.volume_min, min(lot_size, symbol_info.volume_max))
        
        return lot_size
    
    async def place_trade(self, signal: Dict) -> Optional[Dict]:
        """Place a trade based on signal"""
        symbol = signal['symbol']
        direction = signal['direction']
        entry_price = signal['entry_price']
        sl = signal['stop_loss']
        tp = signal['take_profit']
        lot_size = signal['lot_size']
        
        # Create order request
        order_type = mt5.ORDER_TYPE_BUY if direction == 'BUY' else mt5.ORDER_TYPE_SELL
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot_size,
            "type": order_type,
            "price": entry_price,
            "sl": sl,
            "tp": tp,
            "deviation": 20,
            "magic": 123456,
            "comment": f"StarTrade Bot - {self.user_id[:8]}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Send order
        result = mt5.order_send(request)
        
        if result is None:
            print(f"❌ Order failed: No result")
            return None
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"❌ Order failed: {result.retcode} - {result.comment}")
            return None
        
        print(f"✅ Trade placed: {symbol} {direction} @ {entry_price:.5f}")
        
        # Return trade data for database
        return {
            'symbol': symbol,
            'direction': direction,
            'volume': lot_size,
            'entry_price': entry_price,
            'stop_loss': sl,
            'take_profit': tp,
            'mt5_ticket': result.order,
            'model_confidence': signal.get('confidence', 0.5),
            'timestamp': datetime.utcnow()
        }

