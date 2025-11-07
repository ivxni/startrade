"""
TRAIN SINGLE SYMBOL - Interactive Script
=========================================

Simple script to train a single symbol interactively.
Just run and choose your symbol!
"""

import sys
import os
from train_professional_models import ProfessionalModelTrainer
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    print("="*80)
    print("🎯 PROFESSIONAL ML TRADING BOT - SINGLE SYMBOL TRAINING")
    print("="*80)
    print()
    
    # Available symbols
    available_symbols = [
        'EURUSD',   # Euro / US Dollar
        'GBPUSD',   # British Pound / US Dollar
        'USDJPY',   # US Dollar / Japanese Yen
        'AUDUSD',   # Australian Dollar / US Dollar
        'USDCAD',   # US Dollar / Canadian Dollar
        'NZDUSD',   # New Zealand Dollar / US Dollar
        'XAUUSD',   # Gold / US Dollar
    ]
    
    print("Available Symbols:")
    for i, symbol in enumerate(available_symbols, 1):
        print(f"  {i}. {symbol}")
    print()
    
    # Get user input
    while True:
        choice = input("Enter symbol number (1-7) or symbol name (e.g. GBPUSD): ").strip().upper()
        
        # Check if it's a number
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(available_symbols):
                symbol = available_symbols[idx]
                break
            else:
                print("❌ Invalid number! Please enter 1-7.")
        # Check if it's a symbol name
        elif choice in available_symbols:
            symbol = choice
            break
        else:
            print(f"❌ Invalid input! Please enter a number (1-7) or symbol name.")
    
    print()
    print("="*80)
    print(f"✅ Selected: {symbol}")
    print("="*80)
    print()
    
    # Training configuration
    timeframe = '1h'
    use_walk_forward = True
    
    print(f"Configuration:")
    print(f"  Symbol: {symbol}")
    print(f"  Timeframe: {timeframe}")
    print(f"  Walk-Forward: {use_walk_forward}")
    print()
    
    # Confirm
    confirm = input("Start training? (Y/n): ").strip().lower()
    if confirm and confirm not in ['y', 'yes', 'ja']:
        print("❌ Training cancelled.")
        return
    
    print()
    print("="*80)
    print("🚀 STARTING TRAINING...")
    print("="*80)
    print()
    
    # Initialize trainer
    trainer = ProfessionalModelTrainer()
    
    try:
        if use_walk_forward:
            # Walk-Forward Optimization
            logger.info(f"Starting Walk-Forward training for {symbol}...")
            metrics = trainer.walk_forward_train(symbol, timeframe)
        else:
            # Single model training
            logger.info(f"Starting single model training for {symbol}...")
            metrics = trainer.train_single_model(symbol, timeframe)
        
        if metrics:
            print()
            print("="*80)
            print("✅ TRAINING COMPLETE!")
            print("="*80)
            print()
            print("📊 Results:")
            print(f"  MAE: {metrics['mae']:.2f} pips")
            print(f"  RMSE: {metrics['rmse']:.2f} pips")
            print(f"  Directional Accuracy: {metrics['directional_accuracy']:.1f}%")
            print(f"  R² Score: {metrics['r2']:.3f}")
            if 'num_windows' in metrics:
                print(f"  Walk-Forward Windows: {int(metrics['num_windows'])}")
            print()
            print(f"📁 Models saved to: models/walk_forward/{symbol}_{timeframe}/")
            print()
        else:
            print()
            print("❌ Training failed! Check logs for details.")
            print()
            
    except Exception as e:
        logger.error(f"Training failed: {e}")
        import traceback
        traceback.print_exc()
        print()
        print("❌ An error occurred during training!")
        print()
    
    print("="*80)
    print("DONE!")
    print("="*80)


if __name__ == '__main__':
    main()


