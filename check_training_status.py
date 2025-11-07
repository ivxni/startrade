"""
Check Training Status
=====================
"""

from pathlib import Path
import json
from datetime import datetime

def main():
    print("="*80)
    print("TRAINING STATUS CHECK")
    print("="*80)
    print()
    
    # All symbols
    all_symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'XAUUSD']
    
    for symbol in all_symbols:
        status = "[PENDING]"
        details = ""
        
        # Check walk_forward
        wf_dir = Path(f'models/walk_forward/{symbol}_1h')
        if wf_dir.exists():
            summary_file = wf_dir / 'training_summary.json'
            if summary_file.exists():
                with open(summary_file) as f:
                    data = json.load(f)
                    status = "[DONE-WF]"
                    details = f"MAE: {data.get('avg_mae', 0):.2f} pips, Windows: {data.get('num_windows', 0)}"
            else:
                num_models = len(list(wf_dir.glob('window_*')))
                status = "[WF-TRAINING]"
                details = f"{num_models} windows saved"
        
        # Check ultra_light
        ul_dir = Path(f'models/ultra_light/{symbol}_1h')
        if ul_dir.exists():
            summary_file = ul_dir / 'summary.json'
            if summary_file.exists():
                with open(summary_file) as f:
                    data = json.load(f)
                    status = "[DONE-UL]"
                    details = f"MAE: {data.get('avg_mae', 0):.2f} pips, Windows: {data.get('num_windows', 0)}"
            else:
                num_models = len(list(ul_dir.glob('window_*')))
                status = "[UL-TRAINING]"
                details = f"{num_models} windows saved"
        
        # Check lightweight
        lw_dir = Path(f'models/lightweight/{symbol}_1h')
        if lw_dir.exists():
            summary_file = lw_dir / 'training_summary.json'
            if summary_file.exists():
                with open(summary_file) as f:
                    data = json.load(f)
                    status = "[DONE-LW]"
                    details = f"MAE: {data.get('avg_mae', 0):.2f} pips"
            else:
                num_models = len(list(lw_dir.glob('window_*')))
                status = "[LW-TRAINING]"
                details = f"{num_models} windows saved"
        
        print(f"{symbol:8s} {status:15s} {details}")
    
    print()
    print("="*80)
    print()
    print("Legend:")
    print("  [DONE-WF]      - Completed (Walk-Forward)")
    print("  [DONE-UL]      - Completed (Ultra-Light)")
    print("  [DONE-LW]      - Completed (Lightweight)")
    print("  [*-TRAINING]   - Currently training")
    print("  [PENDING]      - Not started yet")
    print()


if __name__ == '__main__':
    main()

