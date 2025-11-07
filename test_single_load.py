"""
Test single symbol data loading
"""

from src.data_collector import DataCollector

collector = DataCollector()

# Test AUDUSD
print("Testing AUDUSD...")
df = collector.load_data('AUDUSD', timeframe='1h')

if df is not None and not df.empty:
    print(f"SUCCESS! Loaded {len(df)} bars")
    print(f"Columns: {list(df.columns)}")
    print(f"\nFirst 3 rows:")
    print(df.head(3))
else:
    print("FAILED! No data loaded")

