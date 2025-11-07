"""
Hyperparameter Optimization with Optuna
Uses Walk-Forward Validation to find optimal parameters
"""

import optuna
import numpy as np
import pandas as pd
import logging
from typing import Dict
from train_professional_models import ProfessionalModelTrainer
from src.models.ensemble_model import AdvancedEnsembleModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HyperparameterOptimizer:
    """
    Optimize ML model hyperparameters using Optuna
    """
    
    def __init__(self, symbol: str = 'EURUSD', timeframe: str = '1h'):
        self.symbol = symbol
        self.timeframe = timeframe
        self.trainer = ProfessionalModelTrainer()
        
    def objective(self, trial: optuna.Trial) -> float:
        """
        Optuna objective function to minimize
        
        Args:
            trial: Optuna trial object
            
        Returns:
            MAE score (lower is better)
        """
        logger.info("\n" + "="*80)
        logger.info(f"TRIAL {trial.number}")
        logger.info("="*80)
        
        # Suggest hyperparameters
        config = {
            # XGBoost params
            'xgb_n_estimators': trial.suggest_int('xgb_n_estimators', 50, 300, step=50),
            'xgb_max_depth': trial.suggest_int('xgb_max_depth', 3, 10),
            'xgb_learning_rate': trial.suggest_float('xgb_learning_rate', 0.01, 0.3, log=True),
            'xgb_subsample': trial.suggest_float('xgb_subsample', 0.6, 1.0),
            'xgb_colsample_bytree': trial.suggest_float('xgb_colsample_bytree', 0.6, 1.0),
            
            # RandomForest params
            'rf_n_estimators': trial.suggest_int('rf_n_estimators', 50, 300, step=50),
            'rf_max_depth': trial.suggest_int('rf_max_depth', 5, 30),
            'rf_min_samples_split': trial.suggest_int('rf_min_samples_split', 2, 20),
            'rf_min_samples_leaf': trial.suggest_int('rf_min_samples_leaf', 1, 10),
            
            # GradientBoosting params
            'gb_n_estimators': trial.suggest_int('gb_n_estimators', 50, 300, step=50),
            'gb_max_depth': trial.suggest_int('gb_max_depth', 3, 10),
            'gb_learning_rate': trial.suggest_float('gb_learning_rate', 0.01, 0.3, log=True),
            
            # LSTM params
            'lstm_hidden_size': trial.suggest_categorical('lstm_hidden_size', [32, 64, 128]),
            'lstm_num_layers': trial.suggest_int('lstm_num_layers', 1, 3),
            'lstm_dropout': trial.suggest_float('lstm_dropout', 0.0, 0.5),
            'lstm_learning_rate': trial.suggest_float('lstm_learning_rate', 0.0001, 0.01, log=True),
            
            # Feature engineering params
            'feature_lookback': trial.suggest_int('feature_lookback', 10, 50, step=10),
            'forecast_horizon': trial.suggest_int('forecast_horizon', 1, 5),
        }
        
        logger.info("\nTrying hyperparameters:")
        for key, value in config.items():
            logger.info(f"  {key}: {value}")
        
        try:
            # Update trainer config
            self.trainer.config.update(config)
            self.trainer.forecast_horizon = config['forecast_horizon']
            
            # Train with walk-forward (use only 5 windows for speed)
            self.trainer.train_window_months = 6
            self.trainer.test_window_months = 1
            self.trainer.step_months = 2  # Larger steps = fewer windows
            
            results = self.trainer.walk_forward_train(
                symbol=self.symbol,
                timeframe=self.timeframe,
                save_models=False  # Don't save during optimization
            )
            
            if results is None:
                return float('inf')  # Failed trial
            
            # Return average MAE (lower is better)
            mae = results['mae']
            logger.info(f"\n✅ Trial {trial.number} completed: MAE = {mae:.2f} pips")
            
            return mae
            
        except Exception as e:
            logger.error(f"\n❌ Trial {trial.number} failed: {e}")
            return float('inf')
    
    def optimize(self, n_trials: int = 50) -> Dict:
        """
        Run hyperparameter optimization
        
        Args:
            n_trials: Number of trials to run
            
        Returns:
            Best hyperparameters
        """
        logger.info("\n" + "="*80)
        logger.info("HYPERPARAMETER OPTIMIZATION")
        logger.info("="*80)
        logger.info(f"Symbol: {self.symbol}")
        logger.info(f"Timeframe: {self.timeframe}")
        logger.info(f"Trials: {n_trials}")
        logger.info("="*80 + "\n")
        
        # Create Optuna study
        study = optuna.create_study(
            direction='minimize',  # Minimize MAE
            sampler=optuna.samplers.TPESampler(seed=42),
            pruner=optuna.pruners.MedianPruner()
        )
        
        # Run optimization
        study.optimize(self.objective, n_trials=n_trials, show_progress_bar=True)
        
        # Results
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZATION COMPLETE!")
        logger.info("="*80)
        logger.info(f"\nBest MAE: {study.best_value:.2f} pips")
        logger.info(f"Best Trial: #{study.best_trial.number}")
        logger.info("\nBest Hyperparameters:")
        for key, value in study.best_params.items():
            logger.info(f"  {key}: {value}")
        
        # Save results
        results = {
            'best_mae': study.best_value,
            'best_params': study.best_params,
            'best_trial': study.best_trial.number,
            'study': study
        }
        
        # Save to CSV
        df = study.trials_dataframe()
        df.to_csv(f'optimization_results_{self.symbol}_{self.timeframe}.csv', index=False)
        logger.info(f"\n📄 Results saved to: optimization_results_{self.symbol}_{self.timeframe}.csv")
        
        # Plot optimization history (if plotly available)
        try:
            import plotly
            fig1 = optuna.visualization.plot_optimization_history(study)
            fig1.write_html(f'optimization_history_{self.symbol}_{self.timeframe}.html')
            
            fig2 = optuna.visualization.plot_param_importances(study)
            fig2.write_html(f'param_importances_{self.symbol}_{self.timeframe}.html')
            
            logger.info(f"📊 Visualizations saved!")
        except ImportError:
            logger.info("⚠️ Install plotly for visualizations: pip install plotly")
        
        return results


def main():
    """
    Run hyperparameter optimization
    """
    # Configuration
    SYMBOL = 'EURUSD'
    TIMEFRAME = '1h'
    N_TRIALS = 30  # Start with 30 trials (~3-4 hours)
    
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           HYPERPARAMETER OPTIMIZATION WITH OPTUNA            ║
    ║                                                              ║
    ║  This will test different parameter combinations to find     ║
    ║  the optimal configuration for your trading models.          ║
    ║                                                              ║
    ║  Expected duration: ~3-5 hours for 30 trials                ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Run optimization
    optimizer = HyperparameterOptimizer(symbol=SYMBOL, timeframe=TIMEFRAME)
    results = optimizer.optimize(n_trials=N_TRIALS)
    
    logger.info("\n" + "="*80)
    logger.info("🎉 OPTIMIZATION DONE!")
    logger.info("="*80)
    logger.info(f"\n✨ Best MAE achieved: {results['best_mae']:.2f} pips")
    logger.info(f"\n📋 Next steps:")
    logger.info(f"  1. Update your config with the best parameters")
    logger.info(f"  2. Retrain models with optimized settings")
    logger.info(f"  3. Backtest on different market conditions")
    logger.info("\n" + "="*80)


if __name__ == '__main__':
    main()

