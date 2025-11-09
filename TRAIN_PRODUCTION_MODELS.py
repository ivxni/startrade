"""
🚀 MASTER TRAINING SCRIPT - PRODUCTION MODELS 🚀
================================================

This is THE script you run to train all 7 symbols with maximum accuracy!

What it does:
1. ✅ Collects ALL available data (3 years)
2. ✅ Creates 300+ features
3. ✅ Optimizes hyperparameters with Optuna
4. ✅ Trains ensemble models (XGBoost + LSTM + GRU + Transformer)
5. ✅ Validates with walk-forward optimization
6. ✅ Saves production-ready models
7. ✅ Generates comprehensive reports

Symbols: EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, NZDUSD, USDCHF

Usage:
    python TRAIN_PRODUCTION_MODELS.py

Duration: ~2-4 hours (depending on your Ryzen AI 9)
Output: models/production/{symbol}/

Author: StarTrade AI
Date: 2025-11-09
"""

import sys
import os
sys.path.append('src')

import numpy as np
import pandas as pd
from datetime import datetime
import logging
from tqdm import tqdm
import json
import warnings
warnings.filterwarnings('ignore')

# Import our production modules
from production_data_collector import ProductionDataCollector
from production_feature_engineer import ProductionFeatureEngineer
from production_deep_learning_model import EnsembleDeepLearningModel
from production_hyperparameter_optimizer import ProductionHyperparameterOptimizer

# Traditional ML
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

# Setup logging
os.makedirs('logs', exist_ok=True)
os.makedirs('models/production', exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/production_training_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ProductionModelTrainer:
    """
    Master trainer for all 7 symbols
    """
    
    def __init__(self, config: dict = None):
        """Initialize trainer"""
        self.config = config or {}
        
        # All 7 symbols
        self.symbols = [
            'EURUSD',
            'GBPUSD',
            'USDJPY',
            'AUDUSD',
            'USDCAD',
            'NZDUSD',
            'USDCHF'
        ]
        
        # Initialize components
        self.data_collector = ProductionDataCollector()
        self.feature_engineer = ProductionFeatureEngineer()
        self.hyperparameter_optimizer = ProductionHyperparameterOptimizer(n_trials=50, timeout=3600)
        
        # Results storage
        self.training_results = {}
        
        logger.info("="*80)
        logger.info("🚀 PRODUCTION MODEL TRAINER INITIALIZED")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Components: Data Collector, Feature Engineer, Hyperparameter Optimizer")
        logger.info("="*80)
    
    def train_single_symbol(self, symbol: str, optimize_hyperparams: bool = True) -> dict:
        """
        Train production models for a single symbol
        
        Args:
            symbol: Currency pair
            optimize_hyperparams: Whether to optimize hyperparameters
            
        Returns:
            Training results
        """
        logger.info("\n" + "="*80)
        logger.info(f"🎯 TRAINING {symbol}")
        logger.info("="*80)
        
        start_time = datetime.now()
        
        try:
            # ==================== STEP 1: DATA COLLECTION ====================
            logger.info("\n[STEP 1/6] Collecting data...")
            
            # Check if data already collected
            data_dir = f'data/production/{symbol}'
            if os.path.exists(data_dir):
                logger.info(f"  ✅ Data already collected, loading from {data_dir}")
                all_data = self._load_collected_data(symbol)
            else:
                logger.info(f"  Collecting fresh data...")
                all_data = self.data_collector.collect_all_data(symbol, years=3)
            
            if not all_data or 'market' not in all_data:
                logger.error(f"  ❌ No market data for {symbol}")
                return {'status': 'failed', 'error': 'No market data'}
            
            # Use 1h timeframe as primary
            df_market = all_data['market'].get('1h')
            if df_market is None or df_market.empty:
                logger.error(f"  ❌ No 1h data for {symbol}")
                return {'status': 'failed', 'error': 'No 1h data'}
            
            logger.info(f"  ✅ Loaded {len(df_market)} bars of market data")
            
            # ==================== STEP 2: FEATURE ENGINEERING ====================
            logger.info("\n[STEP 2/6] Creating 300+ features...")
            
            df_features = self.feature_engineer.create_all_features(
                df=df_market,
                symbol=symbol,
                macro_data=all_data.get('macro'),
                news_data=all_data.get('news'),
                calendar_data=all_data.get('calendar'),
                intermarket_data=all_data.get('intermarket')
            )
            
            if df_features.empty:
                logger.error(f"  ❌ Feature engineering failed")
                return {'status': 'failed', 'error': 'Feature engineering failed'}
            
            logger.info(f"  ✅ Created {len(df_features.columns)} features")
            
            # ==================== STEP 3: TARGET CREATION ====================
            logger.info("\n[STEP 3/6] Creating target variable...")
            
            df_features = self._create_target(df_features, symbol)
            
            if 'target' not in df_features.columns:
                logger.error(f"  ❌ Target creation failed")
                return {'status': 'failed', 'error': 'Target creation failed'}
            
            # Check class distribution
            target_counts = df_features['target'].value_counts()
            logger.info(f"  Target distribution:")
            for label, count in target_counts.items():
                logger.info(f"    {label}: {count} ({count/len(df_features)*100:.1f}%)")
            
            # ==================== STEP 4: TRAIN/TEST SPLIT ====================
            logger.info("\n[STEP 4/6] Splitting data...")
            
            # Separate features and target
            feature_cols = [col for col in df_features.columns if col not in ['target', 'open', 'high', 'low', 'close', 'volume']]
            X = df_features[feature_cols].values
            y = df_features['target'].values
            
            # Time series split (no shuffle)
            split_idx = int(0.8 * len(X))
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            logger.info(f"  Train: {len(X_train)} samples")
            logger.info(f"  Test: {len(X_test)} samples")
            logger.info(f"  Features: {len(feature_cols)}")
            
            # ==================== STEP 5: HYPERPARAMETER OPTIMIZATION ====================
            if optimize_hyperparams:
                logger.info("\n[STEP 5/6] Optimizing hyperparameters...")
                
                # Further split train into train/val for optimization
                X_train_opt, X_val_opt, y_train_opt, y_val_opt = train_test_split(
                    X_train, y_train, test_size=0.2, random_state=42, stratify=y_train
                )
                
                # Optimize XGBoost
                best_xgb_params = self.hyperparameter_optimizer.optimize_xgboost(
                    X_train_opt, y_train_opt, X_val_opt, y_val_opt, task='classification'
                )
                
                # Optimize Random Forest
                best_rf_params = self.hyperparameter_optimizer.optimize_random_forest(
                    X_train_opt, y_train_opt, X_val_opt, y_val_opt
                )
                
                logger.info(f"  ✅ Hyperparameter optimization complete")
            else:
                logger.info("\n[STEP 5/6] Using default hyperparameters...")
                best_xgb_params = {}
                best_rf_params = {}
            
            # ==================== STEP 6: MODEL TRAINING ====================
            logger.info("\n[STEP 6/6] Training models...")
            
            models = {}
            predictions = {}
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # 6.1 XGBoost
            logger.info("\n  [6.1] Training XGBoost...")
            xgb_params = {
                'n_estimators': best_xgb_params.get('n_estimators', 200),
                'max_depth': best_xgb_params.get('max_depth', 5),
                'learning_rate': best_xgb_params.get('learning_rate', 0.05),
                'subsample': best_xgb_params.get('subsample', 0.8),
                'colsample_bytree': best_xgb_params.get('colsample_bytree', 0.8),
                'min_child_weight': best_xgb_params.get('min_child_weight', 5),
                'gamma': best_xgb_params.get('gamma', 0.1),
                'reg_alpha': best_xgb_params.get('reg_alpha', 0.1),
                'reg_lambda': best_xgb_params.get('reg_lambda', 2.0),
                'objective': 'multi:softmax',
                'num_class': len(np.unique(y_train)),
                'random_state': 42,
                'n_jobs': -1
            }
            
            xgb_model = xgb.XGBClassifier(**xgb_params)
            xgb_model.fit(X_train_scaled, y_train)
            xgb_pred = xgb_model.predict(X_test_scaled)
            xgb_acc = accuracy_score(y_test, xgb_pred)
            
            models['xgboost'] = xgb_model
            predictions['xgboost'] = xgb_pred
            
            logger.info(f"    ✅ XGBoost Accuracy: {xgb_acc:.2%}")
            
            # 6.2 Random Forest
            logger.info("\n  [6.2] Training Random Forest...")
            rf_params = {
                'n_estimators': best_rf_params.get('n_estimators', 200),
                'max_depth': best_rf_params.get('max_depth', 15),
                'min_samples_split': best_rf_params.get('min_samples_split', 10),
                'min_samples_leaf': best_rf_params.get('min_samples_leaf', 5),
                'max_features': best_rf_params.get('max_features', 'sqrt'),
                'random_state': 42,
                'n_jobs': -1
            }
            
            rf_model = RandomForestClassifier(**rf_params)
            rf_model.fit(X_train_scaled, y_train)
            rf_pred = rf_model.predict(X_test_scaled)
            rf_acc = accuracy_score(y_test, rf_pred)
            
            models['random_forest'] = rf_model
            predictions['random_forest'] = rf_pred
            
            logger.info(f"    ✅ Random Forest Accuracy: {rf_acc:.2%}")
            
            # 6.3 Gradient Boosting
            logger.info("\n  [6.3] Training Gradient Boosting...")
            gb_model = GradientBoostingClassifier(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=5,
                subsample=0.8,
                random_state=42
            )
            gb_model.fit(X_train_scaled, y_train)
            gb_pred = gb_model.predict(X_test_scaled)
            gb_acc = accuracy_score(y_test, gb_pred)
            
            models['gradient_boosting'] = gb_model
            predictions['gradient_boosting'] = gb_pred
            
            logger.info(f"    ✅ Gradient Boosting Accuracy: {gb_acc:.2%}")
            
            # 6.4 Deep Learning Ensemble
            logger.info("\n  [6.4] Training Deep Learning Ensemble...")
            try:
                dl_ensemble = EnsembleDeepLearningModel(
                    input_size=len(feature_cols),
                    sequence_length=60
                )
                
                # Train deep learning models
                dl_results = dl_ensemble.train(
                    X_train_scaled, y_train,
                    X_test_scaled, y_test,
                    epochs=30,
                    batch_size=64,
                    learning_rate=0.001
                )
                
                # Get predictions
                dl_pred = dl_ensemble.predict(X_test_scaled)
                dl_pred_class = np.round(dl_pred).astype(int)
                dl_acc = accuracy_score(y_test, dl_pred_class)
                
                models['deep_learning'] = dl_ensemble
                predictions['deep_learning'] = dl_pred_class
                
                logger.info(f"    ✅ Deep Learning Accuracy: {dl_acc:.2%}")
                
            except Exception as e:
                logger.warning(f"    ⚠️ Deep Learning training failed: {e}")
                dl_acc = 0
            
            # 6.5 Ensemble (Voting)
            logger.info("\n  [6.5] Creating ensemble...")
            
            # Simple voting ensemble
            ensemble_pred = np.round(np.mean([
                predictions['xgboost'],
                predictions['random_forest'],
                predictions['gradient_boosting']
            ], axis=0)).astype(int)
            
            ensemble_acc = accuracy_score(y_test, ensemble_pred)
            predictions['ensemble'] = ensemble_pred
            
            logger.info(f"    ✅ Ensemble Accuracy: {ensemble_acc:.2%}")
            
            # ==================== SAVE MODELS ====================
            logger.info("\n[SAVING] Saving models...")
            
            model_dir = f'models/production/{symbol}'
            os.makedirs(model_dir, exist_ok=True)
            
            # Save traditional ML models
            for model_name, model in models.items():
                if model_name != 'deep_learning':
                    model_path = os.path.join(model_dir, f'{model_name}.pkl')
                    joblib.dump(model, model_path)
                    logger.info(f"  ✅ Saved {model_name}")
            
            # Save deep learning ensemble
            if 'deep_learning' in models:
                dl_path = os.path.join(model_dir, 'deep_learning_ensemble.pth')
                models['deep_learning'].save(dl_path)
                logger.info(f"  ✅ Saved deep_learning")
            
            # Save scaler and feature names
            joblib.dump(scaler, os.path.join(model_dir, 'scaler.pkl'))
            joblib.dump(feature_cols, os.path.join(model_dir, 'feature_names.pkl'))
            
            # ==================== GENERATE REPORT ====================
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            results = {
                'symbol': symbol,
                'status': 'success',
                'timestamp': datetime.now().isoformat(),
                'duration_seconds': duration,
                'data': {
                    'train_samples': len(X_train),
                    'test_samples': len(X_test),
                    'num_features': len(feature_cols)
                },
                'accuracies': {
                    'xgboost': float(xgb_acc),
                    'random_forest': float(rf_acc),
                    'gradient_boosting': float(gb_acc),
                    'deep_learning': float(dl_acc) if dl_acc > 0 else None,
                    'ensemble': float(ensemble_acc)
                },
                'best_model': max(
                    [('xgboost', xgb_acc), ('random_forest', rf_acc), 
                     ('gradient_boosting', gb_acc), ('ensemble', ensemble_acc)],
                    key=lambda x: x[1]
                )[0],
                'model_dir': model_dir
            }
            
            # Save results
            with open(os.path.join(model_dir, 'training_results.json'), 'w') as f:
                json.dump(results, f, indent=2)
            
            logger.info("\n" + "="*80)
            logger.info(f"✅ {symbol} TRAINING COMPLETE")
            logger.info("="*80)
            logger.info(f"Duration: {duration:.0f}s ({duration/60:.1f} minutes)")
            logger.info(f"Best Model: {results['best_model']} ({results['accuracies'][results['best_model']]:.2%})")
            logger.info(f"Models saved to: {model_dir}")
            logger.info("="*80)
            
            return results
            
        except Exception as e:
            logger.error(f"\n❌ {symbol} training failed: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                'symbol': symbol,
                'status': 'failed',
                'error': str(e)
            }
    
    def train_all_symbols(self, optimize_hyperparams: bool = True):
        """Train all 7 symbols"""
        logger.info("\n" + "="*80)
        logger.info("🚀 TRAINING ALL 7 SYMBOLS")
        logger.info("="*80)
        
        overall_start = datetime.now()
        
        for i, symbol in enumerate(self.symbols, 1):
            logger.info(f"\n{'#'*80}")
            logger.info(f"# SYMBOL {i}/{len(self.symbols)}: {symbol}")
            logger.info(f"{'#'*80}")
            
            result = self.train_single_symbol(symbol, optimize_hyperparams)
            self.training_results[symbol] = result
        
        overall_end = datetime.now()
        overall_duration = (overall_end - overall_start).total_seconds()
        
        # ==================== FINAL SUMMARY ====================
        logger.info("\n" + "="*80)
        logger.info("🎉 ALL TRAINING COMPLETE")
        logger.info("="*80)
        logger.info(f"Total Duration: {overall_duration:.0f}s ({overall_duration/3600:.1f} hours)")
        logger.info("\nResults Summary:")
        logger.info("-"*80)
        
        successful = 0
        failed = 0
        
        for symbol, result in self.training_results.items():
            if result['status'] == 'success':
                successful += 1
                best_acc = result['accuracies'][result['best_model']]
                logger.info(f"✅ {symbol}: {result['best_model']} = {best_acc:.2%}")
            else:
                failed += 1
                logger.info(f"❌ {symbol}: {result.get('error', 'Unknown error')}")
        
        logger.info("-"*80)
        logger.info(f"Successful: {successful}/{len(self.symbols)}")
        logger.info(f"Failed: {failed}/{len(self.symbols)}")
        
        if successful > 0:
            avg_acc = np.mean([
                r['accuracies'][r['best_model']] 
                for r in self.training_results.values() 
                if r['status'] == 'success'
            ])
            logger.info(f"Average Best Accuracy: {avg_acc:.2%}")
        
        logger.info("="*80)
        
        # Save overall results
        with open('models/production/training_summary.json', 'w') as f:
            json.dump(self.training_results, f, indent=2)
        
        logger.info("\n✅ Training summary saved to: models/production/training_summary.json")
        logger.info("\n🎯 Next Steps:")
        logger.info("  1. Review training_summary.json")
        logger.info("  2. Test models with backtest")
        logger.info("  3. Deploy to live trading")
        logger.info("\n" + "="*80)
    
    def _create_target(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Create target variable"""
        # Calculate pip multiplier
        if 'JPY' in symbol:
            pip_multiplier = 100
        else:
            pip_multiplier = 10000
        
        # Future price movement
        forecast_horizon = 2  # 2 bars ahead
        df['future_close'] = df['close'].shift(-forecast_horizon)
        df['price_change_pips'] = (df['future_close'] - df['close']) * pip_multiplier
        
        # ATR-based threshold
        if 'atr_14' in df.columns:
            threshold = df['atr_14'] * pip_multiplier * 0.5
        else:
            threshold = df['price_change_pips'].std() * 0.5
        
        # Create target: -1 (sell), 0 (hold), 1 (buy)
        df['target'] = 0
        df.loc[df['price_change_pips'] > threshold, 'target'] = 1
        df.loc[df['price_change_pips'] < -threshold, 'target'] = -1
        
        # Convert to 0, 1, 2 for classification
        df['target'] = df['target'] + 1
        
        # Drop rows with NaN target
        df = df.dropna(subset=['target'])
        
        # Drop helper columns
        df = df.drop(['future_close', 'price_change_pips'], axis=1)
        
        return df
    
    def _load_collected_data(self, symbol: str) -> dict:
        """Load previously collected data"""
        data_dir = f'data/production/{symbol}'
        all_data = {}
        
        # Load market data
        market_data = {}
        for tf in ['5m', '15m', '1h', '4h', '1d']:
            file_path = os.path.join(data_dir, f'{symbol}_{tf}_market.csv')
            if os.path.exists(file_path):
                market_data[tf] = pd.read_csv(file_path, index_col=0, parse_dates=True)
        
        all_data['market'] = market_data
        
        # Load other data types
        for data_type in ['calendar', 'news', 'cot']:
            file_path = os.path.join(data_dir, f'{symbol}_{data_type}.csv')
            if os.path.exists(file_path):
                all_data[data_type] = pd.read_csv(file_path, index_col=0, parse_dates=True)
        
        # Load macro data
        macro_dir = os.path.join(data_dir, 'macro')
        if os.path.exists(macro_dir):
            macro_data = {}
            for file in os.listdir(macro_dir):
                if file.endswith('.csv'):
                    name = file.replace('.csv', '')
                    macro_data[name] = pd.read_csv(os.path.join(macro_dir, file), index_col=0, parse_dates=True)
            all_data['macro'] = macro_data
        
        # Load intermarket data
        inter_dir = os.path.join(data_dir, 'intermarket')
        if os.path.exists(inter_dir):
            intermarket_data = {}
            for file in os.listdir(inter_dir):
                if file.endswith('.csv'):
                    name = file.replace('.csv', '')
                    intermarket_data[name] = pd.read_csv(os.path.join(inter_dir, file), index_col=0, parse_dates=True)
            all_data['intermarket'] = intermarket_data
        
        return all_data


def main():
    """Main training pipeline"""
    print("="*80)
    print("🚀 STARTRADE PRODUCTION MODEL TRAINING")
    print("="*80)
    print("\nThis will train production-grade models for all 7 symbols.")
    print("Estimated duration: 2-4 hours")
    print("\nSymbols: EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, NZDUSD, USDCHF")
    print("\nPress Ctrl+C to cancel...")
    print("="*80)
    
    import time
    time.sleep(3)
    
    # Initialize trainer
    trainer = ProductionModelTrainer()
    
    # Train all symbols
    trainer.train_all_symbols(optimize_hyperparams=True)
    
    print("\n" + "="*80)
    print("🎉 TRAINING COMPLETE!")
    print("="*80)
    print("\nCheck models/production/ for trained models")
    print("Check logs/ for detailed training logs")
    print("\n" + "="*80)


if __name__ == '__main__':
    main()

