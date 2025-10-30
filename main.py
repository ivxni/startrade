"""
AI Trading Bot - Main Entry Point
StarTrade - Intelligent Forex Trading System
"""

import argparse
import sys
import os
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# Add src to path
sys.path.append('src')

from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from ml_model import MLTradingModel
from backtester import Backtester
from trader import DemoTrader
from utils import ConfigLoader, TradingLogger
from multi_asset_features import MultiAssetFeatureEngineer
from macro_data import MacroDataCollector, DummyMacroDataCollector
from news_sentiment import NewsSentimentAnalyzer, DummyNewsSentimentAnalyzer


def collect_data(args, config):
    """Collect historical market data"""
    logger = TradingLogger("main").get_logger()
    logger.info("Starting data collection...")
    
    collector = DataCollector()
    
    # Get symbols from config or args
    symbols = args.symbols if args.symbols else config.get('trading', {}).get('symbols', ['EURUSD'])
    
    # Calculate date range
    if args.period:
        if args.period.endswith('d'):
            days = int(args.period[:-1])
        elif args.period.endswith('m'):
            days = int(args.period[:-1]) * 30
        elif args.period.endswith('y'):
            days = int(args.period[:-1]) * 365
        else:
            days = 365
        
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    else:
        start_date = args.start_date or config.get('backtest', {}).get('start_date', '2020-01-01')
    
    end_date = args.end_date or datetime.now().strftime('%Y-%m-%d')
    
    # Map timeframe format to Yahoo Finance interval format
    timeframe_map = {
        'm1': '1m', 'm5': '5m', 'm15': '15m', 'm30': '30m',
        'h1': '1h', 'h4': '4h', 'd1': '1d', 'w1': '1wk', 'mn1': '1mo'
    }
    
    if args.interval:
        interval = args.interval
    else:
        # Get from config and convert format
        config_timeframe = config.get('trading', {}).get('timeframe', 'H1').lower()
        interval = timeframe_map.get(config_timeframe, config_timeframe)
    
    # Download data for all symbols
    for symbol in symbols:
        logger.info(f"Downloading {symbol} data...")
        df = collector.download_forex_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            interval=interval
        )
        
        if not df.empty:
            logger.info(f"Successfully downloaded {len(df)} bars for {symbol}")
    
    logger.info("Data collection completed!")


def train_model(args, config):
    """Train machine learning model"""
    logger = TradingLogger("main").get_logger()
    logger.info("Starting model training...")
    
    # Load data
    symbol = args.symbol or config.get('trading', {}).get('symbols', ['EURUSD'])[0]
    
    collector = DataCollector()
    
    # Try to load existing data first
    data_files = [f for f in os.listdir('data') if f.startswith(symbol) and f.endswith('.csv')]
    
    if data_files:
        logger.info(f"Loading existing data: {data_files[0]}")
        df = collector.load_data(os.path.join('data', data_files[0]))
    else:
        logger.info(f"No existing data found, downloading {symbol}...")
        start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        df = collector.download_forex_data(symbol, start_date=start_date, interval="1h")
    
    if df.empty:
        logger.error("No data available for training")
        return
    
    # Add features
    logger.info("Calculating technical features...")
    engineer = FeatureEngineer(config)
    df_features = engineer.add_all_features(df)
    
    # Add multi-asset correlation features
    if config.get('features', {}).get('use_multi_asset', True):
        logger.info("Adding multi-asset correlation features...")
        try:
            multi_asset_engineer = MultiAssetFeatureEngineer(config)
            timeframe = config.get('trading', {}).get('timeframe', '1h')
            df_features = multi_asset_engineer.process_symbol(symbol, df_features, timeframe)
        except Exception as e:
            logger.warning(f"Could not add multi-asset features: {e}")
    
    # Add macroeconomic features
    if config.get('features', {}).get('use_macro', True):
        logger.info("Adding macroeconomic features...")
        try:
            # Try real API first, fall back to dummy if no API key
            if config.get('data', {}).get('fred_api_key'):
                macro_collector = MacroDataCollector(config)
            else:
                logger.warning("No FRED API key found, using dummy macro data")
                macro_collector = DummyMacroDataCollector(config)
            
            df_features = macro_collector.add_macro_features_to_symbol(symbol, df_features)
        except Exception as e:
            logger.warning(f"Could not add macro features: {e}")
    
    # Add news sentiment features
    if config.get('features', {}).get('use_sentiment', True):
        logger.info("Adding news sentiment features...")
        try:
            # Try real API first, fall back to dummy if no API key
            if config.get('data', {}).get('newsapi_key'):
                sentiment_analyzer = NewsSentimentAnalyzer(config)
            else:
                logger.warning("No NewsAPI key found, using dummy sentiment data")
                sentiment_analyzer = DummyNewsSentimentAnalyzer(config)
            
            df_features = sentiment_analyzer.add_sentiment_features(symbol, df_features)
        except Exception as e:
            logger.warning(f"Could not add sentiment features: {e}")
    
    # Create target
    logger.info("Creating target variable...")
    forward_periods = args.forward_periods or 5
    df_features['target'] = engineer.create_target(df_features, forward_periods=forward_periods)
    
    # Better NaN handling: Drop rows where target is NaN, forward-fill features
    logger.info(f"Shape before NaN handling: {df_features.shape}")
    df_features = df_features[df_features['target'].notna()]  # Keep only rows with valid target
    logger.info(f"Shape after removing rows with NaN target: {df_features.shape}")
    
    # Forward-fill feature NaNs (common for macro/sentiment data)
    df_features = df_features.fillna(method='ffill').fillna(method='bfill').fillna(0)
    logger.info(f"Shape after filling NaNs: {df_features.shape}")
    
    logger.info(f"Training data shape: {df_features.shape}")
    logger.info(f"Target distribution:\n{df_features['target'].value_counts()}")
    
    # Train model
    model_type = args.model_type or config.get('ml', {}).get('model_type', 'random_forest')
    test_size = config.get('ml', {}).get('train_test_split', 0.2)
    
    ml_model = MLTradingModel(config)
    metrics = ml_model.train(df_features, model_type=model_type, test_size=test_size)
    
    # Save model
    model_name = f"{symbol}_{model_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    model_path = ml_model.save_model(model_name)
    
    logger.info(f"Model saved to: {model_path}")
    logger.info("Training completed!")


def run_backtest(args, config):
    """Run backtest on historical data"""
    logger = TradingLogger("main").get_logger()
    logger.info("Starting backtest...")
    
    symbol = args.symbol or config.get('trading', {}).get('symbols', ['EURUSD'])[0]
    
    # Load data
    collector = DataCollector()
    data_files = [f for f in os.listdir('data') if f.startswith(symbol) and f.endswith('.csv')]
    
    if not data_files:
        logger.error(f"No data found for {symbol}. Run 'collect' mode first.")
        return
    
    df = collector.load_data(os.path.join('data', data_files[0]))
    
    if df.empty:
        logger.error("Failed to load data")
        return
    
    # Add features (SAME AS TRAINING!)
    engineer = FeatureEngineer(config)
    df_features = engineer.add_all_features(df)
    
    # Add multi-asset features if enabled
    if config.get('features', {}).get('use_multi_asset', False):
        try:
            logger.info("Adding multi-asset correlation features...")
            multi_asset_engineer = MultiAssetFeatureEngineer(config)
            df_features = multi_asset_engineer.process_symbol(symbol, df_features)
        except Exception as e:
            logger.warning(f"Could not add multi-asset features: {e}")
    
    # Add macro features if enabled
    if config.get('features', {}).get('use_macro', False):
        try:
            logger.info("Adding macroeconomic features...")
            fred_api_key = config.get('data', {}).get('fred_api_key')
            if fred_api_key and len(str(fred_api_key)) > 10:
                macro_collector = MacroDataCollector(fred_api_key)
                df_features = macro_collector.add_macro_features_to_symbol(symbol, df_features)
            else:
                logger.info("Using dummy macro data for backtest")
                macro_collector = DummyMacroDataCollector()
                df_features = macro_collector.add_macro_features(df_features)
        except Exception as e:
            logger.warning(f"Could not add macro features: {e}")
            # Add dummy macro data as fallback
            logger.info("Adding dummy macro data as fallback")
            try:
                macro_collector = DummyMacroDataCollector()
                df_features = macro_collector.add_macro_features(df_features)
            except:
                pass
    
    # Add sentiment features if enabled
    if config.get('features', {}).get('use_sentiment', False):
        try:
            logger.info("Adding news sentiment features...")
            newsapi_key = config.get('data', {}).get('newsapi_key')
            if newsapi_key and len(str(newsapi_key)) > 10:
                sentiment_analyzer = NewsSentimentAnalyzer(newsapi_key)
                df_features = sentiment_analyzer.add_sentiment_features(symbol, df_features)
            else:
                logger.info("Using dummy sentiment data for backtest")
                sentiment_analyzer = DummyNewsSentimentAnalyzer()
                df_features = sentiment_analyzer.add_sentiment_features(df_features)
        except Exception as e:
            logger.warning(f"Could not add sentiment features: {e}")
            # Add dummy sentiment data as fallback
            logger.info("Adding dummy sentiment data as fallback")
            try:
                sentiment_analyzer = DummyNewsSentimentAnalyzer()
                df_features = sentiment_analyzer.add_sentiment_features(df_features)
            except:
                pass
    
    # Load or create signals
    if args.model_path:
        # Use ML model for signals
        logger.info(f"Loading model from {args.model_path}")
        ml_model = MLTradingModel(config)
        ml_model.load_model(args.model_path)
        
        # Create target for training data
        df_features['target'] = engineer.create_target(df_features)
        
        # Better NaN handling (SAME AS TRAINING!)
        logger.info(f"Shape before NaN handling: {df_features.shape}")
        df_features = df_features[df_features['target'].notna()]
        logger.info(f"Shape after removing rows with NaN target: {df_features.shape}")
        df_features = df_features.fillna(method='ffill').fillna(method='bfill').fillna(0)
        logger.info(f"Shape after filling NaNs: {df_features.shape}")
        
        # Generate predictions with confidence filtering
        logger.info("Generating predictions with confidence filtering...")
        predictions = ml_model.predict(df_features)
        
        # Get prediction probabilities for confidence filtering
        try:
            probabilities = ml_model.predict_proba(df_features)
            # Max probability for each prediction (confidence)
            confidence = np.max(probabilities, axis=1)
            
            # Apply confidence threshold
            min_confidence = config.get('ml', {}).get('min_confidence_for_trade', 0.70)
            logger.info(f"Applying confidence filter: {min_confidence}")
            
            # Filter out low-confidence predictions
            signals = pd.Series(predictions, index=df_features.index)
            low_confidence_mask = confidence < min_confidence
            signals[low_confidence_mask] = 0  # HOLD for low confidence
            
            logger.info(f"Filtered {low_confidence_mask.sum()} low-confidence signals")
            logger.info(f"High-confidence BUY signals: {(signals == 1).sum()}")
            logger.info(f"High-confidence SELL signals: {(signals == -1).sum()}")
            logger.info(f"HOLD signals: {(signals == 0).sum()}")
        except Exception as e:
            logger.warning(f"Could not apply confidence filtering: {e}")
            signals = pd.Series(predictions, index=df_features.index)
    else:
        # Use simple RSI strategy
        logger.info("Using RSI strategy (no model specified)")
        signals = pd.Series(0, index=df_features.index)
        signals[df_features['rsi'] < 30] = 1  # Buy
        signals[df_features['rsi'] > 70] = -1  # Sell
    
    # Run backtest with optimized settings
    initial_capital = args.capital or config.get('trading', {}).get('initial_capital', 10000)
    
    # Get risk settings
    use_dynamic_stops = config.get('risk', {}).get('use_dynamic_stops', False)
    position_multiplier = config.get('risk', {}).get('position_size_multiplier', 1.0)
    
    # Calculate dynamic stops based on ATR if enabled
    if use_dynamic_stops and 'atr' in df_features.columns:
        # Use ATR for stop loss/take profit (more adaptive to volatility)
        avg_atr = df_features['atr'].mean()
        # Convert ATR to pips (ATR is in price units)
        stop_loss_pips = (avg_atr * 2.5) / 0.0001  # 2.5x ATR for stop
        take_profit_pips = (avg_atr * 7.5) / 0.0001  # 7.5x ATR for target (1:3 ratio)
        logger.info(f"Using dynamic ATR-based stops: SL={stop_loss_pips:.1f} pips, TP={take_profit_pips:.1f} pips")
    else:
        stop_loss_pips = config.get('risk', {}).get('stop_loss_pips', 25)
        take_profit_pips = config.get('risk', {}).get('take_profit_pips', 75)
        logger.info(f"Using fixed stops: SL={stop_loss_pips} pips, TP={take_profit_pips} pips")
    
    backtester = Backtester(initial_capital=initial_capital, config=config)
    results = backtester.run_backtest(
        df=df_features,
        signals=signals,
        stop_loss_pips=stop_loss_pips,
        take_profit_pips=take_profit_pips,
        position_size=1.0 * position_multiplier  # Apply multiplier for larger positions
    )
    
    # Save results
    results_file = backtester.tracker.save_results(
        f"backtest_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    logger.info(f"Results saved to: {results_file}")
    
    # Plot equity curve
    if not args.no_plot:
        plot_path = f"results/equity_curve_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        backtester.plot_equity_curve(save_path=plot_path)
    
    logger.info("Backtest completed!")


def run_demo_trading(args, config):
    """Run demo trading with live simulation"""
    logger = TradingLogger("main").get_logger()
    logger.info("Starting demo trading...")
    
    symbol = args.symbol or config.get('trading', {}).get('symbols', ['EURUSD'])[0]
    initial_capital = args.capital or config.get('trading', {}).get('initial_capital', 10000)
    
    # Initialize trader
    trader = DemoTrader(config, initial_capital=initial_capital)
    
    # Load model if specified
    if args.model_path:
        logger.info(f"Loading model from {args.model_path}")
        ml_model = MLTradingModel(config)
        ml_model.load_model(args.model_path)
        engineer = FeatureEngineer(config)
    else:
        logger.warning("No model specified, using simple RSI strategy")
        ml_model = None
        engineer = FeatureEngineer(config)
    
    # Trading loop
    collector = DataCollector()
    
    logger.info(f"Starting demo trading for {symbol}")
    logger.info("Press Ctrl+C to stop")
    
    try:
        iteration = 0
        while True:
            iteration += 1
            
            # Get latest data
            df = collector.get_latest_data(symbol, period="1mo", interval="1h")
            
            if df.empty:
                logger.warning("No data received, waiting...")
                time.sleep(60)
                continue
            
            # Add features
            df_features = engineer.add_all_features(df)
            
            if df_features.empty:
                logger.warning("No features calculated, waiting...")
                time.sleep(60)
                continue
            
            # Get latest bar
            latest = df_features.iloc[-1]
            current_price = latest['close']
            
            # Generate signal
            if ml_model:
                # Use ML model
                signal_pred = ml_model.predict(df_features.tail(1))
                signal = int(signal_pred[0])
            else:
                # Use RSI strategy
                if latest['rsi'] < 30:
                    signal = 1  # Buy
                elif latest['rsi'] > 70:
                    signal = -1  # Sell
                else:
                    signal = 0  # Hold
            
            # Process signal
            atr = latest.get('atr', None)
            trader.process_signals(symbol, current_price, signal, atr)
            
            # Print status every 10 iterations
            if iteration % 10 == 0:
                trader.print_status()
            
            # Wait before next iteration (e.g., check every minute)
            time.sleep(60)
            
    except KeyboardInterrupt:
        logger.info("\nStopping demo trading...")
        
        # Close all positions
        for position in trader.positions.copy():
            trader.close_position(position['id'], position['current_price'], "manual_stop")
        
        # Print final status
        trader.print_status()
        
        # Print performance summary
        logger.info("\nFinal Performance:")
        trader.tracker.print_summary()
        
        # Save results
        results_file = trader.tracker.save_results(
            f"demo_trading_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        logger.info(f"Results saved to: {results_file}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="AI Trading Bot - StarTrade")
    
    parser.add_argument('--mode', type=str, required=True,
                       choices=['collect', 'train', 'backtest', 'demo'],
                       help='Operation mode')
    
    parser.add_argument('--symbol', type=str,
                       help='Trading symbol (e.g., EURUSD)')
    
    parser.add_argument('--symbols', type=str, nargs='+',
                       help='Multiple symbols for data collection')
    
    parser.add_argument('--start-date', type=str,
                       help='Start date (YYYY-MM-DD)')
    
    parser.add_argument('--end-date', type=str,
                       help='End date (YYYY-MM-DD)')
    
    parser.add_argument('--period', type=str,
                       help='Period (e.g., 30d, 6m, 1y)')
    
    parser.add_argument('--interval', type=str,
                       help='Data interval (1m, 5m, 15m, 1h, 1d)')
    
    parser.add_argument('--model-path', type=str,
                       help='Path to trained model')
    
    parser.add_argument('--model-type', type=str,
                       choices=['random_forest', 'gradient_boosting', 'xgboost'],
                       help='Type of ML model to train')
    
    parser.add_argument('--forward-periods', type=int,
                       help='Forward periods for target creation')
    
    parser.add_argument('--capital', type=float,
                       help='Initial capital')
    
    parser.add_argument('--config', type=str, default='config/config.yaml',
                       help='Path to configuration file')
    
    parser.add_argument('--no-plot', action='store_true',
                       help='Disable plotting')
    
    args = parser.parse_args()
    
    # Load configuration
    try:
        config = ConfigLoader.load_config(args.config)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please create a config.yaml file from config.example.yaml")
        sys.exit(1)
    
    # Execute based on mode
    if args.mode == 'collect':
        collect_data(args, config)
    elif args.mode == 'train':
        train_model(args, config)
    elif args.mode == 'backtest':
        run_backtest(args, config)
    elif args.mode == 'demo':
        run_demo_trading(args, config)


if __name__ == "__main__":
    main()

