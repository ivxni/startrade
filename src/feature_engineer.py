"""
Feature Engineering Module
Calculates technical indicators and creates features for ML model
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from utils import TradingLogger


class FeatureEngineer:
    """Create features from market data for machine learning"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize feature engineer
        
        Args:
            config: Configuration dictionary with indicator settings
        """
        self.config = config or {}
        self.logger = TradingLogger("feature_engineer").get_logger()
    
    def calculate_sma(self, df: pd.DataFrame, period: int, column: str = 'close') -> pd.Series:
        """
        Calculate Simple Moving Average
        
        Args:
            df: DataFrame with market data
            period: Period for SMA
            column: Column to calculate SMA on
            
        Returns:
            Series with SMA values
        """
        return df[column].rolling(window=period).mean()
    
    def calculate_ema(self, df: pd.DataFrame, period: int, column: str = 'close') -> pd.Series:
        """
        Calculate Exponential Moving Average
        
        Args:
            df: DataFrame with market data
            period: Period for EMA
            column: Column to calculate EMA on
            
        Returns:
            Series with EMA values
        """
        return df[column].ewm(span=period, adjust=False).mean()
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = 14, column: str = 'close') -> pd.Series:
        """
        Calculate Relative Strength Index
        
        Args:
            df: DataFrame with market data
            period: Period for RSI (default: 14)
            column: Column to calculate RSI on
            
        Returns:
            Series with RSI values (0-100)
        """
        delta = df[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_macd(
        self,
        df: pd.DataFrame,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
        column: str = 'close'
    ) -> Dict[str, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        Args:
            df: DataFrame with market data
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period
            column: Column to calculate MACD on
            
        Returns:
            Dictionary with MACD, signal, and histogram
        """
        ema_fast = self.calculate_ema(df, fast, column)
        ema_slow = self.calculate_ema(df, slow, column)
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    def calculate_bollinger_bands(
        self,
        df: pd.DataFrame,
        period: int = 20,
        std_dev: float = 2.0,
        column: str = 'close'
    ) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands
        
        Args:
            df: DataFrame with market data
            period: Period for moving average
            std_dev: Number of standard deviations
            column: Column to calculate on
            
        Returns:
            Dictionary with upper, middle, and lower bands
        """
        sma = self.calculate_sma(df, period, column)
        std = df[column].rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return {
            'bb_upper': upper_band,
            'bb_middle': sma,
            'bb_lower': lower_band
        }
    
    def calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate Average True Range
        
        Args:
            df: DataFrame with market data
            period: Period for ATR
            
        Returns:
            Series with ATR values
        """
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        
        return atr
    
    def calculate_stochastic(
        self,
        df: pd.DataFrame,
        k_period: int = 14,
        d_period: int = 3
    ) -> Dict[str, pd.Series]:
        """
        Calculate Stochastic Oscillator
        
        Args:
            df: DataFrame with market data
            k_period: Period for %K
            d_period: Period for %D
            
        Returns:
            Dictionary with %K and %D
        """
        low_min = df['low'].rolling(window=k_period).min()
        high_max = df['high'].rolling(window=k_period).max()
        
        k = 100 * (df['close'] - low_min) / (high_max - low_min)
        d = k.rolling(window=d_period).mean()
        
        return {
            'stoch_k': k,
            'stoch_d': d
        }
    
    def calculate_momentum(self, df: pd.DataFrame, period: int = 10, column: str = 'close') -> pd.Series:
        """
        Calculate momentum
        
        Args:
            df: DataFrame with market data
            period: Period for momentum
            column: Column to calculate on
            
        Returns:
            Series with momentum values
        """
        return df[column].diff(period)
    
    def calculate_rate_of_change(self, df: pd.DataFrame, period: int = 10, column: str = 'close') -> pd.Series:
        """
        Calculate Rate of Change (ROC)
        
        Args:
            df: DataFrame with market data
            period: Period for ROC
            column: Column to calculate on
            
        Returns:
            Series with ROC values
        """
        return ((df[column] - df[column].shift(period)) / df[column].shift(period)) * 100
    
    def add_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add all technical indicators as features
        
        Args:
            df: DataFrame with market data
            
        Returns:
            DataFrame with all features added
        """
        self.logger.info("Calculating technical indicators...")
        
        # Make a copy to avoid modifying original
        df_features = df.copy()
        
        # Moving Averages
        ema_periods = self.config.get('indicators', {}).get('ema_periods', [9, 21, 50, 200])
        for period in ema_periods:
            df_features[f'ema_{period}'] = self.calculate_ema(df, period)
        
        # RSI
        if self.config.get('indicators', {}).get('use_rsi', True):
            rsi_period = self.config.get('indicators', {}).get('rsi_period', 14)
            df_features['rsi'] = self.calculate_rsi(df, rsi_period)
        
        # MACD
        if self.config.get('indicators', {}).get('use_macd', True):
            macd_data = self.calculate_macd(df)
            df_features['macd'] = macd_data['macd']
            df_features['macd_signal'] = macd_data['signal']
            df_features['macd_histogram'] = macd_data['histogram']
        
        # Bollinger Bands
        if self.config.get('indicators', {}).get('use_bollinger', True):
            bb_period = self.config.get('indicators', {}).get('bollinger_period', 20)
            bb_std = self.config.get('indicators', {}).get('bollinger_std', 2)
            bb_data = self.calculate_bollinger_bands(df, bb_period, bb_std)
            df_features['bb_upper'] = bb_data['bb_upper']
            df_features['bb_middle'] = bb_data['bb_middle']
            df_features['bb_lower'] = bb_data['bb_lower']
            # Bollinger Band Width
            df_features['bb_width'] = (bb_data['bb_upper'] - bb_data['bb_lower']) / bb_data['bb_middle']
        
        # ATR
        if self.config.get('indicators', {}).get('use_atr', True):
            atr_period = self.config.get('indicators', {}).get('atr_period', 14)
            df_features['atr'] = self.calculate_atr(df, atr_period)
        
        # Stochastic
        if self.config.get('indicators', {}).get('use_stochastic', True):
            stoch_data = self.calculate_stochastic(df)
            df_features['stoch_k'] = stoch_data['stoch_k']
            df_features['stoch_d'] = stoch_data['stoch_d']
        
        # Additional features
        df_features['momentum'] = self.calculate_momentum(df)
        df_features['roc'] = self.calculate_rate_of_change(df)
        
        # Price-based features
        df_features['high_low_ratio'] = df['high'] / df['low']
        df_features['close_open_ratio'] = df['close'] / df['open']
        
        # Volume features (if available)
        if 'volume' in df.columns:
            df_features['volume_sma_20'] = df['volume'].rolling(window=20).mean()
            df_features['volume_ratio'] = df['volume'] / df_features['volume_sma_20']
        
        # Lagged features (previous bars)
        for lag in [1, 2, 3, 5]:
            df_features[f'close_lag_{lag}'] = df['close'].shift(lag)
            df_features[f'returns_lag_{lag}'] = df['close'].pct_change(lag)
        
        # Drop NaN values created by indicators
        initial_rows = len(df_features)
        df_features = df_features.dropna()
        dropped_rows = initial_rows - len(df_features)
        
        self.logger.info(f"Added {len(df_features.columns) - len(df.columns)} features")
        self.logger.info(f"Dropped {dropped_rows} rows with NaN values")
        
        return df_features
    
    def create_target(
        self,
        df: pd.DataFrame,
        forward_periods: int = 1,
        threshold: float = 0.0001
    ) -> pd.Series:
        """
        Create target variable for supervised learning
        
        Args:
            df: DataFrame with market data
            forward_periods: Number of periods to look forward
            threshold: Minimum price change to consider (default: 0.01%)
            
        Returns:
            Series with target: 1 (buy), -1 (sell), 0 (hold)
        """
        future_price = df['close'].shift(-forward_periods)
        price_change = (future_price - df['close']) / df['close']
        
        # Create target: 1 for upward move, -1 for downward, 0 for sideways
        target = pd.Series(0, index=df.index)
        target[price_change > threshold] = 1  # Buy signal
        target[price_change < -threshold] = -1  # Sell signal
        
        return target


if __name__ == "__main__":
    # Test feature engineer
    from data_collector import DataCollector
    from datetime import datetime, timedelta
    
    # Load sample data
    collector = DataCollector()
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
    df = collector.download_forex_data("EURUSD", start_date=start_date, interval="1h")
    
    if not df.empty:
        # Create feature engineer
        config = {
            'indicators': {
                'use_rsi': True,
                'rsi_period': 14,
                'use_macd': True,
                'use_bollinger': True,
                'use_ema': True,
                'ema_periods': [9, 21, 50],
                'use_stochastic': True,
                'use_atr': True,
                'atr_period': 14
            }
        }
        
        engineer = FeatureEngineer(config)
        df_features = engineer.add_all_features(df)
        
        print(f"\nOriginal shape: {df.shape}")
        print(f"With features shape: {df_features.shape}")
        print(f"\nFeature columns:")
        print(df_features.columns.tolist())
        print(f"\nSample data:")
        print(df_features.tail())

