"""
Test Script - Prueft ob alle wichtigen Packages installiert sind
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

print("Teste Installation...\n")

# Test 1: Core Packages
try:
    import numpy as np
    import pandas as pd
    import sklearn
    print("✅ Core Packages (numpy, pandas, sklearn)")
except ImportError as e:
    print(f"❌ Core Packages fehlen: {e}")

# Test 2: Machine Learning
try:
    import xgboost as xgb
    print("✅ XGBoost")
except ImportError as e:
    print(f"❌ XGBoost fehlt: {e}")

try:
    import torch
    print(f"✅ PyTorch (Version: {torch.__version__})")
    if torch.cuda.is_available():
        print(f"   🚀 GPU verfügbar: {torch.cuda.get_device_name(0)}")
    else:
        print("   ⚠️  Nur CPU (kein Problem, funktioniert trotzdem)")
except ImportError as e:
    print(f"❌ PyTorch fehlt: {e}")

try:
    import optuna
    print("✅ Optuna")
except ImportError as e:
    print(f"❌ Optuna fehlt: {e}")

# Test 3: MetaTrader 5
try:
    import MetaTrader5 as mt5
    print("✅ MetaTrader5")
    
    # Versuche MT5 zu verbinden
    if mt5.initialize():
        print("   ✅ MT5 Verbindung erfolgreich!")
        account_info = mt5.account_info()
        if account_info:
            print(f"   📊 Account: {account_info.login}")
        mt5.shutdown()
    else:
        print("   ⚠️  MT5 nicht gestartet (bitte MT5 öffnen)")
except ImportError as e:
    print(f"❌ MetaTrader5 fehlt: {e}")

# Test 4: Technical Analysis
try:
    import pandas_ta
    print("✅ pandas-ta")
except ImportError as e:
    print(f"❌ pandas-ta fehlt: {e}")

# Test 5: Visualization
try:
    import matplotlib
    import seaborn
    import plotly
    print("✅ Visualization (matplotlib, seaborn, plotly)")
except ImportError as e:
    print(f"❌ Visualization Packages fehlen: {e}")

# Test 6: Production Modules
try:
    import sys
    sys.path.append('src')
    from production_data_collector import ProductionDataCollector
    from production_feature_engineer import ProductionFeatureEngineer
    print("✅ Production Modules")
except ImportError as e:
    print(f"❌ Production Modules fehlen: {e}")

print("\n" + "="*50)
print("🎯 Installation Test abgeschlossen!")
print("="*50)
print("\nWenn alles ✅ ist, kannst du mit dem Training starten:")
print("  python TRAIN_PRODUCTION_MODELS.py")

