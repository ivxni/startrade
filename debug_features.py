"""
Debug Script - Check what's happening with features
"""

import sys
sys.path.append('src')

import pandas as pd
from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from utils import ConfigLoader

print("="*60)
print("DEBUG: Feature Engineering")
print("="*60)

# Load config
config = ConfigLoader.load_config('config/config.yaml')
print(f"\nEMA Periods in config: {config.get('indicators', {}).get('ema_periods')}")

# Load data
collector = DataCollector()
df = collector.load_data('data/EURUSD_2024-10-30_2025-10-30_1h.csv')

print(f"\nOriginal data shape: {df.shape}")
print(f"Original columns: {df.columns.tolist()}")
print(f"\nFirst 5 rows:")
print(df.head())
print(f"\nAny NaN in original? {df.isnull().any().any()}")

# Add features step by step
engineer = FeatureEngineer(config)

print("\n" + "="*60)
print("Adding features...")
print("="*60)

df_features = engineer.add_all_features(df)

print(f"\nAfter features shape: {df_features.shape}")
print(f"Features added: {len(df_features.columns) - len(df.columns)}")

if df_features.empty:
    print("\n⚠️  ALLE DATEN GELÖSCHT!")
    print("\nLet's check each indicator separately:")
    
    # Test each indicator
    df_test = df.copy()
    
    # EMA
    print("\nTesting EMA...")
    for period in [9, 21, 50]:
        df_test[f'ema_{period}'] = engineer.calculate_ema(df, period)
    print(f"After EMA: {df_test.dropna().shape}")
    
    # RSI
    print("\nTesting RSI...")
    df_test['rsi'] = engineer.calculate_rsi(df, 14)
    print(f"After RSI: {df_test.dropna().shape}")
    
    # MACD
    print("\nTesting MACD...")
    macd_data = engineer.calculate_macd(df)
    df_test['macd'] = macd_data['macd']
    print(f"After MACD: {df_test.dropna().shape}")
    
else:
    print(f"\n✓ SUCCESS! {len(df_features)} rows available for training")
    print(f"\nFeature columns:")
    for col in df_features.columns:
        if col not in df.columns:
            nan_count = df_features[col].isnull().sum()
            print(f"  {col}: {nan_count} NaN")
    
    # Create target
    print("\nCreating target...")
    df_features['target'] = engineer.create_target(df_features)
    df_features = df_features.dropna()
    
    print(f"\nFinal shape after target: {df_features.shape}")
    print(f"\nTarget distribution:")
    print(df_features['target'].value_counts())

print("\n" + "="*60)

