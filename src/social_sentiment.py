"""
SOCIAL SENTIMENT ANALYSIS
Analyzes retail trader sentiment from Twitter, Reddit, StockTwits.

Key Principle: "The Crowd is Usually Wrong!"
- Extreme bullish sentiment = potential TOP (contrarian sell signal)
- Extreme bearish sentiment = potential BOTTOM (contrarian buy signal)

This is especially powerful in Forex where 90%+ of retail traders lose money.

Data Sources:
- Reddit API (100% FREE)
- Twitter API (free tier available)
- StockTwits API (free)

Sentiment Analysis:
- VADER (Valence Aware Dictionary for Sentiment Reasoning)
- Count of bullish/bearish keywords
- Volume of mentions (high volume = retail FOMO)
"""

import praw
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from utils import TradingLogger


class SocialSentimentAnalyzer:
    """
    Analyzes social media sentiment for trading signals
    """
    
    def __init__(self, reddit_client_id: Optional[str] = None,
                 reddit_client_secret: Optional[str] = None):
        """
        Initialize Social Sentiment Analyzer
        
        Args:
            reddit_client_id: Reddit API client ID
            reddit_client_secret: Reddit API client secret
        """
        self.logger = TradingLogger("social_sentiment").get_logger()
        
        # Initialize VADER sentiment analyzer
        self.vader = SentimentIntensityAnalyzer()
        
        # Reddit API (if credentials provided)
        self.reddit = None
        if reddit_client_id and reddit_client_secret:
            try:
                self.reddit = praw.Reddit(
                    client_id=reddit_client_id,
                    client_secret=reddit_client_secret,
                    user_agent='forex_trading_bot'
                )
                self.logger.info("Reddit API initialized")
            except Exception as e:
                self.logger.error(f"Error initializing Reddit API: {e}")
        
        # Bullish/Bearish keywords
        self.bullish_keywords = [
            'buy', 'long', 'bull', 'bullish', 'moon', 'pump', 'rally',
            'breakout', 'uptrend', 'calls', 'going up', 'to the moon'
        ]
        
        self.bearish_keywords = [
            'sell', 'short', 'bear', 'bearish', 'dump', 'crash', 'fall',
            'breakdown', 'downtrend', 'puts', 'going down', 'tanking'
        ]
        
        # Subreddits to monitor for Forex discussion
        self.forex_subreddits = [
            'Forex',
            'Daytrading',
            'wallstreetbets',  # Sometimes discusses forex
            'stocks',  # For DXY/USD sentiment
        ]
    
    def analyze_reddit_sentiment(self, symbol: str, hours_back: int = 24) -> Dict:
        """
        Analyze Reddit sentiment for a symbol
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            hours_back: Hours of posts to analyze
            
        Returns:
            Dictionary with sentiment metrics
        """
        if self.reddit is None:
            self.logger.warning("Reddit API not initialized")
            return self._get_neutral_sentiment()
        
        # Search terms for the symbol
        search_terms = self._get_search_terms(symbol)
        
        posts = []
        sentiments = []
        
        try:
            for subreddit_name in self.forex_subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for mentions
                    for term in search_terms:
                        for post in subreddit.search(term, time_filter='day', limit=20):
                            # Check if post is within time window
                            post_time = datetime.fromtimestamp(post.created_utc)
                            hours_ago = (datetime.now() - post_time).total_seconds() / 3600
                            
                            if hours_ago <= hours_back:
                                # Analyze sentiment
                                text = post.title + " " + post.selftext
                                sentiment = self.vader.polarity_scores(text)
                                
                                posts.append({
                                    'text': text,
                                    'time': post_time,
                                    'score': post.score,
                                    'sentiment': sentiment
                                })
                                
                                sentiments.append(sentiment['compound'])
                except Exception as e:
                    self.logger.error(f"Error searching {subreddit_name}: {e}")
                    continue
            
            if not sentiments:
                self.logger.warning(f"No Reddit posts found for {symbol}")
                return self._get_neutral_sentiment()
            
            # Calculate aggregate sentiment
            return self._calculate_aggregate_sentiment(posts, sentiments)
            
        except Exception as e:
            self.logger.error(f"Error analyzing Reddit sentiment: {e}")
            return self._get_neutral_sentiment()
    
    def _get_search_terms(self, symbol: str) -> List[str]:
        """Get search terms for a symbol"""
        terms = [symbol]
        
        # Add variations
        if 'USD' in symbol:
            terms.append('dollar')
            terms.append('USD')
        if 'EUR' in symbol:
            terms.append('euro')
            terms.append('EUR')
        if 'GBP' in symbol:
            terms.append('pound')
            terms.append('sterling')
            terms.append('GBP')
        if 'JPY' in symbol:
            terms.append('yen')
            terms.append('JPY')
        
        return terms
    
    def _calculate_aggregate_sentiment(self, posts: List[Dict], sentiments: List[float]) -> Dict:
        """
        Calculate aggregate sentiment from posts
        
        Args:
            posts: List of post dictionaries
            sentiments: List of sentiment scores
            
        Returns:
            Aggregate sentiment metrics
        """
        # Average sentiment
        avg_sentiment = np.mean(sentiments)
        
        # Weighted sentiment (weight by post score/upvotes)
        if posts:
            weights = [max(post['score'], 1) for post in posts]
            weighted_sentiment = np.average(sentiments, weights=weights)
        else:
            weighted_sentiment = avg_sentiment
        
        # Bullish/Bearish classification
        bullish_count = sum(1 for s in sentiments if s > 0.05)
        bearish_count = sum(1 for s in sentiments if s < -0.05)
        neutral_count = len(sentiments) - bullish_count - bearish_count
        
        total = len(sentiments)
        
        # Sentiment ratio
        bullish_pct = bullish_count / total * 100 if total > 0 else 0
        bearish_pct = bearish_count / total * 100 if total > 0 else 0
        
        # Interpretation
        interpretation = self._interpret_sentiment(bullish_pct, bearish_pct, total)
        
        return {
            'post_count': total,
            'avg_sentiment': avg_sentiment,
            'weighted_sentiment': weighted_sentiment,
            'bullish_count': bullish_count,
            'bearish_count': bearish_count,
            'neutral_count': neutral_count,
            'bullish_pct': bullish_pct,
            'bearish_pct': bearish_pct,
            'interpretation': interpretation,
            'signal': self._get_contrarian_signal(interpretation)
        }
    
    def _interpret_sentiment(self, bullish_pct: float, bearish_pct: float, total: int) -> str:
        """Interpret sentiment percentages"""
        if total < 5:
            return 'insufficient_data'
        
        # Extreme bullish (contrarian bearish signal!)
        if bullish_pct > 75:
            return 'extreme_bullish'
        # Very bullish
        elif bullish_pct > 60:
            return 'very_bullish'
        # Moderately bullish
        elif bullish_pct > 50:
            return 'moderately_bullish'
        # Extreme bearish (contrarian bullish signal!)
        elif bearish_pct > 75:
            return 'extreme_bearish'
        # Very bearish
        elif bearish_pct > 60:
            return 'very_bearish'
        # Moderately bearish
        elif bearish_pct > 50:
            return 'moderately_bearish'
        else:
            return 'neutral'
    
    def _get_contrarian_signal(self, interpretation: str) -> int:
        """
        Get contrarian trading signal
        
        Principle: When everyone is bullish = time to sell!
                  When everyone is bearish = time to buy!
        
        Returns:
            1 = buy, -1 = sell, 0 = neutral
        """
        if 'extreme_bullish' in interpretation:
            return -1  # Too much bullishness = sell signal!
        elif 'extreme_bearish' in interpretation:
            return 1   # Too much bearishness = buy signal!
        else:
            return 0   # Not extreme enough to be contrarian
    
    def _get_neutral_sentiment(self) -> Dict:
        """Return neutral sentiment when no data available"""
        return {
            'post_count': 0,
            'avg_sentiment': 0.0,
            'weighted_sentiment': 0.0,
            'bullish_count': 0,
            'bearish_count': 0,
            'neutral_count': 0,
            'bullish_pct': 0.0,
            'bearish_pct': 0.0,
            'interpretation': 'insufficient_data',
            'signal': 0
        }
    
    def add_sentiment_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Add social sentiment features to DataFrame
        
        Args:
            df: DataFrame with market data
            symbol: Trading symbol
            
        Returns:
            DataFrame with added features
        """
        # Get sentiment
        sentiment = self.analyze_reddit_sentiment(symbol, hours_back=24)
        
        # Add features (same for all rows - current market sentiment)
        df['social_sentiment_score'] = sentiment['weighted_sentiment']
        df['social_post_count'] = sentiment['post_count']
        df['social_bullish_pct'] = sentiment['bullish_pct']
        df['social_bearish_pct'] = sentiment['bearish_pct']
        
        # Interpretation flags
        interpretation = sentiment['interpretation']
        df['social_extreme_bullish'] = 1 if interpretation == 'extreme_bullish' else 0
        df['social_extreme_bearish'] = 1 if interpretation == 'extreme_bearish' else 0
        df['social_neutral'] = 1 if interpretation == 'neutral' or interpretation == 'insufficient_data' else 0
        
        # Contrarian signal
        df['social_contrarian_signal'] = sentiment['signal']
        
        if sentiment['post_count'] > 0:
            self.logger.info(
                f"Added sentiment features for {symbol}: {interpretation} "
                f"({sentiment['bullish_pct']:.0f}% bullish, {sentiment['post_count']} posts)"
            )
        else:
            self.logger.warning(f"No social sentiment data for {symbol}")
        
        return df


if __name__ == "__main__":
    """Test social sentiment analyzer"""
    print("="*80)
    print("TESTING SOCIAL SENTIMENT ANALYZER")
    print("="*80)
    
    # Initialize without Reddit API (will return neutral sentiment)
    analyzer = SocialSentimentAnalyzer()
    
    print("\n[INFO] Reddit API not configured - using neutral sentiment")
    print("\nTo use Reddit API:")
    print("  1. Go to https://www.reddit.com/prefs/apps")
    print("  2. Create a new app (script type)")
    print("  3. Get client_id and client_secret")
    print("  4. Pass them to SocialSentimentAnalyzer()")
    
    print("\n" + "="*80)
    print("Testing sentiment analysis (neutral mode):")
    
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    for symbol in symbols:
        sentiment = analyzer.analyze_reddit_sentiment(symbol)
        print(f"\n{symbol}:")
        print(f"  Posts: {sentiment['post_count']}")
        print(f"  Sentiment: {sentiment['interpretation']}")
        print(f"  Contrarian Signal: {sentiment['signal']}")
    
    print("\n" + "="*80)
    print("NOTE: Configure Reddit API for real sentiment data!")
    print("="*80)

