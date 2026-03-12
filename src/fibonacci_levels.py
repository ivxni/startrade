"""
FIBONACCI RETRACEMENT LEVELS
Automatically detects swing highs/lows and calculates Fibonacci levels.

Fibonacci ratios (proven to work in markets!):
- 23.6% - Minor support/resistance
- 38.2% - Moderate support/resistance  
- 50.0% - Psychological level
- 61.8% - GOLDEN RATIO (strongest!)
- 78.6% - Deep retracement

These levels act as magnets for price - traders worldwide use them!
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
from utils import TradingLogger


class FibonacciAnalyzer:
    """
    Detects swing points and calculates Fibonacci retracement levels
    """
    
    def __init__(self, swing_window: int = 20):
        """
        Initialize Fibonacci Analyzer
        
        Args:
            swing_window: Window size for swing point detection
        """
        self.logger = TradingLogger("fibonacci").get_logger()
        self.swing_window = swing_window
        
        # Fibonacci ratios
        self.fib_ratios = {
            'fib_0': 0.000,   # Start
            'fib_236': 0.236,
            'fib_382': 0.382,
            'fib_500': 0.500,
            'fib_618': 0.618,  # Golden Ratio!
            'fib_786': 0.786,
            'fib_100': 1.000   # End
        }
    
    def find_swing_points(self, df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        """
        Find swing highs and swing lows
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Tuple of (swing_highs, swing_lows) Series
        """
        # Swing High: Price is highest in window
        swing_highs = df['high'].rolling(
            window=self.swing_window, 
            center=True
        ).max()
        
        is_swing_high = (df['high'] == swing_highs)
        
        # Swing Low: Price is lowest in window
        swing_lows = df['low'].rolling(
            window=self.swing_window,
            center=True
        ).min()
        
        is_swing_low = (df['low'] == swing_lows)
        
        return is_swing_high, is_swing_low
    
    def calculate_fib_levels(
        self, 
        swing_low: float, 
        swing_high: float,
        direction: str = 'retracement'
    ) -> Dict[str, float]:
        """
        Calculate Fibonacci levels
        
        Args:
            swing_low: Low point of the swing
            swing_high: High point of the swing
            direction: 'retracement' or 'extension'
            
        Returns:
            Dictionary of Fibonacci levels
        """
        price_range = swing_high - swing_low
        
        levels = {}
        
        if direction == 'retracement':
            # Retracement from high to low
            for name, ratio in self.fib_ratios.items():
                levels[name] = swing_high - (price_range * ratio)
        else:
            # Extension beyond swing
            for name, ratio in self.fib_ratios.items():
                levels[name] = swing_low + (price_range * ratio)
        
        return levels
    
    def get_current_fib_levels(self, df: pd.DataFrame, lookback: int = 100) -> Dict:
        """
        Get current Fibonacci levels based on recent swing
        
        Args:
            df: DataFrame with OHLC data
            lookback: Bars to look back for swing points
            
        Returns:
            Dictionary with Fibonacci info
        """
        # Get recent data
        recent_df = df.tail(lookback).copy()
        
        # Find swing points
        is_swing_high, is_swing_low = self.find_swing_points(recent_df)
        
        # Get most recent significant swing high and low
        swing_highs = recent_df[is_swing_high]['high']
        swing_lows = recent_df[is_swing_low]['low']
        
        if len(swing_highs) == 0 or len(swing_lows) == 0:
            return None
        
        # Get latest swing points
        latest_swing_high = swing_highs.iloc[-1]
        latest_swing_low = swing_lows.iloc[-1]
        
        # Determine trend direction
        swing_high_time = swing_highs.index[-1]
        swing_low_time = swing_lows.index[-1]
        
        if swing_high_time > swing_low_time:
            # High came after low = potential downtrend/retracement
            direction = 'downtrend'
            fib_levels = self.calculate_fib_levels(latest_swing_low, latest_swing_high, 'retracement')
        else:
            # Low came after high = potential uptrend/retracement  
            direction = 'uptrend'
            fib_levels = self.calculate_fib_levels(latest_swing_low, latest_swing_high, 'retracement')
        
        return {
            'swing_high': latest_swing_high,
            'swing_low': latest_swing_low,
            'direction': direction,
            'levels': fib_levels
        }
    
    def get_nearest_fib_level(self, current_price: float, fib_info: Dict) -> Tuple[str, float, float]:
        """
        Find nearest Fibonacci level to current price
        
        Args:
            current_price: Current market price
            fib_info: Fibonacci info from get_current_fib_levels()
            
        Returns:
            Tuple of (level_name, level_price, distance_pct)
        """
        if fib_info is None:
            return None, None, None
        
        levels = fib_info['levels']
        
        # Find nearest level
        min_distance = float('inf')
        nearest_level = None
        nearest_price = None
        
        for level_name, level_price in levels.items():
            distance = abs(current_price - level_price)
            distance_pct = (distance / current_price) * 100
            
            if distance < min_distance:
                min_distance = distance
                nearest_level = level_name
                nearest_price = level_price
        
        distance_pct = (min_distance / current_price) * 100
        
        return nearest_level, nearest_price, distance_pct
    
    def add_fibonacci_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add Fibonacci-based features to DataFrame
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            DataFrame with Fibonacci features
        """
        # Get current Fibonacci levels
        fib_info = self.get_current_fib_levels(df)
        
        if fib_info is None:
            # No swing points found, add neutral values
            df['fib_nearest_level'] = 0
            df['fib_distance_pct'] = 0.0
            df['fib_at_golden_ratio'] = 0
            df['fib_at_50_level'] = 0
            df['fib_direction_up'] = 0
            
            self.logger.warning("No Fibonacci levels detected")
            return df
        
        # Current price
        current_price = df['close'].iloc[-1]
        
        # Find nearest level
        nearest_level, nearest_price, distance_pct = self.get_nearest_fib_level(
            current_price, fib_info
        )
        
        # Add features (same for all rows - current market state)
        df['fib_distance_pct'] = distance_pct if distance_pct else 0.0
        
        # Special flags for important levels
        df['fib_at_golden_ratio'] = 1 if nearest_level == 'fib_618' and distance_pct < 0.5 else 0
        df['fib_at_50_level'] = 1 if nearest_level == 'fib_500' and distance_pct < 0.5 else 0
        df['fib_at_382_level'] = 1 if nearest_level == 'fib_382' and distance_pct < 0.5 else 0
        
        # Direction
        df['fib_direction_up'] = 1 if fib_info['direction'] == 'uptrend' else 0
        df['fib_direction_down'] = 1 if fib_info['direction'] == 'downtrend' else 0
        
        # Near any significant level (within 0.3%)
        df['fib_near_level'] = 1 if distance_pct < 0.3 else 0
        
        # Log
        if nearest_level:
            self.logger.info(
                f"Fibonacci: Nearest level {nearest_level} at {nearest_price:.5f} "
                f"(distance: {distance_pct:.2f}%)"
            )
        
        return df
    
    def is_near_fibonacci_level(
        self, 
        price: float, 
        fib_info: Dict,
        tolerance_pct: float = 0.3
    ) -> Tuple[bool, str]:
        """
        Check if price is near a Fibonacci level
        
        Args:
            price: Current price
            fib_info: Fibonacci info
            tolerance_pct: Tolerance in percent
            
        Returns:
            Tuple of (is_near, level_name)
        """
        if fib_info is None:
            return False, None
        
        levels = fib_info['levels']
        
        for level_name, level_price in levels.items():
            distance_pct = abs(price - level_price) / price * 100
            
            if distance_pct < tolerance_pct:
                return True, level_name
        
        return False, None


if __name__ == "__main__":
    """Test Fibonacci analyzer"""
    import sys
    sys.path.append('.')
    from data_collector import DataCollector
    import os
    
    print("="*80)
    print("TESTING FIBONACCI ANALYZER")
    print("="*80)
    
    # Load test data
    dc = DataCollector("data")
    data_files = [f for f in os.listdir('data') if f.startswith('EURUSD') and '5m' in f]
    
    if data_files:
        df = dc.load_data(os.path.join('data', data_files[0]))
        
        if not df.empty:
            print(f"\nLoaded {len(df)} bars of EURUSD data")
            
            # Initialize analyzer
            fib = FibonacciAnalyzer(swing_window=20)
            
            # Get current Fibonacci levels
            print("\n[1/2] Detecting Fibonacci levels...")
            fib_info = fib.get_current_fib_levels(df.tail(200))
            
            if fib_info:
                print(f"\n  Swing High: {fib_info['swing_high']:.5f}")
                print(f"  Swing Low:  {fib_info['swing_low']:.5f}")
                print(f"  Direction:  {fib_info['direction']}")
                
                print("\n  Fibonacci Levels:")
                for level_name, level_price in sorted(fib_info['levels'].items(), 
                                                      key=lambda x: x[1], reverse=True):
                    print(f"    {level_name:12s}: {level_price:.5f}")
                
                # Check current price
                current_price = df['close'].iloc[-1]
                print(f"\n  Current Price: {current_price:.5f}")
                
                is_near, level = fib.is_near_fibonacci_level(current_price, fib_info)
                
                if is_near:
                    print(f"  >>> NEAR {level}! <<<")
                else:
                    print(f"  Not near any Fibonacci level")
            
            # Add features
            print("\n[2/2] Adding Fibonacci features...")
            df_fib = fib.add_fibonacci_features(df.tail(100).copy())
            
            print(f"  [OK] Added Fibonacci features")
            print(f"  Features: fib_distance_pct, fib_at_golden_ratio, fib_at_50_level, etc.")
        else:
            print("[ERROR] No data loaded")
    else:
        print("[ERROR] No EURUSD data found")
    
    print("\n" + "="*80)

