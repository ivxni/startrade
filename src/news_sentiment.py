"""
News Sentiment Analysis Module
Fetches financial news and performs sentiment analysis
Uses: NewsAPI (free tier: 100 requests/day) + VADER Sentiment
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import requests
from datetime import datetime, timedelta
import time
from utils import TradingLogger


class NewsSentimentAnalyzer:
    """Analyze news sentiment for forex trading"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize news sentiment analyzer
        
        Args:
            config: Configuration dictionary (should contain newsapi_key)
        """
        self.config = config or {}
        self.logger = TradingLogger("news_sentiment").get_logger()
        self.api_key = self.config.get('data', {}).get('newsapi_key', None)
        self.base_url = "https://newsapi.org/v2/everything"
        
        # Keyword mapping for forex pairs
        self.forex_keywords = {
            'EURUSD': ['EUR USD', 'euro dollar', 'ECB', 'Federal Reserve', 'EUR/USD'],
            'GBPUSD': ['GBP USD', 'pound dollar', 'sterling', 'Bank of England', 'GBP/USD'],
            'USDJPY': ['USD JPY', 'dollar yen', 'Bank of Japan', 'USD/JPY'],
            'USDCHF': ['USD CHF', 'dollar franc', 'Swiss National Bank', 'USD/CHF'],
            'AUDUSD': ['AUD USD', 'aussie dollar', 'Reserve Bank of Australia', 'AUD/USD'],
            'USDCAD': ['USD CAD', 'dollar loonie', 'Bank of Canada', 'USD/CAD'],
            'NZDUSD': ['NZD USD', 'kiwi dollar', 'Reserve Bank of New Zealand', 'NZD/USD'],
            'GOLD': ['gold price', 'XAU', 'gold futures', 'gold market']
        }
        
        # Try to import VADER sentiment
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
            self.vader_available = True
        except ImportError:
            self.logger.warning("VADER Sentiment not installed. Run: pip install vaderSentiment")
            self.vader_available = False
    
    def fetch_news(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        max_articles: int = 100
    ) -> List[Dict]:
        """
        Fetch news articles for a symbol
        
        Args:
            symbol: Trading symbol (e.g., EURUSD)
            start_date: Start date for news
            end_date: End date for news
            max_articles: Maximum articles to fetch
            
        Returns:
            List of news articles
        """
        if not self.api_key:
            self.logger.warning("NewsAPI key not configured. Set 'newsapi_key' in config.")
            self.logger.info("Get a free API key at: https://newsapi.org/register")
            return []
        
        # Get keywords for symbol
        keywords = self.forex_keywords.get(symbol, [symbol])
        query = ' OR '.join(keywords)
        
        params = {
            'q': query,
            'apiKey': self.api_key,
            'language': 'en',
            'sortBy': 'publishedAt',
            'from': start_date.strftime('%Y-%m-%d'),
            'to': end_date.strftime('%Y-%m-%d'),
            'pageSize': min(max_articles, 100)  # API limit per request
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            articles = data.get('articles', [])
            
            self.logger.info(f"Fetched {len(articles)} articles for {symbol}")
            return articles
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching news for {symbol}: {e}")
            return []
    
    def analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of text using VADER
        
        Args:
            text: Text to analyze
            
        Returns:
            Sentiment score (-1 to +1, where -1=negative, 0=neutral, +1=positive)
        """
        if not self.vader_available or not text:
            return 0.0
        
        scores = self.sentiment_analyzer.polarity_scores(text)
        # Return compound score (normalized between -1 and 1)
        return scores['compound']
    
    def process_articles(
        self,
        articles: List[Dict]
    ) -> pd.DataFrame:
        """
        Process articles and extract sentiment
        
        Args:
            articles: List of article dictionaries from NewsAPI
            
        Returns:
            DataFrame with article data and sentiment scores
        """
        if not articles:
            return pd.DataFrame()
        
        processed = []
        
        for article in articles:
            # Combine title and description for sentiment analysis
            text = f"{article.get('title', '')} {article.get('description', '')}"
            
            sentiment = self.analyze_sentiment(text)
            
            processed.append({
                'published_at': pd.to_datetime(article.get('publishedAt')),
                'title': article.get('title', ''),
                'source': article.get('source', {}).get('name', ''),
                'sentiment': sentiment,
                'url': article.get('url', '')
            })
        
        df = pd.DataFrame(processed)
        df = df.set_index('published_at').sort_index()
        
        return df
    
    def aggregate_sentiment_by_period(
        self,
        sentiment_df: pd.DataFrame,
        freq: str = '1h'
    ) -> pd.DataFrame:
        """
        Aggregate sentiment scores by time period
        
        Args:
            sentiment_df: DataFrame with sentiment data
            freq: Frequency for aggregation (e.g., '1h', '1D')
            
        Returns:
            DataFrame with aggregated sentiment features
        """
        if sentiment_df.empty:
            return pd.DataFrame()
        
        # Resample by period
        agg_data = sentiment_df.resample(freq).agg({
            'sentiment': ['mean', 'std', 'count'],
            'title': 'count'  # Number of articles
        })
        
        # Flatten column names
        agg_data.columns = ['_'.join(col).strip() for col in agg_data.columns.values]
        
        # Rename for clarity
        agg_data = agg_data.rename(columns={
            'sentiment_mean': 'news_sentiment_mean',
            'sentiment_std': 'news_sentiment_std',
            'sentiment_count': 'news_article_count',
            'title_count': 'news_article_count'
        })
        
        # Remove duplicate column
        agg_data = agg_data.loc[:, ~agg_data.columns.duplicated()]
        
        # Add rolling averages
        agg_data['news_sentiment_ma_24h'] = agg_data['news_sentiment_mean'].rolling(window=24).mean()
        agg_data['news_sentiment_trend'] = agg_data['news_sentiment_mean'] - agg_data['news_sentiment_ma_24h']
        
        # Sentiment zones
        agg_data['news_positive'] = (agg_data['news_sentiment_mean'] > 0.2).astype(int)
        agg_data['news_negative'] = (agg_data['news_sentiment_mean'] < -0.2).astype(int)
        agg_data['news_neutral'] = ((agg_data['news_sentiment_mean'] >= -0.2) & 
                                    (agg_data['news_sentiment_mean'] <= 0.2)).astype(int)
        
        return agg_data
    
    def add_sentiment_features(
        self,
        symbol: str,
        price_df: pd.DataFrame,
        lookback_days: int = 7
    ) -> pd.DataFrame:
        """
        Fetch news and add sentiment features to price data
        
        Args:
            symbol: Trading symbol
            price_df: DataFrame with price data
            lookback_days: How many days of news to fetch
            
        Returns:
            DataFrame with sentiment features added
        """
        if not self.api_key or not self.vader_available:
            self.logger.warning("Skipping sentiment features - missing API key or VADER")
            return price_df
        
        # Determine date range
        # Ensure timezone-naive datetime for API calls
        end_date = price_df.index.max()
        if isinstance(end_date, pd.Timestamp) and end_date.tz is not None:
            end_date = end_date.tz_localize(None)
        start_date = end_date - timedelta(days=lookback_days)
        
        # Fetch news
        articles = self.fetch_news(symbol, start_date, end_date)
        
        if not articles:
            self.logger.warning(f"No news articles found for {symbol}")
            return price_df
        
        # Process and aggregate sentiment
        sentiment_df = self.process_articles(articles)
        
        # Determine price data frequency
        freq = pd.infer_freq(price_df.index)
        if not freq:
            freq = '1h'  # Default
        
        agg_sentiment = self.aggregate_sentiment_by_period(sentiment_df, freq)
        
        # Merge with price data
        df = price_df.copy()
        
        # Ensure both indices are timezone-naive
        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        if isinstance(agg_sentiment.index, pd.DatetimeIndex) and agg_sentiment.index.tz is not None:
            agg_sentiment.index = agg_sentiment.index.tz_localize(None)
        
        for col in agg_sentiment.columns:
            # Forward fill sentiment data (news doesn't update every hour)
            df[col] = agg_sentiment[col].reindex(df.index, method='ffill', limit=24)
        
        # Fill NaN with neutral values
        sentiment_cols = [col for col in df.columns if col.startswith('news_')]
        for col in sentiment_cols:
            if 'mean' in col or 'trend' in col:
                df[col] = df[col].fillna(0)
            elif 'count' in col:
                df[col] = df[col].fillna(0)
            elif 'std' in col:
                df[col] = df[col].fillna(0)
        
        self.logger.info(f"Added {len(sentiment_cols)} sentiment features")
        
        return df


class DummyNewsSentimentAnalyzer(NewsSentimentAnalyzer):
    """
    Dummy analyzer that creates synthetic sentiment features without API key
    Use only for testing/demo purposes
    """
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.logger.warning("Using DUMMY sentiment data - not real news!")
    
    def add_sentiment_features(
        self,
        symbol: str,
        price_df: pd.DataFrame,
        lookback_days: int = 7
    ) -> pd.DataFrame:
        """
        Add dummy sentiment features (random sentiment)
        
        Args:
            symbol: Trading symbol
            price_df: DataFrame with price data
            lookback_days: Not used in dummy
            
        Returns:
            DataFrame with dummy sentiment features
        """
        df = price_df.copy()
        
        # Create dummy sentiment (random walk + some correlation with price)
        np.random.seed(42)
        n = len(df)
        
        # Sentiment correlated with price direction
        price_returns = df['close'].pct_change()
        base_sentiment = np.random.randn(n) * 0.3  # Random noise
        trend_sentiment = price_returns.rolling(window=24).mean() * 10  # Trend component
        
        df['news_sentiment_mean'] = (base_sentiment + trend_sentiment).clip(-1, 1)
        df['news_sentiment_std'] = np.abs(np.random.randn(n) * 0.2)
        df['news_article_count'] = np.random.poisson(5, n)
        
        # Rolling features
        df['news_sentiment_ma_24h'] = df['news_sentiment_mean'].rolling(window=24).mean()
        df['news_sentiment_trend'] = df['news_sentiment_mean'] - df['news_sentiment_ma_24h']
        
        # Sentiment zones
        df['news_positive'] = (df['news_sentiment_mean'] > 0.2).astype(int)
        df['news_negative'] = (df['news_sentiment_mean'] < -0.2).astype(int)
        df['news_neutral'] = ((df['news_sentiment_mean'] >= -0.2) & 
                              (df['news_sentiment_mean'] <= 0.2)).astype(int)
        
        self.logger.warning("Created DUMMY sentiment features - not for production use!")
        
        return df


if __name__ == "__main__":
    # Test sentiment analyzer
    import yaml
    import os
    
    # Try to load config
    config_path = '../config/config.yaml'
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    else:
        config = {}
    
    # Use dummy analyzer for testing
    analyzer = DummyNewsSentimentAnalyzer(config)
    
    # Create sample price data
    dates = pd.date_range(start='2024-01-01', end='2024-01-07', freq='1h')
    price_df = pd.DataFrame({
        'open': 1.08 + np.random.randn(len(dates)) * 0.001,
        'high': 1.08 + np.random.randn(len(dates)) * 0.001 + 0.0005,
        'low': 1.08 + np.random.randn(len(dates)) * 0.001 - 0.0005,
        'close': 1.08 + np.random.randn(len(dates)) * 0.001,
        'volume': np.random.randint(1000, 10000, len(dates))
    }, index=dates)
    
    # Add sentiment features
    df_enhanced = analyzer.add_sentiment_features('EURUSD', price_df)
    
    print(f"\nOriginal shape: {price_df.shape}")
    print(f"Enhanced shape: {df_enhanced.shape}")
    print(f"\nSentiment columns:")
    sentiment_cols = [col for col in df_enhanced.columns if col.startswith('news_')]
    print(sentiment_cols)
    print(f"\nSample data:")
    print(df_enhanced[sentiment_cols].tail(10))

