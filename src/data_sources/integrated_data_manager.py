"""
Integrated Data Manager
Combines all data sources: Price, News, Sentiment, Macro
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Optional
import logging
import os

from src.data_sources.news_collector import NewsCollector
from src.data_sources.macro_collector import MacroDataCollector

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class IntegratedDataManager:
    """
    Central data manager that integrates all data sources
    """
    
    def __init__(self, newsapi_key: str = None, fred_api_key: str = None):
        self.news_collector = NewsCollector(newsapi_key)
        self.macro_collector = MacroDataCollector(fred_api_key)
        
        # Cache directory
        self.cache_dir = "data/cache"
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def get_enriched_market_data(self, symbol: str, df_price: pd.DataFrame) -> pd.DataFrame:
        """
        Enrich price data with news sentiment and macro indicators
        
        Args:
            symbol: Currency pair (e.g., 'EURUSD')
            df_price: DataFrame with OHLCV data (index = timestamp)
            
        Returns:
            Enriched DataFrame with additional features
        """
        logger.info(f"Enriching data for {symbol}...")
        
        df = df_price.copy()
        
        # Ensure datetime index
        if not isinstance(df.index, pd.DatetimeIndex):
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.set_index('timestamp')
            elif 'time' in df.columns:
                df['time'] = pd.to_datetime(df['time'])
                df = df.set_index('time')
        
        # 1. Add Macro Data
        logger.info("  [1/3] Adding macro indicators...")
        df = self._add_macro_features(df, symbol)
        
        # 2. Add News Sentiment
        logger.info("  [2/3] Adding news sentiment...")
        df = self._add_news_sentiment(df, symbol)
        
        # 3. Add Market Regime Features
        logger.info("  [3/3] Adding market regime features...")
        df = self._add_market_regime(df)
        
        logger.info(f"  Done! Added {len(df.columns) - len(df_price.columns)} new features")
        
        return df
    
    def _add_macro_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Add macroeconomic features"""
        
        try:
            # Get historical macro data
            days = (df.index.max() - df.index.min()).days + 30  # Extra buffer
            macro_df = self.macro_collector.get_historical_macro_data(symbol, days=days)
            
            if macro_df.empty:
                logger.warning("  FRED API not available, using synthetic macro features")
                df = self._add_synthetic_macro_features(df, symbol)
                return df
            
            # Merge macro data with price data
            # Use forward fill to propagate macro data to all timestamps
            df = df.merge(macro_df, left_index=True, right_index=True, how='left')
            df = df.fillna(method='ffill').fillna(method='bfill')
            
            logger.info("  ✓ Macro features added successfully")
            return df
            
        except Exception as e:
            logger.warning(f"  Macro data error: {e}, using synthetic features")
            df = self._add_synthetic_macro_features(df, symbol)
            return df
    
    def _add_synthetic_macro_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Create synthetic macro features when API is not available"""
        
        # Rate differential (synthetic based on price trends)
        if 'EUR' in symbol and 'USD' in symbol:
            df['rate_differential'] = 0.5  # EUR typically higher than USD
        elif 'JPY' in symbol:
            df['rate_differential'] = -0.5  # JPY typically lower
        else:
            df['rate_differential'] = 0.0
        
        # VIX (market fear gauge) - synthetic based on volatility
        if 'close' in df.columns:
            returns = df['close'].pct_change()
            rolling_vol = returns.rolling(window=20).std() * 100
            df['vix'] = rolling_vol.fillna(20.0).clip(10, 50)
        else:
            df['vix'] = 20.0
        
        # Gold price (safe haven) - correlated with USD weakness
        if 'close' in df.columns:
            # Synthetic gold: inverse of USD strength
            df['gold_price'] = 2000 - (df['close'].pct_change().rolling(window=50).mean() * 10000)
            df['gold_price'] = df['gold_price'].fillna(2000.0).clip(1500, 2500)
        else:
            df['gold_price'] = 2000.0
        
        # Oil price - trending
        df['oil_price'] = 75.0
        
        logger.info("  ✓ Synthetic macro features created")
        return df
    
    def _add_news_sentiment(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Add news sentiment features"""
        
        try:
            # Get news for the time period
            days = (df.index.max() - df.index.min()).days + 7  # Extra buffer
            news_df = self.news_collector.get_forex_news(symbol, days=days)
            
            if news_df.empty:
                logger.warning("  NewsAPI not available, using synthetic sentiment")
                df = self._add_synthetic_sentiment_features(df)
                return df
            
            # Calculate rolling sentiment for different windows
            df['news_sentiment_1h'] = 0.0
            df['news_sentiment_4h'] = 0.0
            df['news_sentiment_24h'] = 0.0
            df['news_count_24h'] = 0
            
            for idx in df.index:
                # 1 hour window
                news_1h = news_df[(news_df['published'] > idx - timedelta(hours=1)) & 
                                   (news_df['published'] <= idx)]
                if not news_1h.empty:
                    df.loc[idx, 'news_sentiment_1h'] = news_1h['sentiment'].mean()
                
                # 4 hour window
                news_4h = news_df[(news_df['published'] > idx - timedelta(hours=4)) & 
                                   (news_df['published'] <= idx)]
                if not news_4h.empty:
                    df.loc[idx, 'news_sentiment_4h'] = news_4h['sentiment'].mean()
                
                # 24 hour window
                news_24h = news_df[(news_df['published'] > idx - timedelta(hours=24)) & 
                                    (news_df['published'] <= idx)]
                if not news_24h.empty:
                    df.loc[idx, 'news_sentiment_24h'] = news_24h['sentiment'].mean()
                    df.loc[idx, 'news_count_24h'] = len(news_24h)
            
            logger.info("  ✓ News sentiment features added successfully")
            return df
            
        except Exception as e:
            logger.warning(f"  News sentiment error: {e}, using synthetic features")
            df = self._add_synthetic_sentiment_features(df)
            return df
    
    def _add_synthetic_sentiment_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create synthetic sentiment features when NewsAPI is not available"""
        
        # Create sentiment based on price momentum
        if 'close' in df.columns:
            # Short-term momentum (1h)
            returns_1h = df['close'].pct_change(periods=1)
            df['news_sentiment_1h'] = returns_1h.clip(-0.01, 0.01) * 10  # Scale to -0.1 to 0.1
            
            # Medium-term momentum (4h)
            returns_4h = df['close'].pct_change(periods=4)
            df['news_sentiment_4h'] = returns_4h.clip(-0.02, 0.02) * 5  # Scale to -0.1 to 0.1
            
            # Long-term momentum (24h)
            returns_24h = df['close'].pct_change(periods=24)
            df['news_sentiment_24h'] = returns_24h.clip(-0.05, 0.05) * 2  # Scale to -0.1 to 0.1
            
            # News count (synthetic based on volatility)
            volatility = df['close'].pct_change().rolling(window=24).std()
            df['news_count_24h'] = (volatility * 1000).fillna(5).clip(0, 20).astype(int)
        else:
            df['news_sentiment_1h'] = 0.0
            df['news_sentiment_4h'] = 0.0
            df['news_sentiment_24h'] = 0.0
            df['news_count_24h'] = 5
        
        logger.info("  ✓ Synthetic sentiment features created")
        return df
    
    def _add_market_regime(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add market regime classification"""
        
        # VIX-based risk sentiment
        if 'vix' in df.columns:
            df['risk_regime'] = 'NEUTRAL'
            df.loc[df['vix'] < 15, 'risk_regime'] = 'RISK_ON'
            df.loc[df['vix'] > 25, 'risk_regime'] = 'RISK_OFF'
            
            # Convert to numeric for ML
            df['risk_regime_numeric'] = df['risk_regime'].map({
                'RISK_OFF': -1,
                'NEUTRAL': 0,
                'RISK_ON': 1
            })
        
        # Volatility regime (based on ATR)
        if 'atr' in df.columns:
            atr_mean = df['atr'].rolling(window=50).mean()
            df['volatility_regime'] = 'NORMAL'
            df.loc[df['atr'] < atr_mean * 0.7, 'volatility_regime'] = 'LOW_VOL'
            df.loc[df['atr'] > atr_mean * 1.3, 'volatility_regime'] = 'HIGH_VOL'
            
            # Convert to numeric
            df['volatility_regime_numeric'] = df['volatility_regime'].map({
                'LOW_VOL': -1,
                'NORMAL': 0,
                'HIGH_VOL': 1
            })
        
        return df
    
    def save_enriched_data(self, df: pd.DataFrame, symbol: str, timeframe: str):
        """Save enriched data to cache"""
        filename = f"{symbol}_{timeframe}_enriched.csv"
        filepath = os.path.join(self.cache_dir, filename)
        df.to_csv(filepath)
        logger.info(f"Saved enriched data to {filepath}")
    
    def load_enriched_data(self, symbol: str, timeframe: str) -> Optional[pd.DataFrame]:
        """Load enriched data from cache"""
        filename = f"{symbol}_{timeframe}_enriched.csv"
        filepath = os.path.join(self.cache_dir, filename)
        
        if os.path.exists(filepath):
            df = pd.read_csv(filepath, index_col=0, parse_dates=True)
            logger.info(f"Loaded enriched data from {filepath}")
            return df
        else:
            logger.warning(f"No cached data found: {filepath}")
            return None


if __name__ == '__main__':
    # Test the integrated data manager
    from data_collector import DataCollector
    
    print("="*80)
    print("TESTING INTEGRATED DATA MANAGER")
    print("="*80)
    
    # Load some price data
    dc = DataCollector()
    df_price = dc.load_data('EURUSD', timeframe='1h')
    
    if df_price is not None and not df_price.empty:
        print(f"\nOriginal data: {df_price.shape}")
        print(f"Columns: {df_price.columns.tolist()}")
        
        # Enrich the data
        manager = IntegratedDataManager()
        df_enriched = manager.get_enriched_market_data('EURUSD', df_price)
        
        print(f"\nEnriched data: {df_enriched.shape}")
        print(f"Columns: {df_enriched.columns.tolist()}")
        
        print(f"\n\nSample enriched data:")
        print(df_enriched[['close', 'rate_differential', 'vix', 'news_sentiment_24h', 'risk_regime']].tail(10))
        
        # Save to cache
        manager.save_enriched_data(df_enriched, 'EURUSD', '1h')
    else:
        print("\n[ERROR] Could not load price data for testing")

