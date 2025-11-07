"""
Feature Selection - Find the most important features
Remove noise and improve model performance
"""

import numpy as np
import pandas as pd
import logging
from sklearn.feature_selection import SelectKBest, mutual_info_regression, RFE
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
from train_professional_models import ProfessionalModelTrainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureSelector:
    """
    Select the most important features for trading models
    """
    
    def __init__(self, symbol: str = 'EURUSD', timeframe: str = '1h'):
        self.symbol = symbol
        self.timeframe = timeframe
        self.trainer = ProfessionalModelTrainer()
        
    def analyze_features(self, top_n: int = 50) -> pd.DataFrame:
        """
        Analyze feature importance using multiple methods
        
        Args:
            top_n: Number of top features to return
            
        Returns:
            DataFrame with feature importance scores
        """
        logger.info("\n" + "="*80)
        logger.info("FEATURE IMPORTANCE ANALYSIS")
        logger.info("="*80)
        
        # Prepare data
        df = self.trainer.prepare_data(self.symbol, self.timeframe)
        
        if df is None or df.empty:
            logger.error("Failed to load data!")
            return None
        
        # Split features and target
        target_col = 'target_pips'
        categorical_cols = ['risk_regime', 'volatility_regime']
        feature_cols = [col for col in df.columns 
                       if col != target_col and col not in categorical_cols]
        
        X = df[feature_cols]
        y = df[target_col]
        
        # Clean data
        X = X.replace([np.inf, -np.inf], np.nan).ffill().fillna(0)
        y = y.replace([np.inf, -np.inf], np.nan)
        valid_mask = ~y.isna()
        X = X[valid_mask]
        y = y[valid_mask]
        
        logger.info(f"\nDataset: {len(X)} samples, {len(feature_cols)} features")
        
        # Use first 5000 samples for speed
        if len(X) > 5000:
            X_sample = X.iloc[:5000]
            y_sample = y.iloc[:5000]
        else:
            X_sample = X
            y_sample = y
        
        # Method 1: XGBoost Feature Importance
        logger.info("\n[1/3] XGBoost Feature Importance...")
        xgb_model = xgb.XGBRegressor(n_estimators=100, max_depth=5, random_state=42)
        xgb_model.fit(X_sample, y_sample)
        xgb_importance = pd.DataFrame({
            'feature': feature_cols,
            'xgb_importance': xgb_model.feature_importances_
        })
        
        # Method 2: Random Forest Feature Importance
        logger.info("[2/3] RandomForest Feature Importance...")
        rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
        rf_model.fit(X_sample, y_sample)
        rf_importance = pd.DataFrame({
            'feature': feature_cols,
            'rf_importance': rf_model.feature_importances_
        })
        
        # Method 3: Mutual Information
        logger.info("[3/3] Mutual Information Score...")
        mi_scores = mutual_info_regression(X_sample, y_sample, random_state=42)
        mi_importance = pd.DataFrame({
            'feature': feature_cols,
            'mi_score': mi_scores
        })
        
        # Combine all methods
        importance_df = xgb_importance.merge(rf_importance, on='feature')
        importance_df = importance_df.merge(mi_importance, on='feature')
        
        # Normalize scores to 0-1
        for col in ['xgb_importance', 'rf_importance', 'mi_score']:
            importance_df[f'{col}_norm'] = (
                (importance_df[col] - importance_df[col].min()) / 
                (importance_df[col].max() - importance_df[col].min())
            )
        
        # Average score
        importance_df['avg_importance'] = importance_df[[
            'xgb_importance_norm', 
            'rf_importance_norm', 
            'mi_score_norm'
        ]].mean(axis=1)
        
        # Sort by average importance
        importance_df = importance_df.sort_values('avg_importance', ascending=False)
        
        # Display top features
        logger.info("\n" + "="*80)
        logger.info(f"TOP {top_n} FEATURES")
        logger.info("="*80)
        
        top_features = importance_df.head(top_n)
        for i, row in enumerate(top_features.itertuples(), 1):
            logger.info(f"{i:3d}. {row.feature:40s} | Score: {row.avg_importance:.4f}")
        
        # Save results
        importance_df.to_csv(f'feature_importance_{self.symbol}_{self.timeframe}.csv', index=False)
        logger.info(f"\n📄 Full results saved to: feature_importance_{self.symbol}_{self.timeframe}.csv")
        
        # Plot top features
        self._plot_feature_importance(top_features, top_n)
        
        return importance_df
    
    def _plot_feature_importance(self, df: pd.DataFrame, top_n: int):
        """Plot feature importance"""
        try:
            plt.figure(figsize=(12, max(8, top_n * 0.3)))
            
            # Sort by average importance
            df_plot = df.head(top_n).sort_values('avg_importance')
            
            plt.barh(range(len(df_plot)), df_plot['avg_importance'])
            plt.yticks(range(len(df_plot)), df_plot['feature'])
            plt.xlabel('Average Importance Score')
            plt.title(f'Top {top_n} Features - {self.symbol} {self.timeframe}')
            plt.tight_layout()
            
            filename = f'feature_importance_plot_{self.symbol}_{self.timeframe}.png'
            plt.savefig(filename, dpi=150, bbox_inches='tight')
            logger.info(f"📊 Plot saved to: {filename}")
            plt.close()
            
        except Exception as e:
            logger.warning(f"Could not create plot: {e}")
    
    def create_optimized_config(self, importance_df: pd.DataFrame, top_n: int = 50) -> dict:
        """
        Create config with selected features
        
        Args:
            importance_df: Feature importance DataFrame
            top_n: Number of features to keep
            
        Returns:
            Config dict with selected features
        """
        top_features = importance_df.head(top_n)['feature'].tolist()
        
        config = {
            'selected_features': top_features,
            'n_features': len(top_features),
            'feature_selection_method': 'ensemble_importance',
            'original_n_features': len(importance_df)
        }
        
        logger.info("\n" + "="*80)
        logger.info("OPTIMIZED CONFIGURATION")
        logger.info("="*80)
        logger.info(f"Original features: {config['original_n_features']}")
        logger.info(f"Selected features: {config['n_features']}")
        logger.info(f"Reduction: {(1 - config['n_features']/config['original_n_features'])*100:.1f}%")
        
        return config


def main():
    """
    Run feature selection analysis
    """
    SYMBOL = 'EURUSD'
    TIMEFRAME = '1h'
    TOP_N = 50  # Keep top 50 features (from 162)
    
    logger.info("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║                   FEATURE SELECTION ANALYSIS                 ║
    ║                                                              ║
    ║  Identify the most important features and remove noise       ║
    ║  to improve model performance and reduce overfitting.        ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Run feature selection
    selector = FeatureSelector(symbol=SYMBOL, timeframe=TIMEFRAME)
    importance_df = selector.analyze_features(top_n=TOP_N)
    
    if importance_df is not None:
        # Create optimized config
        config = selector.create_optimized_config(importance_df, top_n=TOP_N)
        
        logger.info("\n" + "="*80)
        logger.info("🎉 FEATURE SELECTION COMPLETE!")
        logger.info("="*80)
        logger.info("\n📋 Next steps:")
        logger.info("  1. Review the feature importance CSV file")
        logger.info("  2. Update your feature engineering to use top features")
        logger.info("  3. Retrain models with selected features")
        logger.info("  4. Compare performance: before vs after")
        logger.info("\n" + "="*80)


if __name__ == '__main__':
    main()

