"""
Advanced Validation Module
Implements Walk-Forward Optimization and Purged Cross-Validation
to prevent overfitting and data leakage
"""

import pandas as pd
import numpy as np
from typing import List, Tuple, Dict, Any
from sklearn.model_selection import TimeSeriesSplit
from datetime import timedelta
from utils import TradingLogger


class PurgedKFold:
    """
    Purged K-Fold Cross-Validation for Time Series
    
    Prevents data leakage by:
    1. Respecting temporal order
    2. Purging observations that overlap with test set
    3. Embargoing periods after test set
    
    Based on "Advances in Financial Machine Learning" by Marcos Lopez de Prado
    """
    
    def __init__(
        self,
        n_splits: int = 5,
        embargo_pct: float = 0.01,
        purge_pct: float = 0.0
    ):
        """
        Initialize Purged K-Fold
        
        Args:
            n_splits: Number of folds
            embargo_pct: Percentage of data to embargo after test set
            purge_pct: Percentage of data to purge before test set
        """
        self.n_splits = n_splits
        self.embargo_pct = embargo_pct
        self.purge_pct = purge_pct
        self.logger = TradingLogger("purged_kfold").get_logger()
    
    def split(self, X: pd.DataFrame, y: pd.Series = None, groups=None):
        """
        Generate purged train/test splits
        
        Args:
            X: Feature DataFrame with datetime index
            y: Target Series (optional)
            groups: Not used, for compatibility
            
        Yields:
            Tuple of (train_indices, test_indices)
        """
        if not isinstance(X.index, pd.DatetimeIndex):
            self.logger.warning("Index is not DatetimeIndex, converting...")
            X.index = pd.to_datetime(X.index)
        
        n_samples = len(X)
        test_size = n_samples // self.n_splits
        embargo_size = int(test_size * self.embargo_pct)
        purge_size = int(test_size * self.purge_pct)
        
        self.logger.info(f"Purged K-Fold: {self.n_splits} splits")
        self.logger.info(f"Test size: {test_size}, Embargo: {embargo_size}, Purge: {purge_size}")
        
        for i in range(self.n_splits):
            # Calculate test set boundaries
            test_start = i * test_size
            test_end = test_start + test_size
            
            if test_end > n_samples:
                break
            
            # Test indices
            test_indices = list(range(test_start, test_end))
            
            # Train indices (before test set)
            train_start = 0
            train_end = max(0, test_start - purge_size)
            train_indices_before = list(range(train_start, train_end))
            
            # Train indices (after test set + embargo)
            train_start_after = min(n_samples, test_end + embargo_size)
            train_end_after = n_samples
            train_indices_after = list(range(train_start_after, train_end_after))
            
            # Combine train indices
            train_indices = train_indices_before + train_indices_after
            
            if len(train_indices) == 0:
                self.logger.warning(f"Fold {i+1}: No training data available, skipping")
                continue
            
            self.logger.info(
                f"Fold {i+1}: Train samples: {len(train_indices)}, "
                f"Test samples: {len(test_indices)}"
            )
            
            yield np.array(train_indices), np.array(test_indices)
    
    def get_n_splits(self, X=None, y=None, groups=None):
        """Return number of splits"""
        return self.n_splits


class WalkForwardOptimization:
    """
    Walk-Forward Optimization
    
    Simulates realistic trading by:
    1. Training on historical data
    2. Testing on next period
    3. Re-training periodically
    4. Moving forward through time
    
    This prevents look-ahead bias and tests model degradation
    """
    
    def __init__(
        self,
        train_period_months: int = 6,
        test_period_months: int = 1,
        retrain_frequency_months: int = 1
    ):
        """
        Initialize Walk-Forward Optimization
        
        Args:
            train_period_months: Months of data for training
            test_period_months: Months of data for testing
            retrain_frequency_months: How often to retrain
        """
        self.train_period = train_period_months
        self.test_period = test_period_months
        self.retrain_frequency = retrain_frequency_months
        self.logger = TradingLogger("walk_forward").get_logger()
    
    def generate_windows(
        self,
        df: pd.DataFrame
    ) -> List[Tuple[pd.DatetimeIndex, pd.DatetimeIndex]]:
        """
        Generate walk-forward windows
        
        Args:
            df: DataFrame with datetime index
            
        Returns:
            List of (train_index, test_index) tuples
        """
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        windows = []
        start_date = df.index.min()
        end_date = df.index.max()
        
        current_date = start_date + pd.DateOffset(months=self.train_period)
        
        while current_date + pd.DateOffset(months=self.test_period) <= end_date:
            # Training window
            train_start = current_date - pd.DateOffset(months=self.train_period)
            train_end = current_date
            train_mask = (df.index >= train_start) & (df.index < train_end)
            train_index = df.index[train_mask]
            
            # Test window
            test_start = train_end
            test_end = test_start + pd.DateOffset(months=self.test_period)
            test_mask = (df.index >= test_start) & (df.index < test_end)
            test_index = df.index[test_mask]
            
            if len(train_index) > 0 and len(test_index) > 0:
                windows.append((train_index, test_index))
                self.logger.info(
                    f"Window {len(windows)}: "
                    f"Train {train_start.date()} to {train_end.date()} ({len(train_index)} samples), "
                    f"Test {test_start.date()} to {test_end.date()} ({len(test_index)} samples)"
                )
            
            # Move forward
            current_date += pd.DateOffset(months=self.retrain_frequency)
        
        self.logger.info(f"Generated {len(windows)} walk-forward windows")
        return windows
    
    def optimize(
        self,
        df: pd.DataFrame,
        model_class,
        feature_columns: List[str],
        target_column: str = 'target',
        **model_params
    ) -> Dict[str, Any]:
        """
        Run walk-forward optimization
        
        Args:
            df: DataFrame with features and target
            model_class: ML model class to use
            feature_columns: List of feature column names
            target_column: Name of target column
            **model_params: Parameters for model initialization
            
        Returns:
            Dictionary with optimization results
        """
        windows = self.generate_windows(df)
        
        if not windows:
            self.logger.error("No windows generated, check data period")
            return {}
        
        results = {
            'window_results': [],
            'all_predictions': [],
            'all_actuals': [],
            'models': []
        }
        
        for i, (train_idx, test_idx) in enumerate(windows):
            self.logger.info(f"Processing window {i+1}/{len(windows)}...")
            
            # Split data
            X_train = df.loc[train_idx, feature_columns]
            y_train = df.loc[train_idx, target_column]
            X_test = df.loc[test_idx, feature_columns]
            y_test = df.loc[test_idx, target_column]
            
            # Train model
            model = model_class(**model_params)
            model.fit(X_train, y_train)
            
            # Predict
            y_pred = model.predict(X_test)
            
            # Calculate metrics for this window
            from sklearn.metrics import accuracy_score, precision_score, recall_score
            
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
            recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
            
            window_result = {
                'window': i + 1,
                'train_start': train_idx.min(),
                'train_end': train_idx.max(),
                'test_start': test_idx.min(),
                'test_end': test_idx.max(),
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'n_train': len(X_train),
                'n_test': len(X_test)
            }
            
            results['window_results'].append(window_result)
            results['all_predictions'].extend(y_pred)
            results['all_actuals'].extend(y_test.values)
            results['models'].append(model)
            
            self.logger.info(
                f"Window {i+1} - Accuracy: {accuracy:.4f}, "
                f"Precision: {precision:.4f}, Recall: {recall:.4f}"
            )
        
        # Calculate overall metrics
        from sklearn.metrics import accuracy_score
        
        overall_accuracy = accuracy_score(results['all_actuals'], results['all_predictions'])
        
        results['overall_metrics'] = {
            'accuracy': overall_accuracy,
            'n_windows': len(windows),
            'avg_accuracy': np.mean([r['accuracy'] for r in results['window_results']]),
            'std_accuracy': np.std([r['accuracy'] for r in results['window_results']]),
            'min_accuracy': min([r['accuracy'] for r in results['window_results']]),
            'max_accuracy': max([r['accuracy'] for r in results['window_results']])
        }
        
        self.logger.info("\n" + "="*60)
        self.logger.info("WALK-FORWARD OPTIMIZATION RESULTS")
        self.logger.info("="*60)
        for key, value in results['overall_metrics'].items():
            self.logger.info(f"{key}: {value:.4f}" if isinstance(value, float) else f"{key}: {value}")
        
        return results


class DataLeakageDetector:
    """
    Detect potential data leakage in features
    """
    
    def __init__(self):
        self.logger = TradingLogger("leakage_detector").get_logger()
    
    def check_future_data(
        self,
        df: pd.DataFrame,
        feature_columns: List[str],
        target_column: str
    ) -> Dict[str, List[str]]:
        """
        Check if any features contain future information
        
        Args:
            df: DataFrame with features and target
            feature_columns: List of feature columns to check
            target_column: Target column name
            
        Returns:
            Dictionary with suspicious features
        """
        suspicious_features = {
            'perfect_correlation': [],
            'high_correlation': [],
            'suspicious_patterns': []
        }
        
        self.logger.info("Checking for data leakage...")
        
        for feature in feature_columns:
            # Check correlation with target
            correlation = df[feature].corr(df[target_column])
            
            if abs(correlation) > 0.99:
                suspicious_features['perfect_correlation'].append(feature)
                self.logger.warning(f"⚠️  {feature} has perfect correlation: {correlation:.4f}")
            elif abs(correlation) > 0.8:
                suspicious_features['high_correlation'].append(feature)
                self.logger.info(f"High correlation: {feature} ({correlation:.4f})")
            
            # Check if feature has future values (shift check)
            if 'lag' in feature.lower() and '-' in feature.lower():
                suspicious_features['suspicious_patterns'].append(feature)
                self.logger.warning(f"⚠️  {feature} might contain future data (negative lag)")
        
        if any(suspicious_features.values()):
            self.logger.warning("⚠️  Potential data leakage detected!")
        else:
            self.logger.info("✓ No obvious data leakage detected")
        
        return suspicious_features
    
    def validate_temporal_order(self, df: pd.DataFrame) -> bool:
        """
        Validate that dataframe maintains temporal order
        
        Args:
            df: DataFrame with datetime index
            
        Returns:
            True if temporal order is maintained
        """
        if not isinstance(df.index, pd.DatetimeIndex):
            self.logger.error("Index is not DatetimeIndex")
            return False
        
        # Check if sorted
        is_sorted = df.index.is_monotonic_increasing
        
        if is_sorted:
            self.logger.info("✓ Temporal order is correct")
        else:
            self.logger.error("⚠️  Temporal order is violated!")
        
        return is_sorted


if __name__ == "__main__":
    # Test Walk-Forward Optimization
    from data_collector import DataCollector
    from feature_engineer import FeatureEngineer
    from sklearn.ensemble import RandomForestClassifier
    from datetime import datetime, timedelta
    
    print("\n" + "="*60)
    print("TESTING WALK-FORWARD OPTIMIZATION")
    print("="*60)
    
    # Load data
    collector = DataCollector()
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    df = collector.download_forex_data("EURUSD", start_date=start_date, interval="1h")
    
    if not df.empty:
        # Add features
        config = {
            'indicators': {
                'use_rsi': True,
                'use_macd': True,
                'use_bollinger': True,
                'use_ema': True,
                'ema_periods': [9, 21],
                'use_stochastic': True,
                'use_atr': True
            }
        }
        
        engineer = FeatureEngineer(config)
        df_features = engineer.add_all_features(df)
        df_features['target'] = engineer.create_target(df_features, forward_periods=5)
        df_features = df_features.dropna()
        
        print(f"\nData shape: {df_features.shape}")
        
        # Check for data leakage
        print("\n" + "="*60)
        print("CHECKING FOR DATA LEAKAGE")
        print("="*60)
        
        detector = DataLeakageDetector()
        feature_cols = [col for col in df_features.columns 
                       if col not in ['open', 'high', 'low', 'close', 'volume', 'target']]
        
        leakage = detector.check_future_data(df_features, feature_cols, 'target')
        detector.validate_temporal_order(df_features)
        
        # Run Walk-Forward
        print("\n" + "="*60)
        print("RUNNING WALK-FORWARD OPTIMIZATION")
        print("="*60)
        
        wfo = WalkForwardOptimization(
            train_period_months=3,
            test_period_months=1,
            retrain_frequency_months=1
        )
        
        results = wfo.optimize(
            df=df_features,
            model_class=RandomForestClassifier,
            feature_columns=feature_cols,
            target_column='target',
            n_estimators=50,
            max_depth=5,
            random_state=42
        )
        
        print("\n✓ Walk-Forward Optimization complete!")
        print(f"Average Accuracy: {results['overall_metrics']['avg_accuracy']:.4f}")
        print(f"Std Dev: {results['overall_metrics']['std_accuracy']:.4f}")

