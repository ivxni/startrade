"""
Train REGRESSION models (predict price movement in pips)
Instead of classification (BUY/SELL/HOLD), we predict HOW MANY PIPS the price will move

Benefits:
- Better accuracy (regression is easier than 3-class classification)
- More granular predictions (e.g., +5 pips, -3 pips, +15 pips)
- Can set confidence thresholds dynamically (e.g., only trade if prediction > 10 pips)
"""
import sys
import os
sys.path.append('src')

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.feature_selection import SelectKBest, f_regression
import joblib
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def calculate_future_pips(df, forward_periods=4, symbol='EURUSD'):
    """
    Calculate how many pips the price will move in the next N periods
    
    Positive = Price goes UP (BUY opportunity)
    Negative = Price goes DOWN (SELL opportunity)
    """
    # For JPY pairs, 1 pip = 0.01, for others 1 pip = 0.0001
    if 'JPY' in symbol:
        pip_value = 0.01
    else:
        pip_value = 0.0001
    
    # Calculate price change forward_periods ahead
    df['future_close'] = df['close'].shift(-forward_periods)
    df['price_change'] = df['future_close'] - df['close']
    
    # Convert to pips
    df['target_pips'] = df['price_change'] / pip_value
    
    return df

def select_best_features(X_train, y_train, k=30):
    """
    Select top K most important features using F-statistic
    """
    logger.info(f"\n[FEATURE SELECTION] Selecting top {k} features from {len(X_train.columns)}...")
    
    # Use SelectKBest with f_regression
    selector = SelectKBest(score_func=f_regression, k=min(k, len(X_train.columns)))
    selector.fit(X_train, y_train)
    
    # Get selected feature names
    selected_mask = selector.get_support()
    selected_features = X_train.columns[selected_mask].tolist()
    
    # Get feature scores
    scores = pd.DataFrame({
        'feature': X_train.columns,
        'score': selector.scores_
    }).sort_values('score', ascending=False)
    
    logger.info(f"\n[TOP 10 FEATURES]")
    for i, row in scores.head(10).iterrows():
        logger.info(f"  {row['feature']}: {row['score']:.2f}")
    
    return selected_features, selector

def train_regression_model(symbol, timeframe='1h'):
    """Train regression model for a symbol"""
    
    logger.info("\n" + "="*80)
    logger.info(f"TRAINING REGRESSION MODEL: {symbol}")
    logger.info("="*80)
    
    # Load data
    data_file = f'data/{symbol}_{timeframe}_2years.csv'
    
    if not os.path.exists(data_file):
        logger.error(f"Data file not found: {data_file}")
        return None
    
    logger.info(f"Loading data from {data_file}...")
    df = pd.read_csv(data_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.set_index('timestamp').sort_index()
    
    logger.info(f"Loaded {len(df)} bars from {df.index.min()} to {df.index.max()}")
    
    # Add features
    logger.info("\nCalculating features...")
    from feature_engineer import FeatureEngineer
    
    config = {'indicators': {
        'use_rsi': True, 'rsi_period': 14,
        'use_macd': True, 'macd_fast': 12, 'macd_slow': 26, 'macd_signal': 9,
        'use_bollinger': True, 'bollinger_period': 20, 'bollinger_std': 2,
        'use_ema': True, 'ema_periods': [9, 21, 50],
        'use_stochastic': True,
        'use_atr': True, 'atr_period': 14,
        'use_adx': True
    }}
    
    engineer = FeatureEngineer(config)
    df = engineer.add_all_features(df)
    
    logger.info(f"Features added: {len(df.columns)} total columns")
    
    # Calculate target (future price movement in pips)
    # For 1h timeframe: predict 2 bars ahead (2 hours)
    logger.info("\nCalculating target variable (future pips)...")
    df = calculate_future_pips(df, forward_periods=2, symbol=symbol)
    
    # Remove rows with NaN target
    df = df[df['target_pips'].notna()]
    df = df.ffill().bfill().fillna(0)
    
    logger.info(f"\nTarget statistics:")
    logger.info(f"  Mean: {df['target_pips'].mean():.2f} pips")
    logger.info(f"  Std:  {df['target_pips'].std():.2f} pips")
    logger.info(f"  Min:  {df['target_pips'].min():.2f} pips")
    logger.info(f"  Max:  {df['target_pips'].max():.2f} pips")
    
    # Prepare features
    exclude_cols = ['target_pips', 'future_close', 'price_change', 'open', 'high', 'low', 'close', 'volume']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols].copy()
    y = df['target_pips'].copy()
    
    logger.info(f"\nTraining data: {len(X)} samples, {len(X.columns)} features")
    
    # Split data (80% train, 20% test, NO shuffle for time series!)
    test_size = 0.2
    split_idx = int(len(X) * (1 - test_size))
    
    X_train = X.iloc[:split_idx]
    X_test = X.iloc[split_idx:]
    y_train = y.iloc[:split_idx]
    y_test = y.iloc[split_idx:]
    
    logger.info(f"\nTrain: {len(X_train)} samples")
    logger.info(f"Test:  {len(X_test)} samples")
    
    # Feature Selection (keep only top 30 features)
    selected_features, feature_selector = select_best_features(X_train, y_train, k=30)
    
    X_train_selected = X_train[selected_features]
    X_test_selected = X_test[selected_features]
    
    logger.info(f"\n[OK] Using {len(selected_features)} features for training")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_selected)
    X_test_scaled = scaler.transform(X_test_selected)
    
    # Train Ensemble Regression Model
    logger.info("\n" + "="*80)
    logger.info("TRAINING ENSEMBLE REGRESSION (XGBoost + RF + GradientBoosting)")
    logger.info("="*80)
    
    models = {}
    predictions_train = {}
    predictions_test = {}
    
    # 1. XGBoost Regressor
    logger.info("\n[1/3] Training XGBoost Regressor...")
    xgb = XGBRegressor(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1
    )
    xgb.fit(X_train_scaled, y_train)
    predictions_train['xgb'] = xgb.predict(X_train_scaled)
    predictions_test['xgb'] = xgb.predict(X_test_scaled)
    models['xgb'] = xgb
    logger.info(f"  Train MAE: {mean_absolute_error(y_train, predictions_train['xgb']):.2f} pips")
    logger.info(f"  Test MAE:  {mean_absolute_error(y_test, predictions_test['xgb']):.2f} pips")
    
    # 2. Random Forest Regressor
    logger.info("\n[2/3] Training Random Forest Regressor...")
    rf = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    rf.fit(X_train_scaled, y_train)
    predictions_train['rf'] = rf.predict(X_train_scaled)
    predictions_test['rf'] = rf.predict(X_test_scaled)
    models['rf'] = rf
    logger.info(f"  Train MAE: {mean_absolute_error(y_train, predictions_train['rf']):.2f} pips")
    logger.info(f"  Test MAE:  {mean_absolute_error(y_test, predictions_test['rf']):.2f} pips")
    
    # 3. Gradient Boosting Regressor
    logger.info("\n[3/3] Training Gradient Boosting Regressor...")
    gb = GradientBoostingRegressor(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        random_state=42
    )
    gb.fit(X_train_scaled, y_train)
    predictions_train['gb'] = gb.predict(X_train_scaled)
    predictions_test['gb'] = gb.predict(X_test_scaled)
    models['gb'] = gb
    logger.info(f"  Train MAE: {mean_absolute_error(y_train, predictions_train['gb']):.2f} pips")
    logger.info(f"  Test MAE:  {mean_absolute_error(y_test, predictions_test['gb']):.2f} pips")
    
    # Ensemble prediction (average of all models)
    logger.info("\n" + "="*80)
    logger.info("ENSEMBLE RESULTS")
    logger.info("="*80)
    
    y_train_pred = np.mean([predictions_train[k] for k in predictions_train], axis=0)
    y_test_pred = np.mean([predictions_test[k] for k in predictions_test], axis=0)
    
    # Calculate metrics
    train_mae = mean_absolute_error(y_train, y_train_pred)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_test_pred))
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)
    
    logger.info(f"\nTrain Metrics:")
    logger.info(f"  MAE:  {train_mae:.2f} pips")
    logger.info(f"  RMSE: {train_rmse:.2f} pips")
    logger.info(f"  R²:   {train_r2:.4f}")
    
    logger.info(f"\nTest Metrics:")
    logger.info(f"  MAE:  {test_mae:.2f} pips")
    logger.info(f"  RMSE: {test_rmse:.2f} pips")
    logger.info(f"  R²:   {test_r2:.4f}")
    
    # Directional accuracy (did we predict the right direction?)
    train_direction_correct = np.sign(y_train_pred) == np.sign(y_train)
    test_direction_correct = np.sign(y_test_pred) == np.sign(y_test)
    
    train_dir_acc = train_direction_correct.mean() * 100
    test_dir_acc = test_direction_correct.mean() * 100
    
    logger.info(f"\nDirectional Accuracy (most important!):")
    logger.info(f"  Train: {train_dir_acc:.1f}%")
    logger.info(f"  Test:  {test_dir_acc:.1f}%")
    
    # Save model
    os.makedirs('models', exist_ok=True)
    model_name = f"{symbol}_regression_{timeframe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    model_path = os.path.join('models', model_name)
    
    model_data = {
        'models': models,
        'scaler': scaler,
        'feature_selector': feature_selector,
        'selected_features': selected_features,
        'symbol': symbol,
        'timeframe': timeframe,
        'metrics': {
            'train_mae': train_mae,
            'test_mae': test_mae,
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_dir_accuracy': train_dir_acc,
            'test_dir_accuracy': test_dir_acc
        }
    }
    
    joblib.dump(model_data, model_path)
    logger.info(f"\n[SAVED] {model_path}")
    
    logger.info("\n" + "="*80)
    logger.info(f"TRAINING COMPLETE FOR {symbol}!")
    logger.info("="*80)
    logger.info(f"Test MAE: {test_mae:.2f} pips")
    logger.info(f"Directional Accuracy: {test_dir_acc:.1f}%")
    logger.info("="*80)
    
    return model_path

if __name__ == "__main__":
    print("="*80)
    print("TRAIN REGRESSION MODELS FOR ALL SYMBOLS")
    print("="*80)
    print("\nThis will train regression models (predict pips movement):")
    print("  - EURUSD")
    print("  - GBPUSD")
    print("  - USDCAD")
    print("  - AUDUSD")
    print("  - NZDUSD")
    print("\nUsing 1h data with 2 years history (BETTER ACCURACY!)")
    print("="*80)
    print()
    
    symbols = ['EURUSD', 'GBPUSD', 'USDCAD', 'AUDUSD', 'NZDUSD']
    trained_models = {}
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/{len(symbols)}] Training {symbol}...")
        print("-"*80)
        
        try:
            model_path = train_regression_model(symbol, timeframe='1h')
            
            if model_path:
                trained_models[symbol] = model_path
                print(f"\n[OK] {symbol} model trained successfully!")
            else:
                print(f"\n[ERROR] Failed to train {symbol} model!")
        except Exception as e:
            print(f"\n[ERROR] {symbol}: {e}")
            import traceback
            traceback.print_exc()
        
        print("-"*80)
    
    print("\n" + "="*80)
    print("ALL MODELS TRAINING COMPLETE!")
    print("="*80)
    print(f"\nSuccessfully trained: {len(trained_models)}/{len(symbols)} models")
    
    if trained_models:
        print("\nTrained models:")
        for symbol, path in trained_models.items():
            model_file = os.path.basename(path)
            print(f"  [OK] {symbol}: {model_file}")
    
    print("\n[SUCCESS] Regression models ready!")
    print("\nNext step: Update bot to use regression models")
    print("="*80 + "\n")

