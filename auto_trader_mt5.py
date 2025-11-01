"""
AUTO TRADER MIT MT5 INTEGRATION
Vollautomatischer Trading Bot für BlackBull Markets

⚠️⚠️⚠️ WICHTIG ⚠️⚠️⚠️
- IMMER ZUERST MIT DEMO ACCOUNT TESTEN!
- MT5 Terminal muss LAUFEN sein!
- Stelle sicher du bist eingeloggt in MT5!
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import time
import yaml
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from data_collector import DataCollector
from hybrid_scalping_strategy import HybridScalpingStrategy
from mt5_connector import MT5Connector
from reinforcement_learning_trader import ReinforcementLearningTrader
from utils import TradingLogger
from trade_database import TradeDatabase
from adaptive_parameter_manager import AdaptiveParameterManager
from rl_agent import TradingRLAgent


class AutoTraderMT5:
    """
    Vollautomatischer Trading Bot mit MT5
    
    Features:
    - Verbindet mit MT5 (BlackBull Markets)
    - Nutzt Hybrid Scalping Strategy
    - Placed Orders automatisch
    - Managed Positions
    - Risk Management
    - Reinforcement Learning (optional)
    """
    
    def __init__(self, config_file: str = "config/mt5_config.yaml"):
        """Initialize Auto Trader"""
        self.logger = TradingLogger("auto_trader").get_logger()
        
        # Load config
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        # Trading mode
        self.mode = self.config['mt5']['trading']['mode']
        is_demo = (self.mode == 'demo')
        
        # MT5 credentials
        mt5_config = self.config['mt5'][self.mode]
        self.account = mt5_config['account']
        self.password = mt5_config['password']
        self.server = mt5_config['server']
        
        # Validate config
        if self.account == 0000000 or self.password == "yourpassword":
            self.logger.error("="*80)
            self.logger.error("⚠️  MT5 ACCOUNT NOT CONFIGURED!")
            self.logger.error("="*80)
            self.logger.error("Please edit config/mt5_config.yaml with your MT5 credentials!")
            self.logger.error("See MT5_SETUP_GUIDE.md for instructions.")
            sys.exit(1)
        
        # Initialize components
        self.mt5 = MT5Connector(self.account, self.password, self.server, demo=is_demo)
        
        # Initialize AI Learning components
        self.logger.info("Initializing AI Learning components...")
        self.trade_db = TradeDatabase()
        self.adaptive_params = AdaptiveParameterManager(self.trade_db)
        self.rl_agents = {}  # RL agents per symbol
        self.logger.info("✅ AI Learning components initialized!")
        
        # Load models for all trading symbols
        models_dict = {}
        symbols_to_trade = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']  # 24/7 TRADING! All 7 symbols
        
        for symbol in symbols_to_trade:
            # Find model for this symbol (prefer V3 Ultimate > OPTIMIZED > Scalping)
            v3_files = [f for f in os.listdir('models') 
                       if f.startswith(symbol) and 'ultimate_v3' in f.lower() and f.endswith('.pkl')]
            optimized_files = [f for f in os.listdir('models') 
                              if f.startswith(symbol) and 'OPTIMIZED' in f and f.endswith('.pkl')]
            standard_files = [f for f in os.listdir('models') 
                             if f.startswith(symbol) and 'scalping' in f.lower() 
                             and 'OPTIMIZED' not in f and f.endswith('.pkl')]
            
            if v3_files:
                # Use most recent V3 Ultimate model (BEST!)
                latest_model = sorted(v3_files)[-1]
                model_path = os.path.join('models', latest_model)
                models_dict[symbol] = model_path
                self.logger.info(f"Found V3 ULTIMATE model for {symbol}: {latest_model}")
            elif optimized_files:
                # Use most recent OPTIMIZED model
                latest_model = sorted(optimized_files)[-1]
                model_path = os.path.join('models', latest_model)
                models_dict[symbol] = model_path
                self.logger.info(f"Found OPTIMIZED model for {symbol}: {latest_model}")
            elif standard_files:
                # Fallback to standard model
                latest_model = sorted(standard_files)[-1]
                model_path = os.path.join('models', latest_model)
                models_dict[symbol] = model_path
                self.logger.info(f"Found model for {symbol}: {latest_model}")
            else:
                self.logger.warning(f"No model found for {symbol} - will use technical signals only")
        
        # Initialize strategy with all models
        self.strategy = HybridScalpingStrategy(models_dict=models_dict, config=self.config)
        self.data_collector = DataCollector("data")
        
        # Reinforcement Learning (optional)
        self.use_rl = self.config.get('use_rl', False)
        if self.use_rl:
            self.rl_trader = ReinforcementLearningTrader(base_capital=0)  # Will update with real balance
        
        # Trading settings
        # Trade all 5 symbols with Adaptive Learning (weak ones will be auto-disabled!)
        self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']  # 24/7 TRADING! All 7 symbols
        self.auto_execute = self.config['mt5']['execution']['auto_execute']
        self.require_confirmation = self.config['mt5']['execution']['require_confirmation']
        self.min_confidence = self.config['mt5']['execution']['min_confidence']
        
        # Risk settings
        self.max_risk_per_trade_pct = self.config['mt5']['risk']['max_risk_per_trade_pct'] / 100
        self.max_daily_loss_pct = self.config['mt5']['risk']['max_daily_loss_pct'] / 100
        self.max_positions = self.config['mt5']['risk']['max_positions']
        
        # State tracking
        self.daily_pnl = 0
        self.daily_trades = 0
        self.initial_balance = 0
        
        self.logger.info("="*80)
        self.logger.info("AUTO TRADER MT5 INITIALIZED")
        self.logger.info("="*80)
        self.logger.info(f"Mode: {self.mode.upper()}")
        self.logger.info(f"Account: {self.account}")
        self.logger.info(f"Server: {self.server}")
        self.logger.info(f"Auto Execute: {self.auto_execute}")
        self.logger.info(f"Symbols: {', '.join(self.symbols)}")
        self.logger.info("="*80)
    
    def connect(self) -> bool:
        """Connect to MT5"""
        if not self.mt5.connect():
            self.logger.error("Failed to connect to MT5!")
            self.logger.error("\nTroubleshooting:")
            self.logger.error("  1. Is MT5 terminal running?")
            self.logger.error("  2. Are you logged in?")
            self.logger.error("  3. Check config/mt5_config.yaml credentials")
            self.logger.error("  4. See MT5_SETUP_GUIDE.md for help")
            return False
        
        # Get initial balance
        account_info = self.mt5.get_account_info()
        if account_info:
            self.initial_balance = account_info['balance']
            
            if self.use_rl:
                self.rl_trader.base_capital = self.initial_balance
        
        return True
    
    def disconnect(self):
        """Disconnect from MT5"""
        self.mt5.disconnect()
    
    def load_latest_data(self, symbol: str, bars: int = 200) -> Optional[pd.DataFrame]:
        """
        Load latest LIVE data for symbol from MT5
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            bars: Number of bars to fetch (default 200 for proper indicator calculation)
            
        Returns:
            DataFrame with OHLC data or None
        """
        try:
            # Get MT5 symbol name
            mt5_symbol = self.config['symbol_mapping'].get(symbol, symbol)
            
            # Fetch LIVE data from MT5
            df = self.mt5.get_ohlc_data(mt5_symbol, timeframe='5m', bars=bars)
            
            if df is None or len(df) < 50:
                self.logger.warning(f"Not enough data for {symbol} (got {len(df) if df is not None else 0} bars)")
                return None
            
            self.logger.debug(f"Loaded {len(df)} LIVE bars for {symbol}")
            return df
            
        except Exception as e:
            self.logger.error(f"Error loading LIVE data for {symbol}: {e}")
            return None
    
    def load_multi_symbol_data(self, symbols: List[str], bars: int = 200) -> Dict[str, pd.DataFrame]:
        """
        Load LIVE data for multiple symbols from MT5
        (Needed for V3 multi-asset features)
        
        Args:
            symbols: List of symbols (e.g., ['EURUSD', 'GBPUSD', 'USDJPY'])
            bars: Number of bars to fetch
            
        Returns:
            Dictionary mapping symbol -> DataFrame
        """
        data_dict = {}
        
        for symbol in symbols:
            df = self.load_latest_data(symbol, bars=bars)
            if df is not None:
                data_dict[symbol] = df
                self.logger.debug(f"Loaded {len(df)} bars for {symbol}")
        
        return data_dict
    
    def scan_for_signals(self) -> List[Dict]:
        """Scan all symbols for trading signals"""
        self.logger.info("🔍 SCANNING FOR SIGNALS...")
        signals = []
        
        # For V3 models: Load ALL symbols data (needed for multi-asset features)
        # Load data for all trading symbols (needed for correlations)
        all_symbols_for_features = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
        self.logger.info(f"📊 Loading data for: {', '.join(all_symbols_for_features)}")
        multi_symbol_data = self.load_multi_symbol_data(all_symbols_for_features, bars=200)
        self.logger.info(f"✅ Loaded data for {len(multi_symbol_data)} symbols: {list(multi_symbol_data.keys())}")
        
        if len(multi_symbol_data) < len(all_symbols_for_features):
            self.logger.warning(f"Could not load all required symbols for V3 features")
            self.logger.warning(f"Loaded: {list(multi_symbol_data.keys())}")
        
        self.logger.info(f"🎯 Checking signals for: {', '.join(self.symbols)}")
        
        for symbol in self.symbols:
            self.logger.info(f"\n📈 [{symbol}] Analyzing...")
            
            # Check if symbol is enabled (Adaptive Learning)
            if not self.adaptive_params.should_trade_symbol(symbol):
                self.logger.info(f"[{symbol}] ⛔ DISABLED by Adaptive Parameters (poor performance)")
                continue
            
            # Get data for this symbol
            df = multi_symbol_data.get(symbol)
            if df is None or len(df) < 100:
                self.logger.warning(f"[{symbol}] ❌ No data, skipping")
                continue
            
            self.logger.info(f"[{symbol}] ✅ Got {len(df)} bars of data")
            
            try:
                # Get signal from strategy (pass all symbol data for V3 features)
                signal, metadata = self.strategy.generate_hybrid_signal(
                    df,
                    symbol=symbol,
                    min_model_confidence=self.min_confidence,
                    multi_symbol_data=multi_symbol_data  # Pass all data for V3 features!
                )
                
                # LOG SIGNAL DETAILS FOR DEBUGGING
                self.logger.info(f"[{symbol}] Signal: {signal} | Confidence: {metadata.get('model_confidence', 0):.2%} | Reason: {metadata.get('reason', 'N/A')}")
                
                if signal == 0:
                    continue
                
                # Check if should trade
                should_trade, reason = self.strategy.should_trade(df, metadata)
                if not should_trade:
                    self.logger.info(f"[{symbol}] ⚠️ Signal FILTERED - {reason}")
                    continue
                
                # Calculate entry and stops
                current_price = df['close'].iloc[-1]
                stop_loss, take_profit = self.strategy.calculate_dynamic_stops(
                    df, signal, current_price
                )
                
                # Get symbol info from MT5
                mt5_symbol = self.config['symbol_mapping'].get(symbol, symbol)
                symbol_info = self.mt5.get_symbol_info(mt5_symbol)
                
                if symbol_info is None:
                    self.logger.warning(f"Could not get MT5 info for {mt5_symbol}")
                    continue
                
                # Calculate pips
                if signal == 1:
                    sl_pips = (current_price - stop_loss) / symbol_info['point'] / 10
                    tp_pips = (take_profit - current_price) / symbol_info['point'] / 10
                else:
                    sl_pips = (stop_loss - current_price) / symbol_info['point'] / 10
                    tp_pips = (current_price - take_profit) / symbol_info['point'] / 10
                
                # Calculate lot size based on risk
                account_info = self.mt5.get_account_info()
                if account_info is None:
                    continue
                
                risk_amount = account_info['balance'] * self.max_risk_per_trade_pct
                lot_size = self.mt5.calculate_lot_size(mt5_symbol, risk_amount, sl_pips)
                
                # Create signal
                signal_data = {
                    'timestamp': datetime.now(),
                    'symbol': symbol,
                    'mt5_symbol': mt5_symbol,
                    'direction': 'buy' if signal == 1 else 'sell',
                    'entry': current_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'sl_pips': sl_pips,
                    'tp_pips': tp_pips,
                    'lot_size': lot_size,
                    'risk_reward': tp_pips / sl_pips if sl_pips > 0 else 0,
                    'confidence': metadata.get('model_confidence', 0),
                    'reason': metadata.get('reason', 'N/A')
                }
                
                signals.append(signal_data)
                self.logger.info(f"🚀 [SIGNAL FOUND!] {symbol} {signal_data['direction'].upper()} @ {current_price:.5f}")
                self.logger.info(f"   💰 Confidence: {signal_data['confidence']:.1%} | SL: {sl_pips:.1f} pips | TP: {tp_pips:.1f} pips | R:R {signal_data['risk_reward']:.1f}")
                
            except Exception as e:
                self.logger.error(f"❌ Error scanning {symbol}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        self.logger.info(f"\n✅ Scan complete: Found {len(signals)} signal(s)")
        return signals
    
    def execute_signal(self, signal: Dict) -> bool:
        """
        Execute trading signal
        
        Args:
            signal: Signal dictionary
            
        Returns:
            True if order placed successfully
        """
        # Check if should execute
        if not self.auto_execute:
            self.logger.info("Auto-execute is OFF - Signal not executed")
            return False
        
        # Check max positions
        current_positions = self.mt5.get_positions()
        if len(current_positions) >= self.max_positions:
            self.logger.warning(f"Max positions ({self.max_positions}) reached - Signal skipped")
            return False
        
        # Check daily loss limit
        account_info = self.mt5.get_account_info()
        if account_info:
            daily_loss_pct = (self.initial_balance - account_info['balance']) / self.initial_balance
            if daily_loss_pct >= self.max_daily_loss_pct:
                self.logger.warning(f"Daily loss limit ({self.max_daily_loss_pct*100}%) reached - Trading stopped")
                return False
        
        # Ask for confirmation if required
        if self.require_confirmation:
            print("\n" + "="*80)
            print(f"TRADE CONFIRMATION REQUIRED")
            print("="*80)
            print(f"Symbol:      {signal['symbol']}")
            print(f"Direction:   {signal['direction'].upper()}")
            print(f"Entry:       {signal['entry']:.5f}")
            print(f"Stop Loss:   {signal['stop_loss']:.5f} ({signal['sl_pips']:.1f} pips)")
            print(f"Take Profit: {signal['take_profit']:.5f} ({signal['tp_pips']:.1f} pips)")
            print(f"Lot Size:    {signal['lot_size']:.2f}")
            print(f"Risk/Reward: 1:{signal['risk_reward']:.1f}")
            print(f"Confidence:  {signal['confidence']*100:.0f}%")
            print("="*80)
            
            response = input("Execute this trade? (yes/no): ").lower()
            if response not in ['yes', 'y']:
                self.logger.info("Trade declined by user")
                return False
        
        # Place order
        ticket = self.mt5.place_order(
            symbol=signal['mt5_symbol'],
            order_type=signal['direction'],
            volume=signal['lot_size'],
            stop_loss=signal['stop_loss'],
            take_profit=signal['take_profit'],
            comment=f"AI Bot {signal['confidence']*100:.0f}%"
        )
        
        if ticket is None:
            self.logger.error("Failed to place order")
            return False
        
        self.daily_trades += 1
        self.logger.info(f"[SUCCESS] Order placed! Ticket: {ticket}")
        
        # 🧠 AI LEARNING: Save trade to database
        try:
            from datetime import datetime
            trade_data = {
                'timestamp': datetime.now().isoformat(),
                'symbol': signal['symbol'],
                'direction': signal['direction'].upper(),
                'entry_price': signal['entry'],
                'lot_size': signal['lot_size'],
                'stop_loss': signal['stop_loss'],
                'take_profit': signal['take_profit'],
                'model_confidence': signal.get('confidence', 0),
                'technical_signal': signal.get('technical_signal', 0),
                'rsi': signal.get('rsi'),
                'atr': signal.get('atr'),
                'adx': signal.get('adx'),
                'market_regime': signal.get('market_regime'),
                'session': signal.get('session'),
                'model_version': 'v3_ultimate'
            }
            
            trade_id = self.trade_db.add_trade(trade_data)
            self.logger.info(f"🧠 Trade #{trade_id} saved to learning database")
            
            # Store trade_id for later closing
            signal['trade_db_id'] = trade_id
            signal['ticket'] = ticket
            
        except Exception as e:
            self.logger.error(f"Failed to save trade to database: {e}")
        
        return True
    
    def manage_positions(self):
        """Check and manage open positions"""
        positions = self.mt5.get_positions()
        
        for pos in positions:
            # Check if position should be closed (e.g., trailing stop logic)
            # For now, SL/TP handled by MT5
            pass
    
    def update_learning_components(self):
        """
        🧠 AI LEARNING: Update learning components
        - Check for closed trades
        - Train RL agents
        - Update adaptive parameters
        """
        try:
            self.logger.debug("🧠 Updating AI learning components...")
            
            # Update adaptive parameters (every 10+ trades)
            for symbol in self.symbols:
                trades = self.trade_db.get_recent_trades(symbol, limit=100)
                closed_trades = trades[trades['status'] == 'CLOSED'] if not trades.empty else []
                
                if len(closed_trades) >= 10:
                    self.logger.info(f"🧠 [{symbol}] Updating adaptive parameters ({len(closed_trades)} trades)...")
                    self.adaptive_params.update_parameters(symbol)
            
            # Save updated parameters
            self.adaptive_params.save_to_file()
            
        except Exception as e:
            self.logger.error(f"Error updating learning components: {e}")
    
    def run(self, duration_hours: int = 8):
        """
        Run auto trader
        
        Args:
            duration_hours: How many hours to run
        """
        if not self.connect():
            return
        
        self.logger.info("\n" + "="*80)
        self.logger.info("AUTO TRADER IS NOW LIVE!")
        self.logger.info("="*80)
        self.logger.info(f"Running for {duration_hours} hours")
        self.logger.info(f"Press Ctrl+C to stop")
        self.logger.info("="*80)
        
        start_time = datetime.now()
        end_time = start_time + timedelta(hours=duration_hours)
        
        try:
            while datetime.now() < end_time:
                # Scan for signals
                signals = self.scan_for_signals()
                
                # Execute signals
                for signal in signals:
                    self.execute_signal(signal)
                
                # Manage positions
                self.manage_positions()
                
                # 🧠 AI LEARNING: Update learning components every 5 minutes
                if datetime.now().minute % 5 == 0 and datetime.now().second < 10:
                    self.update_learning_components()
                
                # Status update every 30 seconds
                if datetime.now().second % 30 == 0:
                    account_info = self.mt5.get_account_info()
                    if account_info:
                        pnl = account_info['balance'] - self.initial_balance
                        pnl_pct = (pnl / self.initial_balance) * 100
                        
                        print(f"\r[{datetime.now().strftime('%H:%M:%S')}] "
                              f"Balance: ${account_info['balance']:.2f} "
                              f"P&L: ${pnl:+.2f} ({pnl_pct:+.1f}%) "
                              f"Positions: {len(self.mt5.get_positions())} "
                              f"Trades: {self.daily_trades}", 
                              end='', flush=True)
                
                # Wait 30 seconds (check every 30 seconds for more trade opportunities)
                time.sleep(30)
                
        except KeyboardInterrupt:
            self.logger.warning("\n\nBot stopped by user (Ctrl+C)")
        except Exception as e:
            self.logger.error(f"\n\nError: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Display summary
            self.display_summary()
            self.disconnect()
    
    def display_summary(self):
        """Display trading summary"""
        account_info = self.mt5.get_account_info()
        
        if account_info:
            final_balance = account_info['balance']
            total_pnl = final_balance - self.initial_balance
            pnl_pct = (total_pnl / self.initial_balance) * 100
            
            self.logger.info("\n" + "="*80)
            self.logger.info("TRADING SESSION SUMMARY")
            self.logger.info("="*80)
            self.logger.info(f"Starting Balance: ${self.initial_balance:.2f}")
            self.logger.info(f"Ending Balance:   ${final_balance:.2f}")
            self.logger.info(f"Total P&L:        ${total_pnl:+.2f} ({pnl_pct:+.1f}%)")
            self.logger.info(f"Trades Executed:  {self.daily_trades}")
            self.logger.info(f"Open Positions:   {len(self.mt5.get_positions())}")
            self.logger.info("="*80)


def main():
    """Main entry point"""
    print("="*80)
    print("AUTO TRADER MT5 - BLACKBULL MARKETS")
    print("="*80)
    print("\n[!!!] WICHTIG [!!!]")
    print("- MT5 Terminal muss LAUFEN sein!")
    print("- Du musst EINGELOGGT sein in MT5!")
    print("- TESTE ZUERST MIT DEMO ACCOUNT!")
    print("")
    print("Hast du config/mt5_config.yaml konfiguriert?")
    print("Lies MT5_SETUP_GUIDE.md für Hilfe!")
    print("="*80)
    
    response = input("\nMT5 läuft und config ist fertig? (yes/no): ").lower()
    if response not in ['yes', 'y']:
        print("\nBitte:")
        print("  1. Starte MT5 Terminal")
        print("  2. Logge dich ein")
        print("  3. Editiere config/mt5_config.yaml")
        print("  4. Starte diesen Bot erneut")
        return
    
    print("\nWie viele Stunden soll der Bot laufen?")
    try:
        hours = int(input("Enter hours (default 4): ") or "4")
    except:
        hours = 4
    
    print(f"\n[OK] Bot wird für {hours} Stunden laufen")
    print("\nStarting in 3 seconds...")
    time.sleep(3)
    
    # Create and run bot
    bot = AutoTraderMT5()
    bot.run(duration_hours=hours)


if __name__ == "__main__":
    main()

