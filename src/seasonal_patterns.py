"""
SEASONAL & CALENDAR PATTERNS
Historical patterns that repeat based on calendar (month, day, time).

Known Patterns:
- End-of-Month Repatriation (EUR/USD often rises)
- Monday Blues (carry trade unwind)
- Turn-of-the-Month Effect
- London Fix (16:00 GMT spike)
- NY Close (22:00 GMT rebalancing)
- First Friday (NFP volatility)

These patterns are well-documented and exploited by professionals!
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict
from utils import TradingLogger


class SeasonalPatternAnalyzer:
    """
    Analyzes and applies seasonal/calendar patterns
    """
    
    def __init__(self):
        """Initialize Seasonal Pattern Analyzer"""
        self.logger = TradingLogger("seasonal").get_logger()
        
        # Known patterns (from research & experience)
        self.patterns = {
            # Monthly patterns
            'end_of_month_eur': {'days': [28, 29, 30, 31], 'bias': 'bullish', 'strength': 0.6},
            'start_of_month': {'days': [1, 2, 3], 'bias': 'neutral', 'strength': 0.3},
            
            # Weekly patterns
            'monday_blues': {'day': 0, 'bias': 'bearish', 'strength': 0.4},  # Monday
            'friday_close': {'day': 4, 'bias': 'neutral', 'strength': 0.5},  # Friday
            
            # Intraday patterns  
            'london_fix': {'hour': 16, 'bias': 'volatile', 'strength': 0.7},
            'ny_close': {'hour': 22, 'bias': 'volatile', 'strength': 0.6},
            'asian_range': {'hours': range(0, 7), 'bias': 'ranging', 'strength': 0.5},
        }
    
    def is_end_of_month(self, date: pd.Timestamp) -> bool:
        """Check if date is end of month (last 4 days)"""
        # Get last day of month
        if date.month == 12:
            next_month = date.replace(year=date.year + 1, month=1, day=1)
        else:
            next_month = date.replace(month=date.month + 1, day=1)
        
        last_day = (next_month - pd.Timedelta(days=1)).day
        
        # Last 4 days of month
        return date.day >= (last_day - 3)
    
    def is_start_of_month(self, date: pd.Timestamp) -> bool:
        """Check if date is start of month (first 3 days)"""
        return date.day <= 3
    
    def is_turn_of_month(self, date: pd.Timestamp) -> bool:
        """Check if date is turn of month (last 2 days + first 2 days)"""
        return self.is_end_of_month(date) or date.day <= 2
    
    def is_first_friday(self, date: pd.Timestamp) -> bool:
        """Check if date is first Friday of month (NFP day!)"""
        return date.weekday() == 4 and 1 <= date.day <= 7
    
    def get_intraday_pattern(self, hour: int) -> str:
        """
        Get intraday pattern for given hour (GMT)
        
        Returns:
            Pattern name or 'normal'
        """
        if hour == 16:
            return 'london_fix'
        elif hour == 22:
            return 'ny_close'
        elif 0 <= hour < 7:
            return 'asian_range'
        elif 8 <= hour < 12:
            return 'london_open'
        elif 13 <= hour < 17:
            return 'london_ny_overlap'
        elif 17 <= hour < 21:
            return 'ny_session'
        else:
            return 'normal'
    
    def analyze_current_patterns(self, timestamp: pd.Timestamp) -> Dict:
        """
        Analyze what patterns are active for given timestamp
        
        Args:
            timestamp: Current datetime
            
        Returns:
            Dictionary with active patterns and biases
        """
        patterns = {
            'end_of_month': self.is_end_of_month(timestamp),
            'start_of_month': self.is_start_of_month(timestamp),
            'turn_of_month': self.is_turn_of_month(timestamp),
            'first_friday': self.is_first_friday(timestamp),
            'monday': timestamp.weekday() == 0,
            'friday': timestamp.weekday() == 4,
            'intraday_pattern': self.get_intraday_pattern(timestamp.hour)
        }
        
        # Determine overall bias
        bullish_score = 0
        bearish_score = 0
        volatile_score = 0
        
        if patterns['end_of_month']:
            bullish_score += 0.6  # EUR/USD tends to rise
        
        if patterns['monday']:
            bearish_score += 0.4  # Monday often weak
        
        if patterns['first_friday']:
            volatile_score += 0.8  # NFP = high volatility!
        
        if patterns['intraday_pattern'] in ['london_fix', 'ny_close']:
            volatile_score += 0.6
        
        # Overall assessment
        if volatile_score > 0.5:
            overall_bias = 'volatile'
        elif bullish_score > bearish_score:
            overall_bias = 'bullish'
        elif bearish_score > bullish_score:
            overall_bias = 'bearish'
        else:
            overall_bias = 'neutral'
        
        return {
            'patterns': patterns,
            'bias': overall_bias,
            'bullish_score': bullish_score,
            'bearish_score': bearish_score,
            'volatile_score': volatile_score
        }
    
    def add_seasonal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add seasonal pattern features to DataFrame
        
        Args:
            df: DataFrame with datetime index
            
        Returns:
            DataFrame with seasonal features
        """
        # Ensure datetime index
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        # Get current timestamp
        current_time = df.index[-1]
        
        # Analyze patterns
        analysis = self.analyze_current_patterns(current_time)
        
        # Add pattern flags (same for all rows - current state)
        df['seasonal_end_of_month'] = 1 if analysis['patterns']['end_of_month'] else 0
        df['seasonal_start_of_month'] = 1 if analysis['patterns']['start_of_month'] else 0
        df['seasonal_turn_of_month'] = 1 if analysis['patterns']['turn_of_month'] else 0
        df['seasonal_first_friday'] = 1 if analysis['patterns']['first_friday'] else 0
        df['seasonal_monday'] = 1 if analysis['patterns']['monday'] else 0
        df['seasonal_friday'] = 1 if analysis['patterns']['friday'] else 0
        
        # Intraday pattern
        df['seasonal_london_fix'] = 1 if analysis['patterns']['intraday_pattern'] == 'london_fix' else 0
        df['seasonal_ny_close'] = 1 if analysis['patterns']['intraday_pattern'] == 'ny_close' else 0
        df['seasonal_asian_range'] = 1 if analysis['patterns']['intraday_pattern'] == 'asian_range' else 0
        
        # Bias scores
        df['seasonal_bullish_score'] = analysis['bullish_score']
        df['seasonal_bearish_score'] = analysis['bearish_score']
        df['seasonal_volatile_score'] = analysis['volatile_score']
        
        # Overall bias
        df['seasonal_bias_bullish'] = 1 if analysis['bias'] == 'bullish' else 0
        df['seasonal_bias_bearish'] = 1 if analysis['bias'] == 'bearish' else 0
        df['seasonal_bias_volatile'] = 1 if analysis['bias'] == 'volatile' else 0
        
        # Log active patterns
        active_patterns = [k for k, v in analysis['patterns'].items() if v == True]
        if active_patterns:
            self.logger.info(f"Seasonal: Active patterns: {', '.join(active_patterns)}")
            self.logger.info(f"Seasonal: Overall bias = {analysis['bias']}")
        
        return df


if __name__ == "__main__":
    """Test seasonal pattern analyzer"""
    print("="*80)
    print("TESTING SEASONAL PATTERN ANALYZER")
    print("="*80)
    
    spa = SeasonalPatternAnalyzer()
    
    # Test with some dates
    test_dates = [
        pd.Timestamp('2024-10-31 16:00:00'),  # End of month + London Fix
        pd.Timestamp('2024-10-01 09:00:00'),  # Start of month + London open
        pd.Timestamp('2024-10-07 14:00:00'),  # First Friday (NFP!)
        pd.Timestamp('2024-10-14 02:00:00'),  # Monday Asian session
    ]
    
    for date in test_dates:
        print(f"\n{date}")
        analysis = spa.analyze_current_patterns(date)
        
        print(f"  Active patterns:")
        for pattern, active in analysis['patterns'].items():
            if active and pattern != 'intraday_pattern':
                print(f"    - {pattern}")
        
        print(f"  Intraday: {analysis['patterns']['intraday_pattern']}")
        print(f"  Overall bias: {analysis['bias']}")
        print(f"  Scores: Bullish={analysis['bullish_score']:.1f}, "
              f"Bearish={analysis['bearish_score']:.1f}, "
              f"Volatile={analysis['volatile_score']:.1f}")
    
    print("\n" + "="*80)

