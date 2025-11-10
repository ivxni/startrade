"""
Macroeconomic Data Collector
Collects economic indicators from FRED, ECB, etc.
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MacroDataCollector:
    """Collect macroeconomic indicators"""
    
    def __init__(self, fred_api_key: str = None):
        self.fred_api_key = fred_api_key or "3f6f79f2788c8d1c39f91e8574cc6ac1"
        self.fred_base_url = "https://api.stlouisfed.org/fred/series/observations"
        
        # FRED Series IDs for key indicators
        self.series_map = {
            # Interest Rates
            'EUR_RATE': 'ECBDFR',  # ECB Deposit Facility Rate
            'USD_RATE': 'FEDFUNDS',  # Federal Funds Rate
            'GBP_RATE': 'GBRCPIALLMINMEI',  # UK CPI (BoE Rate nicht mehr verfügbar)
            'JPY_RATE': 'INTDSRJPM193N',  # Japan Policy Rate
            'CAD_RATE': 'IRSTCI01CAM156N',  # Canada Policy Rate
            'AUD_RATE': 'IRSTCI01AUM156N',  # Australia Policy Rate
            'NZD_RATE': 'IRSTCI01NZM156N',  # New Zealand Policy Rate
            
            # Economic Indicators
            'US_GDP': 'GDP',
            'US_CPI': 'CPIAUCSL',
            'US_UNEMPLOYMENT': 'UNRATE',
            'EUR_GDP': 'CLVMNACSCAB1GQEU272020',
            'EUR_CPI': 'CP0000EZ19M086NEST',
            
            # Market Indicators
            'VIX': 'VIXCLS',  # Volatility Index
            'US_10Y': 'DGS10',  # 10-Year Treasury Yield
            'US_2Y': 'DGS2',  # 2-Year Treasury Yield
            'DOLLAR_INDEX': 'DTWEXBGS',  # Dollar Index (Trade Weighted)
            'OIL': 'DCOILWTICO',  # WTI Oil Price
        }
    
    def get_fred_data(self, series_id: str, days: int = 365) -> pd.DataFrame:
        """
        Get data from FRED API
        
        Args:
            series_id: FRED series identifier
            days: Number of days to look back
            
        Returns:
            DataFrame with date and value
        """
        try:
            start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            params = {
                'series_id': series_id,
                'api_key': self.fred_api_key,
                'file_type': 'json',
                'observation_start': start_date,
                'sort_order': 'desc'
            }
            
            response = requests.get(self.fred_base_url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                observations = data.get('observations', [])
                
                if observations:
                    df = pd.DataFrame(observations)
                    df['date'] = pd.to_datetime(df['date'])
                    df['value'] = pd.to_numeric(df['value'], errors='coerce')
                    df = df[['date', 'value']].dropna()
                    df = df.sort_values('date')
                    
                    logger.info(f"Fetched {len(df)} observations for {series_id}")
                    return df
                else:
                    logger.warning(f"No observations for {series_id}")
                    return pd.DataFrame()
            else:
                logger.error(f"FRED API error: {response.status_code} for {series_id}")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"Error fetching FRED data for {series_id}: {e}")
            return pd.DataFrame()
    
    def get_interest_rate_differential(self, symbol: str) -> Optional[float]:
        """
        Get interest rate differential for currency pair
        
        Args:
            symbol: Currency pair (e.g., 'EURUSD')
            
        Returns:
            Interest rate differential (base - quote) or None
        """
        base = symbol[:3]
        quote = symbol[3:6]
        
        # Get rates
        base_series = f"{base}_RATE"
        quote_series = f"{quote}_RATE"
        
        if base_series not in self.series_map or quote_series not in self.series_map:
            logger.warning(f"Interest rate data not available for {symbol}")
            return None
        
        base_df = self.get_fred_data(self.series_map[base_series], days=30)
        quote_df = self.get_fred_data(self.series_map[quote_series], days=30)
        
        if base_df.empty or quote_df.empty:
            return None
        
        base_rate = base_df['value'].iloc[-1]
        quote_rate = quote_df['value'].iloc[-1]
        
        differential = base_rate - quote_rate
        
        logger.info(f"{symbol} Rate Differential: {base_rate:.2f}% - {quote_rate:.2f}% = {differential:.2f}%")
        
        return differential
    
    def get_vix_level(self) -> Optional[float]:
        """Get current VIX (market fear gauge)"""
        df = self.get_fred_data(self.series_map['VIX'], days=7)
        if not df.empty:
            return df['value'].iloc[-1]
        return None
    
    def get_gold_price(self) -> Optional[float]:
        """Get current gold price (safe haven indicator)"""
        df = self.get_fred_data(self.series_map['GOLD'], days=7)
        if not df.empty:
            return df['value'].iloc[-1]
        return None
    
    def get_oil_price(self) -> Optional[float]:
        """Get current oil price (affects CAD, NOK)"""
        df = self.get_fred_data(self.series_map['OIL'], days=7)
        if not df.empty:
            return df['value'].iloc[-1]
        return None
    
    def get_macro_snapshot(self, symbol: str) -> Dict:
        """
        Get comprehensive macro snapshot for a currency pair
        
        Returns:
            Dictionary with all macro indicators
        """
        snapshot = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'interest_rate_differential': self.get_interest_rate_differential(symbol),
            'vix': self.get_vix_level(),
            'gold_price': self.get_gold_price(),
            'oil_price': self.get_oil_price()
        }
        
        # Risk sentiment
        if snapshot['vix'] is not None:
            if snapshot['vix'] < 15:
                snapshot['risk_sentiment'] = 'RISK_ON'
            elif snapshot['vix'] < 25:
                snapshot['risk_sentiment'] = 'NEUTRAL'
            else:
                snapshot['risk_sentiment'] = 'RISK_OFF'
        else:
            snapshot['risk_sentiment'] = 'UNKNOWN'
        
        return snapshot
    
    def get_historical_macro_data(self, symbol: str, days: int = 365) -> pd.DataFrame:
        """
        Get historical macro data for feature engineering
        
        Returns:
            DataFrame with date as index and macro indicators as columns
        """
        all_data = []
        
        # Interest rates
        rate_diff = []
        base = symbol[:3]
        quote = symbol[3:6]
        
        base_series = self.series_map.get(f"{base}_RATE")
        quote_series = self.series_map.get(f"{quote}_RATE")
        
        if base_series and quote_series:
            base_df = self.get_fred_data(base_series, days=days)
            quote_df = self.get_fred_data(quote_series, days=days)
            
            if not base_df.empty and not quote_df.empty:
                # Merge on date
                merged = pd.merge(base_df, quote_df, on='date', suffixes=('_base', '_quote'))
                merged['rate_differential'] = merged['value_base'] - merged['value_quote']
                all_data.append(merged[['date', 'rate_differential']])
        
        # VIX
        vix_df = self.get_fred_data(self.series_map['VIX'], days=days)
        if not vix_df.empty:
            vix_df = vix_df.rename(columns={'value': 'vix'})
            all_data.append(vix_df)
        
        # Gold
        gold_df = self.get_fred_data(self.series_map['GOLD'], days=days)
        if not gold_df.empty:
            gold_df = gold_df.rename(columns={'value': 'gold_price'})
            all_data.append(gold_df)
        
        # Oil
        oil_df = self.get_fred_data(self.series_map['OIL'], days=days)
        if not oil_df.empty:
            oil_df = oil_df.rename(columns={'value': 'oil_price'})
            all_data.append(oil_df)
        
        # Merge all data
        if not all_data:
            return pd.DataFrame()
        
        result = all_data[0]
        for df in all_data[1:]:
            result = pd.merge(result, df, on='date', how='outer')
        
        result = result.sort_values('date')
        result = result.set_index('date')
        
        # Forward fill missing values (macro data is often monthly/quarterly)
        result = result.fillna(method='ffill')
        
        logger.info(f"Built macro dataset: {len(result)} rows, {len(result.columns)} features")
        
        return result


if __name__ == '__main__':
    # Test the macro collector
    collector = MacroDataCollector()
    
    print("="*80)
    print("TESTING MACRO DATA COLLECTOR")
    print("="*80)
    
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    for symbol in symbols:
        print(f"\n[{symbol}]")
        print("-"*80)
        
        # Get macro snapshot
        snapshot = collector.get_macro_snapshot(symbol)
        
        print(f"Interest Rate Differential: {snapshot['interest_rate_differential']}")
        print(f"VIX: {snapshot['vix']}")
        print(f"Gold Price: ${snapshot['gold_price']}")
        print(f"Oil Price: ${snapshot['oil_price']}")
        print(f"Risk Sentiment: {snapshot['risk_sentiment']}")
    
    # Test historical data
    print(f"\n{'='*80}")
    print("HISTORICAL MACRO DATA (EURUSD)")
    print("="*80)
    
    df = collector.get_historical_macro_data('EURUSD', days=90)
    print(f"\nShape: {df.shape}")
    print(f"\nColumns: {df.columns.tolist()}")
    print(f"\nLast 5 rows:")
    print(df.tail())

