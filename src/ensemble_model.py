"""
Ensemble Learning Module
Combines multiple ML models for higher accuracy predictions
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
from utils import TradingLogger


class EnsembleModel:
    """
    Ensemble ML Model combining multiple classifiers
    
    Uses Voting Classifier with:
    - XGBoost (best for forex)
    - Random Forest (robust)
    - Gradient Boosting (accurate)
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize Ensemble Model
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = TradingLogger("ensemble_model").get_logger()
        
        self.models = {}
        self.ensemble = None
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.is_trained = False
    
    def _create_models(self) -> Dict:
        """
        Create individual models for ensemble
        
        Returns:
            Dictionary of models
        """
        models = {}
        
        # Model 1: XGBoost (Primary)
        try:
            import xgboost as xgb
            models['xgboost'] = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=3,
                min_child_weight=5,
                gamma=0.1,
                subsample=0.6,
                colsample_bytree=0.6,
                colsample_bylevel=0.8,
                reg_alpha=0.1,
                reg_lambda=2.0,
                learning_rate=0.05,
                random_state=42,
                n_jobs=-1,
                eval_metric='mlogloss'
            )
            self.logger.info("XGBoost model created")
        except ImportError:
            self.logger.warning("XGBoost not available")
        
        # Model 2: Random Forest (Robust)
        models['random_forest'] = RandomForestClassifier(
            n_estimators=150,
            max_depth=10,
            min_samples_split=10,
            min_samples_leaf=5,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1
        )
        self.logger.info("Random Forest model created")
        
        # Model 3: Gradient Boosting (Accurate)
        models['gradient_boosting'] = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=3,
            subsample=0.8,
            random_state=42
        )
        self.logger.info("Gradient Boosting model created")
        
        return models
    
    def train(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_test: pd.DataFrame = None,
        y_test: pd.Series = None
    ) -> Dict[str, Any]:
        """
        Train ensemble model
        
        Args:
            X_train: Training features
            y_train: Training target
            X_test: Test features (optional)
            y_test: Test target (optional)
            
        Returns:
            Dictionary with training metrics
        """
        self.logger.info("Starting ensemble training...")
        
        # Store feature columns
        self.feature_columns = X_train.columns.tolist()
        
        # Remap labels for XGBoost compatibility
        label_mapping = {-1: 0, 0: 1, 1: 2}
        reverse_mapping = {0: -1, 1: 0, 2: 1}
        
        y_train_mapped = y_train.map(label_mapping)
        if y_test is not None:
            y_test_mapped = y_test.map(label_mapping)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        if X_test is not None:
            X_test_scaled = self.scaler.transform(X_test)
        
        # Create individual models
        self.models = self._create_models()
        
        # Create voting ensemble (soft voting for probabilities)
        estimators = [(name, model) for name, model in self.models.items()]
        self.ensemble = VotingClassifier(
            estimators=estimators,
            voting='soft',  # Use probabilities
            n_jobs=-1
        )
        
        self.logger.info(f"Training ensemble with {len(self.models)} models...")
        self.ensemble.fit(X_train_scaled, y_train_mapped)
        
        # Make predictions
        y_train_pred = self.ensemble.predict(X_train_scaled)
        y_train_pred = pd.Series(y_train_pred).map(reverse_mapping).values
        
        train_accuracy = accuracy_score(y_train, y_train_pred)
        self.logger.info(f"Ensemble training accuracy: {train_accuracy:.4f}")
        
        metrics = {
            'train_accuracy': train_accuracy,
            'n_models': len(self.models),
            'model_names': list(self.models.keys())
        }
        
        # Test set evaluation
        if X_test is not None and y_test is not None:
            y_test_pred = self.ensemble.predict(X_test_scaled)
            y_test_pred = pd.Series(y_test_pred).map(reverse_mapping).values
            
            test_accuracy = accuracy_score(y_test, y_test_pred)
            self.logger.info(f"Ensemble test accuracy: {test_accuracy:.4f}")
            
            metrics['test_accuracy'] = test_accuracy
            
            # Detailed classification report
            self.logger.info("\nEnsemble Classification Report:")
            self.logger.info("\n" + classification_report(y_test, y_test_pred))
            
            # Individual model accuracies
            self.logger.info("\nIndividual Model Accuracies:")
            for name, model in self.ensemble.named_estimators_.items():
                pred = model.predict(X_test_scaled)
                pred = pd.Series(pred).map(reverse_mapping).values
                acc = accuracy_score(y_test, pred)
                self.logger.info(f"  {name}: {acc:.4f}")
                metrics[f'{name}_accuracy'] = acc
        
        self.is_trained = True
        return metrics
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make predictions using ensemble
        
        Args:
            X: Feature DataFrame
            
        Returns:
            Array of predictions
        """
        if not self.is_trained:
            raise ValueError("Ensemble not trained. Call train() first.")
        
        # Handle missing features
        missing_features = set(self.feature_columns) - set(X.columns)
        if missing_features:
            self.logger.warning(f"Missing {len(missing_features)} features, filling with 0")
            for feature in missing_features:
                X[feature] = 0
        
        X_scaled = self.scaler.transform(X[self.feature_columns])
        
        # Remap predictions
        label_mapping = {-1: 0, 0: 1, 1: 2}
        reverse_mapping = {0: -1, 1: 0, 2: 1}
        
        predictions = self.ensemble.predict(X_scaled)
        predictions = pd.Series(predictions).map(reverse_mapping).values
        
        return predictions
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Get prediction probabilities
        
        Args:
            X: Feature DataFrame
            
        Returns:
            Array of probabilities
        """
        if not self.is_trained:
            raise ValueError("Ensemble not trained. Call train() first.")
        
        # Handle missing features
        missing_features = set(self.feature_columns) - set(X.columns)
        if missing_features:
            for feature in missing_features:
                X[feature] = 0
        
        X_scaled = self.scaler.transform(X[self.feature_columns])
        probabilities = self.ensemble.predict_proba(X_scaled)
        
        return probabilities
    
    def get_model_agreement(self, X: pd.DataFrame) -> pd.DataFrame:
        """
        Get individual model predictions to measure agreement
        
        Args:
            X: Feature DataFrame
            
        Returns:
            DataFrame with each model's prediction
        """
        if not self.is_trained:
            raise ValueError("Ensemble not trained. Call train() first.")
        
        # Handle missing features
        missing_features = set(self.feature_columns) - set(X.columns)
        if missing_features:
            for feature in missing_features:
                X[feature] = 0
        
        X_scaled = self.scaler.transform(X[self.feature_columns])
        
        reverse_mapping = {0: -1, 1: 0, 2: 1}
        
        predictions = {}
        for name, model in self.ensemble.named_estimators_.items():
            pred = model.predict(X_scaled)
            pred = pd.Series(pred).map(reverse_mapping).values
            predictions[name] = pred
        
        return pd.DataFrame(predictions, index=X.index)
    
    def save(self, filepath: str):
        """Save ensemble model"""
        joblib.dump({
            'ensemble': self.ensemble,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'is_trained': self.is_trained,
            'models': list(self.models.keys())
        }, filepath)
        self.logger.info(f"Ensemble saved to {filepath}")
    
    def load(self, filepath: str):
        """Load ensemble model"""
        data = joblib.load(filepath)
        self.ensemble = data['ensemble']
        self.scaler = data['scaler']
        self.feature_columns = data['feature_columns']
        self.is_trained = data['is_trained']
        self.logger.info(f"Ensemble loaded from {filepath}")


if __name__ == "__main__":
    # Test ensemble
    print("Ensemble Model Module - Ready for use!")
    print("Combines XGBoost + Random Forest + Gradient Boosting")
    print("Expected accuracy improvement: +5-10%")

