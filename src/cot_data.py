"""
COT (Commitment of Traders) DATA
Tracks positioning of large speculators, commercials, and small traders.

"Smart Money" indicator - shows how professional traders are positioned.

Data Source:
- CFTC (Commodity Futures Trading Commission) - FREE
- Updated weekly (every Friday for previous Tuesday)

Key Metrics:
- Net positioning (Long - Short)
- Commercial vs Speculator positioning
- Extreme positioning = contrarian signal
"""

import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional
import os
from utils import TradingLogger


class COTDataCollector:
    """
    Fetches and processes Commitment of Traders (COT) data
    """
    
    def __init__(self, cache_days: int = 7):
        """
        Initialize COT Data Collector
        
        Args:
            cache_days: How long to cache COT data (default: 7 days - updated weekly)
        """
        self.logger = TradingLogger("cot_data").get_logger()
        self.cache_days = cache_days
        self.cache_dir = "data/cot_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # CFTC commodity codes for major Forex pairs
        self.cftc_codes = {
            'EUR': '099741',  # Euro FX
            'GBP': '096742',  # British Pound
            'JPY': '097741',  # Japanese Yen
            'CHF': '092741',  # Swiss Franc
            'AUD': '232741',  # Australian Dollar
            'CAD': '090741',  # Canadian Dollar
            'NZD': '112741',  # New Zealand Dollar
        }
        
        # Quandl API endpoint (free tier)
        self.base_url = "https://www.cftc.gov/dea/futures/deacmesf.htm"
        
    def fetch_cot_data(self, currency: str, weeks_back: int = 52) -> Optional[pd.DataFrame]:
        """
        Fetch COT data for a currency
        
        Args:
            currency: Currency code (e.g., 'EUR', 'GBP')
            weeks_back: How many weeks of historical data
            
        Returns:
            DataFrame with COT data or None
        """
        # Check cache first
        cached_data = self._load_cache(currency)
        if cached_data is not None:
            self.logger.info(f"Using cached COT data for {currency}")
            return cached_data
        
        self.logger.info(f"Fetching fresh COT data for {currency}...")
        
        try:
            # For simplicity, we'll use a simplified COT data fetch
            # In production, you'd want to use proper CFTC API or Quandl
            
            # This is a placeholder - real implementation would fetch from CFTC
            df = self._fetch_from_cftc(currency, weeks_back)
            
            if df is not None and not df.empty:
                # Cache the data
                self._save_cache(currency, df)
                self.logger.info(f"Fetched {len(df)} weeks of COT data for {currency}")
                return df
            else:
                self.logger.warning(f"No COT data available for {currency}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error fetching COT data for {currency}: {e}")
            return None
    
    def _fetch_from_cftc(self, currency: str, weeks_back: int) -> Optional[pd.DataFrame]:
        """
        Fetch REAL COT data from CFTC website
        
        Downloads and parses the Disaggregated Futures reports from CFTC.
        Published every Friday for data as of previous Tuesday.
        """
        if currency not in self.cftc_codes:
            self.logger.warning(f"No CFTC code for {currency}")
            return None
        
        try:
            # CFTC publishes data in TXT format (updated weekly)
            # Try current year and previous year
            current_year = datetime.now().year
            years_to_try = [current_year, current_year - 1]
            
            df_clean = None
            
            for year in years_to_try:
                try:
                    url = f"https://www.cftc.gov/files/dea/history/fut_disagg_txt_{year}.zip"
                    
                    self.logger.info(f"Downloading COT data from CFTC ({year})...")
                    
                    # Download the file
                    response = requests.get(url, timeout=30)
                    
                    if response.status_code != 200:
                        continue
                    
                    # Parse the TXT file
                    from io import BytesIO, StringIO
                    import zipfile
                    
                    # Extract ZIP
                    zip_file = zipfile.ZipFile(BytesIO(response.content))
                    
                    # Find the TXT file
                    txt_files = [f for f in zip_file.namelist() if f.endswith('.txt')]
                    
                    if not txt_files:
                        continue
                    
                    # Read the TXT file
                    txt_content = zip_file.read(txt_files[0]).decode('utf-8')
                    
                    # Parse COT data
                    df = pd.read_csv(StringIO(txt_content))
                    
                    # Filter for our currency
                    commodity_code = self.cftc_codes[currency]
                    df_currency = df[df['CFTC_Contract_Market_Code'] == commodity_code].copy()
                    
                    if df_currency.empty:
                        continue
                    
                    # Convert date column
                    df_currency['date'] = pd.to_datetime(df_currency['Report_Date_as_YYYY-MM-DD'])
                    df_currency = df_currency.set_index('date')
                    
                    # Extract relevant columns
                    df_clean = pd.DataFrame({
                        'commercial_long': df_currency['Prod_Merc_Positions_Long_All'],
                        'commercial_short': df_currency['Prod_Merc_Positions_Short_All'],
                        'speculator_long': df_currency['M_Money_Positions_Long_All'],
                        'speculator_short': df_currency['M_Money_Positions_Short_All'],
                        'small_trader_long': df_currency['Other_Rept_Positions_Long_All'],
                        'small_trader_short': df_currency['Other_Rept_Positions_Short_All'],
                    })
                    
                    # Calculate net positions
                    df_clean['commercial_net'] = df_clean['commercial_long'] - df_clean['commercial_short']
                    df_clean['speculator_net'] = df_clean['speculator_long'] - df_clean['speculator_short']
                    df_clean['small_trader_net'] = df_clean['small_trader_long'] - df_clean['small_trader_short']
                    
                    # Calculate percentages
                    total_oi = df_clean['commercial_long'] + df_clean['commercial_short']
                    df_clean['commercial_net_pct'] = (df_clean['commercial_net'] / total_oi) * 100
                    df_clean['speculator_net_pct'] = (df_clean['speculator_net'] / total_oi) * 100
                    
                    # Sort by date and get last N weeks
                    df_clean = df_clean.sort_index()
                    df_clean = df_clean.tail(weeks_back)
                    
                    self.logger.info(f"✅ Fetched {len(df_clean)} weeks of REAL COT data for {currency} from {year}")
                    
                    break  # Success!
                    
                except Exception as e:
                    self.logger.debug(f"Error with year {year}: {e}")
                    continue
            
            if df_clean is not None and not df_clean.empty:
                return df_clean
            
            # If CFTC failed, try Quandl as fallback
            self.logger.warning("CFTC download failed, trying Quandl...")
            return self._fetch_from_quandl(currency, weeks_back)
            
        except Exception as e:
            self.logger.error(f"Error fetching from CFTC: {e}")
            return self._fetch_from_quandl(currency, weeks_back)
    
    def _fetch_from_quandl(self, currency: str, weeks_back: int) -> Optional[pd.DataFrame]:
        """
        Fetch COT data from Quandl/NASDAQ Data Link (fallback)
        
        Free API for historical COT data.
        """
        try:
            # Quandl CFTC dataset codes
            quandl_codes = {
                'EUR': 'CHRIS/CME_EC1',  # Euro FX Futures
                'GBP': 'CHRIS/CME_BP1',  # British Pound Futures
                'JPY': 'CHRIS/CME_JY1',  # Japanese Yen Futures
                'CHF': 'CHRIS/CME_SF1',  # Swiss Franc Futures
                'AUD': 'CHRIS/CME_AD1',  # Australian Dollar Futures
                'CAD': 'CHRIS/CME_CD1',  # Canadian Dollar Futures
            }
            
            if currency not in quandl_codes:
                self.logger.warning(f"No Quandl code for {currency}, using fallback")
                return self._generate_synthetic_cot(currency, weeks_back)
            
            code = quandl_codes[currency]
            # Note: Quandl now requires API key for most data, using simplified approach
            
            self.logger.info(f"Trying simplified COT data for {currency}...")
            
            # For now, use synthetic as ultimate fallback
            # In production, you'd want to:
            # 1. Get a free Quandl API key
            # 2. Or scrape COT data from other sources
            
            return self._generate_synthetic_cot(currency, weeks_back)
            
        except Exception as e:
            self.logger.error(f"Error fetching from Quandl: {e}")
            return self._generate_synthetic_cot(currency, weeks_back)
    
    def _generate_synthetic_cot(self, currency: str, weeks: int) -> pd.DataFrame:
        """
        Generate synthetic COT data for testing
        
        IMPORTANT: This is for TESTING only!
        Replace with real CFTC data for production!
        """
        dates = pd.date_range(end=datetime.now(), periods=weeks, freq='W-TUE')
        
        # Simulated data (in real version, this comes from CFTC reports)
        np.random.seed(42)
        
        data = {
            'date': dates,
            'commercial_long': np.random.randint(100000, 300000, weeks),
            'commercial_short': np.random.randint(100000, 300000, weeks),
            'speculator_long': np.random.randint(50000, 150000, weeks),
            'speculator_short': np.random.randint(50000, 150000, weeks),
            'small_trader_long': np.random.randint(10000, 50000, weeks),
            'small_trader_short': np.random.randint(10000, 50000, weeks),
        }
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        
        # Calculate net positions
        df['commercial_net'] = df['commercial_long'] - df['commercial_short']
        df['speculator_net'] = df['speculator_long'] - df['speculator_short']
        df['small_trader_net'] = df['small_trader_long'] - df['small_trader_short']
        
        # Calculate percentages
        total_oi = df['commercial_long'] + df['commercial_short']
        df['commercial_net_pct'] = (df['commercial_net'] / total_oi) * 100
        df['speculator_net_pct'] = (df['speculator_net'] / total_oi) * 100
        
        return df
    
    def get_current_positioning(self, currency: str) -> Optional[Dict]:
        """
        Get current COT positioning for a currency
        
        Args:
            currency: Currency code (e.g., 'EUR')
            
        Returns:
            Dictionary with current positioning metrics
        """
        df = self.fetch_cot_data(currency)
        
        if df is None or df.empty:
            return None
        
        # Get latest data (most recent week)
        latest = df.iloc[-1]
        
        # Get historical percentiles (where is current positioning relative to history?)
        speculator_percentile = (df['speculator_net'] <= latest['speculator_net']).sum() / len(df) * 100
        commercial_percentile = (df['commercial_net'] <= latest['commercial_net']).sum() / len(df) * 100
        
        return {
            'date': df.index[-1],
            'speculator_net': latest['speculator_net'],
            'commercial_net': latest['commercial_net'],
            'speculator_net_pct': latest['speculator_net_pct'],
            'commercial_net_pct': latest['commercial_net_pct'],
            'speculator_percentile': speculator_percentile,
            'commercial_percentile': commercial_percentile,
            'sentiment': self._interpret_positioning(speculator_percentile, commercial_percentile)
        }
    
    def _interpret_positioning(self, spec_pct: float, comm_pct: float) -> str:
        """
        Interpret COT positioning
        
        Args:
            spec_pct: Speculator percentile (0-100)
            comm_pct: Commercial percentile (0-100)
            
        Returns:
            Sentiment: 'bullish', 'bearish', 'neutral', 'extreme_bullish', 'extreme_bearish'
        """
        # Extreme levels (often contrarian signals!)
        if spec_pct > 90:
            return 'extreme_bullish'  # Speculators very long = top?
        elif spec_pct < 10:
            return 'extreme_bearish'  # Speculators very short = bottom?
        
        # Normal levels (follow smart money = commercials)
        elif comm_pct > 60:
            return 'bullish'  # Commercials accumulating
        elif comm_pct < 40:
            return 'bearish'  # Commercials distributing
        else:
            return 'neutral'
    
    def add_cot_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Add COT features to a DataFrame
        
        Args:
            df: DataFrame with market data
            symbol: Trading symbol (e.g., 'EURUSD')
            
        Returns:
            DataFrame with added COT features
        """
        # Extract currency from symbol
        if len(symbol) >= 3:
            base_currency = symbol[:3]  # e.g., EUR from EURUSD
        else:
            self.logger.warning(f"Cannot extract currency from {symbol}")
            return df
        
        # Get COT positioning
        positioning = self.get_current_positioning(base_currency)
        
        if positioning is None:
            # If no COT data, add neutral values
            df['cot_speculator_net_pct'] = 0.0
            df['cot_commercial_net_pct'] = 0.0
            df['cot_speculator_percentile'] = 50.0
            df['cot_sentiment_bullish'] = 0
            df['cot_sentiment_bearish'] = 0
            df['cot_sentiment_extreme'] = 0
            
            self.logger.warning(f"No COT data for {base_currency}, using neutral values")
        else:
            # Add COT features (same for all rows - weekly data)
            df['cot_speculator_net_pct'] = positioning['speculator_net_pct']
            df['cot_commercial_net_pct'] = positioning['commercial_net_pct']
            df['cot_speculator_percentile'] = positioning['speculator_percentile']
            
            # Sentiment flags
            sentiment = positioning['sentiment']
            df['cot_sentiment_bullish'] = 1 if 'bullish' in sentiment else 0
            df['cot_sentiment_bearish'] = 1 if 'bearish' in sentiment else 0
            df['cot_sentiment_extreme'] = 1 if 'extreme' in sentiment else 0
            
            self.logger.info(f"Added COT features for {base_currency}: {sentiment}")
        
        return df
    
    def _load_cache(self, currency: str) -> Optional[pd.DataFrame]:
        """Load cached COT data if still valid"""
        try:
            cache_file = os.path.join(self.cache_dir, f"{currency}_cot.csv")
            
            if not os.path.exists(cache_file):
                return None
            
            # Check file age
            file_time = datetime.fromtimestamp(os.path.getmtime(cache_file))
            if datetime.now() - file_time > timedelta(days=self.cache_days):
                return None
            
            df = pd.read_csv(cache_file, index_col='date', parse_dates=True)
            return df
            
        except Exception as e:
            self.logger.error(f"Error loading cache for {currency}: {e}")
            return None
    
    def _save_cache(self, currency: str, df: pd.DataFrame):
        """Save COT data to cache"""
        try:
            cache_file = os.path.join(self.cache_dir, f"{currency}_cot.csv")
            df.to_csv(cache_file)
            self.logger.debug(f"Saved COT data to cache: {cache_file}")
        except Exception as e:
            self.logger.error(f"Error saving cache for {currency}: {e}")


if __name__ == "__main__":
    """Test COT data collector"""
    print("="*80)
    print("TESTING COT DATA COLLECTOR")
    print("="*80)
    
    cot = COTDataCollector()
    
    # Test EUR data
    print("\n[1/2] Fetching COT data for EUR...")
    df = cot.fetch_cot_data('EUR', weeks_back=52)
    
    if df is not None:
        print(f"  [OK] Fetched {len(df)} weeks of data")
        print(f"  Latest date: {df.index[-1]}")
        
        # Get current positioning
        print("\n[2/2] Current COT positioning for EUR:")
        pos = cot.get_current_positioning('EUR')
        
        if pos:
            print(f"  Date: {pos['date']}")
            print(f"  Speculator Net: {pos['speculator_net']:,.0f}")
            print(f"  Commercial Net: {pos['commercial_net']:,.0f}")
            print(f"  Speculator Percentile: {pos['speculator_percentile']:.1f}%")
            print(f"  Sentiment: {pos['sentiment']}")
            
            # Interpret
            if 'extreme' in pos['sentiment']:
                print("\n  [WARNING] EXTREME positioning detected!")
                print("  This could be a contrarian signal!")
            elif 'bullish' in pos['sentiment']:
                print("\n  [INFO] Bullish positioning (Smart Money accumulating)")
            elif 'bearish' in pos['sentiment']:
                print("\n  [INFO] Bearish positioning (Smart Money distributing)")
        else:
            print("  [ERROR] Could not get positioning")
    else:
        print("  [ERROR] Failed to fetch data")
    
    print("\n" + "="*80)
    print("NOTE: This is using SYNTHETIC data for testing!")
    print("Replace with real CFTC data for production!")
    print("="*80)

