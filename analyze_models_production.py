"""
================================================================================
PRODUCTION MODEL ANALYSIS
================================================================================
Analyzes trained models for production readiness
"""

import os
import joblib
import numpy as np
from pathlib import Path
from datetime import datetime

def analyze_model_file(model_path, symbol):
    """Analyze a single model file"""
    print(f"\n{'='*80}")
    print(f"ANALYZING: {symbol}")
    print(f"File: {model_path.name}")
    print(f"{'='*80}\n")
    
    # Load model
    try:
        model_data = joblib.load(model_path)
        
        # Extract components
        model = model_data.get('model')
        scaler = model_data.get('scaler')
        threshold = model_data.get('threshold_pips', model_data.get('threshold', 'Unknown'))
        
        # Try to get stored metrics if available
        test_accuracy = model_data.get('test_accuracy', None)
        test_predictions = model_data.get('test_predictions', None)
        test_actuals = model_data.get('test_actuals', None)
        feature_names = model_data.get('feature_names', [])
        
        print(f"[+] Model loaded successfully")
        print(f"    Type: {type(model).__name__}")
        print(f"    Threshold: {threshold}")
        
        if test_accuracy:
            print(f"    Test Accuracy: {test_accuracy*100:.2f}%")
        
    except Exception as e:
        print(f"[X] Failed to load model: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    # Analyze model structure
    print(f"\n--- Model Structure ---")
    
    if hasattr(model, 'n_estimators'):
        print(f"  Estimators: {model.n_estimators}")
    if hasattr(model, 'max_depth'):
        print(f"  Max Depth: {model.max_depth}")
    if hasattr(model, 'learning_rate'):
        print(f"  Learning Rate: {model.learning_rate}")
    
    # Feature importance
    if hasattr(model, 'feature_importances_') and len(feature_names) > 0:
        print(f"\n--- Top 10 Most Important Features ---")
        importances = model.feature_importances_
        indices = np.argsort(importances)[::-1][:10]
        
        for i, idx in enumerate(indices, 1):
            if idx < len(feature_names):
                print(f"  {i:2d}. {feature_names[idx]:30s}: {importances[idx]:.4f}")
    
    # Analyze predictions if available
    if test_predictions is not None and test_actuals is not None:
        print(f"\n--- Test Set Analysis ---")
        
        # Convert to numpy arrays
        y_pred = np.array(test_predictions)
        y_test = np.array(test_actuals)
        
        # Calculate accuracy
        accuracy = (y_pred == y_test).mean()
        
        # Distribution of predictions
        unique_pred, counts_pred = np.unique(y_pred, return_counts=True)
        pred_dist = dict(zip(unique_pred, counts_pred))
        
        # Distribution of actuals
        unique_actual, counts_actual = np.unique(y_test, return_counts=True)
        actual_dist = dict(zip(unique_actual, counts_actual))
        
        total_pred = len(y_pred)
        total_actual = len(y_test)
        
        print(f"  Test Size: {len(y_test)} samples")
        print(f"  Overall Accuracy: {accuracy*100:.2f}%")
        
        print(f"\n  Prediction Distribution:")
        label_map = {-1: 'SELL', 0: 'HOLD', 1: 'BUY'}
        for label in [-1, 0, 1]:
            count = pred_dist.get(label, 0)
            pct = (count / total_pred * 100) if total_pred > 0 else 0
            label_name = label_map.get(label, str(label))
            print(f"    {label_name:5s}: {count:5d} ({pct:5.1f}%)")
        
        print(f"\n  Actual Distribution:")
        for label in [-1, 0, 1]:
            count = actual_dist.get(label, 0)
            pct = (count / total_actual * 100) if total_actual > 0 else 0
            label_name = label_map.get(label, str(label))
            print(f"    {label_name:5s}: {count:5d} ({pct:5.1f}%)")
        
        # Class-wise accuracy
        print(f"\n  Class-wise Accuracy:")
        for label in [-1, 0, 1]:
            mask = (y_test == label)
            if mask.sum() > 0:
                cls_pred = y_pred[mask]
                cls_accuracy = (cls_pred == label).sum() / mask.sum()
                label_name = label_map.get(label, str(label))
                print(f"    {label_name:5s}: {cls_accuracy*100:5.1f}% (n={mask.sum()})")
        
        # Calculate BUY/SELL recall
        buy_mask = (y_test == 1)
        sell_mask = (y_test == -1)
        
        buy_recall = ((y_pred[buy_mask] == 1).sum() / buy_mask.sum()) if buy_mask.sum() > 0 else 0
        sell_recall = ((y_pred[sell_mask] == -1).sum() / sell_mask.sum()) if sell_mask.sum() > 0 else 0
        
        # SCORING SYSTEM
        print(f"\n{'='*80}")
        print(f"PRODUCTION READINESS SCORE")
        print(f"{'='*80}\n")
        
        score = 0
        max_score = 0
        feedback = []
        
        # 1. Accuracy (35 points)
        max_score += 35
        if accuracy >= 0.70:
            score += 35
            feedback.append("[EXCELLENT] Accuracy >= 70%")
        elif accuracy >= 0.60:
            score += 28
            feedback.append("[VERY GOOD] Accuracy >= 60%")
        elif accuracy >= 0.55:
            score += 22
            feedback.append("[GOOD] Accuracy >= 55%")
        elif accuracy >= 0.50:
            score += 15
            feedback.append("[OK] Accuracy >= 50%")
        elif accuracy >= 0.45:
            score += 10
            feedback.append("[ACCEPTABLE] Accuracy >= 45%")
        elif accuracy >= 0.40:
            score += 5
            feedback.append("[WEAK] Accuracy >= 40%")
        else:
            score += 0
            feedback.append("[POOR] Accuracy < 40%")
        
        # 2. Prediction Distribution (25 points)
        max_score += 25
        hold_pct = pred_dist.get(0, 0) / total_pred * 100
        buy_pct = pred_dist.get(1, 0) / total_pred * 100
        sell_pct = pred_dist.get(-1, 0) / total_pred * 100
        trading_pct = buy_pct + sell_pct
        
        if hold_pct < 30 and trading_pct > 70:
            score += 25
            feedback.append("[EXCELLENT] Strong trading signal balance")
        elif hold_pct < 40 and trading_pct > 60:
            score += 20
            feedback.append("[VERY GOOD] Good trading signal balance")
        elif hold_pct < 50:
            score += 15
            feedback.append("[GOOD] Decent signal balance")
        elif hold_pct < 60:
            score += 10
            feedback.append("[OK] Acceptable signal balance")
        elif hold_pct < 70:
            score += 5
            feedback.append("[WEAK] Too many HOLD signals")
        else:
            score += 0
            feedback.append("[POOR] Excessive HOLD signals (>70%)")
        
        # 3. BUY/SELL Detection (25 points)
        max_score += 25
        avg_recall = (buy_recall + sell_recall) / 2
        
        if avg_recall >= 0.70:
            score += 25
            feedback.append("[EXCELLENT] Excellent BUY/SELL detection")
        elif avg_recall >= 0.60:
            score += 20
            feedback.append("[VERY GOOD] Very good BUY/SELL detection")
        elif avg_recall >= 0.50:
            score += 15
            feedback.append("[GOOD] Good BUY/SELL detection")
        elif avg_recall >= 0.40:
            score += 10
            feedback.append("[OK] Acceptable BUY/SELL detection")
        elif avg_recall >= 0.30:
            score += 5
            feedback.append("[WEAK] Weak BUY/SELL detection")
        else:
            score += 0
            feedback.append("[POOR] Very weak BUY/SELL detection")
        
        # 4. Distribution Balance (15 points)
        max_score += 15
        buy_sell_balance = 1 - abs(buy_pct - sell_pct) / 100
        
        if buy_sell_balance >= 0.90:  # <10% difference
            score += 15
            feedback.append("[EXCELLENT] Perfect BUY/SELL balance")
        elif buy_sell_balance >= 0.80:  # <20% difference
            score += 12
            feedback.append("[VERY GOOD] Good BUY/SELL balance")
        elif buy_sell_balance >= 0.70:  # <30% difference
            score += 9
            feedback.append("[GOOD] Decent BUY/SELL balance")
        elif buy_sell_balance >= 0.60:  # <40% difference
            score += 6
            feedback.append("[OK] Acceptable BUY/SELL balance")
        else:
            score += 3
            feedback.append("[WEAK] Unbalanced BUY/SELL predictions")
        
        # Calculate final score
        score_pct = (score / max_score) * 100
        
        for fb in feedback:
            print(f"  {fb}")
        
        print(f"\n  FINAL SCORE: {score}/{max_score} ({score_pct:.1f}%)")
        
        # Status determination
        if score_pct >= 85:
            status = "PRODUCTION READY"
            emoji = "+++"
            recommendation = "Ready for live trading"
        elif score_pct >= 75:
            status = "GOOD FOR LIVE TESTING"
            emoji = "++"
            recommendation = "Test on demo account first, then move to live"
        elif score_pct >= 65:
            status = "DEMO TESTING RECOMMENDED"
            emoji = "+"
            recommendation = "Test thoroughly on demo account"
        elif score_pct >= 55:
            status = "USE WITH CAUTION"
            emoji = "~"
            recommendation = "Monitor closely, consider retraining"
        else:
            status = "NEEDS IMPROVEMENT"
            emoji = "X"
            recommendation = "Retrain with better parameters or more data"
        
        print(f"\n  STATUS: [{emoji}] {status}")
        print(f"  RECOMMENDATION: {recommendation}")
        
        return {
            'symbol': symbol,
            'accuracy': accuracy,
            'score': score_pct,
            'status': status,
            'emoji': emoji,
            'hold_pct': hold_pct,
            'buy_pct': buy_pct,
            'sell_pct': sell_pct,
            'buy_recall': buy_recall,
            'sell_recall': sell_recall,
            'threshold': threshold,
            'model_type': type(model).__name__
        }
    
    else:
        print(f"\n[!] No test predictions stored in model file")
        print(f"    Cannot perform detailed analysis")
        
        return {
            'symbol': symbol,
            'accuracy': None,
            'score': None,
            'status': 'UNKNOWN',
            'emoji': '?',
            'threshold': threshold,
            'model_type': type(model).__name__
        }


def main():
    print("\n" + "="*80)
    print("PRODUCTION MODEL ANALYSIS")
    print("="*80)
    print("\nAnalyzing all trained models for production readiness...\n")
    
    # Find models directory
    models_dir = Path('models')
    if not models_dir.exists():
        print("[X] Models directory not found!")
        return
    
    # Define symbols
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
    
    results = []
    
    for symbol in symbols:
        # Find latest model (prioritize: adaptive > optimized > fast)
        adaptive_files = list(models_dir.glob(f'{symbol}_v3_adaptive_*.pkl'))
        optimized_files = list(models_dir.glob(f'{symbol}_v3_optimized_*.pkl'))
        fast_files = list(models_dir.glob(f'{symbol}_v3_fast_*.pkl'))
        
        model_files = adaptive_files or optimized_files or fast_files
        
        if not model_files:
            print(f"\n[!] No v3 model found for {symbol}")
            continue
        
        # Get latest model
        latest_model = sorted(model_files)[-1]
        
        # Analyze it
        result = analyze_model_file(latest_model, symbol)
        if result:
            results.append(result)
    
    # SUMMARY
    print("\n\n" + "="*80)
    print("SUMMARY - ALL MODELS")
    print("="*80 + "\n")
    
    if not results:
        print("[X] No models were analyzed successfully!")
        return
    
    # Create summary table
    print(f"{'SYM':<8} {'ACCURACY':<12} {'BUY%':<8} {'SELL%':<8} {'HOLD%':<8} {'SCORE':<10} {'STATUS':<25}")
    print("-" * 90)
    
    for r in sorted(results, key=lambda x: x['score'] if x['score'] else 0, reverse=True):
        acc_str = f"{r['accuracy']*100:>5.1f}%" if r['accuracy'] else "N/A    "
        buy_str = f"{r.get('buy_pct', 0):>5.1f}%" if 'buy_pct' in r else "N/A  "
        sell_str = f"{r.get('sell_pct', 0):>5.1f}%" if 'sell_pct' in r else "N/A  "
        hold_str = f"{r.get('hold_pct', 0):>5.1f}%" if 'hold_pct' in r else "N/A  "
        score_str = f"{r['score']:>5.1f}%" if r['score'] else "N/A    "
        
        print(f"{r['symbol']:<8} "
              f"{acc_str:<12} "
              f"{buy_str:<8} "
              f"{sell_str:<8} "
              f"{hold_str:<8} "
              f"{score_str:<10} "
              f"[{r['emoji']}] {r['status']:<22}")
    
    # Overall stats
    valid_results = [r for r in results if r['accuracy'] is not None]
    
    if valid_results:
        avg_accuracy = np.mean([r['accuracy'] for r in valid_results])
        avg_score = np.mean([r['score'] for r in valid_results])
        
        print("\n" + "="*80)
        print("OVERALL STATISTICS")
        print("="*80 + "\n")
        
        print(f"  Models Analyzed:  {len(valid_results)}/{len(symbols)}")
        print(f"  Average Accuracy: {avg_accuracy*100:.1f}%")
        print(f"  Average Score:    {avg_score:.1f}%")
        
        # Categorize models
        production_ready = [r for r in valid_results if r['score'] >= 85]
        live_testing = [r for r in valid_results if 75 <= r['score'] < 85]
        demo_testing = [r for r in valid_results if 65 <= r['score'] < 75]
        caution = [r for r in valid_results if 55 <= r['score'] < 65]
        needs_work = [r for r in valid_results if r['score'] < 55]
        
        print("\n" + "-"*80)
        print("RECOMMENDATIONS BY CATEGORY")
        print("-"*80 + "\n")
        
        if production_ready:
            print(f"[+++] PRODUCTION READY ({len(production_ready)}):")
            for r in production_ready:
                print(f"      {r['symbol']:8s} - Ready for live trading (Score: {r['score']:.1f}%)")
        
        if live_testing:
            print(f"\n[++] GOOD FOR LIVE TESTING ({len(live_testing)}):")
            for r in live_testing:
                print(f"     {r['symbol']:8s} - Test on demo, then go live (Score: {r['score']:.1f}%)")
        
        if demo_testing:
            print(f"\n[+] DEMO TESTING RECOMMENDED ({len(demo_testing)}):")
            for r in demo_testing:
                print(f"    {r['symbol']:8s} - Needs more demo testing (Score: {r['score']:.1f}%)")
        
        if caution:
            print(f"\n[~] USE WITH CAUTION ({len(caution)}):")
            for r in caution:
                print(f"    {r['symbol']:8s} - Monitor closely (Score: {r['score']:.1f}%)")
        
        if needs_work:
            print(f"\n[X] NEEDS IMPROVEMENT ({len(needs_work)}):")
            for r in needs_work:
                print(f"    {r['symbol']:8s} - Consider retraining (Score: {r['score']:.1f}%)")
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE!")
    print("="*80 + "\n")
    
    print("Next Steps:")
    print("  1. Start with PRODUCTION READY models for live trading")
    print("  2. Test GOOD FOR LIVE TESTING models on demo first")
    print("  3. Monitor all models in real-time")
    print("  4. Retrain models marked as NEEDS IMPROVEMENT")
    print()


if __name__ == '__main__':
    main()

