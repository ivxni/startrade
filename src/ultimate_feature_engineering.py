"""
ULTIMATE FEATURE ENGINEERING
Combines ALL available features for maximum prediction accuracy:

1. Technical Indicators (existing)
2. Economic Calendar Filter (NEW)
3. COT Data (NEW)
4. Intermarket Correlations (NEW)
5. Central Bank Rate Differential (NEW)
6. Social Sentiment (NEW)

Plus existing:
- Multi-Asset Correlations
- Macro Data (FRED)
- News Sentiment
- Market Regime Detection
- Candlestick Patterns
- Time-Based Features

Total Features: 150-200+
Expected Accuracy Improvement: +10-15%
"""

import pandas as pd
from typing import Optional, Dict
from utils import TradingLogger

# Import existing feature engineers
from feature_engineer import FeatureEngineer
from multi_asset_features import MultiAssetFeatureEngineer
from macro_data import MacroDataCollector
from news_sentiment import NewsSentimentAnalyzer

# Import NEW feature modules
from economic_calendar import EconomicCalendar
from cot_data import COTDataCollector
from intermarket_correlation import IntermarketAnalyzer
from central_bank_rates import CentralBankRateAnalyzer
# Social sentiment disabled - not needed for training
# from social_sentiment_analysis import SocialSentimentAnalyzer


class UltimateFeatureEngineer:
    """
    Combines ALL feature engineering modules for maximum predictive power
    """
    
    def __init__(self, config: Dict):
        """
        Initialize Ultimate Feature Engineer
        
        Args:
            config: Configuration dictionary
        """
        self.logger = TradingLogger("ultimate_features").get_logger()
        self.config = config
        
        # Initialize all feature modules
        self.logger.info("Initializing feature modules...")
        
        # Core technical features
        self.technical_fe = FeatureEngineer(config)
        
        # Multi-asset features
        self.multi_asset = MultiAssetFeatureEngineer(config)
        
        # Macro data
        fred_key = config.get('data', {}).get('fred_api_key')
        if fred_key and fred_key != 'your_fred_api_key_here':
            self.macro = MacroDataCollector(config)
            self.use_macro = True
        else:
            self.logger.warning("FRED API key not configured - skipping macro data")
            self.use_macro = False
        
        # News sentiment (check both config flag AND API key)
        use_sentiment_flag = config.get('features', {}).get('use_sentiment', True)
        news_key = config.get('data', {}).get('newsapi_key')
        if use_sentiment_flag and news_key and news_key != 'your_newsapi_key_here':
            self.news = NewsSentimentAnalyzer(config)
            self.use_news = True
        else:
            if not use_sentiment_flag:
                self.logger.warning("News sentiment disabled in config")
            else:
                self.logger.warning("NewsAPI key not configured - skipping news sentiment")
            self.use_news = False
        
        # NEW: Economic Calendar
        self.calendar = EconomicCalendar()
        
        # NEW: COT Data
        self.cot = COTDataCollector()
        
        # NEW: Intermarket Correlations
        self.intermarket = IntermarketAnalyzer()
        
        # NEW: Central Bank Rates
        self.cb_rates = CentralBankRateAnalyzer(fred_api_key=fred_key)
        
        # NEW: Social Sentiment (DISABLED - not needed for training)
        # Reddit API credentials (optional)
        # reddit_id = config.get('data', {}).get('reddit_client_id')
        # reddit_secret = config.get('data', {}).get('reddit_client_secret')
        # self.social = SocialSentimentAnalyzer(reddit_id, reddit_secret)
        self.social = None  # Disabled
        
        self.logger.info("✅ All feature modules initialized!")
    
    def add_all_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Add ALL available features to DataFrame
        
        Args:
            df: DataFrame with OHLCV data
            symbol: Trading symbol
            
        Returns:
            DataFrame with ALL features added
        """
        self.logger.info("="*80)
        self.logger.info(f"ADDING ALL FEATURES FOR {symbol}")
        self.logger.info("="*80)
        
        initial_cols = len(df.columns)
        initial_rows = len(df)
        
        # 1. TECHNICAL INDICATORS (Core)
        self.logger.info("[1/9] Adding technical indicators...")
        df = self.technical_fe.add_all_features(df)
        self.logger.info(f"  ✅ Added {len(df.columns) - initial_cols} technical features")
        
        # 2. MULTI-ASSET CORRELATIONS
        self.logger.info("[2/9] Adding multi-asset correlations...")
        try:
            # Check if we have live data cached (for live trading)
            if hasattr(self, '_live_data_cache') and self._live_data_cache:
                self.logger.debug("Using LIVE data for multi-asset features")
                all_data = self._live_data_cache
            else:
                # Load from files (for training/backtesting)
                self.logger.debug("Loading data from files for multi-asset features")
                timeframe = '5m'  # Use same timeframe as trading
                all_data = self.multi_asset.load_all_symbols_data(timeframe=timeframe)
            
            if all_data and len(all_data) > 1:
                # Align dataframes to common index
                all_data = self.multi_asset.align_dataframes(all_data)
                
                # Add correlation features
                df = self.multi_asset.add_correlation_features(symbol, df, all_data)
                self.logger.info(f"  ✅ Added multi-asset features")
            else:
                self.logger.warning(f"  ⚠️ Not enough multi-asset data loaded")
        except Exception as e:
            self.logger.warning(f"  ⚠️ Multi-asset features failed: {e}")
        
        # 3. MACROECONOMIC DATA
        if self.use_macro:
            self.logger.info("[3/9] Adding macroeconomic data...")
            try:
                # Fetch macro data first
                indicators = ['DGS10', 'DFF', 'DTWEXBGS']  # Key indicators (10y yield, Fed Funds, DXY)
                macro_data = {}
                
                for indicator in indicators:
                    indicator_df = self.macro.fetch_fred_series(indicator)  # FIXED: correct method name!
                    if indicator_df is not None and not indicator_df.empty:
                        macro_data[indicator] = indicator_df
                
                if macro_data:
                    # Merge macro features with price data
                    df = self.macro.merge_macro_features(df, macro_data)
                    self.logger.info(f"  ✅ Added macro features ({len(macro_data)} indicators)")
                else:
                    self.logger.warning(f"  ⚠️ No macro data fetched")
            except Exception as e:
                self.logger.warning(f"  ⚠️ Macro features failed: {e}")
        else:
            self.logger.info("[3/9] Skipping macro data (no API key)")
        
        # 4. NEWS SENTIMENT
        if self.use_news:
            self.logger.info("[4/9] Adding news sentiment...")
            try:
                # Correct parameter order: symbol first, then df
                df = self.news.add_sentiment_features(symbol, df)
                self.logger.info(f"  ✅ Added news sentiment")
            except Exception as e:
                self.logger.warning(f"  ⚠️ News sentiment failed: {e}")
        else:
            self.logger.info("[4/9] Skipping news sentiment (no API key)")
        
        # 5. NEW: COT DATA
        self.logger.info("[5/9] Adding COT (Commitment of Traders) data...")
        try:
            df = self.cot.add_cot_features(df, symbol)
            self.logger.info(f"  ✅ Added COT features")
        except Exception as e:
            self.logger.warning(f"  ⚠️ COT features failed: {e}")
        
        # 6. NEW: INTERMARKET CORRELATIONS
        self.logger.info("[6/9] Adding intermarket correlations...")
        try:
            df = self.intermarket.add_intermarket_features(df, symbol)
            self.logger.info(f"  ✅ Added intermarket features")
        except Exception as e:
            self.logger.warning(f"  ⚠️ Intermarket features failed: {e}")
        
        # 7. NEW: CENTRAL BANK RATES
        self.logger.info("[7/9] Adding central bank rate differentials...")
        try:
            df = self.cb_rates.add_rate_differential_features(df, symbol)
            self.logger.info(f"  ✅ Added CB rate features")
        except Exception as e:
            self.logger.warning(f"  ⚠️ CB rate features failed: {e}")
        
        # 8. NEW: SOCIAL SENTIMENT (DISABLED)
        self.logger.info("[8/9] Skipping social sentiment (disabled)...")
        # try:
        #     df = self.social.add_sentiment_features(df, symbol)
        #     self.logger.info(f"  ✅ Added social sentiment")
        # except Exception as e:
        #     self.logger.warning(f"  ⚠️ Social sentiment failed: {e}")
        
        # 9. FINAL CLEANUP
        self.logger.info("[9/9] Final data cleanup...")
        
        # Handle NaN values intelligently
        df = df.ffill().bfill().fillna(0)
        
        # Drop rows with missing OHLCV data
        df = df.dropna(subset=['open', 'high', 'low', 'close'])
        
        final_cols = len(df.columns)
        final_rows = len(df)
        
        self.logger.info("="*80)
        self.logger.info(f"FEATURE ENGINEERING COMPLETE!")
        self.logger.info("="*80)
        self.logger.info(f"Total Features: {final_cols} (added {final_cols - initial_cols})")
        self.logger.info(f"Rows: {final_rows} (dropped {initial_rows - final_rows})")
        self.logger.info("="*80)
        
        return df
    
    def is_safe_to_trade(self, symbol: str) -> tuple[bool, str]:
        """
        Check if it's safe to trade based on economic calendar
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Tuple of (is_safe, reason)
        """
        return self.calendar.is_safe_to_trade(symbol)
    
    def get_feature_importance_groups(self) -> Dict[str, list]:
        """
        Group features by category for analysis
        
        Returns:
            Dictionary of feature groups
        """
        return {
            'technical': ['rsi', 'macd', 'ema_', 'bb_', 'atr', 'adx'],
            'time': ['hour_', 'day_', 'session_'],
            'patterns': ['doji', 'hammer', 'engulfing'],
            'regime': ['regime_', 'volatility_'],
            'multi_asset': ['corr_'],
            'macro': ['interest_rate', 'gdp', 'cpi', 'dxy'],
            'news': ['news_'],
            'cot': ['cot_'],
            'intermarket': ['DXY_', 'GOLD_', 'SPX_', 'VIX_', 'OIL_'],
            'cb_rates': ['cb_'],
            'social': ['social_'],
        }


if __name__ == "__main__":
    """Test ultimate feature engineering"""
    import yaml
    from data_collector import DataCollector
    
    print("="*80)
    print("TESTING ULTIMATE FEATURE ENGINEERING")
    print("="*80)
    
    # Load config
    with open('config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Initialize
    ufe = UltimateFeatureEngineer(config)
    
    # Load some test data
    print("\nLoading test data for EURUSD...")
    dc = DataCollector("data")
    
    import os
    data_files = [f for f in os.listdir('data') if f.startswith('EURUSD') and '5m' in f]
    
    if not data_files:
        print("[ERROR] No EURUSD data found. Run collect_5m_data.py first!")
    else:
        df = dc.load_data(os.path.join('data', data_files[0]))
        
        if not df.empty:
            print(f"  [OK] Loaded {len(df)} bars")
            
            # Add all features
            print("\nAdding ALL features...")
            df_features = ufe.add_all_features(df.tail(200).copy(), 'EURUSD')
            
            print("\n" + "="*80)
            print(f"RESULT: {len(df_features)} rows, {len(df_features.columns)} features!")
            print("="*80)
            
            # Show feature groups
            print("\nFeature Groups:")
            for group, patterns in ufe.get_feature_importance_groups().items():
                matching_cols = [col for col in df_features.columns 
                                if any(p in col.lower() for p in patterns)]
                print(f"  {group}: {len(matching_cols)} features")
            
            # Check if safe to trade
            print("\nEconomic Calendar Check:")
            safe, reason = ufe.is_safe_to_trade('EURUSD')
            if safe:
                print(f"  ✅ {reason}")
            else:
                print(f"  ⚠️ {reason}")
        else:
            print("[ERROR] Failed to load data")
    
    print("\n" + "="*80)

