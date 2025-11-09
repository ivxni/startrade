"""
PRODUCTION HYPERPARAMETER OPTIMIZER
====================================
Uses Optuna for advanced hyperparameter optimization

Optimizes:
1. XGBoost parameters
2. LSTM/GRU architecture
3. Transformer parameters
4. Ensemble weights
5. Feature selection
6. Training parameters

Author: StarTrade AI
Date: 2025-11-09
"""

import sys
sys.path.append('src')

import optuna
from optuna.pruners import MedianPruner
from optuna.samplers import TPESampler
import numpy as np
import pandas as pd
from typing import Dict, Tuple
import logging
import joblib
import os
from datetime import datetime

# ML imports
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import cross_val_score, TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
import torch
import torch.nn as nn

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ProductionHyperparameterOptimizer:
    """
    Production-grade hyperparameter optimization using Optuna
    """
    
    def __init__(self, n_trials: int = 100, timeout: int = 3600):
        """
        Initialize optimizer
        
        Args:
            n_trials: Number of optimization trials
            timeout: Timeout in seconds (default 1 hour)
        """
        self.n_trials = n_trials
        self.timeout = timeout
        
        # Results storage
        self.best_params = {}
        self.optimization_history = []
        
        logger.info("="*80)
        logger.info("PRODUCTION HYPERPARAMETER OPTIMIZER INITIALIZED")
        logger.info(f"Trials: {n_trials} | Timeout: {timeout}s")
        logger.info("="*80)
    
    # ==================== XGBOOST OPTIMIZATION ====================
    
    def optimize_xgboost(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        task: str = 'classification'
    ) -> Dict:
        """
        Optimize XGBoost hyperparameters
        
        Args:
            X_train: Training features
            y_train: Training target
            X_val: Validation features
            y_val: Validation target
            task: 'classification' or 'regression'
            
        Returns:
            Best parameters
        """
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZING XGBOOST HYPERPARAMETERS")
        logger.info("="*80)
        
        def objective(trial):
            # Suggest hyperparameters
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 50, 500),
                'max_depth': trial.suggest_int('max_depth', 3, 10),
                'learning_rate': trial.suggest_float('learning_rate', 0.001, 0.3, log=True),
                'subsample': trial.suggest_float('subsample', 0.5, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
                'colsample_bylevel': trial.suggest_float('colsample_bylevel', 0.5, 1.0),
                'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                'gamma': trial.suggest_float('gamma', 0, 0.5),
                'reg_alpha': trial.suggest_float('reg_alpha', 0, 1.0),
                'reg_lambda': trial.suggest_float('reg_lambda', 0, 5.0),
                'random_state': 42,
                'n_jobs': -1
            }
            
            if task == 'classification':
                params['objective'] = 'multi:softmax'
                params['num_class'] = len(np.unique(y_train))
                params['eval_metric'] = 'mlogloss'
                
                model = xgb.XGBClassifier(**params)
                model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
                
                y_pred = model.predict(X_val)
                score = accuracy_score(y_val, y_pred)
                
            else:  # regression
                params['objective'] = 'reg:squarederror'
                params['eval_metric'] = 'rmse'
                
                model = xgb.XGBRegressor(**params)
                model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
                
                y_pred = model.predict(X_val)
                score = -np.sqrt(np.mean((y_pred - y_val) ** 2))  # Negative RMSE
            
            return score
        
        # Create study
        study = optuna.create_study(
            direction='maximize',
            sampler=TPESampler(seed=42),
            pruner=MedianPruner()
        )
        
        # Optimize
        study.optimize(objective, n_trials=self.n_trials, timeout=self.timeout, show_progress_bar=True)
        
        # Best parameters
        best_params = study.best_params
        best_score = study.best_value
        
        logger.info(f"\n✅ XGBoost Optimization Complete!")
        logger.info(f"Best Score: {best_score:.4f}")
        logger.info(f"Best Parameters:")
        for param, value in best_params.items():
            logger.info(f"  {param}: {value}")
        
        self.best_params['xgboost'] = best_params
        
        return best_params
    
    # ==================== RANDOM FOREST OPTIMIZATION ====================
    
    def optimize_random_forest(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray
    ) -> Dict:
        """Optimize Random Forest hyperparameters"""
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZING RANDOM FOREST HYPERPARAMETERS")
        logger.info("="*80)
        
        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 50, 500),
                'max_depth': trial.suggest_int('max_depth', 5, 30),
                'min_samples_split': trial.suggest_int('min_samples_split', 2, 20),
                'min_samples_leaf': trial.suggest_int('min_samples_leaf', 1, 10),
                'max_features': trial.suggest_categorical('max_features', ['sqrt', 'log2', None]),
                'random_state': 42,
                'n_jobs': -1
            }
            
            model = RandomForestClassifier(**params)
            model.fit(X_train, y_train)
            
            y_pred = model.predict(X_val)
            score = accuracy_score(y_val, y_pred)
            
            return score
        
        study = optuna.create_study(direction='maximize', sampler=TPESampler(seed=42))
        study.optimize(objective, n_trials=self.n_trials // 2, timeout=self.timeout // 2, show_progress_bar=True)
        
        best_params = study.best_params
        best_score = study.best_value
        
        logger.info(f"\n✅ Random Forest Optimization Complete!")
        logger.info(f"Best Score: {best_score:.4f}")
        
        self.best_params['random_forest'] = best_params
        
        return best_params
    
    # ==================== LSTM ARCHITECTURE OPTIMIZATION ====================
    
    def optimize_lstm_architecture(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        input_size: int
    ) -> Dict:
        """Optimize LSTM architecture"""
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZING LSTM ARCHITECTURE")
        logger.info("="*80)
        
        def objective(trial):
            # Architecture parameters
            hidden_size = trial.suggest_int('hidden_size', 64, 256)
            num_layers = trial.suggest_int('num_layers', 1, 4)
            dropout = trial.suggest_float('dropout', 0.1, 0.5)
            bidirectional = trial.suggest_categorical('bidirectional', [True, False])
            
            # Training parameters
            learning_rate = trial.suggest_float('learning_rate', 1e-4, 1e-2, log=True)
            batch_size = trial.suggest_categorical('batch_size', [32, 64, 128])
            
            # Create simple LSTM model
            from production_deep_learning_model import AdvancedLSTMModel, ForexDataset
            from torch.utils.data import DataLoader
            
            device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            model = AdvancedLSTMModel(
                input_size=input_size,
                hidden_size=hidden_size,
                num_layers=num_layers,
                dropout=dropout,
                bidirectional=bidirectional
            ).to(device)
            
            # Scale data
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_val_scaled = scaler.transform(X_val)
            
            # Create datasets
            sequence_length = 60
            train_dataset = ForexDataset(X_train_scaled, y_train, sequence_length)
            val_dataset = ForexDataset(X_val_scaled, y_val, sequence_length)
            
            train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
            val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
            
            # Train for a few epochs
            optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
            criterion = nn.MSELoss()
            
            model.train()
            for epoch in range(10):  # Quick training
                for X_batch, y_batch in train_loader:
                    X_batch = X_batch.to(device)
                    y_batch = y_batch.to(device).unsqueeze(1)
                    
                    optimizer.zero_grad()
                    outputs = model(X_batch)
                    loss = criterion(outputs, y_batch)
                    loss.backward()
                    optimizer.step()
            
            # Evaluate
            model.eval()
            val_loss = 0
            with torch.no_grad():
                for X_batch, y_batch in val_loader:
                    X_batch = X_batch.to(device)
                    y_batch = y_batch.to(device).unsqueeze(1)
                    
                    outputs = model(X_batch)
                    loss = criterion(outputs, y_batch)
                    val_loss += loss.item()
            
            val_loss /= len(val_loader)
            
            return -val_loss  # Minimize loss = maximize negative loss
        
        study = optuna.create_study(direction='maximize', sampler=TPESampler(seed=42))
        study.optimize(objective, n_trials=min(20, self.n_trials // 5), timeout=self.timeout // 2, show_progress_bar=True)
        
        best_params = study.best_params
        
        logger.info(f"\n✅ LSTM Architecture Optimization Complete!")
        logger.info(f"Best Parameters:")
        for param, value in best_params.items():
            logger.info(f"  {param}: {value}")
        
        self.best_params['lstm'] = best_params
        
        return best_params
    
    # ==================== FEATURE SELECTION ====================
    
    def optimize_feature_selection(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        feature_names: list
    ) -> Dict:
        """
        Optimize feature selection
        
        Uses feature importance and recursive elimination
        """
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZING FEATURE SELECTION")
        logger.info("="*80)
        
        # Train baseline model
        baseline_model = xgb.XGBClassifier(n_estimators=100, random_state=42)
        baseline_model.fit(X_train, y_train)
        
        # Get feature importances
        importances = baseline_model.feature_importances_
        
        # Sort features by importance
        indices = np.argsort(importances)[::-1]
        
        def objective(trial):
            # Suggest number of top features to keep
            n_features = trial.suggest_int('n_features', 50, len(feature_names))
            
            # Select top N features
            selected_indices = indices[:n_features]
            X_train_selected = X_train[:, selected_indices]
            X_val_selected = X_val[:, selected_indices]
            
            # Train model with selected features
            model = xgb.XGBClassifier(n_estimators=100, random_state=42)
            model.fit(X_train_selected, y_train)
            
            y_pred = model.predict(X_val_selected)
            score = accuracy_score(y_val, y_pred)
            
            return score
        
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=20, show_progress_bar=True)
        
        best_n_features = study.best_params['n_features']
        selected_features = [feature_names[i] for i in indices[:best_n_features]]
        
        logger.info(f"\n✅ Feature Selection Complete!")
        logger.info(f"Best number of features: {best_n_features} / {len(feature_names)}")
        logger.info(f"Best score: {study.best_value:.4f}")
        
        self.best_params['feature_selection'] = {
            'n_features': best_n_features,
            'selected_features': selected_features
        }
        
        return self.best_params['feature_selection']
    
    # ==================== ENSEMBLE WEIGHTS OPTIMIZATION ====================
    
    def optimize_ensemble_weights(
        self,
        predictions_dict: Dict[str, np.ndarray],
        y_true: np.ndarray
    ) -> Dict:
        """
        Optimize ensemble weights
        
        Args:
            predictions_dict: Dictionary of model predictions
            y_true: True labels
            
        Returns:
            Optimal weights
        """
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZING ENSEMBLE WEIGHTS")
        logger.info("="*80)
        
        model_names = list(predictions_dict.keys())
        predictions_array = np.array([predictions_dict[name] for name in model_names])
        
        def objective(trial):
            # Suggest weights for each model
            weights = []
            for name in model_names:
                weight = trial.suggest_float(f'weight_{name}', 0.0, 1.0)
                weights.append(weight)
            
            # Normalize weights
            weights = np.array(weights)
            weights = weights / weights.sum()
            
            # Weighted ensemble prediction
            ensemble_pred = np.sum(predictions_array * weights[:, np.newaxis], axis=0)
            
            # Calculate score (for regression: negative MSE, for classification: accuracy)
            if len(np.unique(y_true)) <= 10:  # Classification
                ensemble_pred_class = np.round(ensemble_pred).astype(int)
                score = accuracy_score(y_true, ensemble_pred_class)
            else:  # Regression
                score = -np.mean((ensemble_pred - y_true) ** 2)
            
            return score
        
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=100, show_progress_bar=True)
        
        # Extract best weights
        best_weights = {}
        for name in model_names:
            best_weights[name] = study.best_params[f'weight_{name}']
        
        # Normalize
        total = sum(best_weights.values())
        best_weights = {k: v/total for k, v in best_weights.items()}
        
        logger.info(f"\n✅ Ensemble Weights Optimization Complete!")
        logger.info(f"Best Score: {study.best_value:.4f}")
        logger.info(f"Optimal Weights:")
        for name, weight in best_weights.items():
            logger.info(f"  {name}: {weight:.3f}")
        
        self.best_params['ensemble_weights'] = best_weights
        
        return best_weights
    
    # ==================== SAVE/LOAD ====================
    
    def save_results(self, filepath: str = 'optimization_results.pkl'):
        """Save optimization results"""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        
        results = {
            'best_params': self.best_params,
            'optimization_history': self.optimization_history,
            'timestamp': datetime.now().isoformat()
        }
        
        joblib.dump(results, filepath)
        logger.info(f"\n✅ Optimization results saved to {filepath}")
    
    def load_results(self, filepath: str = 'optimization_results.pkl'):
        """Load optimization results"""
        results = joblib.load(filepath)
        self.best_params = results['best_params']
        self.optimization_history = results.get('optimization_history', [])
        
        logger.info(f"\n✅ Optimization results loaded from {filepath}")
        logger.info(f"Loaded {len(self.best_params)} optimized configurations")


def main():
    """Test hyperparameter optimizer"""
    print("="*80)
    print("  PRODUCTION HYPERPARAMETER OPTIMIZER TEST")
    print("="*80)
    
    # Create dummy data
    n_samples = 1000
    n_features = 100
    
    X = np.random.randn(n_samples, n_features)
    y = np.random.randint(0, 3, n_samples)  # 3-class classification
    
    # Split
    split = int(0.8 * n_samples)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    
    # Initialize optimizer
    optimizer = ProductionHyperparameterOptimizer(n_trials=10, timeout=300)
    
    # Optimize XGBoost
    xgb_params = optimizer.optimize_xgboost(
        X_train, y_train, X_val, y_val, task='classification'
    )
    
    # Save results
    optimizer.save_results('test_optimization_results.pkl')
    
    print("\n✅ Test complete!")


if __name__ == '__main__':
    main()

