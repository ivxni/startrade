#!/usr/bin/env python3
"""
Optimized Training Script
Uses best features and hyperparameters from optimization
"""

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
print(f"\nUsing {feature_config['n_features']} selected features")
print(f"Using optimized hyperparameters (MAE: {hyperparam_config['best_mae']:.2f} pips)")
print("="*80)

# Create trainer with optimized config
trainer = ProfessionalModelTrainer()

# Update config with optimized hyperparameters
trainer.config.update(hyperparam_config['parameters'])

# Train with walk-forward validation
symbols = ['EURUSD', 'GBPUSD', 'USDCAD', 'AUDUSD', 'NZDUSD']

for symbol in symbols:
    print(f"\n{'='*80}")
    print(f"TRAINING: {symbol}")
    print('='*80)
    
    results = trainer.walk_forward_train(
        symbol=symbol,
        timeframe='1h',
        save_models=True
    )
    
    if results:
        print(f"\n✅ {symbol} completed!")
        print(f"   MAE: {results['mae']:.2f} pips")
        print(f"   Dir Acc: {results['directional_accuracy']:.1f}%")
    else:
        print(f"\n❌ {symbol} failed!")

print("\n" + "="*80)
print("🎉 OPTIMIZED TRAINING COMPLETE!")
print("="*80)
