"""
Start Hyperparameter Optimization after checking prerequisites
"""

import time
import logging
from pathlib import Path
from optimize_hyperparameters import main as run_optimization

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def wait_for_feature_selection(max_wait_seconds=900):  # 15 minutes max
    """
    Wait for feature selection to complete
    
    Args:
        max_wait_seconds: Maximum time to wait
        
    Returns:
        True if completed, False if timeout
    """
    logger.info("="*80)
    logger.info("WAITING FOR FEATURE SELECTION TO COMPLETE...")
    logger.info("="*80)
    
    start_time = time.time()
    
    while time.time() - start_time < max_wait_seconds:
        csv_files = list(Path('.').glob('feature_importance_*.csv'))
        
        if csv_files:
            logger.info("\n✅ Feature Selection complete!")
            logger.info(f"   Found: {csv_files[0]}")
            return True
        
        elapsed = int(time.time() - start_time)
        logger.info(f"\r⏳ Waiting... ({elapsed}s elapsed)", end='')
        time.sleep(10)  # Check every 10 seconds
    
    logger.info("\n⚠️ Timeout waiting for feature selection")
    return False


if __name__ == '__main__':
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           HYPERPARAMETER OPTIMIZATION STARTER                ║
    ║                                                              ║
    ║  This will wait for feature selection to finish, then        ║
    ║  start hyperparameter optimization.                          ║
    ║                                                              ║
    ║  Duration: ~3-5 hours                                        ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check if feature selection is already done
    csv_files = list(Path('.').glob('feature_importance_*.csv'))
    
    if not csv_files:
        logger.info("\n⏳ Feature selection not complete yet. Waiting...")
        if not wait_for_feature_selection():
            logger.error("\n❌ Feature selection didn't complete in time.")
            logger.info("   You can manually start optimization later with:")
            logger.info("   python optimize_hyperparameters.py")
            exit(1)
    else:
        logger.info("\n✅ Feature selection already complete!")
        logger.info(f"   Using: {csv_files[0]}")
    
    logger.info("\n" + "="*80)
    logger.info("STARTING HYPERPARAMETER OPTIMIZATION")
    logger.info("="*80)
    logger.info("\n⚠️ This will take 3-5 hours!")
    logger.info("   You can close this window - it will run in background")
    logger.info("\n" + "="*80 + "\n")
    
    # Start optimization
    run_optimization()

