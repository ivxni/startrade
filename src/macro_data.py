"""
Macroeconomic Data Module
Fetches and integrates macro indicators (interest rates, inflation, GDP, etc.)
Uses FRED API (Federal Reserve Economic Data) - FREE but requires API key
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import requests
from datetime import datetime, timedelta
import os
from utils import TradingLogger


class MacroDataCollector:
    """Collect macroeconomic data for forex trading"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize macro data collector
        
        Args:
            config: Configuration dictionary (should contain fred_api_key)
        """
        self.config = config or {}
        self.logger = TradingLogger("macro_data").get_logger()
        self.api_key = self.config.get('data', {}).get('fred_api_key', None)
        self.base_url = "https://api.stlouisfed.org/fred/series/observations"
        
        # FRED series IDs for key macro indicators
        self.series_map = {
            # Interest Rates
            'fed_funds_rate': 'DFF',  # Federal Funds Effective Rate
            'us_10y_yield': 'DGS10',  # 10-Year Treasury Constant Maturity Rate
            'us_2y_yield': 'DGS2',    # 2-Year Treasury Constant Maturity Rate
            'ecb_rate': 'ECBDFR',     # ECB Deposit Facility Rate
            
            # Inflation
            'us_cpi': 'CPIAUCSL',     # US Consumer Price Index
            'us_pce': 'PCEPI',        # US Personal Consumption Expenditures Price Index
            
            # Economic Activity
            'us_gdp': 'GDP',          # US Real GDP
            'us_unemployment': 'UNRATE',  # US Unemployment Rate
            'us_retail_sales': 'RSXFS',   # US Retail Sales
            'us_industrial_production': 'INDPRO',  # US Industrial Production Index
            
            # Dollar Index (Trade Weighted)
            'dxy_broad': 'DTWEXBGS',  # Trade Weighted US Dollar Index: Broad
            'dxy_major': 'DTWEXAFEGS',  # Trade Weighted US Dollar Index: Major Currencies
        }
    
    def fetch_fred_series(
        self,
        series_id: str,
        start_date: str = None,
        end_date: str = None
    ) -> pd.DataFrame:
        """
        Fetch data from FRED API
        
        Args:
            series_id: FRED series ID
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            DataFrame with date and value columns
        """
        if not self.api_key:
            self.logger.warning("FRED API key not configured. Set 'fred_api_key' in config.")
            return pd.DataFrame()
        
        # Default to last 2 years if not specified
        if not start_date:
            start_date = (datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        params = {
            'series_id': series_id,
            'api_key': self.api_key,
            'file_type': 'json',
            'observation_start': start_date,
            'observation_end': end_date
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            observations = data.get('observations', [])
            
            if not observations:
                self.logger.warning(f"No data returned for series {series_id}")
                return pd.DataFrame()
            
            # Convert to DataFrame
            df = pd.DataFrame(observations)
            df['date'] = pd.to_datetime(df['date'])
            df['value'] = pd.to_numeric(df['value'], errors='coerce')
            df = df[['date', 'value']].dropna()
            df = df.set_index('date')
            
            self.logger.info(f"Fetched {len(df)} observations for {series_id}")
            return df
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching FRED series {series_id}: {e}")
            return pd.DataFrame()
    
    def fetch_all_macro_indicators(
        self,
        start_date: str = None,
        end_date: str = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Fetch all configured macro indicators
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            
        Returns:
            Dictionary of {indicator_name: DataFrame}
        """
        all_data = {}
        
        for name, series_id in self.series_map.items():
            self.logger.info(f"Fetching {name} ({series_id})...")
            df = self.fetch_fred_series(series_id, start_date, end_date)
            if not df.empty:
                all_data[name] = df
        
        return all_data
    
    def merge_macro_features(
        self,
        price_df: pd.DataFrame,
        macro_data: Dict[str, pd.DataFrame],
        forward_fill_limit: int = 30
    ) -> pd.DataFrame:
        """
        Merge macro indicators with price data
        
        Args:
            price_df: DataFrame with price data (must have DateTimeIndex)
            macro_data: Dictionary of macro data {name: DataFrame}
            forward_fill_limit: Max days to forward fill macro data
            
        Returns:
            DataFrame with macro features added
        """
        df = price_df.copy()
        
        # Ensure price_df index is timezone-naive for easier merging
        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        
        for name, macro_df in macro_data.items():
            # Resample macro data to match price frequency
            # Most macro data is daily or less frequent
            macro_series = macro_df['value']
            
            # Ensure macro index is also timezone-naive
            if isinstance(macro_series.index, pd.DatetimeIndex) and macro_series.index.tz is not None:
                macro_series.index = macro_series.index.tz_localize(None) 
            
            # Reindex to price data frequency and forward fill
            # (macro data typically updates less frequently than price data)
            macro_aligned = macro_series.reindex(df.index, method='ffill', limit=forward_fill_limit)
            
            df[f'macro_{name}'] = macro_aligned
            
            # Add rate of change for economic indicators
            # Use fill_method=None to avoid FutureWarning (pandas 2.x)
            df[f'macro_{name}_change_1m'] = macro_aligned.pct_change(20, fill_method=None)  # ~1 month
            df[f'macro_{name}_change_3m'] = macro_aligned.pct_change(60, fill_method=None)  # ~3 months
        
        # Derive additional features
        
        # Yield Curve (2Y-10Y spread) - Leading recession indicator
        if 'macro_us_10y_yield' in df.columns and 'macro_us_2y_yield' in df.columns:
            df['macro_yield_curve_slope'] = df['macro_us_10y_yield'] - df['macro_us_2y_yield']
            df['macro_yield_curve_inverted'] = (df['macro_yield_curve_slope'] < 0).astype(int)
        
        # Interest rate differential (Fed vs ECB) - Key for EURUSD
        if 'macro_fed_funds_rate' in df.columns and 'macro_ecb_rate' in df.columns:
            df['macro_interest_rate_differential'] = df['macro_fed_funds_rate'] - df['macro_ecb_rate']
        
        # Real interest rate (nominal rate - inflation)
        if 'macro_fed_funds_rate' in df.columns and 'macro_us_cpi' in df.columns:
            inflation_rate = df['macro_us_cpi'].pct_change(12) * 100  # YoY inflation
            df['macro_real_interest_rate'] = df['macro_fed_funds_rate'] - inflation_rate
        
        self.logger.info(f"Added {len([col for col in df.columns if col.startswith('macro_')])} macro features")
        
        return df
    
    def add_macro_features_to_symbol(
        self,
        symbol: str,
        price_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Fetch and add macro features for a specific symbol
        
        Args:
            symbol: Trading symbol (e.g., EURUSD)
            price_df: DataFrame with price data
            
        Returns:
            DataFrame with macro features added
        """
        if not self.api_key:
            self.logger.warning("Skipping macro features - no FRED API key configured")
            self.logger.info("Get a free API key at: https://fred.stlouisfed.org/docs/api/api_key.html")
            return price_df
        
        # Determine date range from price data
        start_date = price_df.index.min().strftime('%Y-%m-%d')
        end_date = price_df.index.max().strftime('%Y-%m-%d')
        
        # Fetch macro data
        macro_data = self.fetch_all_macro_indicators(start_date, end_date)
        
        if not macro_data:
            self.logger.warning("No macro data fetched")
            return price_df
        
        # Merge with price data
        df_enhanced = self.merge_macro_features(price_df, macro_data)
        
        return df_enhanced


class DummyMacroDataCollector(MacroDataCollector):
    """
    Dummy collector that creates synthetic macro features without API key
    Use only for testing/demo purposes
    """
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.logger.warning("Using DUMMY macro data - not real economic indicators!")
    
    def add_macro_features_to_symbol(
        self,
        symbol: str,
        price_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Add dummy macro features (random walk + trend)
        
        Args:
            symbol: Trading symbol
            price_df: DataFrame with price data
            
        Returns:
            DataFrame with dummy macro features
        """
        df = price_df.copy()
        
        # Create dummy features with realistic names but synthetic data
        np.random.seed(42)
        n = len(df)
        
        # Interest rates (slow-moving, mean-reverting)
        df['macro_fed_funds_rate'] = 4.5 + np.random.randn(n).cumsum() * 0.01
        df['macro_us_10y_yield'] = 4.0 + np.random.randn(n).cumsum() * 0.01
        df['macro_us_2y_yield'] = 4.2 + np.random.randn(n).cumsum() * 0.01
        
        # Yield curve
        df['macro_yield_curve_slope'] = df['macro_us_10y_yield'] - df['macro_us_2y_yield']
        df['macro_yield_curve_inverted'] = (df['macro_yield_curve_slope'] < 0).astype(int)
        
        # DXY (correlated with USD pairs)
        df['macro_dxy_broad'] = 100 + np.random.randn(n).cumsum() * 0.05
        
        # Add rate of change
        for col in ['macro_fed_funds_rate', 'macro_us_10y_yield', 'macro_dxy_broad']:
            df[f'{col}_change_1m'] = df[col].pct_change(20)
            df[f'{col}_change_3m'] = df[col].pct_change(60)
        
        self.logger.warning("Created DUMMY macro features - not for production use!")
        
        return df


if __name__ == "__main__":
    # Test macro data collector
    import yaml
    
    # Try to load config
    config_path = '../config/config.yaml'
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    else:
        config = {}
    
    # Use dummy collector for testing
    collector = DummyMacroDataCollector(config)
    
    # Create sample price data
    dates = pd.date_range(start='2023-01-01', end='2024-01-01', freq='1h')
    price_df = pd.DataFrame({
        'open': 1.08 + np.random.randn(len(dates)) * 0.001,
        'high': 1.08 + np.random.randn(len(dates)) * 0.001 + 0.0005,
        'low': 1.08 + np.random.randn(len(dates)) * 0.001 - 0.0005,
        'close': 1.08 + np.random.randn(len(dates)) * 0.001,
        'volume': np.random.randint(1000, 10000, len(dates))
    }, index=dates)
    
    # Add macro features
    df_enhanced = collector.add_macro_features_to_symbol('EURUSD', price_df)
    
    print(f"\nOriginal shape: {price_df.shape}")
    print(f"Enhanced shape: {df_enhanced.shape}")
    print(f"\nMacro columns:")
    macro_cols = [col for col in df_enhanced.columns if col.startswith('macro_')]
    print(macro_cols)
    print(f"\nSample data:")
    print(df_enhanced[macro_cols].tail())

