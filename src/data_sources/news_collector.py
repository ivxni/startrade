"""
News & Sentiment Data Collector
Collects forex news from multiple sources and analyzes sentiment
"""
import requests
from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, List
import time
from textblob import TextBlob
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsCollector:
    """Collect and analyze forex news"""
    
    def __init__(self, newsapi_key: str = None):
        self.newsapi_key = newsapi_key or "e6498bc9d12948f49ef23747d684fe21"
        self.base_url = "https://newsapi.org/v2/everything"
        
    def get_forex_news(self, symbol: str, days: int = 7) -> pd.DataFrame:
        """
        Get forex news for a currency pair
        
        Args:
            symbol: Currency pair (e.g., 'EURUSD')
            days: Number of days to look back
            
        Returns:
            DataFrame with news and sentiment
        """
        # Extract currencies from symbol
        base = symbol[:3]
        quote = symbol[3:6]
        
        # Search queries
        queries = [
            f"{base} {quote}",
            f"{base}/{quote} forex",
            f"{base} currency",
            f"{quote} currency"
        ]
        
        all_articles = []
        from_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        for query in queries:
            try:
                params = {
                    'q': query,
                    'from': from_date,
                    'language': 'en',
                    'sortBy': 'publishedAt',
                    'apiKey': self.newsapi_key
                }
                
                response = requests.get(self.base_url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    articles = data.get('articles', [])
                    all_articles.extend(articles)
                    logger.info(f"Found {len(articles)} articles for '{query}'")
                else:
                    logger.warning(f"NewsAPI error: {response.status_code}")
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error fetching news for '{query}': {e}")
        
        # Remove duplicates
        seen = set()
        unique_articles = []
        for article in all_articles:
            url = article.get('url', '')
            if url and url not in seen:
                seen.add(url)
                unique_articles.append(article)
        
        logger.info(f"Total unique articles: {len(unique_articles)}")
        
        # Convert to DataFrame
        if not unique_articles:
            return pd.DataFrame()
        
        df = pd.DataFrame(unique_articles)
        
        # Analyze sentiment
        df['sentiment'] = df.apply(self._analyze_sentiment, axis=1)
        df['published'] = pd.to_datetime(df['publishedAt'])
        
        # Keep relevant columns
        df = df[['published', 'title', 'description', 'sentiment', 'source', 'url']]
        df = df.sort_values('published', ascending=False)
        
        return df
    
    def _analyze_sentiment(self, row) -> float:
        """
        Analyze sentiment of article
        
        Returns:
            Sentiment score (-1 to 1, negative = bearish, positive = bullish)
        """
        text = f"{row.get('title', '')} {row.get('description', '')}"
        
        if not text.strip():
            return 0.0
        
        try:
            # TextBlob sentiment analysis
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1 to 1
            
            return polarity
            
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return 0.0
    
    def get_aggregated_sentiment(self, symbol: str, hours: int = 24) -> Dict:
        """
        Get aggregated sentiment for last N hours
        
        Returns:
            {
                'sentiment_score': float,  # Average sentiment
                'news_count': int,
                'bullish_count': int,
                'bearish_count': int
            }
        """
        df = self.get_forex_news(symbol, days=max(1, hours // 24 + 1))
        
        if df.empty:
            return {
                'sentiment_score': 0.0,
                'news_count': 0,
                'bullish_count': 0,
                'bearish_count': 0
            }
        
        # Filter last N hours
        cutoff = datetime.now() - timedelta(hours=hours)
        df_recent = df[df['published'] > cutoff]
        
        if df_recent.empty:
            return {
                'sentiment_score': 0.0,
                'news_count': 0,
                'bullish_count': 0,
                'bearish_count': 0
            }
        
        # Calculate metrics
        sentiment_score = df_recent['sentiment'].mean()
        news_count = len(df_recent)
        bullish_count = len(df_recent[df_recent['sentiment'] > 0.1])
        bearish_count = len(df_recent[df_recent['sentiment'] < -0.1])
        
        return {
            'sentiment_score': sentiment_score,
            'news_count': news_count,
            'bullish_count': bullish_count,
            'bearish_count': bearish_count
        }


class RedditSentimentCollector:
    """Collect sentiment from Reddit"""
    
    def __init__(self):
        # For now, we'll use a simple approach
        # In production, use PRAW (Reddit API)
        pass
    
    def get_reddit_sentiment(self, symbol: str) -> float:
        """
        Get Reddit sentiment for currency pair
        
        Returns:
            Sentiment score (-1 to 1)
        """
        # TODO: Implement Reddit API integration
        # For now, return neutral
        return 0.0


if __name__ == '__main__':
    # Test the news collector
    collector = NewsCollector()
    
    print("="*80)
    print("TESTING NEWS COLLECTOR")
    print("="*80)
    
    symbols = ['EURUSD', 'GBPUSD']
    
    for symbol in symbols:
        print(f"\n[{symbol}]")
        print("-"*80)
        
        # Get news
        df = collector.get_forex_news(symbol, days=3)
        print(f"Found {len(df)} articles")
        
        if not df.empty:
            print(f"\nTop 3 recent articles:")
            for idx, row in df.head(3).iterrows():
                print(f"\n  {row['published']}")
                print(f"  {row['title']}")
                print(f"  Sentiment: {row['sentiment']:.3f}")
        
        # Get aggregated sentiment
        sentiment = collector.get_aggregated_sentiment(symbol, hours=24)
        print(f"\n24h Aggregated Sentiment:")
        print(f"  Score: {sentiment['sentiment_score']:.3f}")
        print(f"  News Count: {sentiment['news_count']}")
        print(f"  Bullish: {sentiment['bullish_count']} | Bearish: {sentiment['bearish_count']}")

