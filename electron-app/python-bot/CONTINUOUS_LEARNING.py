import os
import sys
import time
import subprocess
import logging
from datetime import datetime, timedelta
import shutil

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("continuous_learning.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("ContinuousLearner")

# Paths
BOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BOT_DIR, "models", "production")
TRAINING_SCRIPT = "TRAIN_ULTIMATE_V4.py"
PYTHON_EXEC = sys.executable

def get_model_age_hours():
    """Check how old the current models are"""
    if not os.path.exists(MODELS_DIR):
        return 9999
    
    # Check modification time of a key file (e.g. EURUSD/xgboost.pkl or similar)
    # We look for ANY model file to judge age
    newest_time = 0
    for root, dirs, files in os.walk(MODELS_DIR):
        for file in files:
            if file.endswith(".pkl") or file.endswith(".json"):
                path = os.path.join(root, file)
                mtime = os.path.getmtime(path)
                if mtime > newest_time:
                    newest_time = mtime
    
    if newest_time == 0:
        return 9999
        
    age_seconds = time.time() - newest_time
    return age_seconds / 3600

def is_weekend():
    """Check if it's weekend (Saturday or Sunday)"""
    weekday = datetime.now().weekday()
    return weekday >= 5  # 5=Saturday, 6=Sunday

def run_training():
    """Execute the training script"""
    logger.info("[START] STARTING TRAINING SESSION...")
    
    start_time = time.time()
    
    try:
        # Run training script as subprocess
        # We assume the training script saves directly to models/production
        cmd = [PYTHON_EXEC, TRAINING_SCRIPT]
        
        # We redirect output to a separate log file to keep console clean
        with open("training_session.log", "w", encoding='utf-8') as f:
            process = subprocess.Popen(
                cmd, 
                cwd=BOT_DIR,
                stdout=f,
                stderr=subprocess.STDOUT
            )
            
            logger.info(f"Training started (PID: {process.pid}). This may take 1-2 hours.")
            return_code = process.wait()
            
        duration = (time.time() - start_time) / 60
        
        if return_code == 0:
            logger.info(f"[SUCCESS] TRAINING COMPLETE! Duration: {duration:.1f} minutes.")
            logger.info("New models should be in place. The trading bot will load them on next restart/scan.")
            return True
        else:
            logger.error(f"[ERROR] TRAINING FAILED with code {return_code}. Check training_session.log for details.")
            return False
            
    except Exception as e:
        logger.error(f"[ERROR] Critical error during training execution: {e}")
        return False

def main():
    logger.info("[BRAIN] STARTRADE CONTINUOUS LEARNER STARTED")
    logger.info("=========================================")
    logger.info(f"Monitoring models in: {MODELS_DIR}")
    
    # Configuration
    MAX_MODEL_AGE_HOURS = 24 * 3  # Retrain every 3 days max
    FORCE_WEEKEND_TRAINING = True # Always retrain on weekends
    
    while True:
        try:
            now = datetime.now()
            age_hours = get_model_age_hours()
            
            logger.info(f"Model Age: {age_hours:.1f} hours")
            
            should_train = False
            reason = ""
            
            if age_hours > MAX_MODEL_AGE_HOURS:
                should_train = True
                reason = f"Models are too old (> {MAX_MODEL_AGE_HOURS}h)"
            
            elif FORCE_WEEKEND_TRAINING and is_weekend():
                # On weekends, check if we already trained TODAY
                # If models are fresh (< 12h), don't retrain continuously on Saturday
                if age_hours > 12:
                    should_train = True
                    reason = "Weekend Deep Learning Session"
            
            if should_train:
                logger.info(f"[TRIGGER] Triggering Training: {reason}")
                success = run_training()
                if success:
                    logger.info("Sleeping for 12 hours before next check...")
                    time.sleep(12 * 3600) 
                else:
                    logger.warning("Training failed. Retrying in 1 hour...")
                    time.sleep(3600)
            else:
                logger.info("Models are fresh. Next check in 1 hour.")
                time.sleep(3600) # Check every hour
                
        except KeyboardInterrupt:
            logger.info("Continuous Learner stopped by user.")
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}")
            time.sleep(300)

if __name__ == "__main__":
    main()
