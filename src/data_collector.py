"""
Data Collector Module
Collects historical and real-time market data from various sources
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import os
from src.utils import TradingLogger


class DataCollector:
    """Collect market data from various sources"""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize data collector
        
        Args:
            data_dir: Directory to store downloaded data
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.logger = TradingLogger("data_collector").get_logger()
    
    def download_forex_data(
        self,
        symbol: str,
        start_date: str,
        end_date: Optional[str] = None,
        interval: str = "1h"
    ) -> pd.DataFrame:
        """
        Download forex data from Yahoo Finance
        
        Args:
            symbol: Currency pair (e.g., EURUSD=X)
            start_date: Start date in format YYYY-MM-DD
            end_date: End date in format YYYY-MM-DD (default: today)
            interval: Data interval (1m, 5m, 15m, 1h, 1d, etc.)
            
        Returns:
            DataFrame with OHLCV data
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        # Add =X suffix for forex pairs if not present
        # But skip if symbol already contains '=' (like GC=F for futures)
        if '=' not in symbol:
            symbol = symbol + '=X'
        
        self.logger.info(f"Downloading {symbol} data from {start_date} to {end_date}")
        
        try:
            # Download data
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date, interval=interval)
            
            if df.empty:
                self.logger.warning(f"No data downloaded for {symbol}")
                return pd.DataFrame()
            
            # Clean and prepare data
            df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
            df.columns = ['open', 'high', 'low', 'close', 'volume']
            df.index.name = 'timestamp'
            
            # Convert to timezone-naive for consistency
            if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
                df.index = df.index.tz_localize(None)
                self.logger.debug(f"Converted index to timezone-naive before saving")
            
            self.logger.info(f"Downloaded {len(df)} bars for {symbol}")
            
            # Save to file
            # Remove suffix (=X for forex, =F for futures like gold)
            clean_symbol = symbol.replace('=X', '').replace('=F', '')
            filename = f"{clean_symbol}_{start_date}_{end_date}_{interval}.csv"
            filepath = os.path.join(self.data_dir, filename)
            df.to_csv(filepath)
            self.logger.info(f"Data saved to {filepath}")
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error downloading data for {symbol}: {e}")
            return pd.DataFrame()
    
    def download_multiple_symbols(
        self,
        symbols: List[str],
        start_date: str,
        end_date: Optional[str] = None,
        interval: str = "1h"
    ) -> Dict[str, pd.DataFrame]:
        """
        Download data for multiple symbols
        
        Args:
            symbols: List of currency pairs
            start_date: Start date
            end_date: End date
            interval: Data interval
            
        Returns:
            Dictionary mapping symbols to DataFrames
        """
        data = {}
        
        for symbol in symbols:
            df = self.download_forex_data(symbol, start_date, end_date, interval)
            if not df.empty:
                data[symbol] = df
        
        return data
    
    def load_data(self, symbol_or_filepath: str, timeframe: str = None) -> pd.DataFrame:
        """
        Load data from CSV file
        
        Args:
            symbol_or_filepath: Symbol (e.g. 'EURUSD') or path to CSV file
            timeframe: Timeframe (e.g. '1h') - required if symbol is provided
            
        Returns:
            DataFrame with market data (timezone-naive)
        """
        # Determine if input is a filepath or symbol
        if symbol_or_filepath.endswith('.csv') or os.path.isfile(symbol_or_filepath):
            filepath = symbol_or_filepath
        else:
            # It's a symbol, find the corresponding file
            symbol = symbol_or_filepath
            if timeframe is None:
                timeframe = '1h'  # Default
            
            # Look for files matching pattern: SYMBOL_*_*_TIMEFRAME.csv
            matching_files = []
            for filename in os.listdir(self.data_dir):
                if filename.startswith(symbol) and filename.endswith(f'{timeframe}.csv'):
                    matching_files.append(os.path.join(self.data_dir, filename))
            
            if not matching_files:
                self.logger.error(f"No data file found for {symbol} with timeframe {timeframe}")
                return pd.DataFrame()
            
            # Use the most recent file
            filepath = max(matching_files, key=os.path.getmtime)
            self.logger.info(f"Using data file: {filepath}")
        
        try:
            # Try to load with 'timestamp' column first, then 'time', then first column
            df = None
            for col in ['timestamp', 'time']:
                try:
                    df = pd.read_csv(filepath, index_col=col, parse_dates=True)
                    # Rename index to 'timestamp' for consistency
                    df.index.name = 'timestamp'
                    break
                except (KeyError, ValueError):
                    continue
            
            # If still not loaded, try with first column
            if df is None:
                df = pd.read_csv(filepath, index_col=0, parse_dates=True)
                # Rename index to 'timestamp' for consistency
                df.index.name = 'timestamp'
            
            # Convert to timezone-naive for easier merging with other features
            if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
                df.index = df.index.tz_localize(None)
                self.logger.debug(f"Converted index to timezone-naive")
            
            self.logger.info(f"Loaded {len(df)} bars from {filepath}")
            return df
        except Exception as e:
            self.logger.error(f"Error loading data from {filepath}: {e}")
            return pd.DataFrame()
    
    def get_latest_data(
        self,
        symbol: str,
        period: str = "1mo",
        interval: str = "1h"
    ) -> pd.DataFrame:
        """
        Get latest market data
        
        Args:
            symbol: Currency pair
            period: Period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval
            
        Returns:
            DataFrame with recent market data
        """
        if not symbol.endswith('=X'):
            symbol = symbol + '=X'
        
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                return pd.DataFrame()
            
            df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
            df.columns = ['open', 'high', 'low', 'close', 'volume']
            df.index.name = 'timestamp'
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error getting latest data for {symbol}: {e}")
            return pd.DataFrame()
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """
        Validate market data quality
        
        Args:
            df: DataFrame to validate
            
        Returns:
            True if data is valid, False otherwise
        """
        if df.empty:
            self.logger.warning("Data is empty")
            return False
        
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            self.logger.warning(f"Missing columns: {missing_columns}")
            return False
        
        # Check for NaN values
        if df.isnull().any().any():
            nan_count = df.isnull().sum().sum()
            self.logger.warning(f"Data contains {nan_count} NaN values")
            # Fill NaN with forward fill
            df.fillna(method='ffill', inplace=True)
        
        # Check for zero or negative prices
        if (df[['open', 'high', 'low', 'close']] <= 0).any().any():
            self.logger.warning("Data contains zero or negative prices")
            return False
        
        # Check if high >= low
        if (df['high'] < df['low']).any():
            self.logger.warning("Data contains bars where high < low")
            return False
        
        self.logger.info("Data validation passed")
        return True


if __name__ == "__main__":
    # Test data collector
    collector = DataCollector()
    
    # Download sample data
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    df = collector.download_forex_data("EURUSD", start_date=start_date, interval="1h")
    
    if not df.empty:
        print(f"\nDownloaded {len(df)} bars")
        print(f"\nFirst 5 rows:")
        print(df.head())
        print(f"\nLast 5 rows:")
        print(df.tail())
        
        # Validate data
        is_valid = collector.validate_data(df)
        print(f"\nData validation: {'✓ Passed' if is_valid else '✗ Failed'}")

