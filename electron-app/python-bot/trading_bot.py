"""
Trading Bot Core Logic
Uses the advanced Hybrid Scalping Strategy from src/
NOTE: This bot is designed to run on Windows (with MT5) in the Electron app, not on the server!
"""
import os
import sys

# Fix joblib/loky subprocess warning on Windows
# Must be set BEFORE importing joblib or sklearn
os.environ['LOKY_MAX_CPU_COUNT'] = str(os.cpu_count() or 4)

import asyncio
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import pickle
from trading_sessions import is_optimal_time_for_symbol, get_symbol_priority, get_active_symbols

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("[WARNING] MetaTrader5 not available (not on Windows). Trading bot will not function.")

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

# Try to load Position Manager
try:
    from position_manager import PositionManager
    POSITION_MANAGER_AVAILABLE = True
    print("[OK] Position Manager available!")
except Exception as e:
    POSITION_MANAGER_AVAILABLE = False
    print(f"[INFO] Position Manager not available: {e}")

# Try to load News Filter
try:
    from news_filter import NewsFilter
    NEWS_FILTER_AVAILABLE = True
    print("[OK] News Filter available!")
except Exception as e:
    NEWS_FILTER_AVAILABLE = False
    print(f"[INFO] News Filter not available: {e}")

# ==================================================================================
# 🧠 ACTIVE LEARNER - THE BRAIN (NEW!)
# ==================================================================================
class ActiveLearner:
    """
    Implements REAL-TIME Learning from trading history.
    Analyzes past wins/losses to detect Market Regime shifts that the static models miss.
    Stores knowledge PERSISTENTLY (JSON) so it survives restarts.
    """
    def __init__(self):
        self.learning_rate = 0.5
        self.history_window_hours = 48
        self.memory_file = "brain_memory.json"
        self.memory = self.load_memory()
        
    def load_memory(self) -> Dict:
        """Load the brain's memory from disk"""
        import json
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    print(f"   [BRAIN] Loaded memory from {self.memory_file}")
                    data = json.load(f)
                    
                    # PASSIVE DECAY ON STARTUP
                    # Give the bot a 'fresh start' feeling by reducing old karma intensity
                    # This prevents permanent lockouts if a currency was toxic yesterday.
                    if "symbol_karma" in data:
                        for sym in data["symbol_karma"]:
                            data["symbol_karma"][sym] *= 0.75 # Decay by 25% on restart
                            
                    return data
            except Exception as e:
                print(f"   [BRAIN] Failed to load memory: {e}")
        return {"symbol_karma": {}, "global_stats": {}}

    def save_memory(self):
        """Save the brain's memory to disk"""
        import json
        try:
            with open(self.memory_file, 'w') as f:
                json.dump(self.memory, f, indent=4)
        except Exception as e:
            print(f"   [BRAIN] Failed to save memory: {e}")

    def check_currency_cluster_risk(self) -> List[str]:
        """
        Detects if a specific CURRENCY (e.g. USD) is causing losses across multiple pairs.
        Returns a list of 'Toxic Currencies' (e.g. ['USD', 'JPY']).
        """
        currency_karma = {}
        
        # Aggregate karma by currency
        for symbol, karma in self.memory["symbol_karma"].items():
            # Assuming symbol format like 'EURUSD', 'USDJPY' (6 chars)
            # Remove suffixes first
            clean_symbol = symbol.replace('p', '').replace('.r', '').replace('m', '')[:6]
            if len(clean_symbol) != 6: continue
                
            base = clean_symbol[:3]
            quote = clean_symbol[3:]
            
            # If a pair is losing (negative karma), both currencies are suspect
            # But usually it's the common denominator.
            if karma < 0:
                currency_karma[base] = currency_karma.get(base, 0) + karma
                currency_karma[quote] = currency_karma.get(quote, 0) + karma
        
        toxic_currencies = []
        for currency, total_karma in currency_karma.items():
            # Threshold: If a currency has accumulated significant negative karma
            if total_karma < -15.0:
                try:
                    print(f"   [BRAIN] CURRENCY ALERT: {currency} is toxic (Karma: {total_karma:.1f})")
                except UnicodeEncodeError:
                    print(f"   [BRAIN] CURRENCY ALERT: {currency} is toxic (Karma: {total_karma:.1f})".encode('ascii', 'replace').decode('ascii'))
                toxic_currencies.append(currency)
                
        return toxic_currencies

    def update_karma(self, symbol: str, profit: float):
        """Update the 'Karma' of a symbol based on trade result"""
        current_karma = self.memory["symbol_karma"].get(symbol, 0.0)
        
        # Win adds points, Loss subtracts points (weighted by amount)
        # Using a dampening factor to avoid extreme swings
        impact = profit * 0.1 
        new_karma = current_karma + impact
        
        # Decay karma over time (forget old sins)
        new_karma *= 0.95
        
        self.memory["symbol_karma"][symbol] = new_karma
        self.save_memory()

    def log_trade_data(self, trade_data: Dict):
        """
        BLACK BOX RECORDER: Saves trade decision + features to CSV.
        This data is crucial for RETRAINING the models later.
        """
        try:
            # ONLY log if we have features (ML trades). 
            # Pure Algo trades (Laggard/Sniper) without features shouldn't pollute the ML dataset.
            features = trade_data.get('features')
            if not features:
                return

            filename = "learning_dataset.csv"
            
            # Flatten dict (features are nested)
            row = {
                'timestamp': datetime.now().isoformat(),
                'symbol': trade_data.get('symbol'),
                'action': trade_data.get('direction'),
                'price': trade_data.get('entry_price'),
                'confidence': trade_data.get('model_confidence'),
                'strategy': trade_data.get('strategy', 'ML_V4')
            }
            
            # Add features
            row.update(features)
                
            # Save to CSV
            df = pd.DataFrame([row])
            
            if not os.path.exists(filename):
                df.to_csv(filename, index=False)
            else:
                df.to_csv(filename, mode='a', header=False, index=False)
                
            print(f"   [RECORDER] Trade data saved to {filename} (Rows: {len(df)})")
            
        except Exception as e:
            print(f"   [RECORDER] Failed to log trade data: {e}")
        
    def analyze_market_condition(self, symbol: str) -> Dict:
        """
        Analyzes WHY we are winning or losing globally.
        Returns adjustments for confidence thresholds.
        """
        try:
            if not mt5.initialize(): return {}
            
            from datetime import datetime, timedelta
            now = datetime.now()
            start = now - timedelta(hours=self.history_window_hours)
            
            # Get ALL deals from ALL symbols
            deals = mt5.history_deals_get(start, now, group="*")
            if not deals: return {}
            
            # Filter for bot trades only
            bot_deals = [d for d in deals if getattr(d, "magic", 0) == 123456 and d.entry in [1, 3]] # OUT/OUT_BY
            
            if not bot_deals: return {}
            
            # Analyze Performance
            total_pnl = sum(d.profit + d.swap + d.commission for d in bot_deals)
            wins = len([d for d in bot_deals if d.profit > 0])
            losses = len([d for d in bot_deals if d.profit <= 0])
            total = wins + losses
            
            win_rate = wins / total if total > 0 else 0
            
            # Update Karma based on latest history (Self-Healing)
            # This runs every scan to keep memory fresh
            
            # GLOBAL REGIME DETECTION
            global_penalty = 0.0
            
            if total >= 5:
                if win_rate < 0.3:
                    global_penalty = 5.0 # EMERGENCY MODE (Reduced from 10%)
                    print(f"   [BRAIN] Global Win Rate Critical ({win_rate*100:.0f}%) -> +5% Safety All Pairs")
                elif win_rate < 0.45:
                    global_penalty = 3.0 # Caution Mode (Reduced from 5%)
                    print(f"   [BRAIN] Global Win Rate Low ({win_rate*100:.0f}%) -> +3% Safety All Pairs")
                elif total_pnl < -50.0:
                    global_penalty = 3.0 # Drawdown Protection (Reduced from 8%)
                    print(f"   [BRAIN] Global Drawdown (-${abs(total_pnl):.0f}) -> +3% Safety All Pairs")
            
            # Use stored Karma to adjust specific symbol
            karma = self.memory["symbol_karma"].get(symbol, 0.0)
            symbol_penalty = 0.0
            
            if karma < -20: # Very bad history
                symbol_penalty = 10.0
                print(f"   [BRAIN] Bad Karma for {symbol} ({karma:.1f}) -> +10% Penalty")
            elif karma > 20: # Good history
                symbol_penalty = -3.0
                print(f"   [BRAIN] Good Karma for {symbol} ({karma:.1f}) -> -3% Bonus")
                
            return {'global_penalty': global_penalty, 'symbol_penalty': symbol_penalty}
            
        except Exception as e:
            print(f"Active Learning Error: {e}")
            return {}

class TradingBot:
    """Core trading bot logic"""
    
    def __init__(self, user_id: str, mt5_account: str, mt5_password: str, mt5_server: str, risk_settings: dict, symbols: list = None):
        self.user_id = user_id
        self.mt5_account = mt5_account
        self.mt5_password = mt5_password
        self.mt5_server = mt5_server

        # Initialize MT5 connection early so symbol resolution works even if the caller
        # didn't initialize MT5 beforehand.
        self._init_mt5_connection()
        
        # Risk settings from user
        self.max_risk_per_trade = risk_settings.get('max_risk_per_trade', 0.75)
        
        # RECOVERY MODE: Force max daily loss to at least 30% to allow comeback from drawdowns
        # Even if user set 8% or 10%, we override it here to ensure bot can trade to recover.
        user_max_loss = float(risk_settings.get('max_daily_loss', 25.0))
        self.max_daily_loss = max(user_max_loss, 30.0)
        
        self.max_positions = risk_settings.get('max_positions', 5)
        # Add min_confidence (handles both camelCase and snake_case)
        self.min_confidence = float(risk_settings.get('minConfidence', risk_settings.get('min_confidence', 55.0)))
        
        # DYNAMIC CONFIDENCE SETTINGS (V4)
        # Base confidence required to enter a trade - AGGRESSIVE GROWTH MODE
        # Reduced to 60% to catch more opportunities
        self.base_min_confidence = 60.0 
        
        # Symbol-specific thresholds (derived from V4 Training Precision)
        # Optimized for frequency
        self.symbol_thresholds = {
            'EURUSD': 60.0,
            'GBPUSD': 60.0,
            'USDJPY': 70.0,  # JPY still needs caution
            'AUDUSD': 60.0, 
            'USDCAD': 65.0, 
            'NZDUSD': 65.0,  
            'USDCHF': 60.0, 
            'XAUUSD': 70.0,
        }
        
        # Trading symbols (from frontend or default all)
        initial_symbols = symbols if symbols else ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
        
        # Resolve broker-specific symbols (e.g. EURUSD -> EURUSDp)
        self.symbols = self._resolve_broker_symbols(initial_symbols)
        print(f"[TARGET] Bot will trade ONLY these symbols: {', '.join(self.symbols)}")
        
        # Trade cooldown tracker (prevent overtrading same symbol)
        self.last_trade_time = {}  # {symbol: datetime}
        self.cooldown_minutes = 5  # Wait 5 minutes between trades of same symbol
        # Global circuit breaker (used to pause trading after losing streaks)
        self.global_cooldown_until = None
        
        # Load models and initialize advanced bot if available
        self.models = {}
        self.hybrid_strategy = None
        self.production_loader = None
        self.production_engineer = None
        self.position_manager = None
        
        # Try production models first (NEW!)
        if PRODUCTION_MODELS_AVAILABLE:
            self._init_production_models()
        elif ADVANCED_BOT_AVAILABLE:
            self._init_advanced_bot()
        else:
            self._load_models()
        
        # Initialize Position Manager
        if POSITION_MANAGER_AVAILABLE:
            self.position_manager = PositionManager(self)
            print("[OK] Position Manager initialized - Trade Management ACTIVE!")
        
        # Initialize News Filter
        if NEWS_FILTER_AVAILABLE:
            self.news_filter = NewsFilter()
            print("[OK] News Filter initialized - High-Impact News Protection ACTIVE!")
            
        # Initialize Active Learner
        self.active_learner = ActiveLearner()
        self.processed_tickets = set() # Track processed deals to avoid double counting karma
        print("[OK] Active Learner initialized - Real-time Adaptation ACTIVE!")
        
        # MT5 connection already initialized at the start of __init__
    
    def _init_mt5_connection(self):
        """Initialize MT5 connection on bot startup"""
        if not MT5_AVAILABLE:
            print("[ERROR] MetaTrader5 not available on this system")
            return False
        
        # Shutdown any existing connection
        mt5.shutdown()
        
        # Initialize MT5
        if not mt5.initialize():
            print("[ERROR] Failed to initialize MT5")
            return False
        
        # Login to MT5 account
        authorized = mt5.login(
            login=int(self.mt5_account),
            password=self.mt5_password,
            server=self.mt5_server
        )
        
        if not authorized:
            print(f"[ERROR] MT5 login failed for account {self.mt5_account}")
            return False
        
        print(f"[OK] MT5 connected - Account: {self.mt5_account}, Server: {self.mt5_server}")
        return True
    
    def _resolve_broker_symbols(self, requested_symbols):
        """Map generic symbols (EURUSD) to broker-specific symbols (EURUSDp, EURUSD.r, etc.)"""
        if not MT5_AVAILABLE:
            return requested_symbols
            
        resolved = []
        all_symbols = None # Lazy load only if needed
        
        for s in requested_symbols:
            # 1. Check if exact match exists and is visible
            info = mt5.symbol_info(s)
            if info is not None:
                if not info.visible:
                    if not mt5.symbol_select(s, True):
                        print(f"[WARNING] Could not select symbol {s}")
                resolved.append(s)
                continue
                
            # 2. If not found, look for suffix match
            if all_symbols is None:
                all_symbols = mt5.symbols_get()
                if not all_symbols:
                    print(f"[ERROR] Failed to get symbols from MT5")
                    resolved.append(s) # Fallback to original
                    continue
            
            # Find best match (starts with s)
            match = None
            for sym in all_symbols:
                if sym.name.startswith(s):
                    match = sym.name
                    break # Take first match
            
            if match:
                print(f"[INFO] Resolved {s} -> {match}")
                if not mt5.symbol_select(match, True):
                     print(f"[WARNING] Could not select symbol {match}")
                resolved.append(match)
            else:
                print(f"[WARNING] Symbol {s} not found in terminal")
                resolved.append(s)
                
        return resolved

    def _normalize_symbol(self, s: str) -> str:
        """Helper to normalize symbols (remove broker suffixes like .p, .r, .m)"""
        clean = s.upper()
        for suffix in ['P', '.R', 'M', '.PRO', '.ECN', '.RAW']:
            if clean.endswith(suffix):
                return clean[:-len(suffix)]
        return clean.replace('.', '').replace('-', '')

    def _init_production_models(self):
        """Initialize NEW production models (trained with TRAIN_ULTIMATE_V4.py)"""
        print("\n" + "="*80)
        print("[PRODUCTION] INITIALIZING V4 SMART MODELS")
        print("="*80)
        
        try:
            # Initialize production model loader - STANDARD PRODUCTION PATH
            # __file__ is bot_main.py or trading_bot.py in python-bot/
            bot_dir = os.path.dirname(os.path.abspath(__file__))
            models_dir = os.path.join(bot_dir, 'models', 'production')
            print(f"[DEBUG] Loading models from: {models_dir}")
            self.production_loader = ProductionModelLoader(models_dir)
            
            # Load models for our symbols (normalized)
            normalized_symbols = [self._normalize_symbol(s) for s in self.symbols]
            # Map normalized -> real symbol for internal use
            self.symbol_map = {self._normalize_symbol(s): s for s in self.symbols}
            
            loaded_models = self.production_loader.load_all_symbols(normalized_symbols)
            
            if not loaded_models:
                print("[WARNING] V4 models not found, trying V3 fallback...")
                models_dir_v3 = os.path.join(bot_dir, 'models', 'production')
                self.production_loader = ProductionModelLoader(models_dir_v3)
                # IMPORTANT: Always load models by normalized symbol keys (EURUSD, GBPUSD, ...)
                # even if broker symbols have suffixes (EURUSDp, GBPUSDp, ...).
                loaded_models = self.production_loader.load_all_symbols(normalized_symbols)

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
            
            print(f"\n[SUCCESS] PRODUCTION BOT V4 READY!")
            print(f"   - {len(loaded_models)} production models loaded")
            print(f"   - Using Production Feature Engineering")
            
            # (Accuracy display removed to prevent TypeError with boolean return values)
            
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
    
    def _get_market_regime(self, df):
        """Determine if market is TRENDING or RANGING using ADX"""
        try:
            # Import pandas_ta locally to avoid circular imports
            try:
                import pandas_ta as ta
            except ImportError:
                from pandas_ta_compat import ta_compat as ta

            # Calculate ADX (14 periods)
            adx = ta.adx(df['high'], df['low'], df['close'], length=14)
            if adx is None or adx.empty:
                return "UNKNOWN", 0
                
            current_adx = adx['ADX_14'].iloc[-1]
            
            # ADX > 25 = Trending, < 25 = Ranging
            regime = "TRENDING" if current_adx > 25 else "RANGING"
            return regime, current_adx
            
        except Exception as e:
            print(f"[WARNING] ADX calculation failed: {e}")
            return "UNKNOWN", 0

    def _get_production_signal(self, df: pd.DataFrame, symbol: str) -> Optional[Dict]:
        """Generate signal using production models"""
        try:
            # Add production features
            df_features = self.production_engineer.create_all_features(df.copy(), symbol=symbol)
            
            # Drop raw data columns (EXACTLY AS IN TRAINING V4)
            # We need to drop spread and real_volume to match 198 features count
            # Keep tick_volume as it likely carries signal
            drop_cols = ['time', 'open', 'high', 'low', 'close', 'volume', 'spread', 'real_volume']
            feature_cols = [c for c in df_features.columns if c not in drop_cols]
            
            # Get last row as features for prediction
            features_df = df_features[feature_cols].iloc[[-1]]
            
            # Get prediction
            prediction, confidence = self.production_loader.predict(symbol, features_df)
            
            # Map prediction to action
            # 0 = HOLD, 1 = BUY, 2 = SELL
            action_map = {0: 'HOLD', 1: 'BUY', 2: 'SELL'}
            action = action_map.get(prediction, 'HOLD')
            
            return {
                'action': action,
                'confidence': confidence,
                'reason': f'V4 Model Prediction',
                'features': features_df.to_dict(orient='records')[0] # Save features for learning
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
                print(f"[OK] Found model for {symbol}: {latest_model}")
        
        # Initialize Hybrid Strategy with all models
        try:
            # Load full config from config.yaml
            import yaml
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')
            
            if os.path.exists(config_path):
                with open(config_path, 'r') as f:
                    full_config = yaml.safe_load(f)
                print(f" Loaded config from: {config_path}")
            else:
                print(f"[WARNING]  Config not found at {config_path}, using defaults")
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
            
            print(f"\n[TARGET] ADVANCED BOT READY!")
            print(f"   - {len(models_dict)} ML models loaded")
            print(f"   - Using Ultimate Feature Engineering V3")
            print(f"   - Hybrid Scalping Strategy active")
            print("="*80 + "\n")
            
        except Exception as e:
            print(f"[ERROR] Error initializing advanced bot: {e}")
            import traceback
            traceback.print_exc()
            print("[WARNING] Falling back to simple strategy...")
            self.hybrid_strategy = None
            self._load_models()
    
    def _load_models(self):
        """Load ML models for each symbol"""
        models_dir = '../models'  # Relative to backend folder
        
        # Get absolute path
        abs_models_dir = os.path.abspath(models_dir)
        print(f"[SCAN] Looking for models in: {abs_models_dir}")
        
        if not os.path.exists(abs_models_dir):
            print(f"[ERROR] Models directory not found: {abs_models_dir}")
            return
        
        all_files = os.listdir(abs_models_dir)
        print(f" Found {len(all_files)} total files in models directory")
        
        for symbol in self.symbols:
            print(f"[SCAN] Loading model for {symbol}...")
            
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
                    print(f"   [OK] SUCCESS: Loaded model for {symbol}")
                except Exception as e:
                    print(f"   [ERROR] ERROR loading {symbol}: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"   [WARNING]  No v3 ultimate model found for {symbol}")
        
        print(f"\n[STATS] Total models loaded: {len(self.models)}/{len(self.symbols)}")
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
            print("[WARNING]  MT5 not initialized, attempting to reconnect...")
            mt5.shutdown()  # Clean shutdown first
            
            if not mt5.initialize():
                print("[ERROR] Failed to initialize MT5")
                return False
            
            # Try to login
            authorized = mt5.login(
                int(self.mt5_account),
                password=self.mt5_password,
                server=self.mt5_server
            )
            
            if not authorized:
                error = mt5.last_error()
                print(f"[ERROR] MT5 login failed: {error}")
                return False
            
            print("[OK] MT5 reconnected successfully!")
            return True
        
        # MT5 is initialized, check if logged in
        account_info = mt5.account_info()
        if account_info is None:
            print("[WARNING]  Not logged into MT5, attempting to reconnect...")
            authorized = mt5.login(
                int(self.mt5_account),
                password=self.mt5_password,
                server=self.mt5_server
            )
            
            if not authorized:
                error = mt5.last_error()
                print(f"[ERROR] MT5 login failed: {error}")
                return False
            
            print("[OK] MT5 reconnected successfully!")
        
        return True
    
    def _check_closed_trades(self):
        """Check for closed trades and update Karma (Continuous Learning)"""
        try:
            # Check history for last 20 minutes (safety buffer)
            from datetime import timedelta
            # Use a future date for 'to_date' to handle Server Time > Local Time issues
            to_date = datetime.now() + timedelta(hours=24)
            from_date = datetime.now() - timedelta(minutes=20)
            
            deals = mt5.history_deals_get(from_date, to_date)
            
            if deals:
                for deal in deals:
                    # Check if it's a bot trade (magic 123456)
                    # And it's an EXIT deal (ENTRY_OUT = 1)
                    if deal.magic == 123456 and deal.entry == 1:
                        if deal.ticket not in self.processed_tickets:
                            # Update Karma
                            print(f"[LEARNING] [BRAIN] Analysis: Trade Closed {deal.symbol} | Profit: ${deal.profit:.2f} -> Updating Karma")
                            self.active_learner.update_karma(deal.symbol, deal.profit)
                            self.processed_tickets.add(deal.ticket)
                            
        except Exception as e:
            print(f"[WARNING] Failed to check closed trades: {e}")

    async def scan_for_signals(self) -> List[Dict]:
        """
        Scan all symbols for trading signals using Production Models, Advanced Hybrid Strategy, or fallback
        """
        # CRITICAL: Ensure MT5 is connected before scanning!
        if not self._ensure_mt5_connection():
            print("[ERROR] Cannot scan - MT5 not connected!")
            return []
            
        # 0. Check for closed trades (FEEDBACK LOOP)
        self._check_closed_trades()
        
        signals = []
        
        # Priority 1: Use Production Models (BEST)
        if self.production_loader and self.production_engineer:
            print("[PRODUCTION] Using Production ML Models (XGBoost, 223 features)")
            return await self._scan_with_production_models()
        
        # Priority 2: Use Advanced Hybrid Strategy
        if self.hybrid_strategy:
            print("[BOT] Using Advanced Hybrid Scalping Strategy for signal generation")
            return await self._scan_with_advanced_bot()
        
        # Priority 3: Fallback to simple strategy
        print("[WARNING] Using simple fallback strategy")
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
    
    def _calculate_currency_sentiment(self) -> Dict[str, int]:
        """
        Calculates the relative strength of individual currencies based on the H1 trend of all watched symbols.
        Returns a dict like: {'USD': 4, 'EUR': -2, 'JPY': 0, ...}
        """
        scores = {}
        # Initialize scores
        currencies = set()
        for s in self.symbols:
            s_norm = self._normalize_symbol(s)
            currencies.add(s_norm[:3])
            currencies.add(s_norm[3:])
        
        for c in currencies:
            scores[c] = 0
            
        # Scan H1 trends to build scores
        for symbol in self.symbols:
            try:
                trend = self._get_h1_trend_bias(symbol)
                s_norm = self._normalize_symbol(symbol)
                base = s_norm[:3]
                quote = s_norm[3:]
                
                if trend == 'BULLISH':
                    scores[base] = scores.get(base, 0) + 1
                    scores[quote] = scores.get(quote, 0) - 1
                elif trend == 'BEARISH':
                    scores[base] = scores.get(base, 0) - 1
                    scores[quote] = scores.get(quote, 0) + 1
            except:
                continue
                
        return scores

    def _calculate_currency_strength(self, multi_symbol_data: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """Calculate relative strength of currencies"""
        scores = {'USD': 0, 'EUR': 0, 'GBP': 0, 'JPY': 0, 'AUD': 0, 'CAD': 0, 'NZD': 0, 'CHF': 0}
        pairs = {
            'EURUSD': ('EUR', 'USD'), 'GBPUSD': ('GBP', 'USD'), 'AUDUSD': ('AUD', 'USD'),
            'NZDUSD': ('NZD', 'USD'), 'USDJPY': ('USD', 'JPY'), 'USDCAD': ('USD', 'CAD'),
            'USDCHF': ('USD', 'CHF')
        }
        for symbol, (base, quote) in pairs.items():
            if symbol not in multi_symbol_data: continue
            df = multi_symbol_data[symbol]
            if len(df) < 20: continue
            # Calculate % change over last hour (approx 12 bars of 5m)
            try:
                close = df['close'].iloc[-1]
                prev = df['close'].iloc[-12]
                change = (close - prev) / prev * 100
                score = max(min(change * 10, 1.0), -1.0)
                scores[base] += score
                scores[quote] -= score
            except: pass
        return scores

    def _calculate_performance_bias(self, symbol: str) -> float:
        """
        SELF-LEARNING MECHANISM (ENHANCED):
        Analyzes recent performance on this specific symbol (last 48h).
        Returns a adjustment for the confidence threshold.
        
        - Losing Streak / Bad Profit Factor -> Increase Threshold (Protect Capital)
        - Winning Streak / High Profit Factor -> Decrease Threshold (Compound Gains)
        """
        try:
            from datetime import datetime, timedelta
            now = datetime.now()
            # Look back 48 hours to catch recent "Market Mood"
            start_time = now - timedelta(hours=48)
            
            # Get deals history
            deals = mt5.history_deals_get(start_time, now, group=symbol)
            if not deals:
                return 0.0
                
            # Filter meaningful entry/exit pairs
            profits = []
            net_profit = 0.0
            
            for d in deals:
                # Check magic number to only count bot trades
                if getattr(d, "magic", 0) != 123456:
                    continue
                    
                if d.entry == mt5.DEAL_ENTRY_OUT or d.entry == mt5.DEAL_ENTRY_OUT_BY:
                    pnl = float(d.profit) + float(d.commission) + float(d.swap)
                    profits.append(pnl)
                    net_profit += pnl
            
            if not profits:
                return 0.0
                
            # Analyze last 10 trades maximum (more depth)
            recent_profits = profits[-10:]
            wins = sum(1 for p in recent_profits if p > 0)
            losses = sum(1 for p in recent_profits if p < 0)
            total = len(recent_profits)
            
            if total < 2: return 0.0
            
            win_rate = wins / total
            
            # === TOXIC PAIR DETECTION ===
            # If we lost significant money on this pair recently, BLOCK IT (almost)
            if net_profit < -50.0:
                print(f"   [LEARNING] {symbol} is TOXIC (Net: ${net_profit:.2f}) -> DEFENSE MODE (+20%)")
                return 20.0
            
            # ADAPTIVE LOGIC
            if win_rate <= 0.2: # 0-20% WR -> Stop bleeding
                print(f"   [LEARNING] {symbol} performing poorly ({win_rate*100:.0f}% WR) -> HARD MODE (+12%)")
                return 12.0
            elif win_rate <= 0.4: # Losing more than winning
                print(f"   [LEARNING] {symbol} struggling ({win_rate*100:.0f}% WR) -> CAUTIOUS (+6%)")
                return 6.0
            elif win_rate >= 0.7: # High win rate
                print(f"   [LEARNING] {symbol} on fire ({win_rate*100:.0f}% WR) -> AGGRESSIVE (-5%)")
                return -5.0
                
            return 0.0
            
        except Exception as e:
            print(f"Performance calc error: {e}")
            return 0.0

    def _check_global_trend(self, symbol: str, action: str, multi_symbol_data: Dict[str, pd.DataFrame]) -> bool:
        """Check if trade aligns with global currency trends"""
        strength = self._calculate_currency_strength(multi_symbol_data)
        base, quote = symbol[:3], symbol[3:]
        base_score, quote_score = strength.get(base, 0), strength.get(quote, 0)
        
        if action == 'BUY':
            # We buy BASE, sell QUOTE
            # Reject if Base is extremely WEAK (-1.5) or Quote is extremely STRONG (+1.5)
            if base_score < -1.5 or quote_score > 1.5:
                print(f"   [FILTER] Trend Mismatch for BUY {symbol}: {base} weak ({base_score:.1f}) / {quote} strong ({quote_score:.1f})")
                return False
        elif action == 'SELL':
            # We sell BASE, buy QUOTE
            # Reject if Base is extremely STRONG (+1.5) or Quote is extremely WEAK (-1.5)
            if base_score > 1.5 or quote_score < -1.5:
                print(f"   [FILTER] Trend Mismatch for SELL {symbol}: {base} strong ({base_score:.1f}) / {quote} weak ({quote_score:.1f})")
                return False
        return True

    def _scan_for_laggards(self, multi_symbol_data: Dict[str, pd.DataFrame]) -> List[Dict]:
        """
        🦅 LAGGARD HUNTER: Finds symbols that lag behind their correlation group.
        This is a pure mathematical arbitrage strategy (no ML).
        """
        laggard_signals = []
        
        # Define groups (Correlated pairs)
        groups = {
            # All these usually move AGAINST USD (EURUSD up, GBPUSD up...)
            'ANTI_USD': ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD'],
            # All these usually move WITH USD (if USD is base) - none here actually (USDJPY, etc are Base)
            # USDJPY, USDCHF, USDCAD are USD Base pairs -> They move WITH USD.
            'USD_BASE': ['USDJPY', 'USDCHF', 'USDCAD'] 
        }
        
        for group_name, symbols in groups.items():
            # Calculate group momentum (last 15 mins / 3 bars)
            momentums = {}
            valid_symbols = []
            
            for sym in symbols:
                if sym in multi_symbol_data and len(multi_symbol_data[sym]) > 5:
                    df = multi_symbol_data[sym]
                    try:
                        # Change over last 3 bars (15m)
                        current = df['close'].iloc[-1]
                        past = df['close'].iloc[-4]
                        change = (current - past) / past * 100
                        momentums[sym] = change
                        valid_symbols.append(sym)
                    except: pass
            
            if len(valid_symbols) < 3: continue
            
            # Calculate average momentum of the group
            avg_momentum = sum(momentums.values()) / len(momentums)
            
            # We only care if the group is moving significantly (> 0.08% in 15m is a move)
            if abs(avg_momentum) < 0.05: continue
            
            # Find laggards
            for sym in valid_symbols:
                mom = momentums[sym]
                deviation = mom - avg_momentum
                
                # Case 1: Group is moving UP (avg > 0.05)
                if avg_momentum > 0.05:
                    # Symbol is lagging (deviation < -0.04) meaning it moved less or down
                    if deviation < -0.04:
                        print(f"   [HUNTER] {sym} lagging UP move! Group: {avg_momentum:.3f}%, Symbol: {mom:.3f}%")
                        # Logic: Group UP -> BUY
                        laggard_signals.append({
                            'symbol': sym, 'action': 'BUY', 'confidence': 0.85, 'reason': 'Laggard Hunter (Catch-up UP)'
                        })

                # Case 2: Group is moving DOWN (avg < -0.05)
                elif avg_momentum < -0.05:
                    # Symbol is lagging (deviation > 0.04) meaning it moved less or up
                    if deviation > 0.04:
                        print(f"   [HUNTER] {sym} lagging DOWN move! Group: {avg_momentum:.3f}%, Symbol: {mom:.3f}%")
                        # Logic: Group DOWN -> SELL
                        laggard_signals.append({
                            'symbol': sym, 'action': 'SELL', 'confidence': 0.85, 'reason': 'Laggard Hunter (Catch-up DOWN)'
                        })

        return laggard_signals

    def _scan_for_volatility_breakout(self, df: pd.DataFrame, symbol: str) -> Optional[Dict]:
        """
        💥 VBO SNIPER: Detects extreme squeezes and breakouts.
        Only fires when volatility is historically low and suddenly breaks.
        """
        try:
            if len(df) < 50: return None
            
            # 1. Calculate Bollinger Bands (20, 2.0)
            try:
                import pandas_ta as ta
            except ImportError:
                from pandas_ta_compat import ta_compat as ta
                
            bb = ta.bbands(df['close'], length=20, std=2.0)
            if bb is None or bb.empty: return None
            
            # Get latest values
            # Column names in pandas_ta are usually BBL_length_std, BBU...
            upper_col = f'BBU_20_2.0'
            lower_col = f'BBL_20_2.0'
            
            if upper_col not in bb.columns:
                # Fallback for some versions or compatibility layer
                upper_col = bb.columns[2] 
                lower_col = bb.columns[0]
            
            upper = bb[upper_col].iloc[-1]
            lower = bb[lower_col].iloc[-1]
            current_price = df['close'].iloc[-1]
            
            # Calculate Band Width (relative to price)
            width = (upper - lower) / current_price
            
            # 2. Detect Squeeze (Dynamic threshold)
            # JPY pairs usually have wider spreads/volatility
            is_jpy = 'JPY' in symbol
            squeeze_threshold = 0.0030 if is_jpy else 0.0015 # 15-30 pips width is tight for 5M
            
            if width > squeeze_threshold: 
                return None # No squeeze -> No trade
                
            # 3. Detect Breakout (Price closes OUTSIDE the bands) WITH VOLUME CHECK
            prev_close = df['close'].iloc[-2]
            prev_upper = bb[upper_col].iloc[-2]
            prev_lower = bb[lower_col].iloc[-2]
            
            # Volume Check (Sweet Spot)
            # Breakout is only valid if volume is higher than average (Validation)
            avg_volume = df['volume'].rolling(20).mean().iloc[-1]
            curr_volume = df['volume'].iloc[-1]
            
            # If volume data is available and non-zero
            volume_confirmed = True
            if avg_volume > 0:
                if curr_volume < (avg_volume * 1.2): # Volume must be at least 20% above average
                    volume_confirmed = False
            
            # Breakout UP: Closed above upper band (and was inside before)
            if current_price > upper and prev_close <= prev_upper:
                if not volume_confirmed:
                    print(f"   [SNIPER] Ignored UP Breakout on {symbol} - Low Volume (Fakeout?)")
                    return None
                print(f"   [SNIPER] {symbol} Squeeze Breakout UP! Width: {width*10000:.1f} pts | Vol: {curr_volume/avg_volume:.1f}x")
                return {'action': 'BUY', 'confidence': 0.90, 'reason': f'VBO Sniper (Squeeze Breakout)'}
            
            # Breakout DOWN: Closed below lower band (and was inside before)
            elif current_price < lower and prev_close >= prev_lower:
                if not volume_confirmed:
                    print(f"   [SNIPER] Ignored DOWN Breakout on {symbol} - Low Volume (Fakeout?)")
                    return None
                print(f"   [SNIPER] {symbol} Squeeze Breakout DOWN! Width: {width*10000:.1f} pts | Vol: {curr_volume/avg_volume:.1f}x")
                return {'action': 'SELL', 'confidence': 0.90, 'reason': f'VBO Sniper (Squeeze Breakout)'}
                
            return None
            
        except Exception as e:
            # print(f"VBO Error {symbol}: {e}")
            return None

    def _get_h1_trend_bias(self, symbol: str) -> str:
        """
        Check the Higher Timeframe (H1) Trend AND Momentum.
        Returns: 'BULLISH', 'BEARISH', or 'NEUTRAL'
        """
        try:
            # Get H1 data (last 100 bars)
            rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, 100)
            if rates is None or len(rates) < 50:
                return 'NEUTRAL'
                
            df = pd.DataFrame(rates)
            
            # Calculate EMA 50 on H1
            ema_50 = df['close'].ewm(span=50).mean().iloc[-1]
            current_price = df['close'].iloc[-1]
            
            # Calculate H1 RSI (14)
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi_h1 = 100 - (100 / (1 + rs))
            current_rsi = rsi_h1.iloc[-1]
            
            # Trend Direction
            ema_slope = ema_50 - df['close'].ewm(span=50).mean().iloc[-4]
            
            trend = 'NEUTRAL'
            if current_price > ema_50 and ema_slope > 0:
                trend = 'BULLISH'
            elif current_price < ema_50 and ema_slope < 0:
                trend = 'BEARISH'
                
            # Filter exhausted trends (Overbought/Oversold on H1)
            # If H1 RSI > 75, don't buy (too late). If H1 RSI < 25, don't sell.
            if trend == 'BULLISH' and current_rsi > 75:
                # print(f"   [FILTER] H1 Trend Exhausted (RSI {current_rsi:.1f})")
                return 'NEUTRAL' 
            if trend == 'BEARISH' and current_rsi < 25:
                # print(f"   [FILTER] H1 Trend Exhausted (RSI {current_rsi:.1f})")
                return 'NEUTRAL'
                
            return trend
                
        except Exception:
            return 'NEUTRAL'

    def _analyze_price_action(self, symbol: str) -> float:
        """
        Analyzes the Micro-Structure of the last few M5 candles (Price Action).
        Returns a 'Warning Factor' (-1.0 to 1.0).
        Positive = Bullish Pressure (Lower Wicks) + Volume Confirmation
        Negative = Bearish Pressure (Upper Wicks) + Volume Confirmation
        """
        try:
            # Get last 20 M5 candles (needed for average volume)
            rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 20)
            if rates is None or len(rates) < 20:
                return 0.0
            
            df = pd.DataFrame(rates)
            
            # Calculate Average Volume of the last 20 candles
            avg_volume = df['tick_volume'].mean()
            
            score = 0.0
            
            # Analyze the last 3 closed candles (ignoring current forming candle)
            # rates array: [oldest, ..., newest(forming)]
            # We look at indices -2, -3, -4
            for i in range(2, 5): 
                row = df.iloc[-i] 
                
                open_p = row['open']
                close_p = row['close']
                high_p = row['high']
                low_p = row['low']
                tick_vol = row['tick_volume']
                
                # Relative Volume (Is this candle significant?)
                # If avg_volume is 0 (rare), assume normal volume
                rel_vol = tick_vol / avg_volume if avg_volume > 0 else 1.0
                
                body_size = abs(close_p - open_p)
                total_range = high_p - low_p
                
                if total_range == 0: continue
                
                upper_wick = high_p - max(open_p, close_p)
                lower_wick = min(open_p, close_p) - low_p
                
                # Volume Multiplier
                # High Volume (>1.5x avg) makes the signal stronger
                # Low Volume (<0.5x avg) makes the signal weaker (ignored)
                vol_mult = 1.0
                if rel_vol > 1.5:
                    vol_mult = 1.5 # High conviction move
                elif rel_vol < 0.6:
                    vol_mult = 0.5 # Low conviction / Noise
                
                # Check for "Shooting Star" / Rejection from Top (Bearish)
                # Upper wick is large relative to body and range
                if upper_wick > body_size * 2.0 and upper_wick > total_range * 0.4:
                    score -= (1.0 * vol_mult) # Strong Selling Pressure confirmed by Volume
                    
                # Check for "Hammer" / Rejection from Bottom (Bullish)
                # Lower wick is large relative to body and range
                if lower_wick > body_size * 2.0 and lower_wick > total_range * 0.4:
                    score += (1.0 * vol_mult) # Strong Buying Pressure confirmed by Volume
            
            return score
            
        except Exception as e:
            print(f"Error in Price Action Analysis: {e}")
            return 0.0

    async def _scan_with_production_models(self) -> List[Dict]:
        """
        Scan all symbols using PRODUCTION ML MODELS (XGBoost, Random Forest, etc.)
        This is the BEST and most accurate method!
        """
        # Calculate Currency Strength at the START of the scan
        print("\n   [SENTIMENT] Calculating Global Currency Strength...")
        currency_scores = self._calculate_currency_sentiment()
        try:
            sorted_scores = sorted(currency_scores.items(), key=lambda x: x[1], reverse=True)
            print(f"   [RANKING] Strongest to Weakest: {', '.join([f'{k}:{v}' for k,v in sorted_scores])}")
        except: pass

        # === NEW: CLUSTER RISK CHECK ===
        toxic_currencies = self.active_learner.check_currency_cluster_risk()
        if toxic_currencies:
            print(f"   [RISK] [WARN] CLUSTER RISK DETECTED: {', '.join(toxic_currencies)} are toxic today!")

        signals = []
        
        # Load multi-symbol data for correlation analysis
        multi_symbol_data = {}
        for sym in self.symbols:
            try:
                rates = mt5.copy_rates_from_pos(sym, mt5.TIMEFRAME_M5, 0, 100)
                if rates is not None:
                    df = pd.DataFrame(rates)
                    df.columns = ['time', 'open', 'high', 'low', 'close', 'tick_volume', 'spread', 'real_volume']
                    multi_symbol_data[sym] = df
            except: pass
        
        print(f"\n{'='*60}")
        print(f"[SCAN] Production Models - Scanning {len(self.symbols)} symbols")
        print(f"   Min Confidence: {self.min_confidence}%")
        print(f"   Cooldown: {self.cooldown_minutes} min")
        try:
            now_local = datetime.now()
            now_utc = datetime.utcnow()
            print(f"[TIME] Local: {now_local.strftime('%Y-%m-%d %H:%M:%S')} | UTC: {now_utc.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # === BRAIN SCAN ===
            # Ask the Active Learner for global market context
            brain_data = self.active_learner.analyze_market_condition(self.symbols[0] if self.symbols else "GLOBAL")
            global_penalty = brain_data.get('global_penalty', 0.0)
            
            # Best-effort: infer server time from latest tick (epoch seconds)
            try:
                if MT5_AVAILABLE and self.symbols:
                    tick = mt5.symbol_info_tick(self.symbols[0])
                    if tick and getattr(tick, "time", None):
                        server_utc = datetime.utcfromtimestamp(int(tick.time))
                        print(f"[TIME] Server(Tick): {server_utc.strftime('%Y-%m-%d %H:%M:%S')} UTC")
            except Exception:
                pass
        except Exception:
            pass
        print(f"{'='*60}\n")
        
        for symbol in self.symbols:
            try:
                # Check if symbol involves a toxic currency
                sym_norm = self._normalize_symbol(symbol)
                base = sym_norm[:3]
                quote = sym_norm[3:]
                
                if base in toxic_currencies or quote in toxic_currencies:
                    print(f"[PAUSE] {symbol}: Skipped due to Toxic Currency ({base if base in toxic_currencies else quote})")
                    continue

                # 0) Trading Session Filter (reduces chop / dead-market noise)
                try:
                    is_optimal, reason = is_optimal_time_for_symbol(symbol)
                    if not is_optimal:
                        print(f"[PAUSE]  {symbol}: Inactive Session ({reason})")
                        continue
                except Exception:
                    # If session module fails, do not block trading
                    pass

                # Get current market data
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 200)
                
                if rates is None or len(rates) < 100:
                    continue
                
                df = pd.DataFrame(rates)
                df['time'] = pd.to_datetime(df['time'], unit='s')
                
                # Ensure volume column exists
                if 'tick_volume' in df.columns:
                    df['volume'] = df['tick_volume']
                elif 'real_volume' in df.columns:
                    df['volume'] = df['real_volume']
                else:
                    df['volume'] = 0
                
                # 1. Get ML model prediction
                # Use normalized symbol for model lookup
                model_symbol = self._normalize_symbol(symbol)
                ml_signal = self._get_production_signal(df, model_symbol)
                
                # 2. Get VBO Signal (Sniper)
                # Temporarily disabled for V5 Clean to focus on ML signals
                vbo_signal = None # self._scan_for_volatility_breakout(df, symbol)
                
                # 3. DECISION LOGIC (Supreme Court)
                signal_data = None
                
                # Pre-calculate Regime for filtering
                regime, adx_val = self._get_market_regime(df)
                
                # === JPY PAIR SAFETY GUARD ===
                # JPY pairs are notoriously choppy (Fakeouts). We apply stricter filters.
                if "JPY" in symbol:
                    if adx_val < 20:
                        # Force RANGING mode for JPY if ADX is weak, even if technically "TRENDING" by lower standards
                        regime = "RANGING" 
                        # print(f"   [JPY GUARD] Forced RANGING mode for {symbol} (ADX {adx_val:.1f} < 20)")
                    
                    # Increase VBO Sniper requirement for JPY
                    # Breakouts on JPY need EXPLOSIVE momentum (ADX > 30)
                    if vbo_signal and adx_val < 30:
                        print(f"   [JPY GUARD] Ignored Sniper on {symbol} - ADX {adx_val:.1f} too low for JPY Breakout")
                        vbo_signal = None

                if vbo_signal:
                    # SNIPER MODE: AGGRESSIVE BUT SMART
                    
                    # 0. ADX Filter for Breakouts (Avoid Chop)
                    # Breakouts need MOMENTUM. If ADX is low, it's likely a fakeout.
                    if adx_val < 25: # Stricter ADX for breakouts
                        print(f"   [SNIPER] Ignored VBO {vbo_signal['action']} - Market too choppy (ADX: {adx_val:.1f})")
                        vbo_signal = None
                    else:
                        # 1. Check Sentiment Alignment
                        vbo_action = vbo_signal['action']
                        base_curr = self._normalize_symbol(symbol)[:3]
                        quote_curr = self._normalize_symbol(symbol)[3:]
                        base_score = currency_scores.get(base_curr, 0)
                        quote_score = currency_scores.get(quote_curr, 0)
                        
                        sentiment_supports = False
                        if vbo_action == 'BUY' and (base_score >= quote_score):
                            sentiment_supports = True
                        elif vbo_action == 'SELL' and (base_score <= quote_score):
                            sentiment_supports = True
                            
                        # 2. Decision
                        # REVERTED TO CONSERVATIVE: ML CONFIRMATION REQUIRED
                        # We do NOT override ML if ML says HOLD or OPPOSITE.
                        # We only use VBO to BOOST confidence if ML agrees.
                        
                        if sentiment_supports:
                            # Check if ML agrees
                            if ml_signal and ml_signal['action'] == vbo_action:
                                # Both agree! High confidence trade.
                                signal_data = ml_signal
                                signal_data['confidence'] = max(signal_data.get('confidence', 0.0), 0.95) # Boost confidence
                                print(f"   [SNIPER] [!] VBO + ML + Sentiment Agreement! Boosted {vbo_action}")
                            else:
                                # SAFETY FIRST: If ML does not explicitly agree (HOLD or Opposite), we SKIP.
                                # No more "Sniper Only" trades.
                                print(f"   [SNIPER] Ignored VBO {vbo_action} - Waiting for ML confirmation (ML said: {ml_signal['action'] if ml_signal else 'None'})")
                        else:
                            print(f"   [SNIPER] Ignored VBO {vbo_action} - Sentiment does not support it.")
                            # Fallback to ML if available
                            if ml_signal and ml_signal['action'] != 'HOLD':
                                signal_data = ml_signal
                    
                elif ml_signal and ml_signal['action'] != 'HOLD':
                    # Standard ML Logic
                    signal_data = ml_signal
                
                if signal_data:
                    confidence = signal_data.get('confidence', 0.5)
                    action = signal_data.get('action')
                    
                    print(f"   [MARKET] Regime: {regime} (ADX: {adx_val:.1f})")

                    # === 1b. RSI INTELLIGENT FILTER (Mean Reversion vs Trend) ===
                    try:
                        current_rsi = self._calculate_rsi(df['close'], 14).iloc[-1]
                        
                        if regime == "RANGING":
                             # MEAN REVERSION LOGIC: Buy the Dip, Sell the Rip
                             # Stricter: RSI < 30 (Oversold) / RSI > 70 (Overbought)
                             if action == 'BUY' and current_rsi < 30:
                                 smart_threshold = self.symbol_thresholds.get(symbol, self.base_min_confidence) - 5.0
                                 print(f"   [STRATEGY] Range Dip Buy (RSI {current_rsi:.1f}) -> Bonus (-5%)")
                                 reversion_bonus = -5.0
                             elif action == 'SELL' and current_rsi > 70:
                                 smart_threshold = self.symbol_thresholds.get(symbol, self.base_min_confidence) - 5.0
                                 print(f"   [STRATEGY] Range Top Sell (RSI {current_rsi:.1f}) -> Bonus (-5%)")
                                 reversion_bonus = -5.0
                             else:
                                 reversion_bonus = 0.0
                                 
                        else:
                             # TREND FOLLOWING LOGIC (Stupidity Filter)
                             reversion_bonus = 0.0
                             if action == 'BUY' and current_rsi > 70:
                                 print(f"   [FILTER] RSI Overbought ({current_rsi:.1f} > 70) -> Skip BUY")
                                 continue
                             elif action == 'SELL' and current_rsi < 30:
                                 print(f"   [FILTER] RSI Oversold ({current_rsi:.1f} < 30) -> Skip SELL")
                                 continue
                    except Exception:
                        reversion_bonus = 0.0
                        pass 

                    # 2. DYNAMIC CONFIDENCE THRESHOLD (V4)
                    # Look up threshold using normalized symbol if needed
                    smart_threshold = self.symbol_thresholds.get(symbol, self.symbol_thresholds.get(model_symbol, self.base_min_confidence))
                    
                    # Apply Reversion Bonus
                    smart_threshold += reversion_bonus
                    
                    # === 2a. HIGHER TIMEFRAME FILTER (The "Trend King") ===
                    # Check H1 Trend direction
                    h1_trend = self._get_h1_trend_bias(symbol)
                    
                    if h1_trend != 'NEUTRAL':
                        if action == 'BUY':
                            if h1_trend == 'BULLISH':
                                # Trading WITH the trend -> Reward
                                smart_threshold -= 5.0 
                                print(f"   [TREND] H1 is BULLISH (Aligned) -> Threshold lowered to {smart_threshold}%")
                            else:
                                # Trading AGAINST the trend -> Penalty
                                smart_threshold += 10.0
                                print(f"   [TREND] H1 is BEARISH (Counter-Trend) -> Threshold raised to {smart_threshold}%")
                                
                        elif action == 'SELL':
                            if h1_trend == 'BEARISH':
                                # Trading WITH the trend -> Reward
                                smart_threshold -= 5.0
                                print(f"   [TREND] H1 is BEARISH (Aligned) -> Threshold lowered to {smart_threshold}%")
                            else:
                                # Trading AGAINST the trend -> Penalty
                                smart_threshold += 10.0
                                print(f"   [TREND] H1 is BULLISH (Counter-Trend) -> Threshold raised to {smart_threshold}%")

                    # === 2b. PRICE ACTION FILTER (The "Candle Reader") ===
                    pa_score = self._analyze_price_action(symbol)
                    if pa_score != 0:
                        if action == 'BUY':
                            if pa_score < -0.5: # Negative score means Bearish Pressure (Upper Wicks)
                                smart_threshold += 8.0 # Penalty! Market is rejecting highs
                                print(f"   [PRICE ACTION] Detected Bearish Rejection Wicks! -> Caution! (+8% Threshold)")
                            elif pa_score > 0.5:
                                smart_threshold -= 2.0 # Reward! Market is rejecting lows (pushing up)
                                print(f"   [PRICE ACTION] Detected Bullish Support (Hammer)! -> Bonus (-2% Threshold)")
                                
                        elif action == 'SELL':
                            if pa_score > 0.5: # Positive score means Bullish Pressure (Lower Wicks)
                                smart_threshold += 8.0 # Penalty! Market is rejecting lows
                                print(f"   [PRICE ACTION] Detected Bullish Rejection Wicks! -> Caution! (+8% Threshold)")
                            elif pa_score < -0.5:
                                smart_threshold -= 2.0 # Reward! Market is rejecting highs (pushing down)
                                print(f"   [PRICE ACTION] Detected Bearish Resistance (Shooting Star)! -> Bonus (-2% Threshold)")

                    # === 2c. SENTIMENT ANALYSIS (Currency Strength) ===
                    # Check if the currencies back this trade
                    base_curr = self._normalize_symbol(symbol)[:3]
                    quote_curr = self._normalize_symbol(symbol)[3:]
                    
                    base_score = currency_scores.get(base_curr, 0)
                    quote_score = currency_scores.get(quote_curr, 0)
                    
                    sentiment_bonus = 0.0
                    
                    if action == 'BUY':
                        # We want Base Strong (>0) and Quote Weak (<0)
                        if base_score > 0 and quote_score < 0:
                            sentiment_bonus = -3.0 # Strong Confirmation
                            print(f"   [SENTIMENT] {base_curr} is Strong ({base_score}), {quote_curr} is Weak ({quote_score}) -> GREEN LIGHT (-3%)")
                        elif base_score < 0 and quote_score > 0:
                            sentiment_bonus = +10.0 # Major Warning!
                            print(f"   [SENTIMENT] WARNING: {base_curr} is Weak ({base_score}), {quote_curr} is Strong ({quote_score}) -> RED LIGHT (+10%)")
                            
                    elif action == 'SELL':
                        # We want Base Weak (<0) and Quote Strong (>0)
                        if base_score < 0 and quote_score > 0:
                            sentiment_bonus = -3.0 # Strong Confirmation
                            print(f"   [SENTIMENT] {base_curr} is Weak ({base_score}), {quote_curr} is Strong ({quote_score}) -> GREEN LIGHT (-3%)")
                        elif base_score > 0 and quote_score < 0:
                            sentiment_bonus = +10.0 # Major Warning!
                            print(f"   [SENTIMENT] WARNING: {base_curr} is Strong ({base_score}), {quote_curr} is Weak ({quote_score}) -> RED LIGHT (+10%)")
                    
                    smart_threshold += sentiment_bonus
                    
                    # === 2d. SELF-LEARNING PERFORMANCE BIAS (NEW!) ===
                    # Adjust based on how well we are trading this symbol today
                    perf_bias = self._calculate_performance_bias(symbol)
                    smart_threshold += perf_bias
                    
                    # === 2e. GLOBAL BRAIN ADJUSTMENT (NEW!) ===
                    # Apply global penalty if the whole strategy is struggling
                    if global_penalty > 0:
                        smart_threshold += global_penalty
                        print(f"   [BRAIN] Global Penalty applied: +{global_penalty}% Safety")
                        
                    # Apply specific symbol karma from persistent memory
                    symbol_brain = self.active_learner.analyze_market_condition(symbol)
                    karma_penalty = symbol_brain.get('symbol_penalty', 0.0)
                    if karma_penalty != 0:
                        smart_threshold += karma_penalty

                    # Adjust based on Market Regime (REDUCED IMPACT)
                    if regime == "RANGING":
                        if adx_val < 15:
                            smart_threshold += 10.0 # DEAD MARKET - Kill it.
                            print(f"   [FILTER] DEAD MARKET (ADX < 15) -> Threshold increased to {smart_threshold:.1f}%")
                        elif adx_val < 25:
                            smart_threshold += 5.0  # Stronger penalty for chop (+5%)
                            print(f"   [FILTER] Ranging market (Low ADX) -> Threshold increased to {smart_threshold:.1f}%")
                    elif regime == "TRENDING" and adx_val > 40:
                        smart_threshold -= 3.0  # Bonus for strong trends

                    # Combine with User Setting
                    user_setting = self.min_confidence
                    required_confidence = max(smart_threshold, user_setting)

                    # Log what ML found
                    if action == 'HOLD':
                        print(f"[HOLD] {symbol}: {confidence*100:.1f}% (no clear trend)")
                        continue
                    
                    # Check confidence threshold for BUY/SELL
                    if confidence < (required_confidence / 100.0):
                        print(f"[SKIP] {symbol} {action}: {confidence*100:.1f}% (need {required_confidence}%)")
                        continue

                    # 2. Spread Filter (skip expensive entries)
                    # High spread destroys scalping expectancy and increases SL hits.
                    try:
                        tick = mt5.symbol_info_tick(symbol)
                        symbol_info = mt5.symbol_info(symbol)
                        if tick and symbol_info:
                            pip_size = 0.01 if 'JPY' in symbol else (0.1 if ('XAU' in symbol or 'GOLD' in symbol) else 0.0001)
                            spread_price = abs(tick.ask - tick.bid)
                            spread_pips = spread_price / pip_size if pip_size else 0.0

                            atr = self._calculate_atr(df)
                            atr_pips = (atr / pip_size) if (atr and pip_size) else 0.0

                            # Dynamic cap: max( hard_cap , % of ATR )
                            # Increased hard caps to be more lenient
                            hard_cap = 5.0 if 'JPY' in symbol else 4.0
                            atr_cap = 0.30 * atr_pips  # allow up to 30% of current volatility
                            max_spread_pips = max(hard_cap, atr_cap)

                            if spread_pips > max_spread_pips:
                                print(f"[SKIP] {symbol} {action}: Spread too high ({spread_pips:.1f} pips > {max_spread_pips:.1f})")
                                continue
                    except Exception:
                        pass
                    
                    print(f"[SIGNAL] Signal: {symbol} {action} (Confidence: {confidence*100:.1f}%)")
                    
                    # 3. Check Global Trend (Currency Confluence)
                    if not self._check_global_trend(symbol, action, multi_symbol_data):
                        continue
                    
                    # Check News Filter
                    if hasattr(self, 'news_filter') and self.news_filter:
                        can_trade, reason = self.news_filter.can_trade(symbol)
                        if not can_trade:
                            print(f"[NEWS BLOCK] {symbol}: {reason}")
                            continue
                        else:
                            # get_upcoming_events is synchronous now
                            try:
                                news_events = self.news_filter.get_upcoming_events(2)  # hours parameter
                                print(f"[NEWS] Loaded {len(news_events)} high-impact news events")
                            except:
                                pass  # Continue if news check fails
                    
                    current_price = df['close'].iloc[-1]
                    
                    # Create signal based on direction - PASS ADX FOR DYNAMIC TP
                    if action == 'BUY':
                        signal = self._create_buy_signal(symbol, current_price, df, confidence, adx_val)
                        if signal:
                            signals.append(signal)
                    elif action == 'SELL':
                        signal = self._create_sell_signal(symbol, current_price, df, confidence, adx_val)
                        if signal:
                            signals.append(signal)
                
            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        return signals
    
    async def _scan_with_advanced_bot(self) -> List[Dict]:
        """Use the Advanced Hybrid Strategy to scan for signals"""
        signals = []
        
        print(f"\n{'='*80}")
        print(f"[SCAN] SCANNING {len(self.symbols)} SYMBOLS WITH AI MODELS")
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
        
        print(f"[OK] Loaded {len(multi_symbol_data)}/{len(all_major_symbols)} major pairs for correlation analysis\n")
        
        # STEP 2: Filter symbols by trading session
        active_symbols = []
        for symbol in self.symbols:
            is_optimal, reason = is_optimal_time_for_symbol(symbol)
            if is_optimal:
                active_symbols.append(symbol)
                print(f"[OK] {symbol}: Active ({reason})")
            else:
                print(f"[PAUSE]  {symbol}: Inactive ({reason})")
        
        if not active_symbols:
            print("\n[WARNING]  No symbols optimal for current trading session!")
            return []
        
        print(f"\n[TARGET] Trading {len(active_symbols)}/{len(self.symbols)} symbols in current session\n")
        
        # STEP 3: Scan each ACTIVE symbol with full multi-asset context
        for symbol in active_symbols:
            try:
                # Get current market data
                rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 500)  # More data for V3 features
                
                if rates is None:
                    error = mt5.last_error()
                    print(f"[WARNING]  {symbol}: MT5 error - {error}")
                    continue
                
                if len(rates) < 200:
                    print(f"[WARNING]  {symbol}: Insufficient data (got {len(rates)} bars, need 200+)")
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
                
                print(f"\n[STATS] {symbol} @ ${current_price:.5f}")
                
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
                    
                    # 1. MARKET REGIME CHECK (The "Secret Sauce")
                    regime, adx_val = self._get_market_regime(df)
                    print(f"   [MARKET] Regime: {regime} (ADX: {adx_val:.1f})")
                    
                    # Log ML prediction details
                    print(f"   [BOT] AI Model: {signal_data['action']} | Confidence: {confidence*100:.1f}%")
                    print(f"   [INFO] Reason: {reason}")
                    
                    # 2. DYNAMIC CONFIDENCE THRESHOLD (V4)
                    # Get base smart threshold for this symbol
                    smart_threshold = self.symbol_thresholds.get(symbol, self.base_min_confidence)
                    
                    # Adjust based on Market Regime (REDUCED IMPACT)
                    if regime == "RANGING" and adx_val < 20:
                        smart_threshold += 2.0  # Was +5.0 - too restrictive
                        print(f"   [FILTER] Ranging market -> Smart threshold increased to {smart_threshold}%")
                    elif regime == "TRENDING" and adx_val > 40:
                        smart_threshold -= 3.0  # Bonus for strong trends
                        print(f"   [FILTER] Strong trend -> Smart threshold decreased to {smart_threshold}%")

                    # COMBINE WITH USER SETTINGS
                    # We take the HIGHER of:
                    # 1. User's setting from frontend (e.g. 40%)
                    # 2. AI's smart threshold (e.g. 65%)
                    # This ensures safety even if user sets it too low
                    user_setting = self.min_confidence
                    required_confidence = max(smart_threshold, user_setting)
                    
                    if user_setting > smart_threshold:
                        print(f"   [INFO] Using User Setting ({user_setting}%) > AI Threshold ({smart_threshold}%)")
                    else:
                        print(f"   [INFO] Using AI Smart Threshold ({smart_threshold}%) > User Setting ({user_setting}%)")

                    # Check confidence threshold
                    if confidence < (required_confidence / 100.0):
                        print(f"   [REJECT] Low Confidence: {confidence*100:.1f}% < {required_confidence}% Required")
                        continue
                    
                    # Create signal with proper SL/TP
                    if signal_data['action'] == 'BUY':
                        signal = self._create_buy_signal(symbol, current_price, df, confidence, adx_val=adx_val)
                    else:
                        signal = self._create_sell_signal(symbol, current_price, df, confidence, adx_val=adx_val)
                    
                    if signal:
                        # Pass features to signal for recording
                        signal['features'] = signal_data.get('features')
                        
                        signals.append(signal)
                        # Enhanced signal output for console
                        print(f"\n[SIGNAL] [OK] {symbol} {signal_data['action']} SIGNAL @ {current_price:.5f}")
                        print(f"[SIGNAL] [ENTRY] Entry: {signal['entry_price']:.5f}")
                        print(f"[SIGNAL] [SL] Stop Loss: {signal['stop_loss']:.5f} ({abs(signal['entry_price'] - signal['stop_loss']) * 10000:.1f} pips)")
                        print(f"[SIGNAL] [TP] Take Profit: {signal['take_profit']:.5f} ({abs(signal['take_profit'] - signal['entry_price']) * 10000:.1f} pips)")
                        print(f"[SIGNAL] [SIZE] Lot Size: {signal['lot_size']:.2f} | Confidence: {confidence*100:.1f}%\n")
                    else:
                        print(f"   [WARNING]  Signal rejected by risk management")
                else:
                    print(f"   [PAUSE]  No signal (Model: HOLD)")
                
            except Exception as e:
                print(f"   [ERROR] Error scanning {symbol}: {e}")
                continue
        
        # 4. LAGGARD HUNTER (V4 Feature) - Scan for correlation arbitrage opportunities
        if len(multi_symbol_data) > 3:
            laggard_signals = self._scan_for_laggards(multi_symbol_data)
            for ls in laggard_signals:
                sym = ls['symbol']
                # Check if we already have a signal for this symbol
                if any(s['symbol'] == sym for s in signals): continue
                if sym not in self.symbols: continue
                
                if sym in multi_symbol_data:
                    df = multi_symbol_data[sym]
                    current_price = df['close'].iloc[-1]
                    confidence = ls['confidence']
                    
                    if ls['action'] == 'BUY':
                        sig = self._create_buy_signal(sym, current_price, df, confidence)
                    else:
                        sig = self._create_sell_signal(sym, current_price, df, confidence)
                    
                    if sig:
                        sig['strategy'] = 'LAGGARD_HUNTER'
                        signals.append(sig)
                        print(f"[SIGNAL] [HUNTER] HUNTER FOUND {sym} {ls['action']} (Catch-up) @ {current_price:.5f}")

        print(f"\n{'='*80}")
        print(f"[STATS] SCAN COMPLETE: {len(signals)} signal(s) found")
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
    
    def _create_buy_signal(self, symbol: str, current_price: float, df: pd.DataFrame, confidence: float, adx_val: float = 25.0) -> Optional[Dict]:
        """Create BUY signal with proper risk management"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # IMPROVED: Calculate SL based on ATR (SNIPER RECOVERY MODE)
        # INCREASED from 1.2 to 1.5 to prevent "Stop Hunting" in volatile markets
        sl_distance = 1.5 * atr
        
        # Symbol-specific adjustments
        if 'XAU' in symbol or 'GOLD' in symbol:
            min_sl_points = 10.0
            max_sl_points = 25.0  # Tighter max SL for Gold
            sl_distance = max(min_sl_points, min(sl_distance, max_sl_points))
        elif 'JPY' in symbol:
            min_sl_pips = 0.15
            max_sl_pips = 0.35  # Tighter max SL for JPY
            sl_distance = max(min_sl_pips, min(sl_distance, max_sl_pips))
        else:
            min_sl_distance = 0.0010  # Allow tighter stops
            max_sl_distance = 0.0035
            sl_distance = max(min_sl_distance, min(sl_distance, max_sl_distance))
        
        sl = current_price - sl_distance
        
        # === DYNAMIC REWARD RATIO ===
        # Adjust TP based on market strength (ADX)
        if adx_val > 30:
            reward_ratio = 3.0  # Strong trend: Aim for 1:3
        elif adx_val < 20:
            reward_ratio = 1.5  # Weak trend (chop): Aim for 1:1.5
        else:
            reward_ratio = 2.0  # Normal: Aim for 1:2
            
        tp = current_price + (sl_distance * reward_ratio)
        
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
            'timestamp': datetime.now()
        }
    
    def _create_sell_signal(self, symbol: str, current_price: float, df: pd.DataFrame, confidence: float, adx_val: float = 25.0) -> Optional[Dict]:
        """Create SELL signal with proper risk management"""
        atr = self._calculate_atr(df)
        
        if atr == 0:
            return None
        
        # IMPROVED: Calculate SL based on ATR (SNIPER RECOVERY MODE)
        # INCREASED from 1.2 to 1.5 to prevent "Stop Hunting" in volatile markets
        sl_distance = 1.5 * atr
        
        # Symbol-specific adjustments
        if 'XAU' in symbol or 'GOLD' in symbol:
            min_sl_points = 10.0
            max_sl_points = 25.0  # Tighter max SL for Gold
            sl_distance = max(min_sl_points, min(sl_distance, max_sl_points))
        elif 'JPY' in symbol:
            min_sl_pips = 0.15
            max_sl_pips = 0.35  # Tighter max SL for JPY
            sl_distance = max(min_sl_pips, min(sl_distance, max_sl_pips))
        else:
            min_sl_distance = 0.0010  # Allow tighter stops
            max_sl_distance = 0.0035
            sl_distance = max(min_sl_distance, min(sl_distance, max_sl_distance))
        
        sl = current_price + sl_distance
        
        # === DYNAMIC REWARD RATIO ===
        # Adjust TP based on market strength (ADX)
        if adx_val > 30:
            reward_ratio = 3.0  # Strong trend: Aim for 1:3
        elif adx_val < 20:
            reward_ratio = 1.5  # Weak trend (chop): Aim for 1:1.5
        else:
            reward_ratio = 2.0  # Normal: Aim for 1:2

        tp = current_price - (sl_distance * reward_ratio)
        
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
            'timestamp': datetime.now()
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
        """
        IMPROVED LOT SIZE CALCULATION
        - Works correctly for ALL account sizes (100€ to 100,000€)
        - Uses ACTUAL margin requirements from MT5
        - Considers leverage, free margin, and open positions
        - Adaptive based on account size
        """
        account_info = mt5.account_info()
        
        if account_info is None:
            return 0.01  # Default minimum
        
        balance = account_info.balance
        equity = account_info.equity
        free_margin = account_info.margin_free
        used_margin = account_info.margin if account_info.margin else 0
        leverage = account_info.leverage if account_info.leverage else 100
        
        # Get symbol info
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            return 0.01
        
        # === STEP 1: Calculate SL Distance in Pips ===
        point = symbol_info.point
        
        # Calculate pip value correctly for different symbol types
        if 'JPY' in symbol:
            # JPY pairs: 1 pip = 0.01 (2 decimal places)
            pip_size = 0.01
        elif 'XAU' in symbol or 'GOLD' in symbol:
            # Gold: 1 pip = 0.1 (1 decimal place)
            pip_size = 0.1
        else:
            # Standard Forex: 1 pip = 0.0001 (4 decimal places)
            pip_size = 0.0001
        
        sl_distance_price = abs(entry_price - sl_price)
        sl_distance_pips = sl_distance_price / pip_size
        
        if sl_distance_pips == 0:
            return symbol_info.volume_min
        
        print(f"\n[PROFIT] LOT SIZE CALCULATION for {symbol}")
        print(f"{'='*60}")
        print(f"Account Info:")
        print(f"   Balance: ${balance:.2f} | Equity: ${equity:.2f}")
        print(f"   Free Margin: ${free_margin:.2f} | Used Margin: ${used_margin:.2f}")
        print(f"   Leverage: 1:{leverage}")
        
        # === STEP 2: Calculate Risk Amount ===
        # This is the MAXIMUM we want to lose on this trade
        risk_amount = balance * (self.max_risk_per_trade / 100.0)
        
        print(f"\nRisk Settings:")
        print(f"   Max Risk per Trade: {self.max_risk_per_trade}%")
        print(f"   Risk Amount: ${risk_amount:.2f}")
        print(f"   SL Distance: {sl_distance_pips:.1f} pips ({sl_distance_price:.5f} price)")
        
        # === STEP 3: Get ACTUAL Margin Requirements from MT5 ===
        # This is MUCH more accurate than hardcoded estimates!
        try:
            # Calculate margin for 1.0 lot using MT5's calc_margin function
            margin_for_1_lot = mt5.order_calc_margin(
                mt5.ORDER_TYPE_BUY,
                symbol,
                1.0,  # 1 lot
                entry_price
            )
            
            if margin_for_1_lot is None or margin_for_1_lot == 0:
                # Fallback to estimated margin
                if 'XAU' in symbol or 'GOLD' in symbol:
                    margin_for_1_lot = entry_price * 100 / leverage  # Gold contract size = 100 oz
                else:
                    margin_for_1_lot = 100000 / leverage  # Standard lot = 100,000 units
                print(f"   [WARNING] Using estimated margin: ${margin_for_1_lot:.2f} per lot")
            else:
                print(f"   [OK] MT5 Margin Requirement: ${margin_for_1_lot:.2f} per lot")
        except:
            # Fallback calculation
            if 'XAU' in symbol or 'GOLD' in symbol:
                margin_for_1_lot = entry_price * 100 / leverage
            else:
                margin_for_1_lot = 100000 / leverage
            print(f"   [WARNING] Using estimated margin: ${margin_for_1_lot:.2f} per lot")
        
        # === STEP 4: Calculate Pip Value per Lot ===
        # How much $ we lose/gain per pip for 1.0 lot
        try:
            # Use MT5's order_calc_profit to calculate pip value
            # Calculate profit for 1 pip movement on 1 lot
            profit_for_1_pip = mt5.order_calc_profit(
                mt5.ORDER_TYPE_BUY,
                symbol,
                1.0,  # 1 lot
                entry_price,
                entry_price + pip_size  # 1 pip movement
            )
            
            if profit_for_1_pip is None or profit_for_1_pip == 0:
                # Fallback to standard pip values
                if 'XAU' in symbol or 'GOLD' in symbol:
                    pip_value_per_lot = 1.0  # $1 per pip per lot for Gold
                elif 'JPY' in symbol:
                    pip_value_per_lot = 1000 / entry_price  # Approx $9-10/pip
                else:
                    pip_value_per_lot = 10.0  # $10/pip for standard forex
                print(f"   [WARNING] Using estimated pip value: ${pip_value_per_lot:.2f}/pip/lot")
            else:
                pip_value_per_lot = abs(profit_for_1_pip)
                print(f"   [OK] MT5 Pip Value: ${pip_value_per_lot:.2f}/pip/lot")
        except:
            # Fallback
            if 'XAU' in symbol or 'GOLD' in symbol:
                pip_value_per_lot = 1.0
            elif 'JPY' in symbol:
                pip_value_per_lot = 1000 / entry_price
            else:
                pip_value_per_lot = 10.0
            print(f"   [WARNING] Using estimated pip value: ${pip_value_per_lot:.2f}/pip/lot")
        
        # === STEP 5: Calculate Risk-Based Lot Size ===
        # Formula: Lot Size = Risk Amount / (SL Distance in Pips × Pip Value per Lot)
        risk_based_lot = risk_amount / (sl_distance_pips * pip_value_per_lot)
        
        print(f"\nCalculations:")
        print(f"   Risk-based Lot: {risk_based_lot:.3f} lots")
        print(f"      Would risk: ${risk_based_lot * sl_distance_pips * pip_value_per_lot:.2f}")
        print(f"      Would use margin: ${risk_based_lot * margin_for_1_lot:.2f}")
        
        # === STEP 6: Apply Margin-Based Cap (ADAPTIVE) ===
        # CRITICAL: Adjust % based on account size to prevent over/under-leveraging
        
        # Get current open positions count
        positions = mt5.positions_get()
        open_positions_count = len(positions) if positions else 0
        
        # Calculate how much of our Free Margin to use PER TRADE
        # FIXED: Returned to conservative values. High leverage should reduce margin req, NOT increase risk!
        
        if balance < 1000:
            # Small accounts (< 1000€): AGGRESSIVE GROWTH MODE
            # Use up to 15% of free margin per trade (approx 100€ margin on 666€ account)
            max_free_margin_pct = 0.15
        elif balance < 5000:
            # Medium accounts: Balanced growth (8%)
            max_free_margin_pct = 0.08
        else:
            # Large accounts: Preservation (5%)
            max_free_margin_pct = 0.05
        
        # Reduce slightly if we already have positions open
        if open_positions_count > 0:
            reduction = 0.005 * open_positions_count  # -0.5% per open position
            max_free_margin_pct = max(0.01, max_free_margin_pct - reduction)
        
        # Cap at available free margin
        max_margin_to_use = free_margin * max_free_margin_pct
        margin_based_lot = max_margin_to_use / margin_for_1_lot
        
        print(f"   Margin-based Lot: {margin_based_lot:.3f} lots")
        print(f"      Open Positions: {open_positions_count}/{self.max_positions}")
        print(f"      Using {max_free_margin_pct*100:.1f}% of free margin")
        print(f"      Max Margin to use: ${max_margin_to_use:.2f}")
        
        # === STEP 7: Select Lot Size (Risk vs Margin) ===
        
        # BOOST MODE for Small Accounts (< 2000€) - RESTORED BY USER REQUEST
        # We ignore strict risk % limits to allow faster growth
        if balance < 2000:
            print(f"\n   [BOOST] Small Account Mode: Prioritizing Margin Growth")
            # We take the AVERAGE of Risk and Margin based (safer than pure margin)
            lot_size = (risk_based_lot + margin_based_lot) / 2.0
            print(f"   Selected: {lot_size:.3f} lots (Growth Boosted)")
        else:
            # Standard Safety Mode for larger accounts
            lot_size = min(risk_based_lot, margin_based_lot)
            print(f"\n   Selected: {lot_size:.3f} lots (Risk-Safe)")
        
        # === STEP 8: Apply Symbol Min/Max and Round ===
        # Round to valid lot step (usually 0.01)
        lot_step = symbol_info.volume_step if symbol_info.volume_step else 0.01
        lot_size = round(lot_size / lot_step) * lot_step
        
        # Ensure within symbol limits
        lot_size = max(symbol_info.volume_min, min(lot_size, symbol_info.volume_max))
        
        # === STEP 9: Final Safety Checks ===
        # Make sure we're not using too much margin
        required_margin = lot_size * margin_for_1_lot
        margin_level_after = (equity / (used_margin + required_margin) * 100) if (used_margin + required_margin) > 0 else 999
        
        if margin_level_after < 200:
            # Would drop margin level below 200% - reduce lot size
            print(f"   WARNING: Margin level would drop to {margin_level_after:.0f}% - REDUCING lot size")
            # Calculate safe lot size that keeps margin level above 200%
            safe_margin_usage = (equity / 2) - used_margin  # Keep at least 200% margin level
            if safe_margin_usage > 0:
                lot_size = min(lot_size, safe_margin_usage / margin_for_1_lot)
                lot_size = round(lot_size / lot_step) * lot_step
                lot_size = max(symbol_info.volume_min, lot_size)
            else:
                print(f"   ERROR: Not enough margin for safe trade!")
                return 0.0
        
        # === FINAL OUTPUT ===
        actual_risk = lot_size * sl_distance_pips * pip_value_per_lot
        actual_margin = lot_size * margin_for_1_lot
        remaining_margin = free_margin - actual_margin
        
        print(f"\n{'='*60}")
        print(f"FINAL LOT SIZE: {lot_size:.2f} lots")
        print(f"{'='*60}")
        print(f"Risk Analysis:")
        print(f"   Max Risk: ${risk_amount:.2f} ({self.max_risk_per_trade}%)")
        print(f"   Actual Risk: ${actual_risk:.2f} ({actual_risk/balance*100:.2f}%)")
        print(f"\nMargin Analysis:")
        print(f"   Required Margin: ${actual_margin:.2f}")
        print(f"   Free Margin After: ${remaining_margin:.2f}")
        print(f"   Margin Level After: {margin_level_after:.0f}%")
        print(f"\nProfit Potential:")
        print(f"   If TP Hit: ${lot_size * sl_distance_pips * 2.5 * pip_value_per_lot:.2f} (R/R 1:2.5)")
        print(f"   If SL Hit: -${actual_risk:.2f}")
        print(f"{'='*60}\n")
        
        return lot_size
    
    def _get_account_balance(self) -> float:
        """Helper to safely get account balance"""
        try:
            info = mt5.account_info()
            return info.balance if info else 0.0
        except:
            return 0.0

    def _check_currency_exposure(self, symbol: str, direction: str) -> bool:
        """
        Check if we are over-exposed to a specific currency.
        Prevents 'Cluster Risk' (e.g. 5 trades all betting against USD).
        Returns True if exposure is safe, False if too high.
        """
        # LIMIT: Max open trades involving the same currency in the same direction
        # 2 is the sweet spot: Allows building a position, but prevents "All-In" crashes.
        # Strict mode: If user has < 5000 balance, we limit to 1 correlated trade to stay safe.
        balance = self._get_account_balance()
        if balance < 5000:
            MAX_CURRENCY_EXPOSURE = 1
        else:
            MAX_CURRENCY_EXPOSURE = 2
        
        # 1. Identify involved currencies and direction
        # EURUSD: Base=EUR, Quote=USD
        base = symbol[:3]
        # Remove suffixes like 'p', '.r', etc.
        quote = symbol[3:].replace('p', '').replace('.r', '').replace('m', '').replace('.pro', '')
        
        # Determine exposure direction
        # BUY EURUSD -> Long EUR, Short USD
        # SELL EURUSD -> Short EUR, Long USD
        if direction == 'BUY':
            long_ccy = base
            short_ccy = quote
        else:
            long_ccy = quote
            short_ccy = base
            
        # 2. Count existing exposure from OPEN POSITIONS
        positions = mt5.positions_get()
        if not positions:
            return True
            
        long_count = 0
        short_count = 0
        
        for pos in positions:
            # Parse position symbol
            pos_sym = pos.symbol
            # Skip if symbol format is weird
            if len(pos_sym) < 6: continue
            
            pos_base = pos_sym[:3]
            pos_quote = pos_sym[3:].replace('p', '').replace('.r', '').replace('m', '').replace('.pro', '')
            
            pos_type = "BUY" if pos.type == mt5.ORDER_TYPE_BUY else "SELL"
            
            # Determine position exposure
            if pos_type == "BUY":
                pos_long = pos_base
                pos_short = pos_quote
            else:
                pos_long = pos_quote
                pos_short = pos_base
            
            # Check overlap
            if pos_long == long_ccy:
                long_count += 1
            if pos_short == short_ccy:
                short_count += 1
                
        # 3. Decision
        if long_count >= MAX_CURRENCY_EXPOSURE:
            print(f"[RISK] Currency Guard: Too much Long exposure on {long_ccy} ({long_count} trades) - Skipping {symbol}")
            return False
            
        if short_count >= MAX_CURRENCY_EXPOSURE:
            print(f"[RISK] Currency Guard: Too much Short exposure on {short_ccy} ({short_count} trades) - Skipping {symbol}")
            return False
            
        return True

    def _calculate_today_profit(self) -> float:
        """Calculate today's profit/loss"""
        from datetime import datetime, timedelta
        
        # Get today's deals
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        deals = mt5.history_deals_get(today_start, datetime.now())
        
        if not deals:
            return 0.0
        
        # IMPORTANT: Use NET P&L (profit + commission + swap) to match broker statement.
        total_profit = 0.0
        for deal in deals:
            try:
                if deal.type not in [0, 1]:
                    continue
                # Treat any non-IN as closing cashflow (OUT / OUT_BY / INOUT)
                if deal.entry == mt5.DEAL_ENTRY_IN:
                    continue
                total_profit += float(deal.profit or 0) + float(deal.commission or 0) + float(deal.swap or 0)
            except Exception:
                continue
        return float(total_profit)
    
    def _is_symbol_in_loss_cooldown(self, symbol: str) -> bool:
        """
        Check if the symbol is in a 'Loss Cooldown' state.
        If the last trade was a LOSS, we wait longer (60 mins) before re-entering.
        This prevents 'revenge trading' or fighting a changing trend.
        """
        try:
            from datetime import datetime, timedelta
            now = datetime.now()
            # Look back 24 hours to be safe with server time offsets
            from_time = now - timedelta(hours=24)
            # Use future date for to_time to handle Server Time > Local Time
            to_time = now + timedelta(hours=24)
            
            # Get deals for this symbol
            deals = mt5.history_deals_get(from_time, to_time, group=symbol)
            if not deals:
                return False
                
            # Filter for EXIT deals (Entry OUT or OUT_BY)
            # Entry IN is opening, OUT is closing.
            exit_deals = [d for d in deals if d.entry in [mt5.DEAL_ENTRY_OUT, mt5.DEAL_ENTRY_OUT_BY]]
            
            if not exit_deals:
                return False
                
            # Get the very last exit
            last_exit = exit_deals[-1] 
            
            # Check Profit (Net P&L)
            profit = float(last_exit.profit) + float(last_exit.commission) + float(last_exit.swap)
            
            if profit >= 0:
                return False # Last trade was a win, no extra cooldown needed
                
            # Last trade was a LOSS
            # Use the deal time directly if possible, or convert carefully
            close_time = datetime.fromtimestamp(last_exit.time)
            
            # If server time is ahead, close_time might be in future relative to now.
            # We need to handle this.
            # If close_time > now, it means server is ahead. 
            # We should compare against the "latest known server time" or just use absolute difference?
            # Safer: Just check if the deal happened "recently" in absolute terms.
            
            # But wait, if we use local 'now', and close_time is +1 hour, (now - close_time) is negative.
            # We need to normalize.
            # Let's assume the bot is running continuously.
            # Actually, simpler: If the deal is "recent", we block.
            # How to define "recent" if clocks are different?
            # We can check how many candles have passed? No.
            
            # Workaround: Use the time of the last tick for this symbol as "current server time"
            tick = mt5.symbol_info_tick(symbol)
            if tick:
                server_now = datetime.fromtimestamp(tick.time)
            else:
                server_now = now # Fallback
            
            mins_since_loss = (server_now - close_time).total_seconds() / 60
            
            # If negative (weird sync), treat as 0 (just happened)
            if mins_since_loss < 0:
                mins_since_loss = 0
            
            LOSS_COOLDOWN_MINUTES = 60 # Wait 60 mins after a loss to let market settle
            
            if mins_since_loss < LOSS_COOLDOWN_MINUTES:
                print(f"[COOLDOWN] [STOP] {symbol} BLOCKED! Last trade was a LOSS (-${abs(profit):.2f}) {mins_since_loss:.1f} min ago.")
                print(f"   Waiting {LOSS_COOLDOWN_MINUTES} min total to cool off.")
                return True
                
            return False
            
        except Exception as e:
            print(f"[ERROR] Loss cooldown check failed: {e}")
            return False

    async def place_trade(self, signal: Dict) -> Optional[Dict]:
        """Place a trade based on signal"""
        # ===== CRITICAL RISK CHECKS =====
        
        symbol = signal['symbol']
        direction = signal['direction']
        confidence = signal.get('confidence', 0.5)
        
        print(f"[SIGNAL] Signal: {symbol} {direction} (Confidence: {confidence*100:.1f}%)")
        
        # 0. Check News/Event Filter (NEW!)
        if NEWS_FILTER_AVAILABLE and self.news_filter:
            # STRICT MODE: Check for USD news specifically if symbol involves USD
            is_usd_pair = 'USD' in symbol
            
            # Increased buffer: 45 mins before/after for High Impact
            # This protects against "pre-news volatility" and "post-news chaos"
            buffer_mins = 45 if is_usd_pair else 30
            
            is_safe, reason = await self.news_filter.is_safe_to_trade(symbol, minutes_before=buffer_mins, minutes_after=buffer_mins)
            
            if not is_safe:
                print(f"[NEWS] NEWS BLOCK: {symbol} - {reason}")
                print(f"   Skipping trade to avoid high-impact news volatility (Buffer: {buffer_mins}m)")
                return None

        # 0.5 Check Currency Exposure
        if not self._check_currency_exposure(symbol, direction):
            return None
            
        # 0.6 Check SMART LOSS COOLDOWN (The "Anti-Tilt" Guard)
        if self._is_symbol_in_loss_cooldown(symbol):
            return None
        
        # 1. Check cooldown period (prevent overtrading same symbol)
        from datetime import datetime, timedelta
        now = datetime.now()

        # GLOBAL circuit breaker: pause trading for a while after a losing streak
        if self.global_cooldown_until and now < self.global_cooldown_until:
            mins_left = (self.global_cooldown_until - now).total_seconds() / 60
            print(f"[PAUSE] Global cooldown active: {mins_left:.0f} min remaining (losing streak protection)")
            return None

        # Detect last 3 CLOSED bot deals (net) and pause if all losses
        try:
            lookback_hours = 24
            from_time = now - timedelta(hours=lookback_hours)
            recent_deals = mt5.history_deals_get(from_time, now, group="*")
            if recent_deals:
                closed = []
                for d in recent_deals:
                    try:
                        if getattr(d, "magic", None) != 123456:
                            continue
                        if d.type not in [0, 1]:
                            continue
                        if d.entry == mt5.DEAL_ENTRY_IN:
                            continue
                        net = float(d.profit or 0) + float(d.commission or 0) + float(d.swap or 0)
                        closed.append((d.time, net))
                    except Exception:
                        continue
                closed.sort(key=lambda x: x[0], reverse=True)
                last3 = closed[:3]
                if len(last3) == 3 and all(pnl < 0 for _, pnl in last3):
                    # CHECK: Did the last loss happen recently?
                    # If the losses are old (e.g. from last night), don't block trading now!
                    last_loss_time = datetime.fromtimestamp(last3[0][0])
                    mins_since_last_loss = (now - last_loss_time).total_seconds() / 60
                    
                    if mins_since_last_loss < 60:
                        # Pause for 15 minutes if we JUST had a losing streak
                        self.global_cooldown_until = now + timedelta(minutes=15)
                        print(f"[RISK] FRESH Losing streak detected (3 losses, last {mins_since_last_loss:.0f}m ago) -> Pausing 15 min")
                        return None
        except Exception:
            pass
        
        # Check if we already have an OPEN position for this symbol
        positions = mt5.positions_get(symbol=symbol)
        if positions and len(positions) > 0:
            print(f"[PAUSE] Already have {len(positions)} open position(s) for {symbol} - Skip to diversify!")
            return None
        
        # Check in-memory cooldown tracker
        if symbol in self.last_trade_time:
            time_since_last = (now - self.last_trade_time[symbol]).total_seconds() / 60
            if time_since_last < self.cooldown_minutes:
                print(f"[PAUSE] Cooldown active: {self.cooldown_minutes - time_since_last:.1f} min remaining")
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
                    print(f"[PAUSE] Recent {symbol} entry {time_since_last_entry:.1f} min ago - Cooldown active!")
                    return None
        
        # 1. Check max positions limit
        positions = mt5.positions_get()
        if positions and len(positions) >= self.max_positions:
            print(f"[WARNING] Max positions reached ({len(positions)}/{self.max_positions})")
            return None
        
        # 2. Check account info (margin, balance) - retry if fails
        account_info = mt5.account_info()
        if account_info is None:
            # MT5 sometimes needs a moment after a trade - retry once
            import time
            time.sleep(0.5)
            account_info = mt5.account_info()
            
            if account_info is None:
                print(f"[ERROR] Cannot get account info")
                return None
        
        # 3. Check free margin (warn if very low, but don't block - lot size will be adjusted)
        margin_level = (account_info.equity / account_info.margin * 100) if account_info.margin > 0 else 999
        if margin_level < 150:  # Less than 150% margin level is dangerous
            print(f"[WARNING] WARNING: Low margin level: {margin_level:.0f}% (Free: ${account_info.margin_free:.2f})")
            print(f"   Trade will use REDUCED lot size to protect account!")
        
        # Block only if margin level is critically low (under 120%)
        if margin_level < 120:
            print(f"[ERROR] BLOCKED: Margin level too low ({margin_level:.0f}%) - Cannot open new positions!")
            return None
        
        # 4. Check daily loss limit
        today_profit = self._calculate_today_profit()
        max_loss_amount = account_info.balance * (self.max_daily_loss / 100.0)
        
        if today_profit < 0 and abs(today_profit) >= max_loss_amount:
            print(f"[WARNING] Daily loss limit reached: ${today_profit:.2f} (Limit: -${max_loss_amount:.2f} / {self.max_daily_loss}%)")
            return None
        
        print(f"[OK] Risk checks passed: {len(positions) if positions else 0}/{self.max_positions} positions, Free margin: ${account_info.margin_free:.2f}")
        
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
            print(f"[ERROR] Order failed: No result")
            return None
        
        if result.retcode != mt5.TRADE_RETCODE_DONE:
            print(f"[ERROR] Order failed: {result.retcode} - {result.comment}")
            return None
        
        print(f"[OK] Trade placed: {symbol} {direction} @ {entry_price:.5f}")
        
        # RECORD TRADE DATA FOR LEARNING (V5 Preparation)
        try:
            # We add the actual executed price/volume to the log
            log_data = signal.copy()
            log_data['executed_price'] = result.price
            log_data['executed_volume'] = result.volume
            log_data['ticket'] = result.order
            self.active_learner.log_trade_data(log_data)
        except Exception as e:
            print(f"[WARNING] Could not log trade data: {e}")
        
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
            'timestamp': datetime.now()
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
            print(f"[ERROR] ML prediction error for {symbol}: {e}")
            return 0, 0.0
    
    def _get_technical_direction(self, df: pd.DataFrame) -> Optional[str]:
        """
        Get simple technical direction when ML is uncertain (HOLD)
        Uses basic trend indicators to suggest a direction
        Returns 'BUY', 'SELL', or None
        """
        try:
            # Calculate basic indicators
            close = df['close'].iloc[-1]
            sma_20 = df['close'].rolling(20).mean().iloc[-1]
            sma_50 = df['close'].rolling(50).mean().iloc[-1]
            
            # RSI
            delta = df['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            rsi = (100 - (100 / (1 + rs))).iloc[-1]
            
            # Count bullish/bearish signals
            bullish = 0
            bearish = 0
            
            # Trend: Price above/below SMAs
            if close > sma_20:
                bullish += 1
            else:
                bearish += 1
                
            if close > sma_50:
                bullish += 1
            else:
                bearish += 1
            
            # SMA crossover
            if sma_20 > sma_50:
                bullish += 1
            else:
                bearish += 1
            
            # RSI direction
            if 40 < rsi < 60:
                # Neutral RSI - no signal
                pass
            elif rsi < 40:
                bullish += 1  # Oversold = potential buy
            elif rsi > 60:
                bearish += 1  # Overbought = potential sell
            
            # Need clear majority (at least 3 of 4 signals)
            if bullish >= 3 and bearish <= 1:
                return 'BUY'
            elif bearish >= 3 and bullish <= 1:
                return 'SELL'
            
            return None  # No clear direction
            
        except Exception as e:
            return None
    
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
            print(f"[ERROR] Technical analysis error: {e}")
            return None, 0.0

