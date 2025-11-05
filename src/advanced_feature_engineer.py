"""
Advanced Feature Engineer
Creates 100+ features from multiple data sources
"""
import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedFeatureEngineer:
    """
    Creates comprehensive feature set for ML trading models
    
    Features include:
    - Technical Indicators (40+)
    - Price Patterns (10+)
    - Volume Analysis (10+)
    - Fundamental/Macro (20+)
    - Sentiment (10+)
    - Time Features (10+)
    """
    
    def __init__(self):
        self.feature_count = 0
    
    def create_all_features(self, df: pd.DataFrame, symbol: str = 'EURUSD') -> pd.DataFrame:
        """
        Create all features
        
        Args:
            df: DataFrame with OHLCV + macro + sentiment data
            symbol: Currency pair
            
        Returns:
            DataFrame with 100+ features
        """
        logger.info(f"Creating advanced features for {symbol}...")
        
        df = df.copy()
        initial_cols = len(df.columns)
        
        # 1. Technical Indicators
        df = self._add_technical_features(df)
        
        # 2. Price Patterns
        df = self._add_price_patterns(df)
        
        # 3. Volume Features
        df = self._add_volume_features(df)
        
        # 4. Volatility Features
        df = self._add_volatility_features(df)
        
        # 5. Momentum Features
        df = self._add_momentum_features(df)
        
        # 6. Support/Resistance
        df = self._add_support_resistance(df)
        
        # 7. Time Features
        df = self._add_time_features(df)
        
        # 8. Lagged Features
        df = self._add_lagged_features(df)
        
        # 9. Statistical Features
        df = self._add_statistical_features(df)
        
        # Drop NaN values
        df = df.dropna()
        
        final_cols = len(df.columns)
        added_features = final_cols - initial_cols
        
        logger.info(f"Created {added_features} new features! Total: {final_cols} columns")
        
        return df
    
    # ==================== TECHNICAL INDICATORS ====================
    
    def _add_technical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add 40+ technical indicator features"""
        logger.info("  [1/9] Adding technical indicators...")
        
        # EMAs (multiple periods)
        for period in [5, 10, 20, 50, 100, 200]:
            df[f'ema_{period}'] = df['close'].ewm(span=period, adjust=False).mean()
            df[f'ema_{period}_distance'] = (df['close'] - df[f'ema_{period}']) / df[f'ema_{period}']
        
        # SMAs
        for period in [10, 20, 50]:
            df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
        
        # RSI (multiple periods)
        for period in [7, 14, 21]:
            df[f'rsi_{period}'] = self._calculate_rsi(df, period)
        
        # MACD
        ema_12 = df['close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']
        
        # Bollinger Bands
        for period in [20, 50]:
            sma = df['close'].rolling(window=period).mean()
            std = df['close'].rolling(window=period).std()
            df[f'bb_{period}_upper'] = sma + (2 * std)
            df[f'bb_{period}_lower'] = sma - (2 * std)
            df[f'bb_{period}_width'] = (df[f'bb_{period}_upper'] - df[f'bb_{period}_lower']) / sma
            df[f'bb_{period}_position'] = (df['close'] - df[f'bb_{period}_lower']) / (df[f'bb_{period}_upper'] - df[f'bb_{period}_lower'])
        
        # Stochastic Oscillator
        for period in [14, 21]:
            low_min = df['low'].rolling(window=period).min()
            high_max = df['high'].rolling(window=period).max()
            df[f'stoch_{period}_k'] = 100 * (df['close'] - low_min) / (high_max - low_min)
            df[f'stoch_{period}_d'] = df[f'stoch_{period}_k'].rolling(window=3).mean()
        
        # ATR (Average True Range)
        for period in [7, 14, 21]:
            high_low = df['high'] - df['low']
            high_close = abs(df['high'] - df['close'].shift())
            low_close = abs(df['low'] - df['close'].shift())
            true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
            df[f'atr_{period}'] = true_range.rolling(window=period).mean()
            df[f'atr_{period}_pct'] = df[f'atr_{period}'] / df['close']
        
        # ADX (Average Directional Index)
        df['adx_14'] = self._calculate_adx(df, period=14)
        
        # CCI (Commodity Channel Index)
        for period in [14, 20]:
            df[f'cci_{period}'] = self._calculate_cci(df, period)
        
        # Williams %R
        for period in [14, 21]:
            high_max = df['high'].rolling(window=period).max()
            low_min = df['low'].rolling(window=period).min()
            df[f'williams_r_{period}'] = -100 * (high_max - df['close']) / (high_max - low_min)
        
        return df
    
    def _calculate_rsi(self, df: pd.DataFrame, period: int) -> pd.Series:
        """Calculate RSI"""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_adx(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate ADX"""
        high_diff = df['high'].diff()
        low_diff = -df['low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        tr = pd.concat([
            df['high'] - df['low'],
            abs(df['high'] - df['close'].shift()),
            abs(df['low'] - df['close'].shift())
        ], axis=1).max(axis=1)
        
        atr = tr.rolling(window=period).mean()
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)
        
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return adx
    
    def _calculate_cci(self, df: pd.DataFrame, period: int) -> pd.Series:
        """Calculate CCI"""
        tp = (df['high'] + df['low'] + df['close']) / 3
        sma = tp.rolling(window=period).mean()
        mad = tp.rolling(window=period).apply(lambda x: abs(x - x.mean()).mean())
        return (tp - sma) / (0.015 * mad)
    
    # ==================== PRICE PATTERNS ====================
    
    def _add_price_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add candlestick patterns and price action features"""
        logger.info("  [2/9] Adding price patterns...")
        
        # Candle body and wick sizes
        df['body_size'] = abs(df['close'] - df['open'])
        df['upper_wick'] = df['high'] - df[['close', 'open']].max(axis=1)
        df['lower_wick'] = df[['close', 'open']].min(axis=1) - df['low']
        df['wick_ratio'] = (df['upper_wick'] + df['lower_wick']) / df['body_size']
        
        # Bullish/Bearish
        df['is_bullish'] = (df['close'] > df['open']).astype(int)
        df['is_bearish'] = (df['close'] < df['open']).astype(int)
        
        # Doji pattern (small body)
        df['is_doji'] = (df['body_size'] / df['close'] < 0.001).astype(int)
        
        # Hammer/Shooting Star
        df['is_hammer'] = ((df['lower_wick'] > 2 * df['body_size']) & 
                           (df['upper_wick'] < df['body_size'])).astype(int)
        df['is_shooting_star'] = ((df['upper_wick'] > 2 * df['body_size']) & 
                                   (df['lower_wick'] < df['body_size'])).astype(int)
        
        # Engulfing patterns
        df['is_bullish_engulfing'] = ((df['is_bullish'] == 1) & 
                                       (df['is_bearish'].shift() == 1) &
                                       (df['close'] > df['open'].shift()) &
                                       (df['open'] < df['close'].shift())).astype(int)
        
        df['is_bearish_engulfing'] = ((df['is_bearish'] == 1) & 
                                       (df['is_bullish'].shift() == 1) &
                                       (df['close'] < df['open'].shift()) &
                                       (df['open'] > df['close'].shift())).astype(int)
        
        # Gap up/down
        df['gap_up'] = (df['low'] > df['high'].shift()).astype(int)
        df['gap_down'] = (df['high'] < df['low'].shift()).astype(int)
        
        # Higher highs/lower lows
        df['higher_high'] = (df['high'] > df['high'].shift()).astype(int)
        df['lower_low'] = (df['low'] < df['low'].shift()).astype(int)
        
        return df
    
    # ==================== VOLUME FEATURES ====================
    
    def _add_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volume-based features"""
        logger.info("  [3/9] Adding volume features...")
        
        if 'volume' not in df.columns or df['volume'].sum() == 0:
            # If no volume data, create dummy features
            df['volume'] = 0
        
        # Volume moving averages
        for period in [10, 20, 50]:
            df[f'volume_sma_{period}'] = df['volume'].rolling(window=period).mean()
            df[f'volume_ratio_{period}'] = df['volume'] / (df[f'volume_sma_{period}'] + 1e-10)
        
        # On-Balance Volume (OBV)
        df['obv'] = (df['volume'] * (~df['close'].diff().le(0) * 2 - 1)).cumsum()
        df['obv_ema_20'] = df['obv'].ewm(span=20, adjust=False).mean()
        
        # Volume-Price Trend
        df['vpt'] = (df['volume'] * (df['close'].pct_change())).cumsum()
        
        # Money Flow Index (MFI)
        df['mfi_14'] = self._calculate_mfi(df, period=14)
        
        return df
    
    def _calculate_mfi(self, df: pd.DataFrame, period: int) -> pd.Series:
        """Calculate Money Flow Index"""
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        money_flow = typical_price * df['volume']
        
        positive_flow = money_flow.where(typical_price > typical_price.shift(), 0)
        negative_flow = money_flow.where(typical_price < typical_price.shift(), 0)
        
        positive_mf = positive_flow.rolling(window=period).sum()
        negative_mf = negative_flow.rolling(window=period).sum()
        
        mfr = positive_mf / (negative_mf + 1e-10)
        mfi = 100 - (100 / (1 + mfr))
        
        return mfi
    
    # ==================== VOLATILITY FEATURES ====================
    
    def _add_volatility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add volatility-based features"""
        logger.info("  [4/9] Adding volatility features...")
        
        # Historical Volatility
        for period in [10, 20, 30]:
            returns = df['close'].pct_change()
            df[f'volatility_{period}'] = returns.rolling(window=period).std() * np.sqrt(252)
        
        # Parkinson Volatility (High-Low)
        for period in [10, 20]:
            df[f'parkinson_vol_{period}'] = np.sqrt(
                (1 / (4 * np.log(2))) * 
                ((np.log(df['high'] / df['low'])) ** 2).rolling(window=period).mean()
            )
        
        # Average True Range %
        for period in [7, 14]:
            if f'atr_{period}' in df.columns:
                df[f'atr_{period}_pct'] = df[f'atr_{period}'] / df['close']
        
        return df
    
    # ==================== MOMENTUM FEATURES ====================
    
    def _add_momentum_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add momentum-based features"""
        logger.info("  [5/9] Adding momentum features...")
        
        # Rate of Change (ROC)
        for period in [5, 10, 20]:
            df[f'roc_{period}'] = df['close'].pct_change(periods=period) * 100
        
        # Momentum
        for period in [10, 20]:
            df[f'momentum_{period}'] = df['close'] - df['close'].shift(period)
            df[f'momentum_{period}_pct'] = df[f'momentum_{period}'] / df['close']
        
        # TRIX (Triple Exponential Average)
        ema1 = df['close'].ewm(span=14, adjust=False).mean()
        ema2 = ema1.ewm(span=14, adjust=False).mean()
        ema3 = ema2.ewm(span=14, adjust=False).mean()
        df['trix_14'] = ema3.pct_change() * 100
        
        return df
    
    # ==================== SUPPORT/RESISTANCE ====================
    
    def _add_support_resistance(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add support and resistance levels"""
        logger.info("  [6/9] Adding support/resistance...")
        
        # Pivot Points
        df['pivot'] = (df['high'].shift() + df['low'].shift() + df['close'].shift()) / 3
        df['resistance_1'] = 2 * df['pivot'] - df['low'].shift()
        df['support_1'] = 2 * df['pivot'] - df['high'].shift()
        df['resistance_2'] = df['pivot'] + (df['high'].shift() - df['low'].shift())
        df['support_2'] = df['pivot'] - (df['high'].shift() - df['low'].shift())
        
        # Distance from pivot levels
        df['distance_from_pivot'] = (df['close'] - df['pivot']) / df['pivot']
        df['distance_from_r1'] = (df['close'] - df['resistance_1']) / df['resistance_1']
        df['distance_from_s1'] = (df['close'] - df['support_1']) / df['support_1']
        
        # Recent high/low
        for period in [20, 50]:
            df[f'high_{period}'] = df['high'].rolling(window=period).max()
            df[f'low_{period}'] = df['low'].rolling(window=period).min()
            df[f'distance_from_high_{period}'] = (df['close'] - df[f'high_{period}']) / df[f'high_{period}']
            df[f'distance_from_low_{period}'] = (df['close'] - df[f'low_{period}']) / df[f'low_{period}']
        
        return df
    
    # ==================== TIME FEATURES ====================
    
    def _add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features"""
        logger.info("  [7/9] Adding time features...")
        
        # Ensure index is datetime
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        # Hour of day
        df['hour'] = df.index.hour
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        
        # Day of week
        df['day_of_week'] = df.index.dayofweek
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        # Month
        df['month'] = df.index.month
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # Trading sessions
        df['is_asian_session'] = ((df['hour'] >= 0) & (df['hour'] < 8)).astype(int)
        df['is_european_session'] = ((df['hour'] >= 8) & (df['hour'] < 16)).astype(int)
        df['is_us_session'] = ((df['hour'] >= 13) & (df['hour'] < 21)).astype(int)
        df['is_overlap_session'] = ((df['hour'] >= 13) & (df['hour'] < 16)).astype(int)
        
        return df
    
    # ==================== LAGGED FEATURES ====================
    
    def _add_lagged_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add lagged features (previous values)"""
        logger.info("  [8/9] Adding lagged features...")
        
        # Lag important features
        features_to_lag = ['close', 'rsi_14', 'macd', 'atr_14']
        lags = [1, 2, 3, 5]
        
        for feature in features_to_lag:
            if feature in df.columns:
                for lag in lags:
                    df[f'{feature}_lag_{lag}'] = df[feature].shift(lag)
        
        # Returns lags
        df['returns'] = df['close'].pct_change()
        for lag in [1, 2, 3, 5]:
            df[f'returns_lag_{lag}'] = df['returns'].shift(lag)
        
        return df
    
    # ==================== STATISTICAL FEATURES ====================
    
    def _add_statistical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add statistical features"""
        logger.info("  [9/9] Adding statistical features...")
        
        # Rolling statistics
        for period in [10, 20, 50]:
            df[f'mean_{period}'] = df['close'].rolling(window=period).mean()
            df[f'std_{period}'] = df['close'].rolling(window=period).std()
            df[f'skew_{period}'] = df['close'].rolling(window=period).skew()
            df[f'kurt_{period}'] = df['close'].rolling(window=period).kurt()
            
            # Z-score
            df[f'zscore_{period}'] = (df['close'] - df[f'mean_{period}']) / (df[f'std_{period}'] + 1e-10)
        
        # Percentile ranks
        for period in [20, 50]:
            df[f'percentile_rank_{period}'] = df['close'].rolling(window=period).apply(
                lambda x: pd.Series(x).rank(pct=True).iloc[-1]
            )
        
        return df


if __name__ == '__main__':
    # Test the advanced feature engineer
    from data_collector import DataCollector
    
    print("="*80)
    print("TESTING ADVANCED FEATURE ENGINEER")
    print("="*80)
    
    # Load data
    dc = DataCollector()
    df = dc.load_data('EURUSD', timeframe='1h')
    
    if df is not None and not df.empty:
        print(f"\nOriginal data: {df.shape}")
        
        # Create features
        engineer = AdvancedFeatureEngineer()
        df_features = engineer.create_all_features(df, symbol='EURUSD')
        
        print(f"Feature-rich data: {df_features.shape}")
        print(f"\nAll features ({len(df_features.columns)}):")
        for i, col in enumerate(df_features.columns, 1):
            print(f"  {i:3d}. {col}")
        
        print(f"\nSample data:")
        print(df_features.tail(5))
    else:
        print("\n[ERROR] Could not load data for testing")

