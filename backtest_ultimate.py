"""
Ultimate Backtest Script  
Tests ensemble model with all filters
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import argparse
from datetime import datetime

from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from ensemble_model import EnsembleModel
from trading_filters import TradingFilters
from backtester import Backtester
from utils import ConfigLoader, TradingLogger

logger = TradingLogger("ultimate_backtest").get_logger()
config = ConfigLoader.load_config()


def run_ultimate_backtest(symbol: str, model_path: str):
    """Run backtest with ensemble model and filters"""
    
    logger.info("="*80)
    logger.info("ULTIMATE BACKTEST - ENSEMBLE + ALL FILTERS")
    logger.info("="*80)
    
    # 1. Load data
    collector = DataCollector()
    files_15m = [f for f in os.listdir('data') if f.startswith(symbol) and '15m' in f]
    if not files_15m:
        logger.error(f"No 15m data found for {symbol}")
        return
    
    df = collector.load_data(f"data/{files_15m[0]}")
    logger.info(f"Loaded {len(df)} bars")
    
    # 2. Add features (simple version for backtest)
    engineer = FeatureEngineer(config)
    df_features = engineer.add_all_features(df)
    
    # 3. Load ensemble model
    logger.info(f"Loading ensemble from {model_path}")
    ensemble = EnsembleModel(config)
    ensemble.load(model_path)
    
    # 4. Generate predictions
    logger.info("Generating ensemble predictions...")
    predictions = ensemble.predict(df_features)
    probabilities = ensemble.predict_proba(df_features)
    
    # Get confidence (max probability)
    confidence = np.max(probabilities, axis=1)
    
    # Apply confidence filter
    min_confidence = config.get('ml', {}).get('min_confidence_for_trade', 0.45)
    signals = pd.Series(predictions, index=df_features.index)
    low_confidence_mask = confidence < min_confidence
    signals[low_confidence_mask] = 0  # HOLD
    
    logger.info(f"Confidence filter: {low_confidence_mask.sum()} signals filtered")
    logger.info(f"BUY signals: {(signals == 1).sum()}")
    logger.info(f"SELL signals: {(signals == -1).sum()}")
    logger.info(f"HOLD: {(signals == 0).sum()}")
    
    # 5. Apply trading filters
    logger.info("Applying trading filters...")
    filters = TradingFilters(config)
    
    # Add signals to dataframe for filtering
    df_features['signal'] = signals
    
    # Apply filters
    filter_mask, stats = filters.apply_all_filters(
        df_features,
        signal_column='signal',
        enable_regime=True,
        enable_time=True,
        enable_volatility=True,
        enable_mtf=False  # No 1h data in backtest
    )
    
    # Apply filter mask to signals
    final_signals = signals.copy()
    final_signals[~filter_mask] = 0  # Set to HOLD where filter fails
    
    logger.info(f"Final signals after filters:")
    logger.info(f"  BUY: {(final_signals == 1).sum()}")
    logger.info(f"  SELL: {(final_signals == -1).sum()}")
    logger.info(f"  HOLD: {(final_signals == 0).sum()}")
    
    # 6. Run backtest
    logger.info("Running backtest...")
    
    initial_capital = config.get('trading', {}).get('initial_capital', 10000)
    use_dynamic_stops = config.get('risk', {}).get('use_dynamic_stops', False)
    position_multiplier = config.get('risk', {}).get('position_size_multiplier', 1.0)
    
    # Dynamic stops
    if use_dynamic_stops and 'atr' in df_features.columns:
        avg_atr = df_features['atr'].mean()
        stop_loss_pips = (avg_atr * 2.5) / 0.0001
        take_profit_pips = (avg_atr * 7.5) / 0.0001
        logger.info(f"Dynamic ATR stops: SL={stop_loss_pips:.1f} pips, TP={take_profit_pips:.1f} pips")
    else:
        stop_loss_pips = config.get('risk', {}).get('stop_loss_pips', 15)
        take_profit_pips = config.get('risk', {}).get('take_profit_pips', 45)
    
    backtester = Backtester(initial_capital=initial_capital, config=config)
    results = backtester.run_backtest(
        df=df_features,
        signals=final_signals,
        stop_loss_pips=stop_loss_pips,
        take_profit_pips=take_profit_pips,
        position_size=1.0 * position_multiplier
    )
    
    # 7. Print results
    logger.info("="*80)
    logger.info("BACKTEST RESULTS:")
    logger.info("="*80)
    for key, value in results.items():
        logger.info(f"{key}: {value}")
    logger.info("="*80)
    
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--symbol', type=str, default='EURUSD')
    parser.add_argument('--model', type=str, required=True)
    args = parser.parse_args()
    
    results = run_ultimate_backtest(args.symbol, args.model)
    
    print("\n" + "="*80)
    print("ULTIMATE BACKTEST COMPLETE!")
    print("="*80)
    print(f"\nWin Rate: {results.get('win_rate', 0):.2f}%")
    print(f"Profit Factor: {results.get('profit_factor', 0):.2f}")
    print(f"Total Return: ${results.get('total_return', 0):.2f}")
    print(f"Sharpe Ratio: {results.get('sharpe_ratio', 0):.2f}")
    print("="*80)

