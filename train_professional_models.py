"""
Professional ML Trading Bot Training Pipeline
===============================================

This script implements:
1. Data Collection (Price + News + Macro)
2. Advanced Feature Engineering (100+ features)
3. Walk-Forward Optimization
4. Ensemble Training (XGBoost + RF + GB + LSTM + GRU)
5. Comprehensive Backtesting

Author: StarTrade AI Team
Date: 2025-11-05
"""

import os
import sys
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'data_sources'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src', 'models'))

from data_collector import DataCollector
from advanced_feature_engineer import AdvancedFeatureEngineer
from integrated_data_manager import IntegratedDataManager
from ensemble_model import AdvancedEnsembleModel

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ProfessionalModelTrainer:
    """
    Professional ML Model Trainer with Walk-Forward Optimization
    """
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """Initialize trainer"""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.data_collector = DataCollector()
        self.feature_engineer = AdvancedFeatureEngineer()
        self.data_manager = IntegratedDataManager()
        
        # Walk-forward parameters
        self.train_window_months = 6  # Train on 6 months
        self.test_window_months = 1   # Test on 1 month
        self.step_months = 1          # Move forward 1 month each iteration
    
    def prepare_data(self, symbol: str, timeframe: str = '1h') -> pd.DataFrame:
        """
        Prepare comprehensive dataset
        
        Steps:
        1. Load price data
        2. Add macro indicators
        3. Add news sentiment
        4. Create 100+ technical features
        5. Create target variable
        
        Args:
            symbol: Currency pair
            timeframe: Timeframe (1h recommended)
            
        Returns:
            DataFrame with all features and target
        """
        logger.info("="*80)
        logger.info(f"PREPARING DATA FOR {symbol} ({timeframe})")
        logger.info("="*80)
        
        # 1. Load price data
        logger.info("\n[1/5] Loading price data...")
        df = self.data_collector.load_data(symbol, timeframe=timeframe)
        
        if df is None or df.empty:
            logger.error(f"Failed to load data for {symbol}")
            return None
        
        logger.info(f"  Loaded {len(df)} bars from {df.index.min()} to {df.index.max()}")
        
        # 2. Enrich with macro + news
        logger.info("\n[2/5] Adding macro indicators and news sentiment...")
        df = self.data_manager.get_enriched_market_data(symbol, df)
        
        # 3. Create advanced features
        logger.info("\n[3/5] Creating 100+ technical features...")
        df = self.feature_engineer.create_all_features(df, symbol=symbol)
        
        # 4. Create target variable
        logger.info("\n[4/5] Creating target variable...")
        df = self._create_target(df, symbol, forecast_horizon=2)
        
        # 5. Final cleanup
        logger.info("\n[5/5] Final data cleanup...")
        df = df.dropna()
        
        logger.info(f"\nFinal dataset: {df.shape}")
        logger.info(f"Features: {len(df.columns) - 1}")
        logger.info(f"Period: {df.index.min()} to {df.index.max()}")
        
        return df
    
    def _create_target(self, df: pd.DataFrame, symbol: str, forecast_horizon: int = 2) -> pd.DataFrame:
        """
        Create target variable (future pip movement)
        
        Args:
            df: DataFrame with price data
            symbol: Currency pair
            forecast_horizon: Bars ahead to predict
            
        Returns:
            DataFrame with 'target_pips' column
        """
        # Calculate pip multiplier
        if 'JPY' in symbol:
            pip_multiplier = 100  # For JPY pairs, 1 pip = 0.01
        elif 'XAU' in symbol or 'GOLD' in symbol:
            pip_multiplier = 10   # For Gold, 1 pip = 0.1
        else:
            pip_multiplier = 10000  # For most forex, 1 pip = 0.0001
        
        # Future price movement in pips
        df['future_close'] = df['close'].shift(-forecast_horizon)
        df['target_pips'] = (df['future_close'] - df['close']) * pip_multiplier
        
        # Drop the helper column
        df = df.drop('future_close', axis=1)
        
        logger.info(f"  Target created: predicting {forecast_horizon} bars ahead")
        logger.info(f"  Pip multiplier: {pip_multiplier}")
        logger.info(f"  Target stats - Mean: {df['target_pips'].mean():.2f} pips, "
                   f"Std: {df['target_pips'].std():.2f} pips")
        
        return df
    
    def walk_forward_train(
        self,
        symbol: str,
        timeframe: str = '1h',
        save_models: bool = True
    ) -> Dict:
        """
        Walk-Forward Training and Validation
        
        Process:
        1. Split data into rolling windows
        2. Train on window
        3. Test on next period
        4. Step forward and repeat
        5. Aggregate results
        
        Args:
            symbol: Currency pair
            timeframe: Timeframe
            save_models: Whether to save trained models
            
        Returns:
            Aggregated metrics across all windows
        """
        logger.info("\n" + "="*80)
        logger.info(f"WALK-FORWARD OPTIMIZATION: {symbol}")
        logger.info("="*80)
        
        # Prepare data
        df = self.prepare_data(symbol, timeframe)
        
        if df is None or df.empty:
            logger.error("Data preparation failed!")
            return None
        
        # Separate features and target
        target_col = 'target_pips'
        
        # Remove categorical string columns that XGBoost can't handle
        categorical_cols = ['risk_regime', 'volatility_regime']
        feature_cols = [col for col in df.columns 
                        if col != target_col and col not in categorical_cols]
        
        X = df[feature_cols]
        y = df[target_col]
        
        # ========================================
        # DATA CLEANING: Remove inf/nan/outliers
        # ========================================
        logger.info(f"Cleaning data: removing inf, nan, and outliers...")
        
        # 1. Replace inf with nan
        X = X.replace([np.inf, -np.inf], np.nan)
        
        # 2. Check for inf/nan in target
        y = y.replace([np.inf, -np.inf], np.nan)
        
        # 3. Drop rows with nan in target
        valid_mask = ~y.isna()
        X = X[valid_mask]
        y = y[valid_mask]
        
        # 4. Forward fill remaining nan in features, then fill with 0
        X = X.ffill().fillna(0)
        
        # 5. Clip extreme outliers (99.9% percentile)
        for col in X.columns:
            if X[col].dtype in ['float64', 'float32', 'int64', 'int32']:
                upper = X[col].quantile(0.999)
                lower = X[col].quantile(0.001)
                if upper != lower:  # Avoid division by zero
                    X[col] = X[col].clip(lower, upper)
        
        logger.info(f"  Cleaned {len(feature_cols)} features")
        logger.info(f"  Samples after cleaning: {len(X)}")
        logger.info(f"Using {len(feature_cols)} numeric features (removed {len(categorical_cols)} categorical columns)")
        
        # Walk-forward windows
        windows = self._create_walk_forward_windows(df.index)
        
        logger.info(f"\nCreated {len(windows)} walk-forward windows")
        logger.info(f"Train window: {self.train_window_months} months")
        logger.info(f"Test window: {self.test_window_months} month")
        logger.info(f"Step size: {self.step_months} month\n")
        
        all_metrics = []
        
        for i, (train_idx, test_idx) in enumerate(windows, 1):
            logger.info("\n" + "="*80)
            logger.info(f"WINDOW {i}/{len(windows)}")
            logger.info(f"Train: {train_idx.min()} to {train_idx.max()}")
            logger.info(f"Test:  {test_idx.min()} to {test_idx.max()}")
            logger.info("="*80)
            
            # Split data
            X_train = X.loc[train_idx]
            y_train = y.loc[train_idx]
            X_test = X.loc[test_idx]
            y_test = y.loc[test_idx]
            
            logger.info(f"Train size: {len(X_train)} | Test size: {len(X_test)}")
            
            # Train ensemble
            ensemble = AdvancedEnsembleModel(config=self.config)
            
            try:
                metrics = ensemble.train(X_train, y_train, X_test, y_test)
                all_metrics.append(metrics['ensemble'])
                
                # Save model for this window
                if save_models:
                    model_dir = f"models/walk_forward/{symbol}_{timeframe}"
                    os.makedirs(model_dir, exist_ok=True)
                    model_path = os.path.join(model_dir, f"window_{i}_ensemble.pkl")
                    ensemble.save(model_path)
                
                logger.info(f"\n[OK] Window {i} completed successfully!")
                
            except Exception as e:
                logger.error(f"\n[ERROR] Window {i} failed: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # Aggregate results
        if not all_metrics:
            logger.error("No successful windows!")
            return None
        
        logger.info("\n" + "="*80)
        logger.info("WALK-FORWARD OPTIMIZATION RESULTS")
        logger.info("="*80)
        
        avg_metrics = {
            'mae': np.mean([m['mae'] for m in all_metrics]),
            'rmse': np.mean([m['rmse'] for m in all_metrics]),
            'directional_accuracy': np.mean([m['directional_accuracy'] for m in all_metrics]),
            'r2': np.mean([m['r2'] for m in all_metrics]),
            'num_windows': len(all_metrics)
        }
        
        logger.info(f"Average MAE: {avg_metrics['mae']:.2f} pips")
        logger.info(f"Average RMSE: {avg_metrics['rmse']:.2f} pips")
        logger.info(f"Average Directional Accuracy: {avg_metrics['directional_accuracy']:.1f}%")
        logger.info(f"Average R² Score: {avg_metrics['r2']:.3f}")
        logger.info(f"Successful Windows: {avg_metrics['num_windows']}/{len(windows)}")
        logger.info("="*80)
        
        return avg_metrics
    
    def _create_walk_forward_windows(self, index: pd.DatetimeIndex) -> List:
        """
        Create walk-forward windows
        
        Returns:
            List of (train_index, test_index) tuples
        """
        windows = []
        
        start_date = index.min()
        end_date = index.max()
        
        current_date = start_date + pd.DateOffset(months=self.train_window_months)
        
        while current_date + pd.DateOffset(months=self.test_window_months) <= end_date:
            # Train window
            train_start = current_date - pd.DateOffset(months=self.train_window_months)
            train_end = current_date
            
            # Test window
            test_start = train_end
            test_end = test_start + pd.DateOffset(months=self.test_window_months)
            
            # Get indices
            train_idx = index[(index >= train_start) & (index < train_end)]
            test_idx = index[(index >= test_start) & (index < test_end)]
            
            if len(train_idx) > 100 and len(test_idx) > 20:
                windows.append((train_idx, test_idx))
            
            # Step forward
            current_date += pd.DateOffset(months=self.step_months)
        
        return windows
    
    def train_single_model(
        self,
        symbol: str,
        timeframe: str = '1h',
        test_size: float = 0.2
    ) -> Dict:
        """
        Train a single model (no walk-forward) for quick testing
        
        Args:
            symbol: Currency pair
            timeframe: Timeframe
            test_size: Test set ratio
            
        Returns:
            Training metrics
        """
        logger.info("\n" + "="*80)
        logger.info(f"SINGLE MODEL TRAINING: {symbol}")
        logger.info("="*80)
        
        # Prepare data
        df = self.prepare_data(symbol, timeframe)
        
        if df is None or df.empty:
            return None
        
        # Split features and target
        target_col = 'target_pips'
        
        # Remove categorical string columns that XGBoost can't handle
        categorical_cols = ['risk_regime', 'volatility_regime']
        feature_cols = [col for col in df.columns 
                        if col != target_col and col not in categorical_cols]
        
        X = df[feature_cols]
        y = df[target_col]
        
        # ========================================
        # DATA CLEANING: Remove inf/nan/outliers
        # ========================================
        logger.info(f"Cleaning data: removing inf, nan, and outliers...")
        
        # 1. Replace inf with nan
        X = X.replace([np.inf, -np.inf], np.nan)
        
        # 2. Check for inf/nan in target
        y = y.replace([np.inf, -np.inf], np.nan)
        
        # 3. Drop rows with nan in target
        valid_mask = ~y.isna()
        X = X[valid_mask]
        y = y[valid_mask]
        
        # 4. Forward fill remaining nan in features, then fill with 0
        X = X.ffill().fillna(0)
        
        # 5. Clip extreme outliers (99.9% percentile)
        for col in X.columns:
            if X[col].dtype in ['float64', 'float32', 'int64', 'int32']:
                upper = X[col].quantile(0.999)
                lower = X[col].quantile(0.001)
                if upper != lower:  # Avoid division by zero
                    X[col] = X[col].clip(lower, upper)
        
        logger.info(f"  Cleaned {len(feature_cols)} features")
        logger.info(f"  Samples after cleaning: {len(X)}")
        logger.info(f"Using {len(feature_cols)} numeric features (removed {len(categorical_cols)} categorical columns)")
        
        # Train/test split (no shuffle for time series)
        split_idx = int(len(X) * (1 - test_size))
        X_train = X.iloc[:split_idx]
        y_train = y.iloc[:split_idx]
        X_test = X.iloc[split_idx:]
        y_test = y.iloc[split_idx:]
        
        logger.info(f"Train size: {len(X_train)} | Test size: {len(X_test)}")
        
        # Train ensemble
        ensemble = AdvancedEnsembleModel(config=self.config)
        metrics = ensemble.train(X_train, y_train, X_test, y_test)
        
        # Save model
        model_dir = f"models/professional/{symbol}_{timeframe}"
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "ensemble_model.pkl")
        ensemble.save(model_path)
        
        logger.info(f"\nModel saved to: {model_path}")
        
        return metrics


def main():
    """Main training pipeline"""
    logger.info("="*80)
    logger.info("PROFESSIONAL ML TRADING BOT - TRAINING PIPELINE")
    logger.info("="*80)
    
    # Configuration
    SYMBOLS = ['EURUSD']
    TIMEFRAME = '1h'
    USE_WALK_FORWARD = True  # Set to False for quick single model training
    
    trainer = ProfessionalModelTrainer()
    
    all_results = {}
    
    for symbol in SYMBOLS:
        logger.info(f"\n\n{'#'*80}")
        logger.info(f"# PROCESSING: {symbol}")
        logger.info(f"{'#'*80}\n")
        
        try:
            if USE_WALK_FORWARD:
                # Walk-Forward Optimization
                metrics = trainer.walk_forward_train(symbol, TIMEFRAME)
            else:
                # Single model training
                metrics = trainer.train_single_model(symbol, TIMEFRAME)
            
            if metrics:
                all_results[symbol] = metrics
            
        except Exception as e:
            logger.error(f"Failed to train {symbol}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Summary
    logger.info("\n\n" + "="*80)
    logger.info("TRAINING COMPLETE - SUMMARY")
    logger.info("="*80)
    
    if all_results:
        summary_df = pd.DataFrame(all_results).T
        logger.info(f"\n{summary_df.to_string()}")
        
        # Save summary
        summary_df.to_csv('training_summary.csv')
        logger.info("\nSummary saved to: training_summary.csv")
    else:
        logger.error("No models were successfully trained!")
    
    logger.info("\n" + "="*80)
    logger.info("DONE!")
    logger.info("="*80)


if __name__ == '__main__':
    main()

