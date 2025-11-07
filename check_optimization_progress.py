"""
Check optimization progress in real-time
"""

import time
import os
from pathlib import Path
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def check_feature_selection():
    """Check if feature selection is done"""
    csv_files = list(Path('.').glob('feature_importance_*.csv'))
    if csv_files:
        df = pd.read_csv(csv_files[0])
        logger.info("✅ Feature Selection: COMPLETE")
        logger.info(f"   Found {len(df)} features analyzed")
        logger.info(f"   File: {csv_files[0]}")
        return True
    else:
        logger.info("⏳ Feature Selection: RUNNING...")
        return False


def check_hyperparameter_optimization():
    """Check hyperparameter optimization progress"""
    csv_files = list(Path('.').glob('optimization_results_*.csv'))
    if csv_files:
        df = pd.read_csv(csv_files[0])
        n_trials = len(df)
        best_mae = df['value'].min()
        logger.info(f"⏳ Hyperparameter Optimization: RUNNING")
        logger.info(f"   Trials completed: {n_trials}")
        logger.info(f"   Best MAE so far: {best_mae:.2f} pips")
        logger.info(f"   File: {csv_files[0]}")
        
        if n_trials >= 30:  # Assuming 30 trials target
            logger.info("✅ Hyperparameter Optimization: COMPLETE")
            return True
        return False
    else:
        logger.info("⏳ Hyperparameter Optimization: NOT STARTED")
        return False


def main():
    """
    Monitor optimization progress
    """
    logger.info("="*80)
    logger.info("OPTIMIZATION PROGRESS MONITOR")
    logger.info("="*80)
    logger.info("\nChecking current status...\n")
    
    fs_done = check_feature_selection()
    hp_done = check_hyperparameter_optimization()
    
    logger.info("\n" + "="*80)
    logger.info("STATUS SUMMARY")
    logger.info("="*80)
    
    if fs_done and hp_done:
        logger.info("\n🎉 ALL OPTIMIZATIONS COMPLETE!")
        logger.info("\nNext steps:")
        logger.info("  1. Run: python apply_optimization_results.py")
        logger.info("  2. Run: python train_optimized.py")
    elif fs_done:
        logger.info("\n✅ Feature Selection: Done")
        logger.info("⏳ Hyperparameter Optimization: In Progress")
        logger.info("\nEstimated time remaining: ~3-5 hours")
    else:
        logger.info("\n⏳ Optimizations still running...")
        logger.info("\nEstimated total time:")
        logger.info("  - Feature Selection: ~10 minutes")
        logger.info("  - Hyperparameter Opt: ~3-5 hours")
    
    logger.info("\n" + "="*80)


if __name__ == '__main__':
    main()

