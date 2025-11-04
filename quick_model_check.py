"""
Quick Model Check - Analyze model structures and parameters
"""

import joblib
import numpy as np
from pathlib import Path
from datetime import datetime

def quick_check(model_path, symbol):
    """Quick check of model quality based on structure"""
    
    try:
        model_data = joblib.load(model_path)
        
        model = model_data.get('model')
        threshold = model_data.get('threshold_pips', model_data.get('threshold', 'Unknown'))
        feature_names = model_data.get('feature_names', [])
        training_date = model_data.get('training_date', 'Unknown')
        
        # Model parameters
        n_estimators = getattr(model, 'n_estimators', 0)
        max_depth = getattr(model, 'max_depth', 0)
        learning_rate = getattr(model, 'learning_rate', 0)
        
        # Feature importance analysis
        if hasattr(model, 'feature_importances_') and len(feature_names) > 0:
            importances = model.feature_importances_
            
            # Check for feature diversity
            top_10_importance = sorted(importances, reverse=True)[:10]
            importance_concentration = sum(top_10_importance) / sum(importances) * 100
            
            # Count zero-importance features
            zero_importance = (importances == 0).sum()
            zero_pct = zero_importance / len(importances) * 100
            
        else:
            importance_concentration = 0
            zero_pct = 0
        
        # SCORING based on model structure
        score = 0
        max_score = 100
        issues = []
        good_points = []
        
        # 1. Estimators (20 points)
        if n_estimators >= 250:
            score += 20
            good_points.append(f"Good number of trees ({n_estimators})")
        elif n_estimators >= 150:
            score += 15
            good_points.append(f"Decent number of trees ({n_estimators})")
        elif n_estimators >= 100:
            score += 10
            issues.append(f"Relatively few trees ({n_estimators})")
        else:
            score += 0
            issues.append(f"Too few trees ({n_estimators})")
        
        # 2. Max Depth (20 points)
        if 7 <= max_depth <= 12:
            score += 20
            good_points.append(f"Optimal tree depth ({max_depth})")
        elif 5 <= max_depth <= 15:
            score += 15
            good_points.append(f"Good tree depth ({max_depth})")
        elif max_depth < 5:
            score += 5
            issues.append(f"Shallow trees ({max_depth}) - may underfit")
        else:
            score += 10
            issues.append(f"Deep trees ({max_depth}) - may overfit")
        
        # 3. Learning Rate (15 points)
        if 0.01 <= learning_rate <= 0.1:
            score += 15
            good_points.append(f"Good learning rate ({learning_rate})")
        elif 0.001 <= learning_rate <= 0.2:
            score += 10
            issues.append(f"Suboptimal learning rate ({learning_rate})")
        else:
            score += 0
            issues.append(f"Poor learning rate ({learning_rate})")
        
        # 4. Feature Diversity (20 points)
        if importance_concentration < 50:
            score += 20
            good_points.append(f"Good feature diversity ({importance_concentration:.1f}% in top 10)")
        elif importance_concentration < 60:
            score += 15
            good_points.append(f"Decent feature diversity ({importance_concentration:.1f}% in top 10)")
        elif importance_concentration < 70:
            score += 10
            issues.append(f"Moderate feature concentration ({importance_concentration:.1f}% in top 10)")
        else:
            score += 5
            issues.append(f"High feature concentration ({importance_concentration:.1f}% in top 10)")
        
        # 5. Feature Utilization (15 points)
        if zero_pct < 10:
            score += 15
            good_points.append(f"Good feature utilization ({zero_pct:.1f}% unused)")
        elif zero_pct < 20:
            score += 10
            good_points.append(f"Decent feature utilization ({zero_pct:.1f}% unused)")
        else:
            score += 5
            issues.append(f"Many unused features ({zero_pct:.1f}%)")
        
        # 6. Threshold appropriateness (10 points)
        if isinstance(threshold, (int, float)):
            if symbol == 'XAUUSD':
                if threshold >= 0.0004:  # Higher threshold for gold
                    score += 10
                    good_points.append(f"Appropriate threshold for Gold ({threshold})")
                else:
                    score += 5
                    issues.append(f"Low threshold for Gold ({threshold})")
            elif symbol in ['EURUSD', 'GBPUSD', 'USDJPY']:
                if 0.0001 <= threshold <= 0.0003:  # Lower for majors
                    score += 10
                    good_points.append(f"Appropriate threshold for major pair ({threshold})")
                else:
                    score += 5
                    issues.append(f"Threshold may be suboptimal ({threshold})")
            else:
                if 0.0002 <= threshold <= 0.0004:
                    score += 10
                    good_points.append(f"Appropriate threshold ({threshold})")
                else:
                    score += 5
                    issues.append(f"Threshold may need adjustment ({threshold})")
        else:
            score += 0
            issues.append("Threshold not properly set")
        
        score_pct = score / max_score * 100
        
        # Determine status
        if score_pct >= 85:
            status = "EXCELLENT"
            emoji = "+++"
            color = "green"
        elif score_pct >= 75:
            status = "VERY GOOD"
            emoji = "++"
            color = "green"
        elif score_pct >= 65:
            status = "GOOD"
            emoji = "+"
            color = "yellow"
        elif score_pct >= 55:
            status = "ACCEPTABLE"
            emoji = "~"
            color = "yellow"
        else:
            status = "NEEDS WORK"
            emoji = "X"
            color = "red"
        
        return {
            'symbol': symbol,
            'score': score_pct,
            'status': status,
            'emoji': emoji,
            'n_estimators': n_estimators,
            'max_depth': max_depth,
            'learning_rate': learning_rate,
            'threshold': threshold,
            'importance_concentration': importance_concentration,
            'good_points': good_points,
            'issues': issues,
            'training_date': training_date,
            'model_file': model_path.name
        }
        
    except Exception as e:
        print(f"[X] Error analyzing {symbol}: {e}")
        return None


def main():
    print("\n" + "="*80)
    print("QUICK MODEL STRUCTURE CHECK")
    print("="*80)
    print("\nAnalyzing model structures and configurations...\n")
    
    models_dir = Path('models')
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
    
    results = []
    
    for symbol in symbols:
        # Find latest model
        adaptive_files = list(models_dir.glob(f'{symbol}_v3_adaptive_*.pkl'))
        optimized_files = list(models_dir.glob(f'{symbol}_v3_optimized_*.pkl'))
        fast_files = list(models_dir.glob(f'{symbol}_v3_fast_*.pkl'))
        
        model_files = adaptive_files or optimized_files or fast_files
        
        if not model_files:
            continue
        
        latest_model = sorted(model_files)[-1]
        
        print(f"{'='*80}")
        print(f"{symbol:^80}")
        print(f"{'='*80}")
        print(f"File: {latest_model.name}\n")
        
        result = quick_check(latest_model, symbol)
        
        if result:
            print(f"Structure Score: {result['score']:.1f}% [{result['emoji']}] {result['status']}")
            print(f"\nModel Configuration:")
            print(f"  Trees:         {result['n_estimators']}")
            print(f"  Max Depth:     {result['max_depth']}")
            print(f"  Learning Rate: {result['learning_rate']}")
            print(f"  Threshold:     {result['threshold']}")
            print(f"  Trained:       {result['training_date'][:10] if len(result['training_date']) >= 10 else result['training_date']}")
            
            if result['good_points']:
                print(f"\nStrengths:")
                for gp in result['good_points']:
                    print(f"  + {gp}")
            
            if result['issues']:
                print(f"\nAreas for Improvement:")
                for issue in result['issues']:
                    print(f"  - {issue}")
            
            print()
            results.append(result)
    
    # SUMMARY
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80 + "\n")
    
    print(f"{'SYMBOL':<10} {'SCORE':<12} {'TREES':<10} {'DEPTH':<10} {'LR':<10} {'STATUS':<20}")
    print("-" * 80)
    
    for r in sorted(results, key=lambda x: x['score'], reverse=True):
        print(f"{r['symbol']:<10} "
              f"{r['score']:>5.1f}%      "
              f"{r['n_estimators']:<10} "
              f"{r['max_depth']:<10} "
              f"{r['learning_rate']:<10.3f} "
              f"[{r['emoji']}] {r['status']:<17}")
    
    # Stats
    avg_score = np.mean([r['score'] for r in results])
    
    print("\n" + "="*80)
    print("OVERALL ASSESSMENT")
    print("="*80 + "\n")
    
    print(f"Models Analyzed:       {len(results)}/{len(symbols)}")
    print(f"Average Structure Score: {avg_score:.1f}%")
    
    # Categorize
    excellent = [r for r in results if r['score'] >= 85]
    very_good = [r for r in results if 75 <= r['score'] < 85]
    good = [r for r in results if 65 <= r['score'] < 75]
    acceptable = [r for r in results if 55 <= r['score'] < 65]
    needs_work = [r for r in results if r['score'] < 55]
    
    print(f"\nBreakdown:")
    print(f"  [+++] Excellent:  {len(excellent)}")
    print(f"  [++]  Very Good:  {len(very_good)}")
    print(f"  [+]   Good:       {len(good)}")
    print(f"  [~]   Acceptable: {len(acceptable)}")
    print(f"  [X]   Needs Work: {len(needs_work)}")
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80 + "\n")
    
    if avg_score >= 75:
        print("Models are well-configured from a structural perspective.")
        print("Proceed with backtesting and demo testing.")
    elif avg_score >= 65:
        print("Models have good structure overall.")
        print("Some models may benefit from retraining with adjusted parameters.")
    else:
        print("Several models need structural improvements.")
        print("Consider retraining with better hyperparameters.")
    
    if needs_work:
        print(f"\nPriority: Retrain these models:")
        for r in needs_work:
            print(f"  - {r['symbol']}")
    
    print("\n" + "="*80)


if __name__ == '__main__':
    main()

