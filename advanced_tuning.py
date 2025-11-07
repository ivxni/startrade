"""
Advanced Model Tuning Strategies
- Ensemble weighting optimization
- Time-based feature engineering
- Market regime detection
"""

import numpy as np
import pandas as pd
import logging
from typing import Dict, List
from sklearn.metrics import mean_absolute_error
from scipy.optimize import minimize

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedTuner:
    """
    Advanced tuning strategies for trading models
    """
    
    def __init__(self):
        pass
    
    def optimize_ensemble_weights(
        self, 
        predictions: Dict[str, np.ndarray], 
        y_true: np.ndarray
    ) -> Dict[str, float]:
        """
        Find optimal ensemble weights using optimization
        
        Args:
            predictions: Dict of {model_name: predictions_array}
            y_true: True values
            
        Returns:
            Optimal weights for each model
        """
        logger.info("\n" + "="*80)
        logger.info("ENSEMBLE WEIGHT OPTIMIZATION")
        logger.info("="*80)
        
        model_names = list(predictions.keys())
        n_models = len(model_names)
        
        # Stack predictions
        pred_matrix = np.column_stack([predictions[name] for name in model_names])
        
        def objective(weights):
            """Minimize MAE"""
            ensemble_pred = pred_matrix @ weights
            return mean_absolute_error(y_true, ensemble_pred)
        
        # Constraints: weights sum to 1, all positive
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = [(0, 1) for _ in range(n_models)]
        
        # Initial guess: equal weights
        x0 = np.ones(n_models) / n_models
        
        # Optimize
        result = minimize(
            objective, 
            x0, 
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = {
            name: weight 
            for name, weight in zip(model_names, result.x)
        }
        
        logger.info("\nOptimal Ensemble Weights:")
        for name, weight in optimal_weights.items():
            logger.info(f"  {name:15s}: {weight*100:5.2f}%")
        
        logger.info(f"\nOptimized MAE: {result.fun:.2f}")
        
        return optimal_weights
    
    def create_advanced_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create advanced time-based features
        
        Args:
            df: DataFrame with datetime index
            
        Returns:
            DataFrame with new features
        """
        logger.info("\nCreating advanced time features...")
        
        # Session-based features
        df['hour'] = df.index.hour
        df['day_of_week'] = df.index.dayofweek
        
        # Trading sessions (UTC times)
        df['is_asian_session'] = ((df['hour'] >= 0) & (df['hour'] < 8)).astype(int)
        df['is_london_session'] = ((df['hour'] >= 8) & (df['hour'] < 16)).astype(int)
        df['is_ny_session'] = ((df['hour'] >= 13) & (df['hour'] < 22)).astype(int)
        df['is_overlap'] = ((df['hour'] >= 13) & (df['hour'] < 16)).astype(int)  # London+NY
        
        # Weekend effect (if trading crypto)
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Day of month effects
        df['day_of_month'] = df.index.day
        df['is_month_start'] = (df['day_of_month'] <= 5).astype(int)
        df['is_month_end'] = (df['day_of_month'] >= 25).astype(int)
        
        # Week of month
        df['week_of_month'] = (df['day_of_month'] - 1) // 7 + 1
        
        # Cyclical encoding for hour and day
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        logger.info(f"  Added {14} advanced time features")
        
        return df
    
    def detect_market_regime(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Detect market regime using advanced methods
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            DataFrame with regime features
        """
        logger.info("\nDetecting market regimes...")
        
        # Volatility regime (adaptive thresholds)
        df['returns_20'] = df['close'].pct_change(20)
        df['volatility_20'] = df['close'].pct_change().rolling(20).std()
        
        vol_low = df['volatility_20'].quantile(0.33)
        vol_high = df['volatility_20'].quantile(0.67)
        
        df['is_low_volatility'] = (df['volatility_20'] < vol_low).astype(int)
        df['is_high_volatility'] = (df['volatility_20'] > vol_high).astype(int)
        
        # Trend strength using ADX concept
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr_14 = tr.rolling(14).mean()
        
        df['trend_strength'] = (df['close'] - df['close'].shift(14)).abs() / atr_14
        df['is_strong_trend'] = (df['trend_strength'] > df['trend_strength'].quantile(0.7)).astype(int)
        df['is_ranging'] = (df['trend_strength'] < df['trend_strength'].quantile(0.3)).astype(int)
        
        # Mean reversion vs momentum
        df['rsi_14'] = self._calculate_rsi(df['close'], 14)
        df['is_oversold'] = (df['rsi_14'] < 30).astype(int)
        df['is_overbought'] = (df['rsi_14'] > 70).astype(int)
        
        # Volume-based regime (if volume available)
        if 'volume' in df.columns:
            df['volume_ma_20'] = df['volume'].rolling(20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_ma_20']
            df['is_high_volume'] = (df['volume_ratio'] > 1.5).astype(int)
        
        logger.info(f"  Added {8} regime detection features")
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def analyze_model_errors(
        self, 
        y_true: np.ndarray, 
        y_pred: np.ndarray,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Analyze when and why the model makes errors
        
        Args:
            y_true: True values
            y_pred: Predicted values
            df: DataFrame with features
            
        Returns:
            Error analysis DataFrame
        """
        logger.info("\n" + "="*80)
        logger.info("ERROR ANALYSIS")
        logger.info("="*80)
        
        # Calculate errors
        errors = np.abs(y_true - y_pred)
        
        analysis = pd.DataFrame({
            'error': errors,
            'hour': df.index.hour[-len(errors):],
            'day_of_week': df.index.dayofweek[-len(errors):],
            'volatility': df['volatility_20'].iloc[-len(errors):].values,
        })
        
        # Error by hour
        logger.info("\nError by Hour of Day:")
        error_by_hour = analysis.groupby('hour')['error'].mean().sort_values(ascending=False)
        for hour, error in error_by_hour.head(5).items():
            logger.info(f"  Hour {hour:02d}: {error:.2f} pips (worst)")
        
        # Error by day
        logger.info("\nError by Day of Week:")
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        error_by_day = analysis.groupby('day_of_week')['error'].mean()
        for day_idx, error in error_by_day.items():
            logger.info(f"  {days[day_idx]}: {error:.2f} pips")
        
        # Error by volatility
        logger.info("\nError by Volatility:")
        analysis['vol_regime'] = pd.qcut(analysis['volatility'], q=3, labels=['Low', 'Med', 'High'])
        error_by_vol = analysis.groupby('vol_regime')['error'].mean()
        for regime, error in error_by_vol.items():
            logger.info(f"  {regime} Vol: {error:.2f} pips")
        
        return analysis


def main():
    """
    Example usage of advanced tuning
    """
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║                   ADVANCED MODEL TUNING                      ║
    ║                                                              ║
    ║  This script provides utilities for:                         ║
    ║  - Ensemble weight optimization                              ║
    ║  - Advanced time feature engineering                         ║
    ║  - Market regime detection                                   ║
    ║  - Error analysis                                            ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    logger.info("\nTo use these tools:")
    logger.info("  1. Import: from advanced_tuning import AdvancedTuner")
    logger.info("  2. Create instance: tuner = AdvancedTuner()")
    logger.info("  3. Call methods as needed")
    logger.info("\nSee code for detailed examples!")


if __name__ == '__main__':
    main()

