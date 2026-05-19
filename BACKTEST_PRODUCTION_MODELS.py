"""
BACKTEST PRODUCTION MODELS
==========================
Testet die Production Models mit historischen Daten
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import json

sys.path.append('.')
sys.path.append('src')

from production_model_loader import ProductionModelLoader
from production_feature_engineer import ProductionFeatureEngineer
from production_data_collector import ProductionDataCollector

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProductionBacktester:
    """Backtests production models"""
    
    def __init__(self):
        self.loader = ProductionModelLoader()
        self.engineer = ProductionFeatureEngineer()
        
    def backtest_symbol(self, symbol: str, start_date: str = None, end_date: str = None):
        """
        Backtest a single symbol
        
        Args:
            symbol: Trading symbol
            start_date: Start date (YYYY-MM-DD) or None for all data
            end_date: End date (YYYY-MM-DD) or None for all data
        """
        print("\n" + "="*80)
        print(f"BACKTESTING {symbol}")
        print("="*80 + "\n")
        
        # Load model
        model_data = self.loader.load_symbol(symbol)
        if not model_data:
            logger.error(f"Could not load model for {symbol}")
            return None
            
        # Load data - try multiple formats
        possible_files = [
            Path(f"data/production/{symbol}/{symbol}_1h_market.csv"),
            Path(f"data/production/{symbol}/{symbol}_4h_market.csv"),
            Path(f"data/production/{symbol}/{symbol}_1d_market.csv"),
            Path(f"data/production/{symbol}/h1/market_data.csv"),
        ]
        
        data_file = None
        for f in possible_files:
            if f.exists():
                data_file = f
                break
                
        if not data_file:
            logger.error(f"No data file found for {symbol}")
            return None
                
        logger.info(f"Loading data from: {data_file}")
        df = pd.read_csv(data_file)
        
        # Ensure datetime index
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
        elif 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.set_index('timestamp', inplace=True)
        
        # Filter by date range
        if start_date:
            df = df[df.index >= start_date]
        if end_date:
            df = df[df.index <= end_date]
            
        logger.info(f"Data period: {df.index.min()} to {df.index.max()}")
        logger.info(f"Total bars: {len(df)}")
        
        # Add features
        logger.info("Creating features...")
        df_features = self.engineer.create_all_features(df.copy(), symbol=symbol)
        
        # Generate predictions
        logger.info("Generating predictions...")
        predictions = []
        confidences = []
        
        for i in range(len(df_features)):
            features_row = df_features.iloc[[i]]
            pred, conf = self.loader.predict(symbol, features_row)
            predictions.append(pred)
            confidences.append(conf)
            
        df_features['prediction'] = predictions
        df_features['confidence'] = confidences
        
        # Map predictions
        df_features['signal'] = df_features['prediction'].map({0: 'HOLD', 1: 'BUY', 2: 'SELL'})
        
        # Calculate forward returns — NO LOOKAHEAD BIAS
        # Signal generated on bar t → trade executed at open of t+1 → return realized over bar t+1
        # shift(-1) makes returns[t] = return from t to t+1 (the bar AFTER the signal)
        logger.info("Calculating returns...")
        df_features['price'] = df['close']
        df_features['returns'] = df_features['price'].pct_change().shift(-1)

        # Strategy returns (only trade when calibrated confidence > threshold)
        # NOTE: 0.80 is the unified threshold per project plan (Phase 1.4)
        min_confidence = float(os.environ.get('STARTRADE_MIN_CONFIDENCE', '0.80'))
        df_features['strategy_returns'] = 0.0

        # BUY signals — return realized on next bar
        buy_mask = (df_features['prediction'] == 1) & (df_features['confidence'] >= min_confidence)
        df_features.loc[buy_mask, 'strategy_returns'] = df_features.loc[buy_mask, 'returns']

        # SELL signals (inverse returns)
        sell_mask = (df_features['prediction'] == 2) & (df_features['confidence'] >= min_confidence)
        df_features.loc[sell_mask, 'strategy_returns'] = -df_features.loc[sell_mask, 'returns']

        # Drop last row (no forward return available) to avoid NaN bias in metrics
        df_features = df_features.iloc[:-1]
        
        # Calculate metrics
        total_trades = buy_mask.sum() + sell_mask.sum()
        buy_trades = buy_mask.sum()
        sell_trades = sell_mask.sum()
        
        cumulative_returns = (1 + df_features['strategy_returns']).cumprod() - 1
        final_return = cumulative_returns.iloc[-1] * 100
        
        # Win rate
        winning_trades = (df_features['strategy_returns'] > 0).sum()
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Sharpe ratio (annualized)
        if df_features['strategy_returns'].std() > 0:
            sharpe = (df_features['strategy_returns'].mean() / df_features['strategy_returns'].std()) * np.sqrt(252 * 24)  # Hourly data
        else:
            sharpe = 0
            
        # Max drawdown
        cum_returns = (1 + df_features['strategy_returns']).cumprod()
        running_max = cum_returns.expanding().max()
        drawdown = (cum_returns - running_max) / running_max
        max_drawdown = drawdown.min() * 100
        
        # Print results
        print("\n" + "="*80)
        print("BACKTEST RESULTS")
        print("="*80 + "\n")
        
        print(f"Symbol: {symbol}")
        print(f"Period: {df.index.min().date()} to {df.index.max().date()}")
        print(f"Bars: {len(df)}")
        print(f"\nModel: {model_data['results']['best_model']}")
        print(f"Training Accuracy: {model_data['results']['accuracies'][model_data['results']['best_model']]*100:.2f}%")
        print(f"\nTrades:")
        print(f"  Total: {total_trades}")
        print(f"  BUY: {buy_trades}")
        print(f"  SELL: {sell_trades}")
        print(f"\nPerformance:")
        print(f"  Win Rate: {win_rate:.2f}%")
        print(f"  Total Return: {final_return:.2f}%")
        print(f"  Sharpe Ratio: {sharpe:.2f}")
        print(f"  Max Drawdown: {max_drawdown:.2f}%")
        
        # Signal distribution
        print(f"\nSignal Distribution:")
        print(df_features['signal'].value_counts())
        
        print("\n" + "="*80)
        
        return {
            'symbol': symbol,
            'total_trades': int(total_trades),
            'buy_trades': int(buy_trades),
            'sell_trades': int(sell_trades),
            'win_rate': float(win_rate),
            'total_return': float(final_return),
            'sharpe_ratio': float(sharpe),
            'max_drawdown': float(max_drawdown),
            'avg_confidence': float(df_features['confidence'].mean()),
        }
        
    def _find_training_data(self, symbol: str):
        """Try to find training data for a symbol"""
        possible_paths = [
            f"data/production/{symbol}/h1/market_data.csv",
            f"data/production/{symbol}/h4/market_data.csv",
            f"data/production/{symbol}/d1/market_data.csv",
        ]
        
        for path in possible_paths:
            if Path(path).exists():
                return Path(path)
                
        return None
        
    def backtest_all(self, symbols: list = None):
        """Backtest all symbols"""
        if symbols is None:
            symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
            
        results = {}
        for symbol in symbols:
            try:
                result = self.backtest_symbol(symbol)
                if result:
                    results[symbol] = result
            except Exception as e:
                logger.error(f"Backtest failed for {symbol}: {e}")
                import traceback
                traceback.print_exc()
                
        # Print summary
        print("\n" + "="*80)
        print("BACKTEST SUMMARY - ALL SYMBOLS")
        print("="*80 + "\n")
        
        if results:
            df_results = pd.DataFrame(results).T
            print(df_results.to_string())
            
            print(f"\n\nAVERAGES:")
            print(f"  Win Rate: {df_results['win_rate'].mean():.2f}%")
            print(f"  Total Return: {df_results['total_return'].mean():.2f}%")
            print(f"  Sharpe Ratio: {df_results['sharpe_ratio'].mean():.2f}")
            print(f"  Max Drawdown: {df_results['max_drawdown'].mean():.2f}%")
            print(f"  Avg Confidence: {df_results['avg_confidence'].mean()*100:.1f}%")
            
        print("\n" + "="*80)
        
        return results


def main():
    """Main backtest function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Backtest production models')
    parser.add_argument('--symbol', type=str, help='Single symbol to backtest', default=None)
    parser.add_argument('--start', type=str, help='Start date (YYYY-MM-DD)', default=None)
    parser.add_argument('--end', type=str, help='End date (YYYY-MM-DD)', default=None)
    
    args = parser.parse_args()
    
    backtester = ProductionBacktester()
    
    if args.symbol:
        # Backtest single symbol
        backtester.backtest_symbol(args.symbol, args.start, args.end)
    else:
        # Backtest all symbols
        backtester.backtest_all()


if __name__ == "__main__":
    main()

