"""
SUPPORT & RESISTANCE LEVELS
Auto-detection of key price levels where price tends to bounce.

Methods:
1. Price Cluster Analysis (where did price reject multiple times?)
2. Round Number Detection (psychological levels like 1.1000, 1.1500)
3. Historical High/Low Levels
4. Volume-Weighted Levels (where was high volume?)

These levels are used by ALL professional traders!
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from collections import Counter
from utils import TradingLogger


class SupportResistanceDetector:
    """
    Detects support and resistance levels automatically
    """
    
    def __init__(
        self,
        price_precision: int = 4,
        cluster_tolerance: float = 0.0005,  # 0.05% tolerance
        min_touches: int = 2
    ):
        """
        Initialize S/R Detector
        
        Args:
            price_precision: Decimal places for price rounding
            cluster_tolerance: Tolerance for price clustering (as ratio)
            min_touches: Minimum touches to confirm S/R level
        """
        self.logger = TradingLogger("support_resistance").get_logger()
        self.price_precision = price_precision
        self.cluster_tolerance = cluster_tolerance
        self.min_touches = min_touches
    
    def detect_round_numbers(self, current_price: float) -> List[float]:
        """
        Detect nearby round number levels
        
        Round numbers act as psychological levels (1.1000, 1.1500, etc.)
        
        Args:
            current_price: Current market price
            
        Returns:
            List of round number levels near current price
        """
        # Determine the scale
        if current_price >= 100:
            # For JPY pairs (e.g., 150.00)
            round_levels = [
                100, 105, 110, 115, 120, 125, 130, 135, 140, 145, 150,
                155, 160, 165, 170, 175, 180
            ]
        elif current_price >= 10:
            # For pairs like 10.000 - 99.999
            round_levels = [10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100]
        else:
            # For major pairs (1.0000 - 9.9999)
            # Generate levels: 1.0000, 1.0500, 1.1000, 1.1500, etc.
            round_levels = []
            for major in range(0, 10):
                for minor in [0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000, 4500, 
                             5000, 5500, 6000, 6500, 7000, 7500, 8000, 8500, 9000, 9500]:
                    level = major + (minor / 10000)
                    round_levels.append(level)
        
        # Filter to only nearby levels (within 5% of current price)
        nearby_levels = [
            level for level in round_levels
            if abs(level - current_price) / current_price < 0.05
        ]
        
        return sorted(nearby_levels)
    
    def find_price_clusters(self, df: pd.DataFrame, lookback: int = 500) -> List[Dict]:
        """
        Find price clusters (levels where price touched multiple times)
        
        Args:
            df: DataFrame with OHLC data
            lookback: Number of bars to analyze
            
        Returns:
            List of cluster dictionaries
        """
        recent_df = df.tail(lookback).copy()
        
        # Collect all highs and lows
        price_points = []
        
        # Add highs
        price_points.extend(recent_df['high'].tolist())
        
        # Add lows
        price_points.extend(recent_df['low'].tolist())
        
        # Round prices to create clusters
        current_price = df['close'].iloc[-1]
        tolerance = current_price * self.cluster_tolerance
        
        # Group similar prices
        clusters = []
        used_indices = set()
        
        for i, price in enumerate(price_points):
            if i in used_indices:
                continue
            
            # Find all prices within tolerance
            cluster_prices = [price]
            cluster_indices = {i}
            
            for j, other_price in enumerate(price_points):
                if j != i and j not in used_indices:
                    if abs(price - other_price) <= tolerance:
                        cluster_prices.append(other_price)
                        cluster_indices.add(j)
            
            # Only consider if minimum touches met
            if len(cluster_prices) >= self.min_touches:
                avg_price = np.mean(cluster_prices)
                
                clusters.append({
                    'price': avg_price,
                    'touches': len(cluster_prices),
                    'strength': len(cluster_prices) / lookback * 100  # Percentage
                })
                
                used_indices.update(cluster_indices)
        
        # Sort by strength
        clusters.sort(key=lambda x: x['strength'], reverse=True)
        
        return clusters[:10]  # Top 10 levels
    
    def classify_levels(
        self,
        levels: List[Dict],
        current_price: float
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Classify levels as support or resistance
        
        Args:
            levels: List of level dictionaries
            current_price: Current market price
            
        Returns:
            Tuple of (support_levels, resistance_levels)
        """
        support = []
        resistance = []
        
        for level in levels:
            if level['price'] < current_price:
                support.append(level)
            else:
                resistance.append(level)
        
        # Sort support descending (nearest first)
        support.sort(key=lambda x: x['price'], reverse=True)
        
        # Sort resistance ascending (nearest first)
        resistance.sort(key=lambda x: x['price'])
        
        return support, resistance
    
    def get_sr_levels(self, df: pd.DataFrame) -> Dict:
        """
        Get all support and resistance levels
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Dictionary with S/R info
        """
        current_price = df['close'].iloc[-1]
        
        # Find price clusters
        clusters = self.find_price_clusters(df)
        
        # Add round numbers
        round_nums = self.detect_round_numbers(current_price)
        
        for rn in round_nums:
            # Check if not already in clusters
            is_new = True
            for cluster in clusters:
                if abs(cluster['price'] - rn) / current_price < self.cluster_tolerance:
                    is_new = False
                    break
            
            if is_new:
                clusters.append({
                    'price': rn,
                    'touches': 1,  # Assumed
                    'strength': 5,  # Round numbers have inherent strength
                    'type': 'round_number'
                })
        
        # Classify as support/resistance
        support, resistance = self.classify_levels(clusters, current_price)
        
        return {
            'current_price': current_price,
            'support': support[:5],  # Top 5 support levels
            'resistance': resistance[:5],  # Top 5 resistance levels
            'all_levels': clusters
        }
    
    def get_nearest_sr(self, sr_info: Dict) -> Dict:
        """
        Get nearest support and resistance to current price
        
        Args:
            sr_info: S/R info from get_sr_levels()
            
        Returns:
            Dictionary with nearest S/R
        """
        nearest = {
            'support': None,
            'support_distance': None,
            'resistance': None,
            'resistance_distance': None
        }
        
        current_price = sr_info['current_price']
        
        # Nearest support
        if sr_info['support']:
            nearest['support'] = sr_info['support'][0]['price']
            nearest['support_distance'] = (current_price - nearest['support']) / current_price * 100
            nearest['support_strength'] = sr_info['support'][0]['strength']
        
        # Nearest resistance
        if sr_info['resistance']:
            nearest['resistance'] = sr_info['resistance'][0]['price']
            nearest['resistance_distance'] = (nearest['resistance'] - current_price) / current_price * 100
            nearest['resistance_strength'] = sr_info['resistance'][0]['strength']
        
        return nearest
    
    def add_sr_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add support/resistance features to DataFrame
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            DataFrame with S/R features
        """
        # Get S/R levels
        sr_info = self.get_sr_levels(df)
        nearest = self.get_nearest_sr(sr_info)
        
        # Add features (same for all rows - current market state)
        df['sr_support_distance'] = nearest.get('support_distance', 10.0)  # Default far
        df['sr_resistance_distance'] = nearest.get('resistance_distance', 10.0)
        
        df['sr_support_strength'] = nearest.get('support_strength', 0.0)
        df['sr_resistance_strength'] = nearest.get('resistance_strength', 0.0)
        
        # Flags for being near S/R
        df['sr_near_support'] = 1 if nearest.get('support_distance', 10) < 0.3 else 0
        df['sr_near_resistance'] = 1 if nearest.get('resistance_distance', 10) < 0.3 else 0
        
        # Between strong levels (squeeze)
        if (nearest.get('support_distance', 10) < 1.0 and 
            nearest.get('resistance_distance', 10) < 1.0):
            df['sr_in_squeeze'] = 1
        else:
            df['sr_in_squeeze'] = 0
        
        # Log
        if nearest['support']:
            self.logger.info(
                f"S/R: Support at {nearest['support']:.5f} "
                f"({nearest['support_distance']:.2f}% away, "
                f"strength: {nearest['support_strength']:.1f})"
            )
        
        if nearest['resistance']:
            self.logger.info(
                f"S/R: Resistance at {nearest['resistance']:.5f} "
                f"({nearest['resistance_distance']:.2f}% away, "
                f"strength: {nearest['resistance_strength']:.1f})"
            )
        
        return df


if __name__ == "__main__":
    """Test Support/Resistance detector"""
    import sys
    sys.path.append('.')
    from data_collector import DataCollector
    import os
    
    print("="*80)
    print("TESTING SUPPORT/RESISTANCE DETECTOR")
    print("="*80)
    
    # Load test data
    dc = DataCollector("data")
    data_files = [f for f in os.listdir('data') if f.startswith('EURUSD') and '5m' in f]
    
    if data_files:
        df = dc.load_data(os.path.join('data', data_files[0]))
        
        if not df.empty:
            print(f"\nLoaded {len(df)} bars of EURUSD data")
            
            # Initialize detector
            sr = SupportResistanceDetector()
            
            # Detect S/R levels
            print("\n[1/2] Detecting S/R levels...")
            sr_info = sr.get_sr_levels(df.tail(500))
            
            print(f"\n  Current Price: {sr_info['current_price']:.5f}")
            
            print("\n  TOP SUPPORT LEVELS:")
            for i, level in enumerate(sr_info['support'][:3], 1):
                distance = (sr_info['current_price'] - level['price']) / sr_info['current_price'] * 100
                print(f"    {i}. {level['price']:.5f} "
                      f"({distance:.2f}% below, "
                      f"{level['touches']} touches, "
                      f"strength: {level['strength']:.1f})")
            
            print("\n  TOP RESISTANCE LEVELS:")
            for i, level in enumerate(sr_info['resistance'][:3], 1):
                distance = (level['price'] - sr_info['current_price']) / sr_info['current_price'] * 100
                print(f"    {i}. {level['price']:.5f} "
                      f"({distance:.2f}% above, "
                      f"{level['touches']} touches, "
                      f"strength: {level['strength']:.1f})")
            
            # Add features
            print("\n[2/2] Adding S/R features...")
            df_sr = sr.add_sr_features(df.tail(100).copy())
            
            print(f"  [OK] Added S/R features")
            print(f"  Features: sr_support_distance, sr_resistance_distance, etc.")
        else:
            print("[ERROR] No data loaded")
    else:
        print("[ERROR] No EURUSD data found")
    
    print("\n" + "="*80)

