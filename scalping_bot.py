"""
⚡ HIGH-FREQUENCY SCALPING BOT ⚡

Target: 60-100 trades/day, 50-100% daily return
Timeframe: 1-minute candles
Strategy: EMA Crossover + RSI + Mean Reversion

⚠️⚠️⚠️ EXTREME RISK WARNING! ⚠️⚠️⚠️
- Can lose ALL capital in minutes!
- Only use money you can afford to lose!
- ALWAYS start with DEMO account!
- High spread costs (30-50€/day possible)
- Requires constant monitoring!

Author: AI Trading System
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import os

from data_collector import DataCollector
from scalping_strategy import ScalpingStrategy, ScalpingRiskManager
from utils import ConfigLoader, TradingLogger


class ScalpingBot:
    """
    High-Frequency Scalping Bot
    
    Executes 60-100+ trades per day automatically
    """
    
    def __init__(self, config_file: str = "config/scalping_config.yaml"):
        """Initialize Scalping Bot"""
        self.logger = TradingLogger("scalping_bot").get_logger()
        
        self.logger.warning("="*80)
        self.logger.warning("⚡⚡⚡ SCALPING BOT STARTING ⚡⚡⚡")
        self.logger.warning("="*80)
        self.logger.warning("⚠️  HIGH-FREQUENCY TRADING MODE ACTIVE!")
        self.logger.warning("⚠️  Target: 60-100 trades/day, 50-100% return")
        self.logger.warning("⚠️  Risk: Can lose EVERYTHING!")
        self.logger.warning("="*80)
        
        # Load config
        config_loader = ConfigLoader(config_file)
        self.config = config_loader.load_config()
        
        # Initialize components
        self.data_collector = DataCollector(self.config)
        self.strategy = ScalpingStrategy(self.config)
        self.risk_manager = ScalpingRiskManager(self.config)
        
        # Trading state
        self.capital = self.config['trading']['initial_capital']
        self.initial_capital = self.capital
        self.positions = {}
        self.trades_today = 0
        self.daily_pnl = 0
        self.total_trades = 0
        self.wins = 0
        self.losses = 0
        
        # Execution settings
        self.symbols = self.config['trading']['symbols']
        self.check_interval = self.config['execution']['check_interval_seconds']
        
        self.logger.info(f"Initial Capital: ${self.capital:.2f}")
        self.logger.info(f"Symbols: {', '.join(self.symbols)}")
        self.logger.info(f"Timeframe: {self.config['trading']['timeframe']}")
        self.logger.info(f"Check Interval: {self.check_interval}s")
    
    def run(self):
        """
        Main trading loop
        
        Runs continuously, checking for signals every second
        """
        self.logger.info("="*80)
        self.logger.info("🚀 SCALPING BOT IS NOW LIVE!")
        self.logger.info("="*80)
        
        last_check_time = {}
        for symbol in self.symbols:
            last_check_time[symbol] = datetime.now() - timedelta(minutes=2)
        
        try:
            while True:
                # Check if should continue trading
                can_trade, reason = self.risk_manager.can_trade(
                    self.capital,
                    self.initial_capital
                )
                
                if not can_trade:
                    self.logger.warning(f"TRADING STOPPED: {reason}")
                    self.logger.warning("="*80)
                    self.print_daily_summary()
                    break
                
                # Check each symbol
                for symbol in self.symbols:
                    # Only check every minute (new candle)
                    if (datetime.now() - last_check_time[symbol]).seconds < 60:
                        continue
                    
                    last_check_time[symbol] = datetime.now()
                    
                    # Get latest data
                    df = self.get_latest_data(symbol)
                    if df is None or len(df) < 50:
                        continue
                    
                    # Check market conditions
                    if not self.strategy.should_trade(df):
                        self.logger.debug(f"{symbol}: Market conditions not optimal")
                        continue
                    
                    # Generate signals
                    signals = self.strategy.generate_signals(df)
                    current_signal = signals.iloc[-1]
                    
                    # Execute trades
                    if current_signal != 0:
                        self.execute_trade(symbol, df, current_signal)
                    
                    # Check existing positions
                    self.check_positions(symbol, df)
                
                # Print status every 10 seconds
                if datetime.now().second % 10 == 0:
                    self.print_status()
                
                # Wait before next check
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.warning("\n⚠️  Bot stopped by user (Ctrl+C)")
            self.print_daily_summary()
        except Exception as e:
            self.logger.error(f"ERROR: {e}")
            import traceback
            traceback.print_exc()
            self.print_daily_summary()
    
    def get_latest_data(self, symbol: str, bars: int = 100) -> pd.DataFrame:
        """Get latest price data"""
        try:
            # Find latest data file
            data_files = [f for f in os.listdir('data') 
                         if f.startswith(symbol) and '1m' in f]
            
            if not data_files:
                self.logger.warning(f"No data file found for {symbol}")
                return None
            
            # Load most recent file
            df = self.data_collector.load_data(os.path.join('data', data_files[-1]))
            
            # Return last N bars
            return df.tail(bars)
            
        except Exception as e:
            self.logger.error(f"Error loading data for {symbol}: {e}")
            return None
    
    def execute_trade(self, symbol: str, df: pd.DataFrame, signal: int):
        """Execute a trade"""
        # Check if already in position
        if symbol in self.positions:
            self.logger.debug(f"{symbol}: Already in position, skipping")
            return
        
        # Get current price
        current_price = df['close'].iloc[-1]
        
        # Calculate stops
        stop_loss, take_profit = self.strategy.calculate_stops(df, signal, current_price)
        
        # Calculate position size
        stop_distance_pips = abs(current_price - stop_loss) / 0.0001
        position_size = self.strategy.get_position_size(
            self.capital,
            risk_per_trade=self.config['risk']['max_risk_per_trade'],
            stop_distance_pips=stop_distance_pips
        )
        
        # Create position
        position = {
            'symbol': symbol,
            'direction': 'BUY' if signal == 1 else 'SELL',
            'entry_price': current_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'position_size': position_size,
            'entry_time': datetime.now()
        }
        
        self.positions[symbol] = position
        self.trades_today += 1
        self.total_trades += 1
        
        self.logger.info("="*80)
        self.logger.info(f"🚀 NEW TRADE #{self.total_trades}")
        self.logger.info(f"   Symbol: {symbol}")
        self.logger.info(f"   Direction: {position['direction']}")
        self.logger.info(f"   Entry: {current_price:.5f}")
        self.logger.info(f"   Stop Loss: {stop_loss:.5f} ({stop_distance_pips:.1f} pips)")
        self.logger.info(f"   Take Profit: {take_profit:.5f}")
        self.logger.info(f"   Size: {position_size:.2f} lots")
        self.logger.info("="*80)
    
    def check_positions(self, symbol: str, df: pd.DataFrame):
        """Check if position hit SL or TP"""
        if symbol not in self.positions:
            return
        
        position = self.positions[symbol]
        current_price = df['close'].iloc[-1]
        
        # Check stop loss
        if position['direction'] == 'BUY':
            if current_price <= position['stop_loss']:
                self.close_position(symbol, current_price, 'STOP_LOSS')
                return
            elif current_price >= position['take_profit']:
                self.close_position(symbol, current_price, 'TAKE_PROFIT')
                return
        else:  # SELL
            if current_price >= position['stop_loss']:
                self.close_position(symbol, current_price, 'STOP_LOSS')
                return
            elif current_price <= position['take_profit']:
                self.close_position(symbol, current_price, 'TAKE_PROFIT')
                return
    
    def close_position(self, symbol: str, exit_price: float, reason: str):
        """Close position and calculate P&L"""
        position = self.positions[symbol]
        
        # Calculate P&L
        if position['direction'] == 'BUY':
            pips = (exit_price - position['entry_price']) / 0.0001
        else:  # SELL
            pips = (position['entry_price'] - exit_price) / 0.0001
        
        # P&L in currency (1 pip = $10 per 1.0 lot)
        profit = pips * 10 * position['position_size']
        
        # Update capital
        self.capital += profit
        self.daily_pnl += profit
        
        # Update stats
        if profit > 0:
            self.wins += 1
            emoji = "✅"
        else:
            self.losses += 1
            emoji = "❌"
        
        # Record in risk manager
        self.risk_manager.record_trade(profit)
        
        # Calculate hold time
        hold_time = (datetime.now() - position['entry_time']).seconds / 60
        
        self.logger.info("="*80)
        self.logger.info(f"{emoji} TRADE CLOSED - {reason}")
        self.logger.info(f"   Symbol: {symbol}")
        self.logger.info(f"   Direction: {position['direction']}")
        self.logger.info(f"   Entry: {position['entry_price']:.5f}")
        self.logger.info(f"   Exit: {exit_price:.5f}")
        self.logger.info(f"   Pips: {pips:+.1f}")
        self.logger.info(f"   P&L: ${profit:+.2f}")
        self.logger.info(f"   Hold Time: {hold_time:.1f} min")
        self.logger.info(f"   Capital: ${self.capital:.2f} ({(self.capital/self.initial_capital-1)*100:+.1f}%)")
        self.logger.info("="*80)
        
        # Remove position
        del self.positions[symbol]
    
    def print_status(self):
        """Print current status"""
        win_rate = (self.wins / self.total_trades * 100) if self.total_trades > 0 else 0
        daily_return = ((self.capital / self.initial_capital) - 1) * 100
        
        status = (
            f"\n📊 STATUS: "
            f"Capital: ${self.capital:.2f} ({daily_return:+.1f}%) | "
            f"Trades: {self.total_trades} | "
            f"Win Rate: {win_rate:.1f}% | "
            f"Open: {len(self.positions)}"
        )
        
        self.logger.info(status)
    
    def print_daily_summary(self):
        """Print daily summary"""
        win_rate = (self.wins / self.total_trades * 100) if self.total_trades > 0 else 0
        daily_return = ((self.capital / self.initial_capital) - 1) * 100
        avg_win = self.daily_pnl / self.total_trades if self.total_trades > 0 else 0
        
        self.logger.info("\n" + "="*80)
        self.logger.info("📊 DAILY SUMMARY")
        self.logger.info("="*80)
        self.logger.info(f"Starting Capital:  ${self.initial_capital:.2f}")
        self.logger.info(f"Ending Capital:    ${self.capital:.2f}")
        self.logger.info(f"Daily P&L:         ${self.daily_pnl:+.2f} ({daily_return:+.1f}%)")
        self.logger.info(f"Total Trades:      {self.total_trades}")
        self.logger.info(f"Wins:              {self.wins}")
        self.logger.info(f"Losses:            {self.losses}")
        self.logger.info(f"Win Rate:          {win_rate:.1f}%")
        self.logger.info(f"Avg per Trade:     ${avg_win:.2f}")
        self.logger.info("="*80)
        
        # Save results
        self.save_results()
    
    def save_results(self):
        """Save trading results"""
        results = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'initial_capital': self.initial_capital,
            'final_capital': self.capital,
            'daily_pnl': self.daily_pnl,
            'daily_return_pct': ((self.capital / self.initial_capital) - 1) * 100,
            'total_trades': self.total_trades,
            'wins': self.wins,
            'losses': self.losses,
            'win_rate': (self.wins / self.total_trades * 100) if self.total_trades > 0 else 0
        }
        
        # Save to file
        results_dir = 'results/scalping'
        os.makedirs(results_dir, exist_ok=True)
        
        import json
        filename = f"{results_dir}/scalping_{datetime.now().strftime('%Y%m%d')}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        self.logger.info(f"Results saved to {filename}")


def main():
    """Main entry point"""
    print("="*80)
    print("⚡⚡⚡ HIGH-FREQUENCY SCALPING BOT ⚡⚡⚡")
    print("="*80)
    print("\n⚠️⚠️⚠️ EXTREME RISK WARNING! ⚠️⚠️⚠️")
    print("- Can lose ALL capital in minutes!")
    print("- Only use money you can afford to lose!")
    print("- ALWAYS start with DEMO account!")
    print("- High spread costs (~30-50€/day)")
    print("- Requires constant monitoring!")
    print("\nTarget: 60-100 trades/day, 50-100% return")
    print("Strategy: 1m EMA + RSI + Mean Reversion")
    print("="*80)
    
    response = input("\n⚠️  Type 'I ACCEPT THE RISK' to continue: ")
    if response != "I ACCEPT THE RISK":
        print("\n❌ Bot not started. Stay safe!")
        return
    
    print("\n✅ Starting bot in 3 seconds...")
    time.sleep(3)
    
    # Create and run bot
    bot = ScalpingBot()
    bot.run()


if __name__ == "__main__":
    main()

