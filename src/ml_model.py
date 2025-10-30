"""
Machine Learning Model Module
Trains and uses ML models for trading predictions
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.utils.class_weight import compute_class_weight
import joblib
import os
from typing import Tuple, Dict, Any, Optional
from utils import TradingLogger


class MLTradingModel:
    """Machine Learning model for trading predictions"""
    
    def __init__(self, config: Dict = None, model_dir: str = "models"):
        """
        Initialize ML trading model
        
        Args:
            config: Configuration dictionary
            model_dir: Directory to save/load models
        """
        self.config = config or {}
        self.model_dir = model_dir
        os.makedirs(model_dir, exist_ok=True)
        
        self.logger = TradingLogger("ml_model").get_logger()
        
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.is_trained = False
    
    def _create_model(self, model_type: str = "random_forest"):
        """
        Create ML model based on type
        
        Args:
            model_type: Type of model (random_forest, gradient_boosting, xgboost)
            
        Returns:
            ML model instance
        """
        if model_type == "random_forest":
            return RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=10,
                min_samples_leaf=5,
                random_state=42,
                n_jobs=-1
            )
        elif model_type == "gradient_boosting":
            return GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42
            )
        elif model_type == "xgboost":
            try:
                import xgboost as xgb
                return xgb.XGBClassifier(
                    # Number of trees
                    n_estimators=100,
                    
                    # Tree structure (ANTI-OVERFITTING)
                    max_depth=3,  # REDUCED from 5 (shallower trees)
                    min_child_weight=5,  # INCREASED from 1 (more samples required per leaf)
                    gamma=0.1,  # ADDED (minimum loss reduction for split)
                    
                    # Sampling (ANTI-OVERFITTING)
                    subsample=0.6,  # REDUCED from 0.8 (more randomness)
                    colsample_bytree=0.6,  # REDUCED from 0.8 (fewer features per tree)
                    colsample_bylevel=0.8,  # ADDED (feature sampling per level)
                    
                    # Regularization (ANTI-OVERFITTING)
                    reg_alpha=0.1,  # L1 regularization
                    reg_lambda=2.0,  # L2 regularization (increased from default 1.0)
                    
                    # Learning rate
                    learning_rate=0.05,  # REDUCED from 0.1 (slower learning = better generalization)
                    
                    # Other
                    random_state=42,
                    n_jobs=-1,
                    eval_metric='mlogloss',
                    scale_pos_weight=1.0  # Balance classes
                )
            except ImportError:
                self.logger.warning("XGBoost not installed, using Random Forest")
                return RandomForestClassifier(n_estimators=100, random_state=42)
        else:
            self.logger.warning(f"Unknown model type: {model_type}, using Random Forest")
            return RandomForestClassifier(n_estimators=100, random_state=42)
    
    def prepare_data(
        self,
        df: pd.DataFrame,
        target_column: str = 'target'
    ) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare data for training
        
        Args:
            df: DataFrame with features and target
            target_column: Name of target column
            
        Returns:
            Tuple of (features DataFrame, target Series)
        """
        # Drop non-feature columns
        exclude_columns = ['open', 'high', 'low', 'close', 'volume', target_column]
        feature_columns = [col for col in df.columns if col not in exclude_columns]
        
        X = df[feature_columns].copy()
        y = df[target_column].copy()
        
        # Remove any remaining NaN values
        mask = ~(X.isnull().any(axis=1) | y.isnull())
        X = X[mask]
        y = y[mask]
        
        self.feature_columns = feature_columns
        self.logger.info(f"Prepared data with {len(feature_columns)} features")
        
        return X, y
    
    def train(
        self,
        df: pd.DataFrame,
        target_column: str = 'target',
        test_size: float = 0.2,
        model_type: str = "random_forest"
    ) -> Dict[str, Any]:
        """
        Train the ML model
        
        Args:
            df: DataFrame with features and target
            target_column: Name of target column
            test_size: Proportion of data for testing
            model_type: Type of ML model
            
        Returns:
            Dictionary with training metrics
        """
        self.logger.info("Starting model training...")
        
        # Prepare data
        X, y = self.prepare_data(df, target_column)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, shuffle=False
        )
        
        self.logger.info(f"Training set: {len(X_train)} samples")
        self.logger.info(f"Test set: {len(X_test)} samples")
        
        # Remap labels for XGBoost compatibility (expects 0, 1, 2 not -1, 0, 1)
        label_mapping = {-1: 0, 0: 1, 1: 2}
        reverse_mapping = {0: -1, 1: 0, 2: 1}
        
        if model_type == 'xgboost':
            y_train_mapped = y_train.map(label_mapping)
            y_test_mapped = y_test.map(label_mapping)
        else:
            y_train_mapped = y_train
            y_test_mapped = y_test
        
        # Compute class weights to handle imbalanced classes
        classes = np.unique(y_train_mapped)
        class_weights = compute_class_weight('balanced', classes=classes, y=y_train_mapped)
        class_weight_dict = dict(zip(classes, class_weights))
        self.logger.info(f"Computed class weights: {class_weight_dict}")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Create and train model
        self.model = self._create_model(model_type)
        self.logger.info(f"Training {model_type} model...")
        
        # Apply sample weights for training
        sample_weights = np.array([class_weight_dict[label] for label in y_train_mapped])
        
        self.model.fit(X_train_scaled, y_train_mapped, sample_weight=sample_weights)
        
        # Make predictions
        y_train_pred = self.model.predict(X_train_scaled)
        y_test_pred = self.model.predict(X_test_scaled)
        
        # Remap predictions back to original labels for XGBoost
        if model_type == 'xgboost':
            y_train_pred = pd.Series(y_train_pred).map(reverse_mapping).values
            y_test_pred = pd.Series(y_test_pred).map(reverse_mapping).values
            y_train_mapped = y_train  # Use original for metrics
            y_test_mapped = y_test
        
        # Calculate metrics
        train_accuracy = accuracy_score(y_train_mapped, y_train_pred)
        test_accuracy = accuracy_score(y_test_mapped, y_test_pred)
        
        self.logger.info(f"Training accuracy: {train_accuracy:.4f}")
        self.logger.info(f"Test accuracy: {test_accuracy:.4f}")
        
        # Cross-validation
        if model_type == 'xgboost':
            # For XGBoost, remap labels for CV too
            y_train_cv = y_train.map(label_mapping)
            cv_scores = cross_val_score(self.model, X_train_scaled, y_train_cv, cv=5)
        else:
            cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5)
        self.logger.info(f"Cross-validation scores: {cv_scores}")
        self.logger.info(f"Mean CV score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        
        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            feature_importance = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            self.logger.info("\nTop 10 most important features:")
            for idx, row in feature_importance.head(10).iterrows():
                self.logger.info(f"  {row['feature']}: {row['importance']:.4f}")
        
        # Classification report
        self.logger.info("\nClassification Report (Test Set):")
        self.logger.info("\n" + classification_report(y_test_mapped, y_test_pred))
        
        # Confusion matrix
        cm = confusion_matrix(y_test_mapped, y_test_pred)
        self.logger.info("\nConfusion Matrix:")
        self.logger.info(f"\n{cm}")
        
        self.is_trained = True
        
        metrics = {
            'train_accuracy': train_accuracy,
            'test_accuracy': test_accuracy,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'confusion_matrix': cm.tolist(),
            'n_features': len(self.feature_columns),
            'n_train_samples': len(X_train),
            'n_test_samples': len(X_test)
        }
        
        return metrics
    
    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """
        Make predictions on new data
        
        Args:
            df: DataFrame with features
            
        Returns:
            Array of predictions
        """
        if not self.is_trained:
            raise ValueError("Model is not trained. Call train() first.")
        
        # Handle missing features by filling with 0
        missing_features = set(self.feature_columns) - set(df.columns)
        if missing_features:
            self.logger.warning(f"Missing {len(missing_features)} features, filling with 0")
            self.logger.debug(f"Missing features: {list(missing_features)[:5]}...")
            for feature in missing_features:
                df[feature] = 0
        
        X = df[self.feature_columns].copy()
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        
        return predictions
    
    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        """
        Get prediction probabilities
        
        Args:
            df: DataFrame with features
            
        Returns:
            Array of prediction probabilities
        """
        if not self.is_trained:
            raise ValueError("Model is not trained. Call train() first.")
        
        # Handle missing features by filling with 0 (same as predict)
        missing_features = set(self.feature_columns) - set(df.columns)
        if missing_features:
            self.logger.warning(f"Missing {len(missing_features)} features for predict_proba, filling with 0")
            for feature in missing_features:
                df[feature] = 0
        
        X = df[self.feature_columns].copy()
        X_scaled = self.scaler.transform(X)
        
        probabilities = self.model.predict_proba(X_scaled)
        
        return probabilities
    
    def save_model(self, filename: Optional[str] = None):
        """
        Save trained model to disk
        
        Args:
            filename: Optional custom filename
        """
        if not self.is_trained:
            self.logger.warning("Model is not trained. Nothing to save.")
            return
        
        if filename is None:
            from datetime import datetime
            filename = f"model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        
        filepath = os.path.join(self.model_dir, filename)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'config': self.config
        }
        
        joblib.dump(model_data, filepath)
        self.logger.info(f"Model saved to {filepath}")
        
        return filepath
    
    def load_model(self, filepath: str):
        """
        Load trained model from disk
        
        Args:
            filepath: Path to saved model file
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.config = model_data.get('config', {})
        
        self.is_trained = True
        self.logger.info(f"Model loaded from {filepath}")


if __name__ == "__main__":
    # Test ML model
    from data_collector import DataCollector
    from feature_engineer import FeatureEngineer
    from datetime import datetime, timedelta
    
    # Load and prepare data
    collector = DataCollector()
    start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
    df = collector.download_forex_data("EURUSD", start_date=start_date, interval="1h")
    
    if not df.empty:
        # Add features
        config = {
            'indicators': {
                'use_rsi': True,
                'use_macd': True,
                'use_bollinger': True,
                'use_ema': True,
                'ema_periods': [9, 21, 50],
                'use_stochastic': True,
                'use_atr': True
            }
        }
        
        engineer = FeatureEngineer(config)
        df_features = engineer.add_all_features(df)
        
        # Create target
        df_features['target'] = engineer.create_target(df_features, forward_periods=5)
        df_features = df_features.dropna()
        
        print(f"\nTarget distribution:")
        print(df_features['target'].value_counts())
        
        # Train model
        ml_model = MLTradingModel(config)
        metrics = ml_model.train(df_features)
        
        print(f"\n{'='*50}")
        print("TRAINING RESULTS")
        print('='*50)
        for key, value in metrics.items():
            if key != 'confusion_matrix':
                print(f"{key}: {value}")
        
        # Save model
        model_path = ml_model.save_model()
        print(f"\nModel saved to: {model_path}")

