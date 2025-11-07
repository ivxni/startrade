"""
Test training AUDUSD directly
"""

import logging
from train_ultra_light import UltraLightTrainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

print("="*80)
print("TEST: Training AUDUSD")
print("="*80)
print()

trainer = UltraLightTrainer()

try:
    result = trainer.train_xgboost_only('AUDUSD', '1h')
    print("\n[SUCCESS] Training completed!")
    print(f"MAE: {result['avg_mae']:.2f} pips")
    print(f"R2: {result['avg_r2']:.3f}")
    print(f"Dir Acc: {result['avg_directional_accuracy']:.1f}%")
except Exception as e:
    print(f"\n[FAILED] {e}")
    import traceback
    traceback.print_exc()

