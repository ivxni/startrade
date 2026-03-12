import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.append(os.path.dirname(__file__))

print("Importing...")
try:
    from production_feature_engineer import ProductionFeatureEngineer
    print("Success")
except ImportError as e:
    print(f"Error: {e}")
except Exception as e:
    print(f"Exception: {e}")
