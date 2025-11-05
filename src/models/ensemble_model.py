"""
Ensemble Model: XGBoost + LSTM + GRU
Combines multiple models for better predictions
"""
import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import logging

from lstm_model import ForexLSTMTrainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AdvancedEnsembleModel:
    """
    Advanced Ensemble combining:
    - XGBoost (tree-based, good for non-linear patterns)
    - RandomForest (robust, ensemble of trees)
    - GradientBoosting (sequential learning)
    - LSTM (deep learning, time series patterns)
    - GRU (faster than LSTM)
    """
    
    def __init__(self, config: Dict = None):
        """
        Initialize ensemble
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Models
        self.xgb_model = None
        self.rf_model = None
        self.gb_model = None
        self.lstm_model = None
        self.gru_model = None
        
        # Scalers
        self.scaler = StandardScaler()
        
        # Feature columns
        self.feature_columns = None
        
        # Weights for ensemble (learned during training)
        self.weights = {
            'xgboost': 0.25,
            'rf': 0.20,
            'gb': 0.20,
            'lstm': 0.20,
            'gru': 0.15
        }
    
    def train(
        self,
        X_train: pd.DataFrame,
        y_train: pd.Series,
        X_val: Optional[pd.DataFrame] = None,
        y_val: Optional[pd.Series] = None
    ) -> Dict:
        """
        Train all models in the ensemble
        
        Args:
            X_train: Training features
            y_train: Training target (pips)
            X_val: Validation features
            y_val: Validation target
            
        Returns:
            Training metrics
        """
        logger.info("="*80)
        logger.info("TRAINING ADVANCED ENSEMBLE MODEL")
        logger.info("="*80)
        
        self.feature_columns = X_train.columns.tolist()
        
        # Convert to numpy
        X_train_np = X_train.values
        y_train_np = y_train.values
        
        if X_val is not None:
            X_val_np = X_val.values
            y_val_np = y_val.values
        else:
            # Split validation from train
            X_train_np, X_val_np, y_train_np, y_val_np = train_test_split(
                X_train_np, y_train_np, test_size=0.2, shuffle=False
            )
        
        metrics = {}
        
        # 1. Train XGBoost
        logger.info("\n[1/5] Training XGBoost...")
        self.xgb_model = xgb.XGBRegressor(
            n_estimators=200,
            max_depth=6,
            learning_rate=0.05,
            min_child_weight=3,
            gamma=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_alpha=0.1,
            reg_lambda=1.0,
            random_state=42,
            n_jobs=-1
        )
        
        self.xgb_model.fit(
            X_train_np, y_train_np,
            eval_set=[(X_val_np, y_val_np)],
            verbose=False
        )
        
        xgb_pred = self.xgb_model.predict(X_val_np)
        metrics['xgboost'] = self._calculate_metrics(y_val_np, xgb_pred)
        logger.info(f"  XGBoost - MAE: {metrics['xgboost']['mae']:.2f} pips, "
                   f"Dir Acc: {metrics['xgboost']['directional_accuracy']:.1f}%")
        
        # 2. Train RandomForest
        logger.info("\n[2/5] Training RandomForest...")
        self.rf_model = RandomForestRegressor(
            n_estimators=150,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1
        )
        
        self.rf_model.fit(X_train_np, y_train_np)
        rf_pred = self.rf_model.predict(X_val_np)
        metrics['rf'] = self._calculate_metrics(y_val_np, rf_pred)
        logger.info(f"  RandomForest - MAE: {metrics['rf']['mae']:.2f} pips, "
                   f"Dir Acc: {metrics['rf']['directional_accuracy']:.1f}%")
        
        # 3. Train GradientBoosting
        logger.info("\n[3/5] Training GradientBoosting...")
        self.gb_model = GradientBoostingRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.05,
            min_samples_split=5,
            min_samples_leaf=2,
            subsample=0.8,
            random_state=42
        )
        
        self.gb_model.fit(X_train_np, y_train_np)
        gb_pred = self.gb_model.predict(X_val_np)
        metrics['gb'] = self._calculate_metrics(y_val_np, gb_pred)
        logger.info(f"  GradientBoosting - MAE: {metrics['gb']['mae']:.2f} pips, "
                   f"Dir Acc: {metrics['gb']['directional_accuracy']:.1f}%")
        
        # 4. Train LSTM
        logger.info("\n[4/5] Training LSTM...")
        self.lstm_model = ForexLSTMTrainer(
            model_type='lstm',
            sequence_length=24,
            hidden_size=128,
            num_layers=2,
            dropout=0.2,
            learning_rate=0.001,
            batch_size=32,
            epochs=50,
            early_stopping_patience=10
        )
        
        self.lstm_model.train(X_train_np, y_train_np, X_val_np, y_val_np)
        lstm_pred = self.lstm_model.predict(X_val_np)
        
        # Adjust length (LSTM predicts from sequence_length onwards)
        if len(lstm_pred) < len(y_val_np):
            y_val_lstm = y_val_np[self.lstm_model.sequence_length:]
            lstm_pred_aligned = lstm_pred
        else:
            y_val_lstm = y_val_np
            lstm_pred_aligned = lstm_pred[:len(y_val_np)]
        
        metrics['lstm'] = self._calculate_metrics(y_val_lstm, lstm_pred_aligned)
        logger.info(f"  LSTM - MAE: {metrics['lstm']['mae']:.2f} pips, "
                   f"Dir Acc: {metrics['lstm']['directional_accuracy']:.1f}%")
        
        # 5. Train GRU
        logger.info("\n[5/5] Training GRU...")
        self.gru_model = ForexLSTMTrainer(
            model_type='gru',
            sequence_length=24,
            hidden_size=128,
            num_layers=2,
            dropout=0.2,
            learning_rate=0.001,
            batch_size=32,
            epochs=50,
            early_stopping_patience=10
        )
        
        self.gru_model.train(X_train_np, y_train_np, X_val_np, y_val_np)
        gru_pred = self.gru_model.predict(X_val_np)
        
        # Adjust length
        if len(gru_pred) < len(y_val_np):
            y_val_gru = y_val_np[self.gru_model.sequence_length:]
            gru_pred_aligned = gru_pred
        else:
            y_val_gru = y_val_np
            gru_pred_aligned = gru_pred[:len(y_val_np)]
        
        metrics['gru'] = self._calculate_metrics(y_val_gru, gru_pred_aligned)
        logger.info(f"  GRU - MAE: {metrics['gru']['mae']:.2f} pips, "
                   f"Dir Acc: {metrics['gru']['directional_accuracy']:.1f}%")
        
        # 6. Optimize ensemble weights
        logger.info("\n[6/6] Optimizing ensemble weights...")
        self._optimize_weights(X_val_np, y_val_np)
        
        # Final ensemble prediction
        ensemble_pred = self.predict(X_val)
        
        # Adjust for LSTM/GRU sequence length
        min_len = min(len(ensemble_pred), len(y_val_np))
        ensemble_pred = ensemble_pred[-min_len:]
        y_val_final = y_val_np[-min_len:]
        
        metrics['ensemble'] = self._calculate_metrics(y_val_final, ensemble_pred)
        
        logger.info("\n" + "="*80)
        logger.info("ENSEMBLE RESULTS")
        logger.info("="*80)
        logger.info(f"  MAE: {metrics['ensemble']['mae']:.2f} pips")
        logger.info(f"  RMSE: {metrics['ensemble']['rmse']:.2f} pips")
        logger.info(f"  Directional Accuracy: {metrics['ensemble']['directional_accuracy']:.1f}%")
        logger.info(f"  R² Score: {metrics['ensemble']['r2']:.3f}")
        logger.info("\nEnsemble Weights:")
        for model, weight in self.weights.items():
            logger.info(f"  {model:12s}: {weight:.2%}")
        logger.info("="*80)
        
        return metrics
    
    def _optimize_weights(self, X_val: np.ndarray, y_val: np.ndarray):
        """
        Optimize ensemble weights based on validation performance
        """
        # Get predictions from all models
        xgb_pred = self.xgb_model.predict(X_val)
        rf_pred = self.rf_model.predict(X_val)
        gb_pred = self.gb_model.predict(X_val)
        lstm_pred = self.lstm_model.predict(X_val)
        gru_pred = self.gru_model.predict(X_val)
        
        # Align lengths (due to LSTM/GRU sequence length)
        min_len = min(len(lstm_pred), len(gru_pred), len(y_val))
        
        y_val = y_val[-min_len:]
        xgb_pred = xgb_pred[-min_len:]
        rf_pred = rf_pred[-min_len:]
        gb_pred = gb_pred[-min_len:]
        lstm_pred = lstm_pred[-min_len:]
        gru_pred = gru_pred[-min_len:]
        
        # Calculate MAE for each model
        maes = {
            'xgboost': np.mean(np.abs(y_val - xgb_pred)),
            'rf': np.mean(np.abs(y_val - rf_pred)),
            'gb': np.mean(np.abs(y_val - gb_pred)),
            'lstm': np.mean(np.abs(y_val - lstm_pred)),
            'gru': np.mean(np.abs(y_val - gru_pred))
        }
        
        # Inverse MAE for weights (lower MAE = higher weight)
        inverse_maes = {k: 1 / (v + 1e-10) for k, v in maes.items()}
        total = sum(inverse_maes.values())
        
        # Normalize to sum to 1
        self.weights = {k: v / total for k, v in inverse_maes.items()}
        
        logger.info("  Optimized weights based on validation MAE")
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Make ensemble predictions
        
        Args:
            X: Features
            
        Returns:
            Predicted pips
        """
        X_np = X[self.feature_columns].values
        
        # Get predictions from all models
        xgb_pred = self.xgb_model.predict(X_np)
        rf_pred = self.rf_model.predict(X_np)
        gb_pred = self.gb_model.predict(X_np)
        lstm_pred = self.lstm_model.predict(X_np)
        gru_pred = self.gru_model.predict(X_np)
        
        # Align lengths
        min_len = min(len(lstm_pred), len(gru_pred), len(xgb_pred))
        
        xgb_pred = xgb_pred[-min_len:]
        rf_pred = rf_pred[-min_len:]
        gb_pred = gb_pred[-min_len:]
        lstm_pred = lstm_pred[-min_len:]
        gru_pred = gru_pred[-min_len:]
        
        # Weighted average
        ensemble_pred = (
            self.weights['xgboost'] * xgb_pred +
            self.weights['rf'] * rf_pred +
            self.weights['gb'] * gb_pred +
            self.weights['lstm'] * lstm_pred +
            self.weights['gru'] * gru_pred
        )
        
        return ensemble_pred
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
        """Calculate regression and directional accuracy metrics"""
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        
        # Directional accuracy
        y_true_direction = np.sign(y_true)
        y_pred_direction = np.sign(y_pred)
        directional_accuracy = np.mean(y_true_direction == y_pred_direction) * 100
        
        return {
            'mae': mae,
            'rmse': rmse,
            'r2': r2,
            'directional_accuracy': directional_accuracy
        }
    
    def save(self, filepath: str):
        """Save ensemble model"""
        model_data = {
            'xgb_model': self.xgb_model,
            'rf_model': self.rf_model,
            'gb_model': self.gb_model,
            'lstm_model': self.lstm_model,
            'gru_model': self.gru_model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'weights': self.weights,
            'config': self.config
        }
        joblib.dump(model_data, filepath)
        logger.info(f"Ensemble model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load ensemble model"""
        model_data = joblib.load(filepath)
        self.xgb_model = model_data['xgb_model']
        self.rf_model = model_data['rf_model']
        self.gb_model = model_data['gb_model']
        self.lstm_model = model_data['lstm_model']
        self.gru_model = model_data['gru_model']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.weights = model_data['weights']
        self.config = model_data.get('config', {})
        logger.info(f"Ensemble model loaded from {filepath}")


if __name__ == '__main__':
    logger.info("Advanced Ensemble Model module loaded!")

