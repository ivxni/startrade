"""
Test Scalping Strategy with Backtest

This script tests the scalping strategy on historical 1m data
to show expected performance before going live.
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
from datetime import datetime

from data_collector import DataCollector
from scalping_strategy import ScalpingStrategy, ScalpingRiskManager
from utils import TradingLogger
import yaml


def run_scalping_backtest(symbol: str = 'EURUSD', capital: float = 100.0):
    """
    Run a backtest of the scalping strategy
    
    Args:
        symbol: Symbol to test
        capital: Starting capital
    """
    logger = TradingLogger("scalping_backtest").get_logger()
    
    logger.info("="*80)
    logger.info("SCALPING STRATEGY BACKTEST")
    logger.info("="*80)
    
    # Load config
    with open('config/scalping_config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Load data
    data_collector = DataCollector("data")
    data_files = [f for f in os.listdir('data') if f.startswith(symbol) and '1m' in f]
    
    if not data_files:
        logger.error(f"No 1m data found for {symbol}!")
        logger.error("Please run 'collect_1m_data.bat' first!")
        return None
    
    df = data_collector.load_data(os.path.join('data', data_files[-1]))
    logger.info(f"Loaded {len(df)} bars of {symbol} 1m data")
    
    # Initialize strategy
    strategy = ScalpingStrategy(config)
    risk_manager = ScalpingRiskManager(config)
    
    # Calculate indicators
    df = strategy.calculate_indicators(df)
    
    # Generate signals
    logger.info("Generating signals...")
    signals = strategy.generate_signals(df)
    
    logger.info(f"Total signals: {(signals != 0).sum()}")
    logger.info(f"  BUY signals: {(signals == 1).sum()}")
    logger.info(f"  SELL signals: {(signals == -1).sum()}")
    
    # Simulate trading
    logger.info("\nSimulating trades...")
    
    initial_capital = capital
    current_capital = capital
    position = None
    trades = []
    
    for i in range(len(df)):
        if i < 50:  # Need enough data for indicators
            continue
        
        current_bar = df.iloc[:i+1]
        current_price = current_bar['close'].iloc[-1]
        current_signal = signals.iloc[i]
        
        # Check if should trade (time filter, volatility, etc.)
        if not strategy.should_trade(current_bar):
            continue
        
        # If no position and signal
        if position is None and current_signal != 0:
            # Calculate stops
            stop_loss, take_profit = strategy.calculate_stops(
                current_bar,
                current_signal,
                current_price
            )
            
            # Calculate position size
            stop_distance_pips = abs(current_price - stop_loss) / 0.0001
            position_size = strategy.get_position_size(
                current_capital,
                risk_per_trade=0.02,
                stop_distance_pips=stop_distance_pips
            )
            
            # Open position
            position = {
                'entry_price': current_price,
                'entry_bar': i,
                'direction': current_signal,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'position_size': position_size,
                'entry_time': current_bar.index[-1]
            }
        
        # If have position, check for exit
        elif position is not None:
            hit_sl = False
            hit_tp = False
            
            if position['direction'] == 1:  # BUY
                if current_price <= position['stop_loss']:
                    hit_sl = True
                    exit_price = position['stop_loss']
                elif current_price >= position['take_profit']:
                    hit_tp = True
                    exit_price = position['take_profit']
            else:  # SELL
                if current_price >= position['stop_loss']:
                    hit_sl = True
                    exit_price = position['stop_loss']
                elif current_price <= position['take_profit']:
                    hit_tp = True
                    exit_price = position['take_profit']
            
            if hit_sl or hit_tp:
                # Calculate P&L
                if position['direction'] == 1:
                    pips = (exit_price - position['entry_price']) / 0.0001
                else:
                    pips = (position['entry_price'] - exit_price) / 0.0001
                
                profit = pips * 10 * position['position_size']
                current_capital += profit
                
                # Record trade
                trade = {
                    'entry_time': position['entry_time'],
                    'exit_time': current_bar.index[-1],
                    'entry_price': position['entry_price'],
                    'exit_price': exit_price,
                    'direction': 'BUY' if position['direction'] == 1 else 'SELL',
                    'pips': pips,
                    'profit': profit,
                    'capital': current_capital,
                    'exit_reason': 'STOP_LOSS' if hit_sl else 'TAKE_PROFIT',
                    'bars_held': i - position['entry_bar']
                }
                trades.append(trade)
                
                # Check risk limits
                can_trade, reason = risk_manager.can_trade(current_capital, initial_capital)
                if not can_trade:
                    logger.warning(f"Risk limit hit at bar {i}: {reason}")
                    break
                
                risk_manager.record_trade(profit)
                
                # Clear position
                position = None
    
    # Analysis
    logger.info("\n" + "="*80)
    logger.info("BACKTEST RESULTS")
    logger.info("="*80)
    
    if not trades:
        logger.error("No trades executed! Strategy might be too conservative.")
        return None
    
    trades_df = pd.DataFrame(trades)
    
    # Calculate metrics
    total_trades = len(trades_df)
    wins = trades_df[trades_df['profit'] > 0]
    losses = trades_df[trades_df['profit'] <= 0]
    
    win_rate = len(wins) / total_trades * 100
    total_pips = trades_df['pips'].sum()
    total_profit = trades_df['profit'].sum()
    avg_win = wins['profit'].mean() if len(wins) > 0 else 0
    avg_loss = losses['profit'].mean() if len(losses) > 0 else 0
    profit_factor = abs(wins['profit'].sum() / losses['profit'].sum()) if len(losses) > 0 else 999
    
    # Time analysis
    first_trade = trades_df['entry_time'].iloc[0]
    last_trade = trades_df['exit_time'].iloc[-1]
    trading_days = (last_trade - first_trade).days
    trades_per_day = total_trades / max(trading_days, 1)
    
    avg_bars_held = trades_df['bars_held'].mean()
    avg_minutes_held = avg_bars_held  # 1 bar = 1 minute
    
    # Print results
    logger.info(f"Symbol:              {symbol}")
    logger.info(f"Timeframe:           1 minute")
    logger.info(f"Data Period:         {first_trade} to {last_trade}")
    logger.info(f"Trading Days:        {trading_days}")
    logger.info(f"\nCAPITAL:")
    logger.info(f"  Starting:          ${initial_capital:.2f}")
    logger.info(f"  Ending:            ${current_capital:.2f}")
    logger.info(f"  Total P&L:         ${total_profit:+.2f}")
    logger.info(f"  Return:            {(current_capital/initial_capital-1)*100:+.1f}%")
    logger.info(f"  Daily Return:      {(current_capital/initial_capital-1)*100/max(trading_days,1):+.1f}%")
    logger.info(f"\nTRADES:")
    logger.info(f"  Total:             {total_trades}")
    logger.info(f"  Per Day:           {trades_per_day:.1f}")
    logger.info(f"  Wins:              {len(wins)}")
    logger.info(f"  Losses:            {len(losses)}")
    logger.info(f"  Win Rate:          {win_rate:.1f}%")
    logger.info(f"\nPERFORMANCE:")
    logger.info(f"  Total Pips:        {total_pips:+.1f}")
    logger.info(f"  Avg Win:           ${avg_win:.2f}")
    logger.info(f"  Avg Loss:          ${avg_loss:.2f}")
    logger.info(f"  Profit Factor:     {profit_factor:.2f}")
    logger.info(f"  Avg Hold Time:     {avg_minutes_held:.1f} min")
    logger.info("="*80)
    
    # Estimate daily performance
    if trading_days > 0:
        daily_profit = total_profit / trading_days
        logger.info("\nESTIMATED DAILY PERFORMANCE:")
        logger.info(f"  Avg Daily Profit:  ${daily_profit:+.2f}")
        logger.info(f"  Avg Daily Return:  {(daily_profit/initial_capital)*100:+.1f}%")
        logger.info(f"  Avg Trades/Day:    {trades_per_day:.0f}")
        
        # Extrapolate
        logger.info(f"\nIF YOU MAINTAIN THIS PERFORMANCE:")
        logger.info(f"  Day 1:  ${initial_capital:.2f} -> ${initial_capital + daily_profit:.2f}")
        logger.info(f"  Day 7:  ${initial_capital:.2f} -> ${initial_capital + (daily_profit * 7):.2f}")
        logger.info(f"  Day 30: ${initial_capital:.2f} -> ${initial_capital + (daily_profit * 30):.2f}")
        logger.info("\n[WARNING] Past performance does NOT guarantee future results!")
        logger.info("="*80)
    
    return trades_df


if __name__ == "__main__":
    print("="*80)
    print("SCALPING STRATEGY BACKTEST")
    print("="*80)
    print("\nThis will test the scalping strategy on historical data")
    print("to show expected performance.\n")
    
    # Run backtest
    trades = run_scalping_backtest('EURUSD', capital=100.0)
    
    if trades is not None:
        print("\n[OK] Backtest complete! Check the logs above.")
        print("\nIf results look good, you can run the live bot with:")
        print("  start_scalping_bot.bat")
    else:
        print("\n[ERROR] Backtest failed. Please check the logs.")

