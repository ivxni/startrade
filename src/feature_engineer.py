"""
Feature Engineering Module
Calculates technical indicators and creates features for ML model
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime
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
    
    def calculate_adx(self, df: pd.DataFrame, period: int = 14) -> Dict[str, pd.Series]:
        """
        Calculate Average Directional Index (ADX) - Trend Strength Indicator
        
        Args:
            df: DataFrame with market data
            period: Period for ADX calculation
            
        Returns:
            Dictionary with ADX, +DI, -DI values
        """
        # Calculate True Range
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        
        # Calculate Directional Movement
        plus_dm = df['high'] - df['high'].shift()
        minus_dm = df['low'].shift() - df['low']
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        plus_dm[(plus_dm < minus_dm)] = 0
        minus_dm[(minus_dm < plus_dm)] = 0
        
        # Smooth with EMA
        atr = true_range.ewm(span=period, adjust=False).mean()
        plus_di = 100 * (plus_dm.ewm(span=period, adjust=False).mean() / atr)
        minus_di = 100 * (minus_dm.ewm(span=period, adjust=False).mean() / atr)
        
        # Calculate ADX
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-10)
        adx = dx.ewm(span=period, adjust=False).mean()
        
        return {
            'adx': adx,
            'plus_di': plus_di,
            'minus_di': minus_di
        }
    
    def add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add time-based features (hour, day of week, trading session)
        
        Args:
            df: DataFrame with DateTimeIndex
            
        Returns:
            DataFrame with time features added
        """
        df = df.copy()
        
        # Ensure index is DateTimeIndex
        if not isinstance(df.index, pd.DatetimeIndex):
            try:
                df.index = pd.to_datetime(df.index)
            except Exception as e:
                self.logger.warning(f"Could not convert index to datetime: {e}")
                return df
        
        # Hour of day (0-23)
        df['hour'] = df.index.hour
        
        # Day of week (0=Monday, 6=Sunday)
        df['day_of_week'] = df.index.dayofweek
        
        # Is it a weekday? (Mon-Fri = 1, Weekend = 0)
        df['is_weekday'] = (df['day_of_week'] < 5).astype(int)
        
        # Trading Sessions (UTC time assumed)
        # Tokyo: 00:00-09:00, London: 08:00-17:00, New York: 13:00-22:00
        df['session_tokyo'] = ((df['hour'] >= 0) & (df['hour'] < 9)).astype(int)
        df['session_london'] = ((df['hour'] >= 8) & (df['hour'] < 17)).astype(int)
        df['session_newyork'] = ((df['hour'] >= 13) & (df['hour'] < 22)).astype(int)
        
        # Overlap sessions (high volatility)
        df['session_london_newyork'] = ((df['hour'] >= 13) & (df['hour'] < 17)).astype(int)
        df['session_tokyo_london'] = ((df['hour'] >= 8) & (df['hour'] < 9)).astype(int)
        
        # Cyclical encoding for hour (preserves circular nature)
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        
        # Cyclical encoding for day of week
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        return df
    
    def add_market_regime_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add market regime detection features (trending vs ranging, volatility states)
        
        Args:
            df: DataFrame with market data
            
        Returns:
            DataFrame with regime features
        """
        df = df.copy()
        
        # Volatility Regime (based on ATR)
        if 'atr' in df.columns:
            atr_sma_20 = df['atr'].rolling(window=20).mean()
            df['volatility_regime'] = (df['atr'] / atr_sma_20).fillna(1.0)
            df['high_volatility'] = (df['volatility_regime'] > 1.5).astype(int)
            df['low_volatility'] = (df['volatility_regime'] < 0.7).astype(int)
        
        # Trend Detection (using EMAs)
        if 'ema_21' in df.columns and 'ema_50' in df.columns:
            # Golden Cross / Death Cross
            df['ema_21_above_50'] = (df['ema_21'] > df['ema_50']).astype(int)
            df['ema_trend_strength'] = (df['ema_21'] - df['ema_50']) / df['ema_50']
        
        # Range Detection (Bollinger Band Width)
        if 'bb_width' in df.columns:
            bb_width_ma = df['bb_width'].rolling(window=20).mean()
            df['ranging_market'] = (df['bb_width'] < bb_width_ma).astype(int)
        
        # Volatility Clustering (GARCH-like feature)
        returns = df['close'].pct_change()
        df['volatility_clustering'] = returns.rolling(window=20).std()
        
        return df
    
    def add_pattern_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add candlestick pattern recognition features
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            DataFrame with pattern features
        """
        df = df.copy()
        
        # Body size (normalized)
        body = (df['close'] - df['open']).abs()
        candle_range = df['high'] - df['low']
        df['body_size'] = body / (candle_range + 1e-10)
        
        # Candle type
        df['is_bullish'] = (df['close'] > df['open']).astype(int)
        df['is_bearish'] = (df['close'] < df['open']).astype(int)
        
        # Doji pattern (small body)
        df['is_doji'] = (df['body_size'] < 0.1).astype(int)
        
        # Long shadows
        upper_shadow = df['high'] - df[['open', 'close']].max(axis=1)
        lower_shadow = df[['open', 'close']].min(axis=1) - df['low']
        df['upper_shadow_ratio'] = upper_shadow / (candle_range + 1e-10)
        df['lower_shadow_ratio'] = lower_shadow / (candle_range + 1e-10)
        
        # Hammer / Shooting Star patterns
        df['is_hammer'] = ((df['lower_shadow_ratio'] > 0.6) & (df['upper_shadow_ratio'] < 0.1)).astype(int)
        df['is_shooting_star'] = ((df['upper_shadow_ratio'] > 0.6) & (df['lower_shadow_ratio'] < 0.1)).astype(int)
        
        # Engulfing patterns
        prev_body = body.shift(1)
        df['is_engulfing'] = ((body > prev_body * 1.5) & (df['is_bullish'] != df['is_bullish'].shift(1))).astype(int)
        
        return df
    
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
        ema_periods = self.config.get('indicators', {}).get('ema_periods', [9, 21, 50])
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
        
        # ADX (Trend Strength)
        if self.config.get('indicators', {}).get('use_adx', True):
            adx_data = self.calculate_adx(df)
            df_features['adx'] = adx_data['adx']
            df_features['plus_di'] = adx_data['plus_di']
            df_features['minus_di'] = adx_data['minus_di']
        
        # Price-based features
        df_features['high_low_ratio'] = df['high'] / df['low']
        df_features['close_open_ratio'] = df['close'] / df['open']
        
        # Volume features (if available and not zero)
        if 'volume' in df.columns and df['volume'].sum() > 0:
            df_features['volume_sma_20'] = df['volume'].rolling(window=20).mean()
            # Avoid division by zero
            volume_sma = df_features['volume_sma_20'].replace(0, np.nan)
            df_features['volume_ratio'] = df['volume'] / volume_sma
        
        # Lagged features (previous bars)
        for lag in [1, 2, 3, 5]:
            df_features[f'close_lag_{lag}'] = df['close'].shift(lag)
            df_features[f'returns_lag_{lag}'] = df['close'].pct_change(lag)
        
        # Price Position Relative to EMAs (Trading Signals)
        for ema_period in [9, 21, 50]:
            if f'ema_{ema_period}' in df_features.columns:
                df_features[f'price_above_ema_{ema_period}'] = (df['close'] > df_features[f'ema_{ema_period}']).astype(int)
                df_features[f'price_distance_ema_{ema_period}'] = (df['close'] - df_features[f'ema_{ema_period}']) / df_features[f'ema_{ema_period}']
        
        # Volatility Features
        df_features['price_range'] = (df['high'] - df['low']) / df['close']
        df_features['body_to_range'] = (df['close'] - df['open']).abs() / (df['high'] - df['low'] + 1e-10)
        
        # Trend Strength
        df_features['close_vs_5ago'] = (df['close'] - df['close'].shift(5)) / df['close'].shift(5)
        df_features['close_vs_10ago'] = (df['close'] - df['close'].shift(10)) / df['close'].shift(10)
        
        # RSI Zones (mehr Kontext)
        if 'rsi' in df_features.columns:
            df_features['rsi_oversold'] = (df_features['rsi'] < 30).astype(int)
            df_features['rsi_overbought'] = (df_features['rsi'] > 70).astype(int)
            df_features['rsi_neutral'] = ((df_features['rsi'] >= 40) & (df_features['rsi'] <= 60)).astype(int)
        
        # Time-based features
        self.logger.info("Adding time-based features...")
        df_features = self.add_time_features(df_features)
        
        # Candlestick patterns
        self.logger.info("Adding candlestick pattern features...")
        df_features = self.add_pattern_features(df_features)
        
        # Market regime detection
        self.logger.info("Adding market regime features...")
        df_features = self.add_market_regime_features(df_features)
        
        # Handle NaN values more intelligently
        initial_rows = len(df_features)
        
        # Use forward fill, then backward fill, then fill remaining NaNs with 0
        # This is much better than dropping all rows with any NaN
        df_features = df_features.ffill().bfill().fillna(0)
        
        # Only drop rows where critical OHLCV columns are still NaN/missing
        critical_cols = ['open', 'high', 'low', 'close']
        df_features = df_features.dropna(subset=critical_cols)
        
        dropped_rows = initial_rows - len(df_features)
        
        self.logger.info(f"Added {len(df_features.columns) - len(df.columns)} features")
        if dropped_rows > 0:
            self.logger.info(f"Dropped {dropped_rows} rows with missing OHLCV data")
        else:
            self.logger.info(f"All rows retained after feature engineering!")
        
        return df_features
    
    def create_target(
        self,
        df: pd.DataFrame,
        forward_periods: int = 1,
        threshold: float = 0.0005,
        adaptive_threshold: bool = True
    ) -> pd.Series:
        """
        Create target variable for supervised learning
        
        Args:
            df: DataFrame with market data
            forward_periods: Number of periods to look forward
            threshold: Minimum price change to consider (default: 0.05% for 1h Forex)
            adaptive_threshold: If True, use ATR-based threshold
            
        Returns:
            Series with target: 1 (buy), -1 (sell), 0 (hold)
        """
        future_price = df['close'].shift(-forward_periods)
        price_change = (future_price - df['close']) / df['close']
        
        # Use adaptive threshold based on ATR (Average True Range) if available
        if adaptive_threshold and 'atr' in df.columns:
            # Threshold = 0.5 * ATR / close price (dynamic based on volatility)
            adaptive_thresh = (0.5 * df['atr'] / df['close'])
            threshold_to_use = adaptive_thresh
            self.logger.info(f"Using adaptive threshold based on ATR (mean: {adaptive_thresh.mean():.5f})")
        else:
            threshold_to_use = threshold
            self.logger.info(f"Using fixed threshold: {threshold:.5f}")
        
        # Create target: 1 for upward move, -1 for downward, 0 for sideways
        target = pd.Series(0, index=df.index)
        target[price_change > threshold_to_use] = 1  # Buy signal
        target[price_change < -threshold_to_use] = -1  # Sell signal
        
        # Log distribution
        value_counts = target.value_counts()
        self.logger.info(f"Target distribution: BUY={value_counts.get(1, 0)}, SELL={value_counts.get(-1, 0)}, HOLD={value_counts.get(0, 0)}")
        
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

