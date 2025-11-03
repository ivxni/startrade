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
        Scan all symbols for trading signals using ML models
        """
        signals = []
        
        for symbol in self.symbols:
            try:
                # Get current market data
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 200)
                
                if rates is None or len(rates) < 100:
                    continue
                
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                # Calculate technical indicators for ML model
                df = self._calculate_features(df)
                
                # Skip if not enough data
                if len(df) < 50:
                    continue
                
                # Get ML model prediction (if available)
                if symbol in self.models:
                    prediction, confidence = self._get_ml_prediction(symbol, df)
                    
                    # Only trade if confidence is above threshold
                    if confidence < (self.min_confidence / 100.0):
                        continue
                    
                    signal_direction = 'BUY' if prediction == 1 else 'SELL'
                else:
                    # Fallback: Use technical analysis if no ML model
                    signal_direction, confidence = self._get_technical_signal(df)
                    
                    if signal_direction is None or confidence < 0.5:
                        continue
                
                current_price = df['close'].iloc[-1]
                
                # Calculate entry, SL, TP based on direction
                if signal_direction == 'BUY':
                    signal = self._create_buy_signal(symbol, current_price, df, confidence)
                    if signal:
                        signals.append(signal)
                elif signal_direction == 'SELL':
                    signal = self._create_sell_signal(symbol, current_price, df, confidence)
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
    
    def _create_buy_signal(self, symbol: str, current_price: float, df: pd.DataFrame, confidence: float) -> Optional[Dict]:
        """Create BUY signal with proper risk management"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # Calculate SL and TP based on ATR (tighter stops for risk management)
        sl = current_price - (1.5 * atr)  # Reduced from 2x to 1.5x
        tp = current_price + (2.5 * atr)  # Reduced from 3x to 2.5x (better R:R)
        
        # Calculate position size based on risk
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
            'confidence': confidence,
            'timestamp': datetime.utcnow()
        }
    
    def _create_sell_signal(self, symbol: str, current_price: float, df: pd.DataFrame, confidence: float) -> Optional[Dict]:
        """Create SELL signal with proper risk management"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # Calculate SL and TP based on ATR (tighter stops for risk management)
        sl = current_price + (1.5 * atr)  # Reduced from 2x to 1.5x
        tp = current_price - (2.5 * atr)  # Reduced from 3x to 2.5x (better R:R)
        
        # Calculate position size based on risk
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
            'confidence': confidence,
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
        """Calculate lot size based on risk management AND available margin"""
        account_info = mt5.account_info()
        
        if account_info is None:
            return 0.01  # Default minimum
        
        balance = account_info.balance
        free_margin = account_info.margin_free
        equity = account_info.equity
        
        # Get symbol info
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            return 0.01
        
        # === STEP 1: Calculate based on RISK ===
        risk_amount = balance * (self.max_risk_per_trade / 100.0)
        
        # Calculate pip value
        point = symbol_info.point
        pip_value = point * 10  # Standard pip value
        
        # Calculate SL distance in pips
        sl_distance = abs(entry_price - sl_price) / pip_value
        
        if sl_distance == 0:
            return 0.01
        
        # Calculate lot size based on risk
        risk_based_lot = risk_amount / (sl_distance * pip_value * symbol_info.trade_contract_size)
        
        # === STEP 2: Calculate MAX LOT based on FREE MARGIN ===
        # Keep at least 30% of free margin available after trade
        margin_safety_factor = 0.30
        usable_margin = free_margin * (1 - margin_safety_factor)
        
        # Estimate required margin for 1 lot
        # For forex pairs: roughly 1:100 leverage means $1000 margin per 1 lot
        # For gold (XAUUSD): roughly $2000-3000 margin per 1 lot
        if 'XAU' in symbol or 'GOLD' in symbol:
            estimated_margin_per_lot = 2500  # Gold requires more margin
        else:
            estimated_margin_per_lot = 1000  # Forex pairs
        
        # Calculate max lot based on available margin
        margin_based_max_lot = usable_margin / estimated_margin_per_lot
        
        # === STEP 3: Use the SMALLER of the two ===
        lot_size = min(risk_based_lot, margin_based_max_lot)
        
        # Round to valid lot size
        lot_size = round(lot_size, 2)
        
        # Min/Max lot size
        lot_size = max(symbol_info.volume_min, min(lot_size, symbol_info.volume_max))
        
        # === LOGGING ===
        print(f"💰 Lot Size Calculation for {symbol}:")
        print(f"   Balance: ${balance:.2f} | Free Margin: ${free_margin:.2f} | Equity: ${equity:.2f}")
        print(f"   Risk-based lot: {risk_based_lot:.3f} | Margin-based max: {margin_based_max_lot:.3f}")
        print(f"   ✅ Final lot size: {lot_size:.2f} (uses {lot_size * estimated_margin_per_lot:.2f} margin)")
        
        return lot_size
    
    def _calculate_today_profit(self) -> float:
        """Calculate today's profit/loss"""
        from datetime import datetime, timedelta
        
        # Get today's deals
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        deals = mt5.history_deals_get(today_start, datetime.now())
        
        if not deals:
            return 0.0
        
        total_profit = sum(deal.profit for deal in deals if deal.entry == mt5.DEAL_ENTRY_OUT)
        return total_profit
    
    async def place_trade(self, signal: Dict) -> Optional[Dict]:
        """Place a trade based on signal"""
        # ===== CRITICAL RISK CHECKS =====
        
        # 1. Check max positions limit
        positions = mt5.positions_get()
        if positions and len(positions) >= self.max_positions:
            print(f"⚠️ Max positions reached ({len(positions)}/{self.max_positions})")
            return None
        
        # 2. Check account info (margin, balance)
        account_info = mt5.account_info()
        if account_info is None:
            print(f"❌ Cannot get account info")
            return None
        
        # 3. Check free margin (warn if very low, but don't block - lot size will be adjusted)
        margin_level = (account_info.equity / account_info.margin * 100) if account_info.margin > 0 else 999
        if margin_level < 150:  # Less than 150% margin level is dangerous
            print(f"⚠️ WARNING: Low margin level: {margin_level:.0f}% (Free: ${account_info.margin_free:.2f})")
            print(f"   Trade will use REDUCED lot size to protect account!")
        
        # Block only if margin level is critically low (under 120%)
        if margin_level < 120:
            print(f"❌ BLOCKED: Margin level too low ({margin_level:.0f}%) - Cannot open new positions!")
            return None
        
        # 4. Check daily loss limit
        today_profit = self._calculate_today_profit()
        if today_profit < 0 and abs(today_profit) >= (account_info.balance * (self.max_daily_loss / 100)):
            print(f"⚠️ Daily loss limit reached: ${today_profit:.2f}")
            return None
        
        print(f"✅ Risk checks passed: {len(positions) if positions else 0}/{self.max_positions} positions, Free margin: ${account_info.margin_free:.2f}")
        
        # ===== PLACE TRADE =====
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
    
    def _calculate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators for ML model"""
        # Basic indicators
        df['sma_20'] = df['close'].rolling(20).mean()
        df['sma_50'] = df['close'].rolling(50).mean()
        df['ema_12'] = df['close'].ewm(span=12).mean()
        df['ema_26'] = df['close'].ewm(span=26).mean()
        df['rsi'] = self._calculate_rsi(df['close'], 14)
        
        # MACD
        df['macd'] = df['ema_12'] - df['ema_26']
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(20).mean()
        df['bb_std'] = df['close'].rolling(20).std()
        df['bb_upper'] = df['bb_middle'] + (2 * df['bb_std'])
        df['bb_lower'] = df['bb_middle'] - (2 * df['bb_std'])
        
        # ATR
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df['atr'] = tr.rolling(14).mean()
        
        return df
    
    def _get_ml_prediction(self, symbol: str, df: pd.DataFrame) -> tuple:
        """Get ML model prediction"""
        try:
            model = self.models[symbol]
            
            # Prepare features (last candle)
            features = df[[
                'sma_20', 'sma_50', 'ema_12', 'ema_26', 'rsi',
                'macd', 'macd_signal', 'bb_upper', 'bb_lower', 'atr'
            ]].iloc[-1].values.reshape(1, -1)
            
            # Get prediction and probability
            prediction = model.predict(features)[0]
            proba = model.predict_proba(features)[0]
            confidence = max(proba)
            
            return prediction, confidence
            
        except Exception as e:
            print(f"❌ ML prediction error for {symbol}: {e}")
            return 0, 0.0
    
    def _get_technical_signal(self, df: pd.DataFrame) -> tuple:
        """Fallback: Get signal from technical analysis"""
        try:
            current_price = df['close'].iloc[-1]
            sma_20 = df['sma_20'].iloc[-1]
            sma_50 = df['sma_50'].iloc[-1]
            rsi = df['rsi'].iloc[-1]
            macd = df['macd'].iloc[-1]
            macd_signal = df['macd_signal'].iloc[-1]
            
            # Buy signal: Multiple confirmations
            buy_signals = 0
            if sma_20 > sma_50:
                buy_signals += 1
            if rsi < 70 and rsi > 30:
                buy_signals += 1
            if macd > macd_signal:
                buy_signals += 1
            if current_price > df['bb_lower'].iloc[-1] and current_price < df['bb_upper'].iloc[-1]:
                buy_signals += 1
            
            # Sell signal: Multiple confirmations
            sell_signals = 0
            if sma_20 < sma_50:
                sell_signals += 1
            if rsi > 30 and rsi < 70:
                sell_signals += 1
            if macd < macd_signal:
                sell_signals += 1
            if current_price < df['bb_upper'].iloc[-1] and current_price > df['bb_lower'].iloc[-1]:
                sell_signals += 1
            
            # Need at least 3 out of 4 confirmations
            if buy_signals >= 3:
                confidence = buy_signals / 4.0
                return 'BUY', confidence
            elif sell_signals >= 3:
                confidence = sell_signals / 4.0
                return 'SELL', confidence
            else:
                return None, 0.0
                
        except Exception as e:
            print(f"❌ Technical analysis error: {e}")
            return None, 0.0

