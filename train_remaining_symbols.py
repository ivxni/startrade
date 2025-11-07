"""
TRAIN REMAINING SYMBOLS - Automatic Batch Training
===================================================

Trainiert automatisch alle Symbole die noch fehlen!
"""

import logging
from train_ultra_light import UltraLightTrainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_trained_symbols():
    """Check which symbols are already trained"""
    import os
    from pathlib import Path
    
    trained = set()
    
    # Check walk_forward models
    wf_dir = Path('models/walk_forward')
    if wf_dir.exists():
        for subdir in wf_dir.iterdir():
            if subdir.is_dir():
                symbol = subdir.name.replace('_1h', '')
                trained.add(symbol)
    
    # Check lightweight models
    lw_dir = Path('models/lightweight')
    if lw_dir.exists():
        for subdir in lw_dir.iterdir():
            if subdir.is_dir():
                symbol = subdir.name.replace('_1h', '')
                trained.add(symbol)
    
    # Check ultra_light models
    ul_dir = Path('models/ultra_light')
    if ul_dir.exists():
        for subdir in ul_dir.iterdir():
            if subdir.is_dir():
                symbol = subdir.name.replace('_1h', '')
                trained.add(symbol)
    
    return trained


def main():
    print("="*80)
    print("BATCH TRAINING - REMAINING SYMBOLS")
    print("="*80)
    print()
    
    # All symbols
    all_symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'XAUUSD']
    
    # Check what's trained
    trained = check_trained_symbols()
    remaining = [s for s in all_symbols if s not in trained]
    
    print("ALREADY TRAINED:")
    for sym in trained:
        print(f"  [DONE] {sym}")
    print()
    
    print("REMAINING TO TRAIN:")
    for sym in remaining:
        print(f"  [TODO] {sym}")
    print()
    
    if not remaining:
        print("[SUCCESS] ALL SYMBOLS ALREADY TRAINED!")
        return
    
    print(f"Will train {len(remaining)} symbols using ULTRA-LIGHT mode")
    print(f"Estimated time: ~{len(remaining) * 20} minutes")
    print()
    
    confirm = input("Start batch training? (Y/n): ").strip().lower()
    if confirm and confirm not in ['y', 'yes', 'ja']:
        print("[CANCELLED]")
        return
    
    print()
    print("="*80)
    print("STARTING BATCH TRAINING...")
    print("="*80)
    print()
    
    # Train each symbol
    trainer = UltraLightTrainer()
    results = []
    
    for i, symbol in enumerate(remaining, 1):
        print()
        print("="*80)
        print(f"[{i}/{len(remaining)}] TRAINING: {symbol}")
        print("="*80)
        print()
        
        try:
            result = trainer.train_xgboost_only(symbol, '1h')
            results.append({
                'symbol': symbol,
                'status': 'SUCCESS',
                'mae': result['avg_mae'],
                'r2': result['avg_r2'],
                'dir_acc': result['avg_directional_accuracy']
            })
            
            print()
            print(f"[SUCCESS] {symbol} DONE!")
            print(f"   MAE: {result['avg_mae']:.2f} pips")
            print(f"   R2: {result['avg_r2']:.3f}")
            print(f"   Dir Acc: {result['avg_directional_accuracy']:.1f}%")
            print()
            
        except Exception as e:
            logger.error(f"Failed to train {symbol}: {e}")
            results.append({
                'symbol': symbol,
                'status': 'FAILED',
                'error': str(e)
            })
            print()
            print(f"[FAILED] {symbol}: {e}")
            print()
    
    # Final summary
    print()
    print("="*80)
    print("BATCH TRAINING COMPLETE!")
    print("="*80)
    print()
    
    success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
    fail_count = len(results) - success_count
    
    print(f"Success: {success_count}/{len(results)}")
    print(f"Failed: {fail_count}/{len(results)}")
    print()
    
    if success_count > 0:
        print("SUCCESSFUL TRAININGS:")
        for r in results:
            if r['status'] == 'SUCCESS':
                print(f"  [OK] {r['symbol']:8s} - MAE: {r['mae']:5.2f} pips | R2: {r['r2']:5.3f} | Dir: {r['dir_acc']:5.1f}%")
        print()
    
    if fail_count > 0:
        print("FAILED TRAININGS:")
        for r in results:
            if r['status'] == 'FAILED':
                print(f"  [ERROR] {r['symbol']:8s} - {r.get('error', 'Unknown error')}")
        print()
    
    print("="*80)
    print("DONE!")
    print("="*80)


if __name__ == '__main__':
    main()

