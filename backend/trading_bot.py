"""
Trading Bot Core Logic
Uses the advanced Hybrid Scalping Strategy from src/
NOTE: This bot is designed to run on Windows (with MT5) in the Electron app, not on the server!
"""
import asyncio
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import pickle
import os
import sys
from trading_sessions import is_optimal_time_for_symbol, get_symbol_priority, get_active_symbols

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 not available (not on Windows). Trading bot will not function.")

# Add src/ and project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from hybrid_scalping_strategy import HybridScalpingStrategy
    from ultimate_features_v3 import UltimateFeatureEngineerV3
    ADVANCED_BOT_AVAILABLE = True
    print("[OK] Advanced Hybrid Scalping Strategy loaded!")
except Exception as e:
    # Advanced bot not available (modules removed during cleanup)
    # This is expected - we use Production Models instead
    ADVANCED_BOT_AVAILABLE = False

# Try to load production model loader
try:
    from production_model_loader import ProductionModelLoader
    from production_feature_engineer import ProductionFeatureEngineer
    PRODUCTION_MODELS_AVAILABLE = True
    print("[OK] Production models available!")
except Exception as e:
    print(f"[INFO] Production models not available: {e}")
    PRODUCTION_MODELS_AVAILABLE = False


class TradingBot:
    """Core trading bot logic"""
    
    def __init__(self, user_id: str, mt5_account: str, mt5_password: str, mt5_server: str, risk_settings: dict, symbols: list = None):
        self.user_id = user_id
        self.mt5_account = mt5_account
        self.mt5_password = mt5_password
        self.mt5_server = mt5_server
        
        # Risk settings from user
        self.max_risk_per_trade = risk_settings.get('max_risk_per_trade', 0.75)
        self.max_daily_loss = risk_settings.get('max_daily_loss', 8.0)
        self.max_positions = risk_settings.get('max_positions', 5)
        self.min_confidence = risk_settings.get('min_confidence', 40.0)
        
        # Trading symbols (from frontend or default all)
        self.symbols = symbols if symbols else ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
        print(f"🎯 Bot will trade ONLY these symbols: {', '.join(self.symbols)}")
        
        # Trade cooldown tracker (prevent overtrading same symbol)
        self.last_trade_time = {}  # {symbol: datetime}
        self.cooldown_minutes = 5  # Wait 5 minutes between trades of same symbol
        
        # Load models and initialize advanced bot if available
        self.models = {}
        self.hybrid_strategy = None
        self.production_loader = None
        self.production_engineer = None
        
        # Try production models first (NEW!)
        if PRODUCTION_MODELS_AVAILABLE:
            self._init_production_models()
        elif ADVANCED_BOT_AVAILABLE:
            self._init_advanced_bot()
        else:
            self._load_models()
    
    def _init_production_models(self):
        """Initialize NEW production models (trained with TRAIN_PRODUCTION_MODELS.py)"""
        print("\n" + "="*80)
        print("[PRODUCTION] INITIALIZING PRODUCTION MODELS")
        print("="*80)
        
        try:
            # Initialize production model loader
            models_dir = os.path.join(os.path.dirname(__file__), '..', 'models', 'production')
            self.production_loader = ProductionModelLoader(models_dir)
            
            # Load models for our symbols
            loaded_models = self.production_loader.load_all_symbols(self.symbols)
            
            if not loaded_models:
                print("[ERROR] No production models could be loaded")
                print("[FALLBACK] Trying advanced bot...")
                if ADVANCED_BOT_AVAILABLE:
                    self._init_advanced_bot()
                else:
                    self._load_models()
                return
            
            # Initialize feature engineer
            self.production_engineer = ProductionFeatureEngineer()
            
            print(f"\n[SUCCESS] PRODUCTION BOT READY!")
            print(f"   - {len(loaded_models)} production models loaded")
            print(f"   - Using Production Feature Engineering (223 features)")
            print(f"   - Average accuracy: {np.mean([m['results']['accuracies'][m['results']['best_model']] for m in loaded_models.values()])*100:.1f}%")
            print("="*80 + "\n")
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize production models: {e}")
            import traceback
            traceback.print_exc()
            print("[FALLBACK] Trying advanced bot...")
            if ADVANCED_BOT_AVAILABLE:
                self._init_advanced_bot()
            else:
                self._load_models()
    
    def _get_production_signal(self, df: pd.DataFrame, symbol: str) -> Optional[Dict]:
        """Generate signal using production models"""
        try:
            # Add production features
            df_features = self.production_engineer.create_all_features(df.copy(), symbol=symbol)
            
            # Get last row as features for prediction
            features_df = df_features.iloc[[-1]]
            
            # Get prediction
            prediction, confidence = self.production_loader.predict(symbol, features_df)
            
            # Map prediction to action
            # 0 = HOLD, 1 = BUY, 2 = SELL
            action_map = {0: 'HOLD', 1: 'BUY', 2: 'SELL'}
            action = action_map.get(prediction, 'HOLD')
            
            if action == 'HOLD':
                return None
                
            return {
                'action': action,
                'confidence': confidence,
                'reason': f'Production Model ({self.production_loader.training_results[symbol]["best_model"]})'
            }
            
        except Exception as e:
            print(f"[ERROR] Production signal failed for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _init_advanced_bot(self):
        """Initialize the advanced Hybrid Scalping Strategy"""
        print("\n" + "="*80)
        print("[ADVANCED] INITIALIZING HYBRID SCALPING STRATEGY")
        print("="*80)
        
        models_dir = '../models'
        abs_models_dir = os.path.abspath(models_dir)
        
        # Build models dictionary for all symbols
        models_dict = {}
        all_files = os.listdir(abs_models_dir)
        
        for symbol in self.symbols:
            # Find latest model (prefer scalping_5m, fallback to ultimate_v3)
            scalping_files = [f for f in all_files
                            if f.startswith(symbol) and 'scalping_5m' in f.lower() and f.endswith('.pkl')]
            v3_files = [f for f in all_files
                       if f.startswith(symbol) and 'ultimate_v3' in f.lower() and f.endswith('.pkl')]
            
            model_files = scalping_files if scalping_files else v3_files
            
            if model_files:
                latest_model = sorted(model_files)[-1]
                model_path = os.path.join(abs_models_dir, latest_model)
                models_dict[symbol] = model_path
                print(f"✅ Found model for {symbol}: {latest_model}")
        
        # Initialize Hybrid Strategy with all models
        try:
            # Load full config from config.yaml
            import yaml
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')
            
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    full_config = yaml.safe_load(f)
                print(f"📄 Loaded config from: {config_path}")
            else:
                print(f"⚠️  Config not found at {config_path}, using defaults")
                full_config = {}
            
            # Override with user risk settings
            full_config['max_risk_per_trade'] = self.max_risk_per_trade
            full_config['max_daily_loss'] = self.max_daily_loss
            full_config['max_positions'] = self.max_positions
            full_config['min_confidence'] = self.min_confidence / 100.0
            
            self.hybrid_strategy = HybridScalpingStrategy(
                models_dict=models_dict,
                config=full_config
            )
            
            print(f"\n🎯 ADVANCED BOT READY!")
            print(f"   - {len(models_dict)} ML models loaded")
            print(f"   - Using Ultimate Feature Engineering V3")
            print(f"   - Hybrid Scalping Strategy active")
            print("="*80 + "\n")
            
        except Exception as e:
            print(f"❌ Error initializing advanced bot: {e}")
            import traceback
            traceback.print_exc()
            print("⚠️ Falling back to simple strategy...")
            self.hybrid_strategy = None
            self._load_models()
    
    def _load_models(self):
        """Load ML models for each symbol"""
        models_dir = '../models'  # Relative to backend folder
        
        # Get absolute path
        abs_models_dir = os.path.abspath(models_dir)
        print(f"🔍 Looking for models in: {abs_models_dir}")
        
        if not os.path.exists(abs_models_dir):
            print(f"❌ Models directory not found: {abs_models_dir}")
            return
        
        all_files = os.listdir(abs_models_dir)
        print(f"📂 Found {len(all_files)} total files in models directory")
        
        for symbol in self.symbols:
            print(f"🔍 Loading model for {symbol}...")
            
            # Find latest model (prefer scalping_5m, fallback to ultimate_v3)
            scalping_files = [f for f in all_files
                            if f.startswith(symbol) and 'scalping_5m' in f.lower() and f.endswith('.pkl')]
            v3_files = [f for f in all_files
                       if f.startswith(symbol) and 'ultimate_v3' in f.lower() and f.endswith('.pkl')]
            
            model_files = scalping_files if scalping_files else v3_files
            print(f"   Found {len(model_files)} model files for {symbol}")
            
            if model_files:
                latest_model = sorted(model_files)[-1]
                model_path = os.path.join(abs_models_dir, latest_model)
                print(f"   Loading: {latest_model}")
                
                try:
                    with open(model_path, 'rb') as f:
                        self.models[symbol] = pickle.load(f)
                    print(f"   ✅ SUCCESS: Loaded model for {symbol}")
                except Exception as e:
                    print(f"   ❌ ERROR loading {symbol}: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"   ⚠️  No v3 ultimate model found for {symbol}")
        
        print(f"\n📊 Total models loaded: {len(self.models)}/{len(self.symbols)}")
        print(f"   Loaded symbols: {list(self.models.keys())}")
    
    def _ensure_mt5_connection(self) -> bool:
        """
        Ensure MT5 is connected, reconnect if necessary
        Returns True if connected, False otherwise
        """
        # Check if MT5 is initialized
        terminal_info = mt5.terminal_info()
        if terminal_info is None:
            # MT5 not initialized - try to initialize and login
            print("⚠️  MT5 not initialized, attempting to reconnect...")
            mt5.shutdown()  # Clean shutdown first
            
            if not mt5.initialize():
                print("❌ Failed to initialize MT5")
                return False
            
            # Try to login
            authorized = mt5.login(
                int(self.mt5_account),
                password=self.mt5_password,
                server=self.mt5_server
            )
            
            if not authorized:
                error = mt5.last_error()
                print(f"❌ MT5 login failed: {error}")
                return False
            
            print("✅ MT5 reconnected successfully!")
            return True
        
        # MT5 is initialized, check if logged in
        account_info = mt5.account_info()
        if account_info is None:
            print("⚠️  Not logged into MT5, attempting to reconnect...")
            authorized = mt5.login(
                int(self.mt5_account),
                password=self.mt5_password,
                server=self.mt5_server
            )
            
            if not authorized:
                error = mt5.last_error()
                print(f"❌ MT5 login failed: {error}")
                return False
            
            print("✅ MT5 reconnected successfully!")
        
        return True
    
    async def scan_for_signals(self) -> List[Dict]:
        """
        Scan all symbols for trading signals using Advanced Hybrid Strategy or fallback
        """
        # CRITICAL: Ensure MT5 is connected before scanning!
        if not self._ensure_mt5_connection():
            print("❌ Cannot scan - MT5 not connected!")
            return []
        
        signals = []
        
        # Use Advanced Bot if available
        if self.hybrid_strategy:
            print("🤖 Using Advanced Hybrid Scalping Strategy for signal generation")
            return await self._scan_with_advanced_bot()
        
        # Fallback to simple strategy
        print("⚠️ Using simple fallback strategy")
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
    
    async def _scan_with_advanced_bot(self) -> List[Dict]:
        """Use the Advanced Hybrid Strategy to scan for signals"""
        signals = []
        
        print(f"\n{'='*80}")
        print(f"🔍 SCANNING {len(self.symbols)} SYMBOLS WITH AI MODELS")
        print(f"{'='*80}")
        
        # STEP 1: Load ALL MAJOR SYMBOLS for multi-asset correlations
        # V3 models need correlations with ALL major pairs, not just selected ones!
        all_major_symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD']
        multi_symbol_data = {}
        
        for sym in all_major_symbols:
            try:
                rates = mt5.copy_rates_from_pos(sym, mt5.TIMEFRAME_M5, 0, 500)
                if rates is not None and len(rates) >= 200:
                    multi_symbol_data[sym] = pd.DataFrame(rates)
                    multi_symbol_data[sym]['time'] = pd.to_datetime(multi_symbol_data[sym]['time'], unit='s')
                    multi_symbol_data[sym].set_index('time', inplace=True)
            except:
                pass
        
        print(f"✅ Loaded {len(multi_symbol_data)}/{len(all_major_symbols)} major pairs for correlation analysis\n")
        
        # STEP 2: Filter symbols by trading session
        active_symbols = []
        for symbol in self.symbols:
            is_optimal, reason = is_optimal_time_for_symbol(symbol)
            if is_optimal:
                active_symbols.append(symbol)
                print(f"✅ {symbol}: Active ({reason})")
            else:
                print(f"⏸️  {symbol}: Inactive ({reason})")
        
        if not active_symbols:
            print("\n⚠️  No symbols optimal for current trading session!")
            return []
        
        print(f"\n🎯 Trading {len(active_symbols)}/{len(self.symbols)} symbols in current session\n")
        
        # STEP 3: Scan each ACTIVE symbol with full multi-asset context
        for symbol in active_symbols:
            try:
                # Get current market data
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 500)  # More data for V3 features
                
                if rates is None:
                    error = mt5.last_error()
                    print(f"⚠️  {symbol}: MT5 error - {error}")
                    continue
                
                if len(rates) < 200:
                    print(f"⚠️  {symbol}: Insufficient data (got {len(rates)} bars, need 200+)")
                    continue
                
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                current_price = df['close'].iloc[-1]
                
                # FIX: Ensure volume column exists (Forex brokers often don't provide tick volume)
                if 'tick_volume' not in df.columns and 'real_volume' not in df.columns:
                    df['tick_volume'] = 0  # Add dummy volume if missing
                
                # Rename tick_volume to volume for consistency
                if 'tick_volume' in df.columns:
                    df['volume'] = df['tick_volume']
                elif 'real_volume' in df.columns:
                    df['volume'] = df['real_volume']
                else:
                    df['volume'] = 0
                
                print(f"\n📊 {symbol} @ ${current_price:.5f}")
                
                # Use Production Models if available, otherwise Hybrid Strategy
                if self.production_loader and self.production_engineer:
                    signal_data = self._get_production_signal(df, symbol)
                else:
                    # Use Hybrid Strategy to get signal WITH multi-symbol data!
                    signal_data = self.hybrid_strategy.generate_signal(
                        df, 
                        symbol=symbol,
                        multi_symbol_data=multi_symbol_data  # CRITICAL: Pass all symbols!
                    )
                
                if signal_data and signal_data.get('action') in ['BUY', 'SELL']:
                    confidence = signal_data.get('confidence', 0.5)
                    reason = signal_data.get('reason', 'UNKNOWN')
                    
                    # Log ML prediction details
                    print(f"   🤖 AI Model: {signal_data['action']} | Confidence: {confidence*100:.1f}%")
                    print(f"   📈 Reason: {reason}")
                    
                    # Check confidence threshold
                    if confidence < (self.min_confidence / 100.0):
                        print(f"   ❌ Rejected: Confidence {confidence*100:.1f}% < {self.min_confidence}% threshold")
                        continue
                    
                    # Create signal with proper SL/TP
                    if signal_data['action'] == 'BUY':
                        signal = self._create_buy_signal(symbol, current_price, df, confidence)
                    else:
                        signal = self._create_sell_signal(symbol, current_price, df, confidence)
                    
                    if signal:
                        signals.append(signal)
                        print(f"   ✅ SIGNAL GENERATED: {signal_data['action']} @ {current_price:.5f}")
                        print(f"      SL: {signal['stop_loss']:.5f} | TP: {signal['take_profit']:.5f} | Lot: {signal['lot_size']:.2f}")
                    else:
                        print(f"   ⚠️  Signal rejected by risk management")
                else:
                    print(f"   ⏸️  No signal (market not optimal)")
                
            except Exception as e:
                print(f"   ❌ Error scanning {symbol}: {e}")
                continue
        
        print(f"\n{'='*80}")
        print(f"📊 SCAN COMPLETE: {len(signals)} signal(s) found")
        print(f"{'='*80}\n")
        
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
        sl_distance = 1.5 * atr
        
        # CRITICAL: Cap SL distance based on symbol type!
        if 'XAU' in symbol or 'GOLD' in symbol:
            # Gold: Max 15 points SL (= $150 risk per 0.1 lot)
            max_sl_points = 15.0
            sl_distance = min(sl_distance, max_sl_points)
        elif 'JPY' in symbol:
            # JPY pairs: Max 30 pips SL
            max_sl_pips = 0.30  # 30 pips
            sl_distance = min(sl_distance, max_sl_pips)
        else:
            # Other forex: Max 0.003 (30 pips for most pairs)
            max_sl_distance = 0.003
            sl_distance = min(sl_distance, max_sl_distance)
        
        sl = current_price - sl_distance
        tp = current_price + (sl_distance * 2.0)  # 1:2 Risk/Reward
        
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
        sl_distance = 1.5 * atr
        
        # CRITICAL: Cap SL distance based on symbol type!
        if 'XAU' in symbol or 'GOLD' in symbol:
            # Gold: Max 15 points SL (= $150 risk per 0.1 lot)
            max_sl_points = 15.0
            sl_distance = min(sl_distance, max_sl_points)
        elif 'JPY' in symbol:
            # JPY pairs: Max 30 pips SL
            max_sl_pips = 0.30  # 30 pips
            sl_distance = min(sl_distance, max_sl_pips)
        else:
            # Other forex: Max 0.003 (30 pips for most pairs)
            max_sl_distance = 0.003
            sl_distance = min(sl_distance, max_sl_distance)
        
        sl = current_price + sl_distance
        tp = current_price - (sl_distance * 2.0)  # 1:2 Risk/Reward
        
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
        
        # === STEP 1: Calculate pip values (for validation later) ===
        point = symbol_info.point
        pip_value = point * 10  # Standard pip value
        sl_distance = abs(entry_price - sl_price) / pip_value
        
        if sl_distance == 0:
            return 0.01
        
        # === STEP 2: Calculate LOT based on FREE MARGIN (AGGRESSIVE) ===
        # Strategy: Use MORE margin when we have it, scale down only when running low!
        
        # Estimate required margin for 1 lot
        if 'XAU' in symbol or 'GOLD' in symbol:
            estimated_margin_per_lot = 2500  # Gold requires more margin
        else:
            estimated_margin_per_lot = 1000  # Forex pairs
        
        # Calculate FREE MARGIN PERCENTAGE (how much margin we have left)
        margin_level = (equity / account_info.margin * 100) if account_info.margin > 0 else 999
        free_margin_pct = (free_margin / balance * 100) if balance > 0 else 0
        
        # SAFE LOT SIZING based on RISK PERCENTAGE (not margin!)
        # Use max_risk_per_trade % of balance, divided by SL distance
        # This ensures we never risk more than user's configured risk per trade
        
        # Calculate risk amount in account currency
        risk_amount = balance * (self.max_risk_per_trade / 100.0)  # e.g. 1% of balance
        
        # Calculate lot size based on risk and SL distance
        # Formula: Lot = Risk Amount / (SL Distance in pips * Pip Value per lot)
        # For most forex pairs: 1 lot = $10/pip, 0.01 lot = $0.10/pip
        
        if 'XAU' in symbol or 'GOLD' in symbol:
            pip_value_per_lot = 1.0  # Gold: $1 per pip per lot
        elif 'JPY' in symbol:
            pip_value_per_lot = 10.0  # JPY pairs: $10 per pip per lot (at standard leverage)
        else:
            pip_value_per_lot = 10.0  # Standard forex: $10 per pip per lot
        
        # Calculate lot size based on risk
        risk_based_lot = risk_amount / (sl_distance * pip_value_per_lot)
        
        # Apply conservative cap: never use more than 3% of free margin per trade
        max_margin_usage = free_margin * 0.03  # Max 3% of free margin per trade
        margin_cap_lot = max_margin_usage / estimated_margin_per_lot
        
        # Use the SMALLER of risk-based and margin-cap lot sizes (safest!)
        lot_size = min(risk_based_lot, margin_cap_lot)
        
        print(f"   💡 Risk-based lot: {risk_based_lot:.2f} (risk: ${risk_amount:.2f})")
        print(f"   💡 Margin-cap lot: {margin_cap_lot:.2f} (max {max_margin_usage:.2f}€ margin)")
        print(f"   ✅ Using safer option: {lot_size:.2f} lots")
        
        # Round to valid lot size
        lot_size = round(lot_size, 2)
        
        # Min/Max lot size
        lot_size = max(symbol_info.volume_min, min(lot_size, symbol_info.volume_max))
        
        # === LOGGING ===
        print(f"💰 Lot Size Calculation for {symbol}:")
        print(f"   Balance: ${balance:.2f} | Risk per trade: {self.max_risk_per_trade}% = ${risk_amount:.2f}")
        print(f"   SL Distance: {sl_distance:.1f} pips | Free Margin: ${free_margin:.2f}")
        print(f"   ✅ Final lot size: {lot_size:.2f} (uses ~${lot_size * estimated_margin_per_lot:.2f} margin)")
        print(f"   💰 Remaining after trade: ${free_margin - (lot_size * estimated_margin_per_lot):.2f}")
        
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
        
        symbol = signal['symbol']
        direction = signal['direction']
        confidence = signal.get('confidence', 0.5)
        
        print(f"💡 Signal: {symbol} {direction} (Confidence: {confidence*100:.1f}%)")
        
        # 0. Check cooldown period (prevent overtrading same symbol)
        from datetime import datetime, timedelta
        now = datetime.now()
        
        # Check if we already have an OPEN position for this symbol
        positions = mt5.positions_get(symbol=symbol)
        if positions and len(positions) > 0:
            print(f"⏸️ Already have {len(positions)} open position(s) for {symbol} - Skip to diversify!")
            return None
        
        # Check in-memory cooldown tracker
        if symbol in self.last_trade_time:
            time_since_last = (now - self.last_trade_time[symbol]).total_seconds() / 60
            if time_since_last < self.cooldown_minutes:
                print(f"⏸️ Cooldown active: {self.cooldown_minutes - time_since_last:.1f} min remaining")
                return None
        
        # Check recent closed trades (last 5 minutes) to prevent re-entering after quick exit
        from_time = now - timedelta(minutes=self.cooldown_minutes)
        recent_deals = mt5.history_deals_get(from_time, now, group=symbol)
        if recent_deals and len(recent_deals) > 0:
            # Filter only entry deals (not exit deals)
            entry_deals = [d for d in recent_deals if d.entry == mt5.DEAL_ENTRY_IN]
            if entry_deals:
                last_entry = max(entry_deals, key=lambda d: d.time)
                last_entry_time = datetime.fromtimestamp(last_entry.time)
                time_since_last_entry = (now - last_entry_time).total_seconds() / 60
                if time_since_last_entry < self.cooldown_minutes:
                    print(f"⏸️ Recent {symbol} entry {time_since_last_entry:.1f} min ago - Cooldown active!")
                    return None
        
        # 1. Check max positions limit
        positions = mt5.positions_get()
        if positions and len(positions) >= self.max_positions:
            print(f"⚠️ Max positions reached ({len(positions)}/{self.max_positions})")
            return None
        
        # 2. Check account info (margin, balance) - retry if fails
        account_info = mt5.account_info()
        if account_info is None:
            # MT5 sometimes needs a moment after a trade - retry once
            import time
            time.sleep(0.5)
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
        
        # Update cooldown tracker
        self.last_trade_time[symbol] = datetime.now()
        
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

