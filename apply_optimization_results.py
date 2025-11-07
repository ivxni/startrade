"""
Apply optimization results to training pipeline
Automatically integrate best features and hyperparameters
"""

import pandas as pd
import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def apply_feature_selection(csv_path: str, top_n: int = 50):
    """
    Load feature selection results and update config
    
    Args:
        csv_path: Path to feature_importance_*.csv
        top_n: Number of top features to use
    """
    logger.info("="*80)
    logger.info("APPLYING FEATURE SELECTION RESULTS")
    logger.info("="*80)
    
    # Load feature importance
    df = pd.read_csv(csv_path)
    df = df.sort_values('avg_importance', ascending=False)
    
    # Get top features
    top_features = df.head(top_n)['feature'].tolist()
    
    logger.info(f"\nSelected {len(top_features)} features from {len(df)} total")
    logger.info(f"Reduction: {(1 - len(top_features)/len(df))*100:.1f}%")
    
    # Display top 10
    logger.info("\nTop 10 Features:")
    for i, feature in enumerate(top_features[:10], 1):
        importance = df[df['feature'] == feature]['avg_importance'].values[0]
        logger.info(f"  {i:2d}. {feature:40s} ({importance:.4f})")
    
    # Save to JSON for easy loading
    config = {
        'selected_features': top_features,
        'n_features': len(top_features),
        'selection_method': 'ensemble_importance',
        'top_n': top_n
    }
    
    with open('selected_features.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    logger.info("\n✅ Saved to: selected_features.json")
    logger.info("\n📋 To use in training:")
    logger.info("   1. Modify AdvancedFeatureEngineer to only create these features")
    logger.info("   2. Or filter features after creation using this list")
    
    return top_features


def apply_hyperparameters(csv_path: str):
    """
    Load Optuna optimization results and display best params
    
    Args:
        csv_path: Path to optimization_results_*.csv
    """
    logger.info("\n" + "="*80)
    logger.info("APPLYING HYPERPARAMETER OPTIMIZATION RESULTS")
    logger.info("="*80)
    
    # Load optimization results
    df = pd.read_csv(csv_path)
    
    # Find best trial
    best_idx = df['value'].idxmin()
    best_trial = df.iloc[best_idx]
    
    logger.info(f"\nBest Trial: #{int(best_trial['number'])}")
    logger.info(f"Best MAE: {best_trial['value']:.2f} pips")
    logger.info(f"Duration: {best_trial['duration'].total_seconds()/60:.1f} minutes")
    
    # Extract parameters
    logger.info("\n📋 OPTIMAL HYPERPARAMETERS:")
    logger.info("\nXGBoost:")
    param_cols = [col for col in df.columns if col.startswith('params_xgb_')]
    for col in param_cols:
        param_name = col.replace('params_', '')
        value = best_trial[col]
        logger.info(f"  {param_name:30s}: {value}")
    
    logger.info("\nRandomForest:")
    param_cols = [col for col in df.columns if col.startswith('params_rf_')]
    for col in param_cols:
        param_name = col.replace('params_', '')
        value = best_trial[col]
        logger.info(f"  {param_name:30s}: {value}")
    
    logger.info("\nGradientBoosting:")
    param_cols = [col for col in df.columns if col.startswith('params_gb_')]
    for col in param_cols:
        param_name = col.replace('params_', '')
        value = best_trial[col]
        logger.info(f"  {param_name:30s}: {value}")
    
    logger.info("\nLSTM:")
    param_cols = [col for col in df.columns if col.startswith('params_lstm_')]
    for col in param_cols:
        param_name = col.replace('params_', '')
        value = best_trial[col]
        logger.info(f"  {param_name:30s}: {value}")
    
    # Save to JSON
    best_params = {}
    for col in df.columns:
        if col.startswith('params_'):
            param_name = col.replace('params_', '')
            best_params[param_name] = best_trial[col]
    
    config = {
        'best_mae': float(best_trial['value']),
        'trial_number': int(best_trial['number']),
        'parameters': best_params
    }
    
    with open('best_hyperparameters.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    logger.info("\n✅ Saved to: best_hyperparameters.json")
    logger.info("\n📋 To use these parameters:")
    logger.info("   Update your config/config.yaml with these values")


def create_training_script_with_optimization():
    """
    Create a training script that uses optimization results
    """
    script = """#!/usr/bin/env python3
\"\"\"
Optimized Training Script
Uses best features and hyperparameters from optimization
\"\"\"

import json
from train_professional_models import ProfessionalModelTrainer

# Load optimization results
with open('selected_features.json', 'r') as f:
    feature_config = json.load(f)

with open('best_hyperparameters.json', 'r') as f:
    hyperparam_config = json.load(f)

print("="*80)
print("TRAINING WITH OPTIMIZED SETTINGS")
print("="*80)
print(f"\\nUsing {feature_config['n_features']} selected features")
print(f"Using optimized hyperparameters (MAE: {hyperparam_config['best_mae']:.2f} pips)")
print("="*80)

# Create trainer with optimized config
trainer = ProfessionalModelTrainer()

# Update config with optimized hyperparameters
trainer.config.update(hyperparam_config['parameters'])

# Train with walk-forward validation
symbols = ['EURUSD', 'GBPUSD', 'USDCAD', 'AUDUSD', 'NZDUSD']

for symbol in symbols:
    print(f"\\n{'='*80}")
    print(f"TRAINING: {symbol}")
    print('='*80)
    
    results = trainer.walk_forward_train(
        symbol=symbol,
        timeframe='1h',
        save_models=True
    )
    
    if results:
        print(f"\\n✅ {symbol} completed!")
        print(f"   MAE: {results['mae']:.2f} pips")
        print(f"   Dir Acc: {results['directional_accuracy']:.1f}%")
    else:
        print(f"\\n❌ {symbol} failed!")

print("\\n" + "="*80)
print("🎉 OPTIMIZED TRAINING COMPLETE!")
print("="*80)
"""
    
    with open('train_optimized.py', 'w', encoding='utf-8') as f:
        f.write(script)
    
    logger.info("\n✅ Created: train_optimized.py")
    logger.info("   Run this after optimization is complete!")


def main():
    """
    Apply all optimization results
    """
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║              APPLY OPTIMIZATION RESULTS                      ║
    ║                                                              ║
    ║  This will integrate feature selection and hyperparameter    ║
    ║  optimization results into your training pipeline.           ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check for feature selection results
    feature_files = list(Path('.').glob('feature_importance_*.csv'))
    if feature_files:
        logger.info(f"\n✅ Found feature selection results: {feature_files[0]}")
        apply_feature_selection(str(feature_files[0]), top_n=50)
    else:
        logger.info("\n⏳ No feature selection results yet. Run feature_selection.py first.")
    
    # Check for hyperparameter optimization results
    optim_files = list(Path('.').glob('optimization_results_*.csv'))
    if optim_files:
        logger.info(f"\n✅ Found optimization results: {optim_files[0]}")
        apply_hyperparameters(str(optim_files[0]))
    else:
        logger.info("\n⏳ No optimization results yet. Run optimize_hyperparameters.py first.")
    
    # Create optimized training script
    create_training_script_with_optimization()
    
    logger.info("\n" + "="*80)
    logger.info("SUMMARY")
    logger.info("="*80)
    logger.info("\nFiles created:")
    logger.info("  - selected_features.json")
    logger.info("  - best_hyperparameters.json")
    logger.info("  - train_optimized.py")
    logger.info("\nNext steps:")
    logger.info("  1. Wait for all optimizations to complete")
    logger.info("  2. Run: python apply_optimization_results.py")
    logger.info("  3. Run: python train_optimized.py")
    logger.info("="*80)


if __name__ == '__main__':
    main()

