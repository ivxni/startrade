"""
LIQUIDITY ZONES & ORDER BLOCKS
Identifies areas where institutional "smart money" has placed large orders.

Concepts:
1. Order Blocks - Areas where price reversed sharply (institutional buying/selling)
2. Liquidity Zones - High volume areas (where big players are active)
3. Fair Value Gaps - Price gaps that tend to get filled
4. Imbalances - Areas of low liquidity that price revisits

These are advanced concepts used by institutional traders!
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional
from utils import TradingLogger


class LiquidityZoneDetector:
    """
    Detects liquidity zones and order blocks for institutional trading analysis
    """
    
    def __init__(
        self,
        volume_threshold_percentile: float = 80,
        orderblock_min_move: float = 0.003  # 0.3% minimum move
    ):
        """
        Initialize Liquidity Zone Detector
        
        Args:
            volume_threshold_percentile: Percentile for high volume detection
            orderblock_min_move: Minimum price move to identify order block
        """
        self.logger = TradingLogger("liquidity").get_logger()
        self.volume_threshold_percentile = volume_threshold_percentile
        self.orderblock_min_move = orderblock_min_move
    
    def detect_high_volume_zones(self, df: pd.DataFrame, lookback: int = 200) -> List[Dict]:
        """
        Detect zones with unusually high volume
        
        Args:
            df: DataFrame with OHLC + volume data
            lookback: Bars to analyze
            
        Returns:
            List of high volume zone dictionaries
        """
        recent_df = df.tail(lookback).copy()
        
        # If volume is all zeros (common for Forex), skip
        if recent_df['volume'].sum() == 0:
            return []
        
        # Calculate volume threshold
        volume_threshold = recent_df['volume'].quantile(
            self.volume_threshold_percentile / 100
        )
        
        # Find high volume bars
        high_volume_bars = recent_df[recent_df['volume'] >= volume_threshold]
        
        zones = []
        
        for idx, row in high_volume_bars.iterrows():
            zones.append({
                'price': (row['high'] + row['low']) / 2,
                'high': row['high'],
                'low': row['low'],
                'volume': row['volume'],
                'time': idx,
                'type': 'high_volume'
            })
        
        return zones
    
    def detect_order_blocks(self, df: pd.DataFrame, lookback: int = 100) -> List[Dict]:
        """
        Detect order blocks (sharp reversals indicating institutional activity)
        
        Order Block = Last down candle before strong up move (bullish OB)
                      Last up candle before strong down move (bearish OB)
        
        Args:
            df: DataFrame with OHLC data
            lookback: Bars to analyze
            
        Returns:
            List of order block dictionaries
        """
        recent_df = df.tail(lookback).copy()
        
        # Calculate price changes
        recent_df['price_change'] = recent_df['close'].pct_change()
        
        # Calculate forward moves (next N bars)
        forward_window = 5
        recent_df['forward_move'] = (
            recent_df['close'].shift(-forward_window) - recent_df['close']
        ) / recent_df['close']
        
        order_blocks = []
        
        for i in range(len(recent_df) - forward_window):
            row = recent_df.iloc[i]
            forward_move = row['forward_move']
            
            # Bullish Order Block: Down candle followed by strong up move
            if (row['price_change'] < 0 and 
                forward_move > self.orderblock_min_move):
                
                order_blocks.append({
                    'type': 'bullish_ob',
                    'price': (row['high'] + row['low']) / 2,
                    'high': row['high'],
                    'low': row['low'],
                    'time': row.name,
                    'strength': abs(forward_move) * 100
                })
            
            # Bearish Order Block: Up candle followed by strong down move
            elif (row['price_change'] > 0 and 
                  forward_move < -self.orderblock_min_move):
                
                order_blocks.append({
                    'type': 'bearish_ob',
                    'price': (row['high'] + row['low']) / 2,
                    'high': row['high'],
                    'low': row['low'],
                    'time': row.name,
                    'strength': abs(forward_move) * 100
                })
        
        # Sort by strength
        order_blocks.sort(key=lambda x: x['strength'], reverse=True)
        
        return order_blocks[:10]  # Top 10 strongest
    
    def detect_fair_value_gaps(self, df: pd.DataFrame, lookback: int = 100) -> List[Dict]:
        """
        Detect Fair Value Gaps (FVG) - price gaps that tend to get filled
        
        FVG = Gap between candles that hasn't been filled
        
        Args:
            df: DataFrame with OHLC data
            lookback: Bars to analyze
            
        Returns:
            List of FVG dictionaries
        """
        recent_df = df.tail(lookback).copy()
        
        fvgs = []
        
        for i in range(1, len(recent_df) - 1):
            prev_candle = recent_df.iloc[i - 1]
            current_candle = recent_df.iloc[i]
            next_candle = recent_df.iloc[i + 1]
            
            # Bullish FVG: Gap up
            if prev_candle['high'] < next_candle['low']:
                gap_low = prev_candle['high']
                gap_high = next_candle['low']
                
                # Check if gap hasn't been filled yet
                filled = False
                for j in range(i + 1, len(recent_df)):
                    future_low = recent_df.iloc[j]['low']
                    if future_low <= gap_high:
                        filled = True
                        break
                
                if not filled:
                    fvgs.append({
                        'type': 'bullish_fvg',
                        'low': gap_low,
                        'high': gap_high,
                        'mid': (gap_low + gap_high) / 2,
                        'time': current_candle.name,
                        'filled': False
                    })
            
            # Bearish FVG: Gap down
            elif prev_candle['low'] > next_candle['high']:
                gap_high = prev_candle['low']
                gap_low = next_candle['high']
                
                # Check if gap hasn't been filled yet
                filled = False
                for j in range(i + 1, len(recent_df)):
                    future_high = recent_df.iloc[j]['high']
                    if future_high >= gap_low:
                        filled = True
                        break
                
                if not filled:
                    fvgs.append({
                        'type': 'bearish_fvg',
                        'low': gap_low,
                        'high': gap_high,
                        'mid': (gap_low + gap_high) / 2,
                        'time': current_candle.name,
                        'filled': False
                    })
        
        return fvgs
    
    def get_nearest_liquidity(self, df: pd.DataFrame) -> Dict:
        """
        Get nearest liquidity zones to current price
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Dictionary with nearest liquidity info
        """
        current_price = df['close'].iloc[-1]
        
        # Detect all liquidity types
        order_blocks = self.detect_order_blocks(df)
        fvgs = self.detect_fair_value_gaps(df)
        
        # Find nearest bullish support (order blocks or FVGs below price)
        bullish_support = []
        
        for ob in order_blocks:
            if ob['type'] == 'bullish_ob' and ob['price'] < current_price:
                distance = (current_price - ob['price']) / current_price * 100
                bullish_support.append({
                    'price': ob['price'],
                    'distance': distance,
                    'strength': ob['strength'],
                    'type': 'order_block'
                })
        
        for fvg in fvgs:
            if fvg['type'] == 'bullish_fvg' and fvg['mid'] < current_price:
                distance = (current_price - fvg['mid']) / current_price * 100
                bullish_support.append({
                    'price': fvg['mid'],
                    'distance': distance,
                    'strength': 5.0,  # FVGs have inherent strength
                    'type': 'fvg'
                })
        
        # Sort by distance
        bullish_support.sort(key=lambda x: x['distance'])
        
        # Find nearest bearish resistance (order blocks or FVGs above price)
        bearish_resistance = []
        
        for ob in order_blocks:
            if ob['type'] == 'bearish_ob' and ob['price'] > current_price:
                distance = (ob['price'] - current_price) / current_price * 100
                bearish_resistance.append({
                    'price': ob['price'],
                    'distance': distance,
                    'strength': ob['strength'],
                    'type': 'order_block'
                })
        
        for fvg in fvgs:
            if fvg['type'] == 'bearish_fvg' and fvg['mid'] > current_price:
                distance = (fvg['mid'] - current_price) / current_price * 100
                bearish_resistance.append({
                    'price': fvg['mid'],
                    'distance': distance,
                    'strength': 5.0,
                    'type': 'fvg'
                })
        
        # Sort by distance
        bearish_resistance.sort(key=lambda x: x['distance'])
        
        return {
            'bullish_support': bullish_support[:3] if bullish_support else [],
            'bearish_resistance': bearish_resistance[:3] if bearish_resistance else []
        }
    
    def add_liquidity_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add liquidity zone features to DataFrame
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            DataFrame with liquidity features
        """
        # Get nearest liquidity
        liquidity_info = self.get_nearest_liquidity(df)
        
        # Nearest bullish support
        if liquidity_info['bullish_support']:
            nearest_support = liquidity_info['bullish_support'][0]
            df['liq_support_distance'] = nearest_support['distance']
            df['liq_support_strength'] = nearest_support['strength']
            df['liq_support_is_ob'] = 1 if nearest_support['type'] == 'order_block' else 0
            df['liq_support_is_fvg'] = 1 if nearest_support['type'] == 'fvg' else 0
        else:
            df['liq_support_distance'] = 10.0  # Far away
            df['liq_support_strength'] = 0.0
            df['liq_support_is_ob'] = 0
            df['liq_support_is_fvg'] = 0
        
        # Nearest bearish resistance
        if liquidity_info['bearish_resistance']:
            nearest_resistance = liquidity_info['bearish_resistance'][0]
            df['liq_resistance_distance'] = nearest_resistance['distance']
            df['liq_resistance_strength'] = nearest_resistance['strength']
            df['liq_resistance_is_ob'] = 1 if nearest_resistance['type'] == 'order_block' else 0
            df['liq_resistance_is_fvg'] = 1 if nearest_resistance['type'] == 'fvg' else 0
        else:
            df['liq_resistance_distance'] = 10.0
            df['liq_resistance_strength'] = 0.0
            df['liq_resistance_is_ob'] = 0
            df['liq_resistance_is_fvg'] = 0
        
        # Near liquidity zone flag
        df['liq_near_support'] = 1 if df['liq_support_distance'].iloc[0] < 0.5 else 0
        df['liq_near_resistance'] = 1 if df['liq_resistance_distance'].iloc[0] < 0.5 else 0
        
        # Log
        if liquidity_info['bullish_support']:
            support = liquidity_info['bullish_support'][0]
            self.logger.info(
                f"Liquidity: Nearest support ({support['type']}) "
                f"{support['distance']:.2f}% away, strength {support['strength']:.1f}"
            )
        
        if liquidity_info['bearish_resistance']:
            resistance = liquidity_info['bearish_resistance'][0]
            self.logger.info(
                f"Liquidity: Nearest resistance ({resistance['type']}) "
                f"{resistance['distance']:.2f}% away, strength {resistance['strength']:.1f}"
            )
        
        return df


if __name__ == "__main__":
    """Test liquidity zone detector"""
    import sys
    sys.path.append('.')
    from data_collector import DataCollector
    import os
    
    print("="*80)
    print("TESTING LIQUIDITY ZONE DETECTOR")
    print("="*80)
    
    dc = DataCollector("data")
    data_files = [f for f in os.listdir('data') if f.startswith('EURUSD') and '5m' in f]
    
    if data_files:
        df = dc.load_data(os.path.join('data', data_files[0]))
        
        if not df.empty:
            print(f"\nLoaded {len(df)} bars")
            
            liq = LiquidityZoneDetector()
            
            print("\n[1/2] Detecting liquidity zones...")
            liquidity_info = liq.get_nearest_liquidity(df.tail(200))
            
            print(f"\nNEAREST BULLISH SUPPORT:")
            for i, zone in enumerate(liquidity_info['bullish_support'][:2], 1):
                print(f"  {i}. {zone['type']}: {zone['distance']:.2f}% away, "
                      f"strength {zone['strength']:.1f}")
            
            print(f"\nNEAREST BEARISH RESISTANCE:")
            for i, zone in enumerate(liquidity_info['bearish_resistance'][:2], 1):
                print(f"  {i}. {zone['type']}: {zone['distance']:.2f}% away, "
                      f"strength {zone['strength']:.1f}")
            
            print("\n[2/2] Adding liquidity features...")
            df_liq = liq.add_liquidity_features(df.tail(100).copy())
            print("  [OK] Liquidity features added")
    
    print("\n" + "="*80)

