"""
Automatic Data Collection
Downloads new market data daily from MT5
"""

import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict
import os
from utils import TradingLogger
from data_collector import DataCollector


class AutoDataCollector:
    """
    Automatically collects new market data from MT5
    """
    
    def __init__(self):
        """Initialize auto data collector"""
        self.logger = TradingLogger("auto_data").get_logger()
        self.data_collector = DataCollector("data")
        
        self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
        self.timeframes = {
            '5m': mt5.TIMEFRAME_M5,
            '15m': mt5.TIMEFRAME_M15,
            '1h': mt5.TIMEFRAME_H1
        }
        
        self.logger.info("Auto Data Collector initialized")
    
    def connect_mt5(self) -> bool:
        """Connect to MT5"""
        if not mt5.initialize():
            self.logger.error("MT5 initialization failed")
            return False
        
        self.logger.info("✅ Connected to MT5")
        return True
    
    def collect_latest_data(self, symbol: str, timeframe_str: str = '5m', days_back: int = 7) -> pd.DataFrame:
        """
        Collect latest data for symbol
        
        Args:
            symbol: Trading symbol
            timeframe_str: Timeframe ('5m', '15m', '1h')
            days_back: How many days to collect
            
        Returns:
            DataFrame with OHLCV data
        """
        if timeframe_str not in self.timeframes:
            self.logger.error(f"Invalid timeframe: {timeframe_str}")
            return pd.DataFrame()
        
        timeframe = self.timeframes[timeframe_str]
        
        # Calculate number of bars needed
        bars_per_day = {
            '5m': 288,   # 24h * 60min / 5min
            '15m': 96,   # 24h * 60min / 15min
            '1h': 24     # 24h
        }
        
        bars_needed = bars_per_day[timeframe_str] * days_back
        
        # Get rates from MT5
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars_needed)
        
        if rates is None or len(rates) == 0:
            self.logger.error(f"Failed to get rates for {symbol}")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        df.index.name = 'timestamp'
        
        # Rename columns
        df.rename(columns={
            'open': 'open',
            'high': 'high',
            'low': 'low',
            'close': 'close',
            'tick_volume': 'volume'
        }, inplace=True)
        
        df = df[['open', 'high', 'low', 'close', 'volume']]
        
        self.logger.info(f"✅ Collected {len(df)} bars for {symbol} ({timeframe_str})")
        
        return df
    
    def save_data(self, symbol: str, timeframe: str, df: pd.DataFrame):
        """
        Save data to CSV file
        
        Args:
            symbol: Trading symbol
            timeframe: Timeframe string
            df: DataFrame to save
        """
        if df.empty:
            self.logger.warning(f"No data to save for {symbol}")
            return
        
        # Generate filename with date range
        start_date = df.index.min().strftime('%Y%m%d')
        end_date = df.index.max().strftime('%Y%m%d')
        
        filename = f"{symbol}_{start_date}_{end_date}_{timeframe}.csv"
        filepath = os.path.join("data", filename)
        
        # Save
        df.to_csv(filepath)
        
        self.logger.info(f"✅ Saved {filepath}")
    
    def collect_all_symbols(self, timeframe: str = '5m', days_back: int = 7):
        """
        Collect data for all symbols
        
        Args:
            timeframe: Timeframe to collect
            days_back: Days to collect
        """
        self.logger.info("="*80)
        self.logger.info(f"AUTO DATA COLLECTION: {timeframe}, {days_back} days")
        self.logger.info("="*80)
        
        if not self.connect_mt5():
            return
        
        for symbol in self.symbols:
            try:
                self.logger.info(f"\n[{symbol}] Collecting...")
                
                df = self.collect_latest_data(symbol, timeframe, days_back)
                
                if not df.empty:
                    self.save_data(symbol, timeframe, df)
                else:
                    self.logger.warning(f"[{symbol}] No data collected")
                    
            except Exception as e:
                self.logger.error(f"[{symbol}] Error: {e}")
                continue
        
        mt5.shutdown()
        
        self.logger.info("\n" + "="*80)
        self.logger.info("AUTO DATA COLLECTION COMPLETE!")
        self.logger.info("="*80)
    
    def update_historical_data(self, symbol: str, timeframe: str = '5m'):
        """
        Update historical data (merge old + new)
        
        Args:
            symbol: Trading symbol
            timeframe: Timeframe
        """
        # Find most recent file for symbol
        data_dir = "data"
        files = [f for f in os.listdir(data_dir) if f.startswith(symbol) and timeframe in f and f.endswith('.csv')]
        
        if not files:
            self.logger.warning(f"No existing data for {symbol}")
            # Just collect new data
            self.collect_all_symbols(timeframe, 60)  # Get 60 days
            return
        
        # Load most recent file
        latest_file = sorted(files)[-1]
        filepath = os.path.join(data_dir, latest_file)
        
        self.logger.info(f"Loading existing data: {latest_file}")
        
        df_old = pd.read_csv(filepath, index_col=0, parse_dates=True)
        
        # Get last date
        last_date = df_old.index.max()
        days_since = (datetime.now() - last_date).days + 1
        
        self.logger.info(f"Last data point: {last_date}, {days_since} days ago")
        
        if days_since < 1:
            self.logger.info("Data is up-to-date!")
            return
        
        # Collect new data
        if not self.connect_mt5():
            return
        
        df_new = self.collect_latest_data(symbol, timeframe, days_since)
        
        if df_new.empty:
            self.logger.warning("No new data collected")
            mt5.shutdown()
            return
        
        # Merge old + new (remove duplicates)
        df_combined = pd.concat([df_old, df_new])
        df_combined = df_combined[~df_combined.index.duplicated(keep='last')]
        df_combined = df_combined.sort_index()
        
        self.logger.info(f"✅ Merged: {len(df_old)} old + {len(df_new)} new = {len(df_combined)} total")
        
        # Save combined
        self.save_data(symbol, timeframe, df_combined)
        
        mt5.shutdown()


if __name__ == "__main__":
    """Test auto data collector"""
    print("="*80)
    print("TESTING AUTO DATA COLLECTOR")
    print("="*80)
    
    collector = AutoDataCollector()
    
    # Test collecting 7 days of 5m data
    collector.collect_all_symbols(timeframe='5m', days_back=7)
    
    print("\n" + "="*80)
    print("AUTO DATA COLLECTION TEST COMPLETE!")
    print("="*80)

