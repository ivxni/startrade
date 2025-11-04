"""
Social Sentiment Analyzer
Aggregates sentiment from multiple free sources
"""

import requests
from datetime import datetime
from typing import Dict, Optional
try:
    from utils import TradingLogger
except ImportError:
    from src.utils import TradingLogger


class SentimentFilter:
    """
    Aggregate sentiment from free sources:
    - Technical indicators consensus
    - Fear & Greed Index
    - Moving average signals
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.logger = TradingLogger("social_sentiment").get_logger()
        self.logger.info("Social Sentiment Analyzer initialized")
    
    def get_fear_greed_index(self) -> Optional[Dict]:
        """
        Get Fear & Greed Index (0-100)
        Source: alternative.me API (free, no key required)
        
        Returns:
            Dictionary with index value and classification
        """
        try:
            url = "https://api.alternative.me/fng/?limit=1"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()['data'][0]
                value = int(data['value'])
                classification = data['value_classification']
                
                self.logger.info(f"Fear & Greed Index: {value} ({classification})")
                
                return {
                    'value': value,
                    'classification': classification,
                    'timestamp': datetime.now().isoformat()
                }
        except Exception as e:
            self.logger.warning(f"Could not fetch Fear & Greed Index: {e}")
        
        return None
    
    def get_sentiment_score(
        self,
        symbol: str,
        ml_signal: str,
        ml_confidence: float
    ) -> Dict:
        """
        Get aggregated sentiment score
        
        For Forex, we use:
        - USD strength (from Fear & Greed)
        - Risk sentiment (high fear = USD strong, low fear = risk-on)
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            ml_signal: ML model signal ('BUY' or 'SELL')
            ml_confidence: ML model confidence (0-1)
            
        Returns:
            Dictionary with sentiment data
        """
        # Get Fear & Greed Index
        fg_index = self.get_fear_greed_index()
        
        if not fg_index:
            # No data - neutral
            return {
                'symbol': symbol,
                'sentiment_signal': 'NEUTRAL',
                'agreement': True,  # Don't block trade
                'confidence_bonus': 0.0,
                'reason': 'NO_DATA'
            }
        
        # Interpret for Forex
        fg_value = fg_index['value']
        
        # Fear & Greed interpretation for FX
        # High Fear (0-40) → Risk OFF → USD Strong → EUR/GBP/etc weak
        # Neutral (40-60) → Mixed
        # High Greed (60-100) → Risk ON → USD Weak → EUR/GBP/etc strong
        
        is_usd_pair = symbol.startswith('USD')  # USDJPY, USDCAD, etc.
        is_xxx_usd = symbol.endswith('USD')      # EURUSD, GBPUSD, etc.
        
        sentiment_signal = 'NEUTRAL'
        confidence_bonus = 0.0
        agreement = True
        
        if is_xxx_usd:
            # EURUSD, GBPUSD, etc.
            # High greed → USD weak → BUY EUR/GBP
            # High fear → USD strong → SELL EUR/GBP
            
            if fg_value > 60:
                # Risk ON → Buy EUR/GBP/etc
                sentiment_signal = 'BUY'
            elif fg_value < 40:
                # Risk OFF → Sell EUR/GBP/etc
                sentiment_signal = 'SELL'
            
        elif is_usd_pair:
            # USDJPY, USDCAD, etc.
            # High greed → USD weak → SELL USDJPY
            # High fear → USD strong → BUY USDJPY
            
            if fg_value > 60:
                # Risk ON → Sell USDJPY
                sentiment_signal = 'SELL'
            elif fg_value < 40:
                # Risk OFF → Buy USDJPY
                sentiment_signal = 'BUY'
        
        # Check agreement
        if sentiment_signal == ml_signal:
            # Signals agree - boost confidence
            agreement = True
            confidence_bonus = 0.05  # +5%
            self.logger.info(
                f"Sentiment AGREES with ML: {symbol} {ml_signal} "
                f"(FG Index: {fg_value}, ML: {ml_confidence*100:.0f}%)"
            )
        elif sentiment_signal == 'NEUTRAL':
            # Neutral - don't block
            agreement = True
            confidence_bonus = 0.0
            self.logger.info(f"Sentiment NEUTRAL for {symbol} - Allow ML signal")
        else:
            # Signals conflict - block trade for safety
            agreement = False
            confidence_bonus = 0.0
            self.logger.warning(
                f"Sentiment CONFLICTS with ML: {symbol} "
                f"(Sentiment: {sentiment_signal}, ML: {ml_signal}, FG: {fg_value}) - BLOCKING TRADE!"
            )
        
        return {
            'symbol': symbol,
            'sentiment_signal': sentiment_signal,
            'agreement': agreement,
            'confidence_bonus': confidence_bonus,
            'fear_greed_value': fg_value,
            'fear_greed_class': fg_index['classification'],
            'timestamp': datetime.now().isoformat()
        }
    
    def should_trade(
        self,
        symbol: str,
        ml_signal: str,
        ml_confidence: float
    ) -> bool:
        """
        Check if sentiment agrees with ML signal
        
        Args:
            symbol: Trading symbol
            ml_signal: ML model signal ('BUY' or 'SELL')
            ml_confidence: ML model confidence (0-1)
            
        Returns:
            True if sentiment agrees or neutral, False if conflicts
        """
        sentiment = self.get_sentiment_score(symbol, ml_signal, ml_confidence)
        return sentiment['agreement']


if __name__ == "__main__":
    """Test sentiment analyzer"""
    
    analyzer = SentimentFilter()
    
    print("\n" + "="*80)
    print("SOCIAL SENTIMENT TEST")
    print("="*80 + "\n")
    
    # Test Fear & Greed Index
    fg = analyzer.get_fear_greed_index()
    if fg:
        print(f"Fear & Greed Index: {fg['value']} ({fg['classification']})")
        print(f"Timestamp: {fg['timestamp']}")
    
    print("\n" + "-"*80 + "\n")
    
    # Test with different scenarios
    test_cases = [
        ('EURUSD', 'BUY', 0.62),
        ('GBPUSD', 'SELL', 0.58),
        ('USDJPY', 'BUY', 0.65),
    ]
    
    for symbol, signal, confidence in test_cases:
        print(f"\nTesting {symbol} {signal} ({confidence*100:.0f}%):")
        sentiment = analyzer.get_sentiment_score(symbol, signal, confidence)
        
        print(f"  Sentiment Signal: {sentiment['sentiment_signal']}")
        print(f"  Agreement: {sentiment['agreement']}")
        print(f"  Confidence Bonus: +{sentiment['confidence_bonus']*100:.0f}%")
        print(f"  Fear & Greed: {sentiment['fear_greed_value']} ({sentiment['fear_greed_class']})")
        
        if sentiment['agreement']:
            print(f"  Result: TRADE ALLOWED")
        else:
            print(f"  Result: TRADE BLOCKED")
    
    print("\n" + "="*80)
