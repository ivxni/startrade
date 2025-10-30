"""
Semi-Auto Signal Bot
Shows you only the BEST 5-10 trading setups per day

HOW IT WORKS:
1. Scans market every 5 minutes
2. Finds highest-confidence signals
3. Shows you TOP opportunities
4. YOU decide to trade or not in MT5

PERFECT FOR:
- Learning while trading
- Keeping control
- Building confidence
- Phase 1: 100€ -> 500€ safely
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import time
from datetime import datetime, timedelta
from typing import List, Dict

from data_collector import DataCollector
from hybrid_scalping_strategy import HybridScalpingStrategy
from utils import TradingLogger
import json


class SignalBot:
    """
    Semi-Auto Signal Bot
    
    Finds and displays only HIGH-QUALITY trading signals
    YOU trade them manually in MT5
    """
    
    def __init__(self, model_path: str = None):
        """Initialize Signal Bot"""
        self.logger = TradingLogger("signal_bot").get_logger()
        
        self.logger.info("="*80)
        self.logger.info("SEMI-AUTO SIGNAL BOT")
        self.logger.info("="*80)
        
        # Initialize strategy
        self.strategy = HybridScalpingStrategy(model_path=model_path)
        self.data_collector = DataCollector("data")
        
        # Symbols to scan
        self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
        
        # Signal tracking
        self.signals_today = []
        self.max_signals_per_day = 15  # Show max 15 signals/day
        self.min_confidence = 0.55  # Minimum 55% confidence
        
        # Last check times
        self.last_check = {}
        for symbol in self.symbols:
            self.last_check[symbol] = datetime.now() - timedelta(hours=1)
        
        self.logger.info(f"Scanning symbols: {', '.join(self.symbols)}")
        self.logger.info(f"Max signals/day: {self.max_signals_per_day}")
        self.logger.info(f"Min confidence: {self.min_confidence*100:.0f}%")
        self.logger.info("="*80)
    
    def load_latest_data(self, symbol: str, bars: int = 200) -> pd.DataFrame:
        """Load latest data for symbol"""
        try:
            # Find data file
            data_files = [f for f in os.listdir('data') 
                         if f.startswith(symbol) and '5m' in f]
            
            if not data_files:
                self.logger.warning(f"No 5m data for {symbol}")
                return None
            
            # Load most recent
            df = self.data_collector.load_data(os.path.join('data', data_files[-1]))
            return df.tail(bars)
            
        except Exception as e:
            self.logger.error(f"Error loading data for {symbol}: {e}")
            return None
    
    def scan_for_signals(self) -> List[Dict]:
        """
        Scan all symbols for trading signals
        
        Returns:
            List of signal dictionaries
        """
        signals = []
        
        for symbol in self.symbols:
            # Load data
            df = self.load_latest_data(symbol)
            if df is None or len(df) < 100:
                continue
            
            # Check for signal
            try:
                signal, metadata = self.strategy.generate_hybrid_signal(
                    df,
                    min_model_confidence=self.min_confidence
                )
                
                if signal == 0:
                    continue
                
                # Check if should trade
                should_trade, reason = self.strategy.should_trade(df, metadata)
                if not should_trade:
                    self.logger.debug(f"{symbol}: Signal found but filtered: {reason}")
                    continue
                
                # Calculate entry and stops
                current_price = df['close'].iloc[-1]
                stop_loss, take_profit = self.strategy.calculate_dynamic_stops(
                    df, signal, current_price
                )
                
                # Calculate pips
                if signal == 1:
                    sl_pips = (current_price - stop_loss) / 0.0001
                    tp_pips = (take_profit - current_price) / 0.0001
                else:
                    sl_pips = (stop_loss - current_price) / 0.0001
                    tp_pips = (current_price - take_profit) / 0.0001
                
                # Create signal
                signal_data = {
                    'timestamp': datetime.now(),
                    'symbol': symbol,
                    'direction': 'BUY' if signal == 1 else 'SELL',
                    'entry': current_price,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit,
                    'sl_pips': sl_pips,
                    'tp_pips': tp_pips,
                    'risk_reward': tp_pips / sl_pips if sl_pips > 0 else 0,
                    'model_confidence': metadata.get('model_confidence', 0),
                    'reason': metadata.get('reason', 'N/A'),
                    'rsi': metadata.get('rsi', 0),
                    'technical_signal': metadata.get('technical_signal', 0),
                    'model_signal': metadata.get('model_signal', 0)
                }
                
                signals.append(signal_data)
                self.logger.info(f"[NEW SIGNAL] {symbol} {signal_data['direction']} @ {current_price:.5f}")
                
            except Exception as e:
                self.logger.error(f"Error scanning {symbol}: {e}")
                continue
        
        return signals
    
    def display_signal(self, signal: Dict, index: int):
        """Display signal in nice format"""
        print("\n" + "="*80)
        print(f"SIGNAL #{index} - {signal['timestamp'].strftime('%H:%M:%S')}")
        print("="*80)
        print(f"Symbol:          {signal['symbol']}")
        print(f"Direction:       {signal['direction']}")
        print(f"Entry Price:     {signal['entry']:.5f}")
        print(f"Stop Loss:       {signal['stop_loss']:.5f} ({signal['sl_pips']:.1f} pips)")
        print(f"Take Profit:     {signal['take_profit']:.5f} ({signal['tp_pips']:.1f} pips)")
        print(f"Risk/Reward:     1:{signal['risk_reward']:.1f}")
        print(f"Model Confidence: {signal['model_confidence']*100:.0f}%")
        print(f"Reason:          {signal['reason']}")
        print(f"RSI:             {signal['rsi']:.1f}")
        print("="*80)
        print("\nTO TRADE IN MT5:")
        if signal['direction'] == 'BUY':
            print(f"  1. Buy {signal['symbol']} at market")
        else:
            print(f"  1. Sell {signal['symbol']} at market")
        print(f"  2. Set Stop Loss:    {signal['stop_loss']:.5f}")
        print(f"  3. Set Take Profit:  {signal['take_profit']:.5f}")
        print(f"  4. Suggested Lot Size: 0.1-0.5 lots (depending on capital)")
        print("="*80)
    
    def run(self, duration_hours: int = 8):
        """
        Run signal bot for specified hours
        
        Args:
            duration_hours: How many hours to run (default 8 = full trading day)
        """
        self.logger.info("\n" + "="*80)
        self.logger.info("SIGNAL BOT IS NOW ACTIVE!")
        self.logger.info("="*80)
        self.logger.info(f"Running for {duration_hours} hours")
        self.logger.info(f"Will show you TOP {self.max_signals_per_day} signals")
        self.logger.info("\nMonitoring market... (Press Ctrl+C to stop)")
        self.logger.info("="*80)
        
        start_time = datetime.now()
        end_time = start_time + timedelta(hours=duration_hours)
        
        signal_counter = 0
        
        try:
            while datetime.now() < end_time:
                # Check if we've reached max signals
                if len(self.signals_today) >= self.max_signals_per_day:
                    self.logger.info(f"\nMax signals ({self.max_signals_per_day}) reached for today!")
                    self.logger.info("Bot will continue monitoring but won't show more signals.")
                    time.sleep(300)  # Check every 5 min
                    continue
                
                # Scan for signals
                new_signals = self.scan_for_signals()
                
                # Display new signals
                for signal in new_signals:
                    # Check if not duplicate
                    is_duplicate = False
                    for old_signal in self.signals_today:
                        if (old_signal['symbol'] == signal['symbol'] and
                            old_signal['direction'] == signal['direction'] and
                            (signal['timestamp'] - old_signal['timestamp']).seconds < 600):
                            is_duplicate = True
                            break
                    
                    if not is_duplicate:
                        signal_counter += 1
                        self.display_signal(signal, signal_counter)
                        self.signals_today.append(signal)
                        
                        # Save signal
                        self.save_signal(signal)
                
                # Status update
                if datetime.now().second % 30 == 0:  # Every 30 seconds
                    print(f"\r[{datetime.now().strftime('%H:%M:%S')}] Signals today: {len(self.signals_today)}/{self.max_signals_per_day} | Scanning...", end='', flush=True)
                
                # Wait 1 second before next scan
                time.sleep(1)
                
        except KeyboardInterrupt:
            self.logger.warning("\n\nBot stopped by user (Ctrl+C)")
        
        # Summary
        self.display_daily_summary()
    
    def save_signal(self, signal: Dict):
        """Save signal to file"""
        try:
            signals_dir = 'signals'
            os.makedirs(signals_dir, exist_ok=True)
            
            filename = f"{signals_dir}/signals_{datetime.now().strftime('%Y%m%d')}.json"
            
            # Load existing
            if os.path.exists(filename):
                with open(filename, 'r') as f:
                    signals = json.load(f)
            else:
                signals = []
            
            # Add new signal (convert timestamp to string)
            signal_copy = signal.copy()
            signal_copy['timestamp'] = signal_copy['timestamp'].isoformat()
            signals.append(signal_copy)
            
            # Save
            with open(filename, 'w') as f:
                json.dump(signals, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to save signal: {e}")
    
    def display_daily_summary(self):
        """Display summary of signals"""
        self.logger.info("\n" + "="*80)
        self.logger.info("DAILY SIGNAL SUMMARY")
        self.logger.info("="*80)
        self.logger.info(f"Total Signals Shown: {len(self.signals_today)}")
        
        if len(self.signals_today) > 0:
            buy_signals = len([s for s in self.signals_today if s['direction'] == 'BUY'])
            sell_signals = len([s for s in self.signals_today if s['direction'] == 'SELL'])
            
            avg_confidence = np.mean([s['model_confidence'] for s in self.signals_today])
            avg_rr = np.mean([s['risk_reward'] for s in self.signals_today])
            
            self.logger.info(f"BUY Signals:         {buy_signals}")
            self.logger.info(f"SELL Signals:        {sell_signals}")
            self.logger.info(f"Avg Confidence:      {avg_confidence*100:.0f}%")
            self.logger.info(f"Avg Risk/Reward:     1:{avg_rr:.1f}")
            
            # By symbol
            by_symbol = {}
            for signal in self.signals_today:
                symbol = signal['symbol']
                by_symbol[symbol] = by_symbol.get(symbol, 0) + 1
            
            self.logger.info("\nSignals by Symbol:")
            for symbol, count in by_symbol.items():
                self.logger.info(f"  {symbol}: {count}")
        
        self.logger.info("="*80)
        self.logger.info(f"Signals saved to: signals/signals_{datetime.now().strftime('%Y%m%d')}.json")
        self.logger.info("="*80)


def main():
    """Main entry point"""
    print("="*80)
    print("SEMI-AUTO SIGNAL BOT")
    print("="*80)
    print("\nThis bot will:")
    print("  [X] Scan 3 currency pairs every 5 minutes")
    print("  [X] Find the BEST 5-15 trading opportunities")
    print("  [X] Show you EXACTLY what to trade in MT5")
    print("  [X] You decide when to enter (full control!)")
    print("\nBenefits:")
    print("  [X] Learn while trading")
    print("  [X] No automated risk")
    print("  [X] See AI + Technical confirmation")
    print("  [X] Perfect for Phase 1 (100€ -> 500€)")
    print("="*80)
    
    # Check for Ultimate Model
    model_files = [f for f in os.listdir('models') if 'ultimate' in f.lower() and f.endswith('.pkl')]
    
    if model_files:
        model_path = os.path.join('models', model_files[-1])
        print(f"\n[OK] Found Ultimate Model: {model_files[-1]}")
    else:
        print("\n[WARNING] No Ultimate Model found!")
        print("Bot will use technical signals only (lower accuracy)")
        model_path = None
    
    print("\nHow many hours should the bot run?")
    print("  Recommendation: 4-8 hours (one trading session)")
    try:
        hours = int(input("Enter hours (default 4): ") or "4")
    except:
        hours = 4
    
    print(f"\n[OK] Bot will run for {hours} hours")
    print("\nStarting in 3 seconds...")
    time.sleep(3)
    
    # Create and run bot
    bot = SignalBot(model_path=model_path)
    bot.run(duration_hours=hours)


if __name__ == "__main__":
    main()

