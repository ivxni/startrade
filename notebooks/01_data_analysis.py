"""
Data Analysis Script
Analyze market data and trading performance

This script demonstrates how to:
1. Load and analyze market data
2. Calculate and visualize technical indicators
3. Analyze backtest results
4. Evaluate trading performance
"""

import sys
sys.path.append('../src')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta

from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from utils import ConfigLoader

# Set plot style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def analyze_market_data():
    """Analyze market data and visualize patterns"""
    print("="*60)
    print("MARKET DATA ANALYSIS")
    print("="*60)
    
    # Load configuration
    config = ConfigLoader.load_config('../config/config.yaml')
    
    # Initialize data collector
    collector = DataCollector(data_dir='../data')
    
    # Download recent data
    symbol = 'EURUSD'
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
    
    print(f"\nDownloading {symbol} data...")
    df = collector.download_forex_data(symbol, start_date=start_date, interval='1h')
    
    if df.empty:
        print("No data available. Please check your connection.")
        return
    
    print(f"Loaded {len(df)} bars")
    
    # Basic statistics
    print("\n" + "="*60)
    print("BASIC STATISTICS")
    print("="*60)
    print(df[['open', 'high', 'low', 'close', 'volume']].describe())
    
    # Calculate returns
    df['returns'] = df['close'].pct_change()
    
    print(f"\nAverage Daily Return: {df['returns'].mean():.4f}")
    print(f"Volatility (Std Dev): {df['returns'].std():.4f}")
    print(f"Max Gain: {df['returns'].max():.4f}")
    print(f"Max Loss: {df['returns'].min():.4f}")
    
    # Add technical indicators
    print("\nCalculating technical indicators...")
    engineer = FeatureEngineer(config)
    df_features = engineer.add_all_features(df)
    
    # Create visualizations
    fig, axes = plt.subplots(5, 1, figsize=(15, 12))
    
    # 1. Price and Moving Averages
    axes[0].plot(df_features.index, df_features['close'], label='Close Price', linewidth=1.5)
    axes[0].plot(df_features.index, df_features['ema_21'], label='EMA 21', alpha=0.7)
    axes[0].plot(df_features.index, df_features['ema_50'], label='EMA 50', alpha=0.7)
    axes[0].set_title(f'{symbol} - Price and Moving Averages', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('Price')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # 2. RSI
    axes[1].plot(df_features.index, df_features['rsi'], color='purple', linewidth=1.5)
    axes[1].axhline(y=70, color='r', linestyle='--', alpha=0.5, label='Overbought (70)')
    axes[1].axhline(y=30, color='g', linestyle='--', alpha=0.5, label='Oversold (30)')
    axes[1].set_title('RSI (Relative Strength Index)', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('RSI')
    axes[1].set_ylim(0, 100)
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    # 3. MACD
    axes[2].plot(df_features.index, df_features['macd'], label='MACD', linewidth=1.5)
    axes[2].plot(df_features.index, df_features['macd_signal'], label='Signal', linewidth=1.5)
    axes[2].bar(df_features.index, df_features['macd_histogram'], label='Histogram', alpha=0.3)
    axes[2].set_title('MACD', fontsize=12, fontweight='bold')
    axes[2].set_ylabel('MACD')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    # 4. Bollinger Bands
    axes[3].plot(df_features.index, df_features['close'], label='Close', linewidth=1.5)
    axes[3].plot(df_features.index, df_features['bb_upper'], label='Upper Band', alpha=0.5, linestyle='--')
    axes[3].plot(df_features.index, df_features['bb_middle'], label='Middle Band', alpha=0.5)
    axes[3].plot(df_features.index, df_features['bb_lower'], label='Lower Band', alpha=0.5, linestyle='--')
    axes[3].fill_between(df_features.index, df_features['bb_lower'], df_features['bb_upper'], alpha=0.1)
    axes[3].set_title('Bollinger Bands', fontsize=12, fontweight='bold')
    axes[3].set_ylabel('Price')
    axes[3].legend()
    axes[3].grid(True, alpha=0.3)
    
    # 5. Volume and ATR
    ax5_vol = axes[4]
    ax5_atr = ax5_vol.twinx()
    
    ax5_vol.bar(df_features.index, df_features['volume'], label='Volume', alpha=0.3, color='blue')
    ax5_atr.plot(df_features.index, df_features['atr'], label='ATR', color='red', linewidth=2)
    
    ax5_vol.set_title('Volume and ATR (Average True Range)', fontsize=12, fontweight='bold')
    ax5_vol.set_xlabel('Date')
    ax5_vol.set_ylabel('Volume', color='blue')
    ax5_atr.set_ylabel('ATR', color='red')
    
    ax5_vol.legend(loc='upper left')
    ax5_atr.legend(loc='upper right')
    ax5_vol.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../results/market_analysis.png', dpi=300, bbox_inches='tight')
    print("\nChart saved to: results/market_analysis.png")
    plt.show()
    
    # Correlation analysis
    print("\n" + "="*60)
    print("FEATURE CORRELATION ANALYSIS")
    print("="*60)
    
    # Select numeric columns
    numeric_cols = df_features.select_dtypes(include=[np.number]).columns
    correlation_cols = ['close', 'rsi', 'macd', 'bb_width', 'atr', 'stoch_k', 'momentum', 'roc']
    correlation_cols = [col for col in correlation_cols if col in numeric_cols]
    
    corr_matrix = df_features[correlation_cols].corr()
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Feature Correlation Matrix', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('../results/correlation_matrix.png', dpi=300, bbox_inches='tight')
    print("\nCorrelation matrix saved to: results/correlation_matrix.png")
    plt.show()
    
    print("\n✓ Analysis complete!")


def analyze_backtest_results():
    """Analyze backtest results from JSON files"""
    import json
    import os
    
    print("\n" + "="*60)
    print("BACKTEST RESULTS ANALYSIS")
    print("="*60)
    
    results_dir = '../results'
    
    # Find all backtest result files
    result_files = [f for f in os.listdir(results_dir) 
                   if f.startswith('backtest_') and f.endswith('.json')]
    
    if not result_files:
        print("No backtest results found. Run a backtest first!")
        return
    
    # Load the most recent result
    result_files.sort(reverse=True)
    latest_result = result_files[0]
    
    print(f"\nAnalyzing: {latest_result}")
    
    with open(os.path.join(results_dir, latest_result), 'r') as f:
        data = json.load(f)
    
    metrics = data['metrics']
    trades = pd.DataFrame(data['trades'])
    
    # Print metrics
    print("\n" + "="*60)
    print("PERFORMANCE METRICS")
    print("="*60)
    for key, value in metrics.items():
        print(f"{key}: {value}")
    
    if trades.empty:
        print("\nNo trades to analyze.")
        return
    
    # Trade analysis
    print("\n" + "="*60)
    print("TRADE ANALYSIS")
    print("="*60)
    
    # Convert timestamps
    trades['entry_time'] = pd.to_datetime(trades['entry_time'])
    trades['exit_time'] = pd.to_datetime(trades['exit_time'])
    
    # Winners vs Losers
    winners = trades[trades['profit'] > 0]
    losers = trades[trades['profit'] < 0]
    
    print(f"\nWinning Trades: {len(winners)}")
    print(f"Losing Trades: {len(losers)}")
    print(f"Average Win: ${winners['profit'].mean():.2f}")
    print(f"Average Loss: ${losers['profit'].mean():.2f}")
    print(f"Largest Win: ${winners['profit'].max():.2f}" if not winners.empty else "No wins")
    print(f"Largest Loss: ${losers['profit'].min():.2f}" if not losers.empty else "No losses")
    
    # Visualizations
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # 1. Profit distribution
    axes[0, 0].hist(trades['profit'], bins=30, edgecolor='black', alpha=0.7)
    axes[0, 0].axvline(x=0, color='r', linestyle='--', linewidth=2)
    axes[0, 0].set_title('Profit Distribution', fontsize=12, fontweight='bold')
    axes[0, 0].set_xlabel('Profit ($)')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. Cumulative profit
    trades_sorted = trades.sort_values('exit_time')
    cumulative_profit = trades_sorted['profit'].cumsum()
    axes[0, 1].plot(trades_sorted['exit_time'], cumulative_profit, linewidth=2)
    axes[0, 1].fill_between(trades_sorted['exit_time'], 0, cumulative_profit, alpha=0.3)
    axes[0, 1].set_title('Cumulative Profit Over Time', fontsize=12, fontweight='bold')
    axes[0, 1].set_xlabel('Date')
    axes[0, 1].set_ylabel('Cumulative Profit ($)')
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Trade duration
    axes[1, 0].hist(trades['duration'], bins=30, edgecolor='black', alpha=0.7, color='green')
    axes[1, 0].set_title('Trade Duration Distribution', fontsize=12, fontweight='bold')
    axes[1, 0].set_xlabel('Duration (hours)')
    axes[1, 0].set_ylabel('Frequency')
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Win/Loss by direction
    if 'direction' in trades.columns:
        direction_profit = trades.groupby('direction')['profit'].agg(['sum', 'mean', 'count'])
        direction_profit.plot(kind='bar', ax=axes[1, 1], rot=0)
        axes[1, 1].set_title('Performance by Direction', fontsize=12, fontweight='bold')
        axes[1, 1].set_xlabel('Direction')
        axes[1, 1].set_ylabel('Value')
        axes[1, 1].legend(['Total Profit', 'Avg Profit', 'Count'])
        axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../results/backtest_analysis.png', dpi=300, bbox_inches='tight')
    print("\nBacktest analysis saved to: results/backtest_analysis.png")
    plt.show()
    
    print("\n✓ Analysis complete!")


if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║          StarTrade - Data Analysis Script                ║
    ║                                                            ║
    ║  This script analyzes market data and trading results    ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    # Run market data analysis
    analyze_market_data()
    
    # Run backtest analysis
    analyze_backtest_results()
    
    print("\n" + "="*60)
    print("ALL ANALYSIS COMPLETE!")
    print("="*60)
    print("\nCheck the 'results/' folder for generated charts.")

