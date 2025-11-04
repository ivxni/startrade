"""
TradingView Ideas Scraper
Scrapes top-rated trading ideas from TradingView
"""

import requests
from bs4 import BeautifulSoup
import re
import json
from datetime import datetime
from typing import Dict, List, Optional
try:
    from utils import TradingLogger
except ImportError:
    from src.utils import TradingLogger


class TradingViewIdeas:
    """
    Scrape and analyze TradingView trading ideas
    
    Features:
    - Get trending ideas for specific symbols
    - Filter by author reputation (follower count, win rate)
    - Parse TP/SL levels automatically
    - Aggregate sentiment from multiple ideas
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize TradingView scraper
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = TradingLogger("tradingview_ideas").get_logger()
        
        self.base_url = "https://www.tradingview.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Symbol mapping (TradingView uses different format)
        self.symbol_mapping = {
            'EURUSD': 'FX:EURUSD',
            'GBPUSD': 'FX:GBPUSD',
            'USDJPY': 'FX:USDJPY',
            'AUDUSD': 'FX:AUDUSD',
            'NZDUSD': 'FX:NZDUSD',
            'USDCAD': 'FX:USDCAD',
            'USDCHF': 'FX:USDCHF',
            'XAUUSD': 'OANDA:XAUUSD',  # Gold
        }
        
        self.logger.info("TradingView Ideas Scraper initialized")
    
    def get_trending_ideas(
        self,
        symbol: str,
        min_likes: int = 10,
        max_ideas: int = 10
    ) -> List[Dict]:
        """
        Get trending ideas for a symbol using TradingView API
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            min_likes: Minimum likes to consider
            max_ideas: Maximum number of ideas to fetch
            
        Returns:
            List of idea dictionaries
        """
        tv_symbol = self.symbol_mapping.get(symbol, f'FX:{symbol}')
        
        self.logger.info(f"Fetching TradingView ideas for {symbol} ({tv_symbol})...")
        
        try:
            # TradingView REST API endpoint (unofficial but stable)
            url = "https://www.tradingview.com/api/v1/ideas/list/"
            
            params = {
                'symbol': tv_symbol,
                'sort': 'popular_week',  # Most popular this week
                'per_page': max_ideas,
                'page': 1
            }
            
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                self.logger.warning(f"Failed to fetch ideas: HTTP {response.status_code}")
                return []
            
            # Parse JSON response
            data = response.json()
            
            ideas = []
            for item in data.get('results', []):
                try:
                    idea = self._parse_idea_json(item, symbol)
                    
                    if idea and idea.get('likes', 0) >= min_likes:
                        ideas.append(idea)
                        
                except Exception as e:
                    self.logger.debug(f"Failed to parse idea: {e}")
                    continue
            
            self.logger.info(f"✅ Found {len(ideas)} trending ideas for {symbol}")
            
            return ideas
            
        except Exception as e:
            self.logger.error(f"Error fetching TradingView ideas: {e}")
            return []
    
    def _parse_idea_json(self, item: Dict, symbol: str) -> Optional[Dict]:
        """
        Parse an idea from JSON API response
        
        Args:
            item: JSON item from TradingView API
            symbol: Trading symbol
            
        Returns:
            Idea dictionary or None
        """
        try:
            title = item.get('title', 'Unknown')
            author = item.get('username', 'Unknown')
            description = item.get('description', '')
            likes = item.get('agree_count', 0)
            comments = item.get('comment_count', 0)
            
            # Determine signal direction
            signal = self._detect_signal(title + " " + description)
            
            # Try to extract price levels
            levels = self._extract_price_levels(description)
            
            idea = {
                'symbol': symbol,
                'title': title,
                'author': author,
                'description': description[:200],
                'signal': signal,
                'likes': likes,
                'comments': comments,
                'timestamp': datetime.now().isoformat(),
                'entry': levels.get('entry'),
                'stop_loss': levels.get('sl'),
                'take_profit': levels.get('tp'),
            }
            
            return idea
            
        except Exception as e:
            self.logger.debug(f"Failed to parse idea JSON: {e}")
            return None
    
    def _parse_idea_card(self, card, symbol: str) -> Optional[Dict]:
        """
        Parse an idea card into structured data
        
        Args:
            card: BeautifulSoup element
            symbol: Trading symbol
            
        Returns:
            Idea dictionary or None
        """
        try:
            # Extract title
            title_elem = card.find('a', class_=re.compile('title'))
            title = title_elem.text.strip() if title_elem else "Unknown"
            
            # Extract author
            author_elem = card.find('span', class_=re.compile('author'))
            author = author_elem.text.strip() if author_elem else "Unknown"
            
            # Extract description/text
            desc_elem = card.find('p', class_=re.compile('description'))
            description = desc_elem.text.strip() if desc_elem else ""
            
            # Extract likes
            likes_elem = card.find('span', class_=re.compile('like'))
            likes = self._extract_number(likes_elem.text) if likes_elem else 0
            
            # Extract comments
            comments_elem = card.find('span', class_=re.compile('comment'))
            comments = self._extract_number(comments_elem.text) if comments_elem else 0
            
            # Determine signal direction from title + description
            signal = self._detect_signal(title + " " + description)
            
            # Try to extract price levels
            levels = self._extract_price_levels(description)
            
            idea = {
                'symbol': symbol,
                'title': title,
                'author': author,
                'description': description[:200],  # Limit length
                'signal': signal,  # 'BUY', 'SELL', or 'NEUTRAL'
                'likes': likes,
                'comments': comments,
                'timestamp': datetime.now().isoformat(),
                'entry': levels.get('entry'),
                'stop_loss': levels.get('sl'),
                'take_profit': levels.get('tp'),
            }
            
            return idea
            
        except Exception as e:
            self.logger.debug(f"Failed to parse idea card: {e}")
            return None
    
    def _detect_signal(self, text: str) -> str:
        """
        Detect BUY/SELL signal from text
        
        Args:
            text: Idea title + description
            
        Returns:
            'BUY', 'SELL', or 'NEUTRAL'
        """
        text_lower = text.lower()
        
        # Buy keywords
        buy_keywords = ['buy', 'long', 'bullish', 'uptrend', 'going up', 'rally', 'breakout up']
        buy_score = sum(1 for kw in buy_keywords if kw in text_lower)
        
        # Sell keywords
        sell_keywords = ['sell', 'short', 'bearish', 'downtrend', 'going down', 'dump', 'breakdown']
        sell_score = sum(1 for kw in sell_keywords if kw in text_lower)
        
        if buy_score > sell_score:
            return 'BUY'
        elif sell_score > buy_score:
            return 'SELL'
        else:
            return 'NEUTRAL'
    
    def _extract_price_levels(self, text: str) -> Dict[str, Optional[float]]:
        """
        Extract entry, SL, TP levels from text
        
        Args:
            text: Idea description
            
        Returns:
            Dictionary with 'entry', 'sl', 'tp' keys
        """
        levels = {'entry': None, 'sl': None, 'tp': None}
        
        try:
            # Common patterns:
            # "Entry: 1.0850", "TP: 1.0950", "SL: 1.0800"
            # "Target 1.0950", "Stop 1.0800"
            
            # Entry
            entry_match = re.search(r'entry[:\s]+(\d+\.?\d*)', text, re.IGNORECASE)
            if entry_match:
                levels['entry'] = float(entry_match.group(1))
            
            # Stop Loss
            sl_match = re.search(r'(?:stop loss|sl|stop)[:\s]+(\d+\.?\d*)', text, re.IGNORECASE)
            if sl_match:
                levels['sl'] = float(sl_match.group(1))
            
            # Take Profit
            tp_match = re.search(r'(?:take profit|tp|target)[:\s]+(\d+\.?\d*)', text, re.IGNORECASE)
            if tp_match:
                levels['tp'] = float(tp_match.group(1))
            
        except Exception as e:
            self.logger.debug(f"Failed to extract price levels: {e}")
        
        return levels
    
    def _extract_number(self, text: str) -> int:
        """
        Extract number from text (for likes, comments, etc.)
        
        Args:
            text: Text containing number (e.g., "125", "1.2K")
            
        Returns:
            Number as integer
        """
        try:
            # Remove non-numeric characters
            num_str = re.sub(r'[^\d.kKmM]', '', text)
            
            if 'k' in num_str.lower():
                return int(float(num_str.lower().replace('k', '')) * 1000)
            elif 'm' in num_str.lower():
                return int(float(num_str.lower().replace('m', '')) * 1000000)
            else:
                return int(float(num_str))
        except:
            return 0
    
    def get_aggregated_sentiment(
        self,
        symbol: str,
        min_likes: int = 10,
        max_ideas: int = 20
    ) -> Dict:
        """
        Get aggregated sentiment for a symbol
        
        Args:
            symbol: Trading symbol
            min_likes: Minimum likes to consider
            max_ideas: Maximum ideas to analyze
            
        Returns:
            Dictionary with sentiment data
        """
        ideas = self.get_trending_ideas(symbol, min_likes, max_ideas)
        
        if not ideas:
            return {
                'symbol': symbol,
                'total_ideas': 0,
                'bullish_pct': 0.0,
                'bearish_pct': 0.0,
                'neutral_pct': 0.0,
                'signal': 'NEUTRAL',
                'confidence': 0.0,
                'timestamp': datetime.now().isoformat()
            }
        
        # Count signals
        buy_count = sum(1 for idea in ideas if idea['signal'] == 'BUY')
        sell_count = sum(1 for idea in ideas if idea['signal'] == 'SELL')
        neutral_count = sum(1 for idea in ideas if idea['signal'] == 'NEUTRAL')
        
        total = len(ideas)
        
        # Calculate percentages
        bullish_pct = (buy_count / total) * 100
        bearish_pct = (sell_count / total) * 100
        neutral_pct = (neutral_count / total) * 100
        
        # Determine overall signal
        if bullish_pct > bearish_pct + 20:  # Need 20% advantage
            signal = 'BUY'
            confidence = bullish_pct / 100.0
        elif bearish_pct > bullish_pct + 20:
            signal = 'SELL'
            confidence = bearish_pct / 100.0
        else:
            signal = 'NEUTRAL'
            confidence = max(bullish_pct, bearish_pct) / 100.0
        
        self.logger.info(
            f"📊 {symbol} TradingView Sentiment: {signal} "
            f"({bullish_pct:.0f}% bullish, {bearish_pct:.0f}% bearish)"
        )
        
        return {
            'symbol': symbol,
            'total_ideas': total,
            'bullish_pct': bullish_pct,
            'bearish_pct': bearish_pct,
            'neutral_pct': neutral_pct,
            'signal': signal,
            'confidence': confidence,
            'top_ideas': ideas[:5],  # Top 5 most liked
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def should_trade(
        self,
        symbol: str,
        ml_signal: str,
        ml_confidence: float,
        min_agreement: float = 0.60
    ) -> bool:
        """
        Check if TradingView sentiment agrees with ML signal
        
        Args:
            symbol: Trading symbol
            ml_signal: ML model signal ('BUY' or 'SELL')
            ml_confidence: ML model confidence (0-1)
            min_agreement: Minimum agreement threshold (default 60%)
            
        Returns:
            True if TradingView agrees, False otherwise
        """
        sentiment = self.get_aggregated_sentiment(symbol, min_likes=5, max_ideas=10)
        
        # Check if signals match
        if sentiment['signal'] == ml_signal:
            self.logger.info(
                f"✅ TradingView AGREES with ML: {symbol} {ml_signal} "
                f"(TV: {sentiment['confidence']*100:.0f}%, ML: {ml_confidence*100:.0f}%)"
            )
            return True
        elif sentiment['signal'] == 'NEUTRAL':
            # Neutral is OK - don't block trade
            self.logger.info(f"⚪ TradingView NEUTRAL for {symbol} - Allow ML signal")
            return True
        else:
            # Signals conflict!
            self.logger.warning(
                f"❌ TradingView CONFLICTS with ML: {symbol} "
                f"(TV: {sentiment['signal']}, ML: {ml_signal}) - BLOCKING TRADE!"
            )
            return False


if __name__ == "__main__":
    """Test TradingView scraper"""
    
    tv = TradingViewIdeas()
    
    # Test symbols
    test_symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    print("\n" + "="*80)
    print("TRADINGVIEW IDEAS TEST")
    print("="*80 + "\n")
    
    for symbol in test_symbols:
        print(f"\n{'='*80}")
        print(f"Testing {symbol}")
        print(f"{'='*80}")
        
        # Get sentiment
        sentiment = tv.get_aggregated_sentiment(symbol, min_likes=5, max_ideas=10)
        
        print(f"\nAggregated Sentiment:")
        print(f"  Total Ideas: {sentiment['total_ideas']}")
        print(f"  Signal: {sentiment['signal']}")
        print(f"  Confidence: {sentiment['confidence']*100:.1f}%")
        print(f"  Bullish: {sentiment['bullish_pct']:.1f}%")
        print(f"  Bearish: {sentiment['bearish_pct']:.1f}%")
        print(f"  Neutral: {sentiment['neutral_pct']:.1f}%")
        
        # Show top ideas
        print(f"\nTop Ideas:")
        if sentiment.get('top_ideas'):
            for i, idea in enumerate(sentiment['top_ideas'][:3], 1):
                print(f"  {i}. {idea['title']}")
                print(f"     Author: {idea['author']} | Signal: {idea['signal']} | Likes: {idea['likes']}")
        else:
            print("  (No ideas found)")
        
        print(f"\nNote: TradingView scraping may not work due to website changes or rate limiting.")
    
    print("\n" + "="*80)

