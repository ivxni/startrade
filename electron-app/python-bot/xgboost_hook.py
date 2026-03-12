"""
XGBoost Runtime Hook for PyInstaller
Copies xgboost.dll to all candidate paths at runtime
"""
import os
import sys
import shutil

def setup_xgboost():
    """Copy XGBoost DLL to expected locations"""
    # Find the DLL in our bundled location
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        return  # Not frozen, nothing to do
    
    # Source DLL location (where we bundled it)
    source_dll = os.path.join(base_path, 'xgboost', 'lib', 'xgboost.dll')
    
    if not os.path.exists(source_dll):
        # Try alternative location
        source_dll = os.path.join(base_path, 'xgboost.dll')
    
    if not os.path.exists(source_dll):
        print(f"[XGBOOST HOOK] DLL not found at expected locations")
        return
    
    # Target locations XGBoost looks for
    target_dirs = [
        os.path.join(base_path, 'lib'),
        os.path.join(base_path, 'bin'),
        os.path.join(base_path, 'Library', 'bin'),
    ]
    
    for target_dir in target_dirs:
        try:
            os.makedirs(target_dir, exist_ok=True)
            target_dll = os.path.join(target_dir, 'xgboost.dll')
            if not os.path.exists(target_dll):
                shutil.copy2(source_dll, target_dll)
                print(f"[XGBOOST HOOK] Copied DLL to {target_dll}")
        except Exception as e:
            print(f"[XGBOOST HOOK] Failed to copy to {target_dir}: {e}")

# Run setup
setup_xgboost()

