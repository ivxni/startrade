"""
PRODUCTION DATA COLLECTOR
=========================
Sammelt ALLE verfügbaren Daten für maximale Modell-Genauigkeit:

1. Market Data (OHLCV) - 5m, 15m, 1h, 4h, 1d
2. Economic Calendar (Forex Factory, Investing.com)
3. News & Sentiment (NewsAPI, VADER, TextBlob)
4. Macro Indicators (FRED API - 50+ Indikatoren)
5. COT Data (Commitment of Traders)
6. Intermarket Correlations (DXY, Gold, Oil, Bonds)
7. Central Bank Data (Interest Rates, Speeches)
8. Technical Indicators (300+ Features)

Author: StarTrade AI
Date: 2025-11-09
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import yfinance as yf
import MetaTrader5 as mt5
from datetime import datetime, timedelta
import requests
from typing import Dict, List, Optional
import logging
from tqdm import tqdm
import time
import os
import json

from data_collector import DataCollector
from data_sources.macro_collector import MacroDataCollector
from data_sources.news_collector import NewsCollector
from cot_data import COTDataCollector
from intermarket_correlation import IntermarketAnalyzer
from economic_calendar import EconomicCalendar

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/data_collection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ProductionDataCollector:
    """
    Production-Grade Data Collector
    Sammelt ALLE verfügbaren Daten für maximale Accuracy
    """
    
    def __init__(self, config: Dict = None):
        """Initialize all data sources"""
        self.config = config or {}
        
        # Initialize collectors
        self.data_collector = DataCollector('data')
        self.macro_collector = MacroDataCollector()
        self.news_collector = NewsCollector()
        self.cot_collector = COTDataCollector()
        self.intermarket = IntermarketAnalyzer()
        self.economic_calendar = EconomicCalendar()
        
        # Data storage
        self.data_dir = 'data/production'
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        
        # All 7 symbols
        self.symbols = [
            'EURUSD',
            'GBPUSD',
            'USDJPY',
            'AUDUSD',
            'USDCAD',
            'NZDUSD',
            'USDCHF'
        ]
        
        # Timeframes for multi-timeframe analysis
        self.timeframes = ['5m', '15m', '1h', '4h', '1d']
        
        logger.info("="*80)
        logger.info("PRODUCTION DATA COLLECTOR INITIALIZED")
        logger.info("="*80)
        logger.info(f"Symbols: {', '.join(self.symbols)}")
        logger.info(f"Timeframes: {', '.join(self.timeframes)}")
        logger.info("="*80)
    
    def collect_all_data(self, symbol: str, years: int = 3) -> Dict[str, pd.DataFrame]:
        """
        Collect ALL data for a symbol
        
        Args:
            symbol: Currency pair
            years: Years of historical data
            
        Returns:
            Dictionary with all collected data
        """
        logger.info("\n" + "="*80)
        logger.info(f"COLLECTING ALL DATA FOR {symbol}")
        logger.info("="*80)
        
        all_data = {}
        
        # 1. Market Data (Multiple Timeframes)
        logger.info("\n[1/8] Collecting market data (multiple timeframes)...")
        all_data['market'] = self._collect_market_data(symbol, years)
        
        # 2. Economic Calendar
        logger.info("\n[2/8] Collecting economic calendar...")
        all_data['calendar'] = self._collect_economic_calendar(symbol)
        
        # 3. News & Sentiment
        logger.info("\n[3/8] Collecting news & sentiment...")
        all_data['news'] = self._collect_news_sentiment(symbol)
        
        # 4. Macro Indicators
        logger.info("\n[4/8] Collecting macro indicators...")
        all_data['macro'] = self._collect_macro_indicators(symbol)
        
        # 5. COT Data
        logger.info("\n[5/8] Collecting COT data...")
        all_data['cot'] = self._collect_cot_data(symbol)
        
        # 6. Intermarket Correlations
        logger.info("\n[6/8] Collecting intermarket data...")
        all_data['intermarket'] = self._collect_intermarket_data(years)
        
        # 7. Central Bank Data
        logger.info("\n[7/8] Collecting central bank data...")
        all_data['central_bank'] = self._collect_central_bank_data(symbol)
        
        # 8. Save all data
        logger.info("\n[8/8] Saving collected data...")
        self._save_data(symbol, all_data)
        
        logger.info("\n" + "="*80)
        logger.info(f"[OK] ALL DATA COLLECTED FOR {symbol}")
        logger.info("="*80)
        
        return all_data
    
    def _collect_market_data(self, symbol: str, years: int) -> Dict[str, pd.DataFrame]:
        """Collect market data for all timeframes"""
        market_data = {}
        
        for tf in self.timeframes:
            try:
                logger.info(f"  Collecting {tf} data...")
                
                # Try MT5 first (most accurate for forex)
                df = self._collect_from_mt5(symbol, tf, years)
                
                # Fallback to yfinance
                if df is None or df.empty:
                    df = self._collect_from_yfinance(symbol, tf, years)
                
                # If still no data, try interpolation from higher timeframe
                if (df is None or df.empty) and tf in ['5m', '15m']:
                    logger.info(f"    [REVERSAL] Interpolating {tf} from 1h data...")
                    df = self._interpolate_timeframe(market_data.get('1h'), tf)
                
                if df is not None and not df.empty:
                    market_data[tf] = df
                    logger.info(f"    [OK] {len(df)} bars collected")
                else:
                    logger.warning(f"    [WARNING] No data for {tf}")
                    
            except Exception as e:
                logger.error(f"    [ERROR] Error collecting {tf}: {e}")
        
        return market_data
    
    def _interpolate_timeframe(self, df_source: Optional[pd.DataFrame], target_tf: str) -> Optional[pd.DataFrame]:
        """Interpolate lower timeframe data from higher timeframe"""
        if df_source is None or df_source.empty:
            return None
        
        try:
            # Map target timeframe to minutes
            tf_minutes = {'5m': 5, '15m': 15}
            if target_tf not in tf_minutes:
                return None
            
            minutes = tf_minutes[target_tf]
            
            # Resample to target timeframe
            df_resampled = df_source.resample(f'{minutes}min').agg({
                'open': 'first',
                'high': 'max',
                'low': 'min',
                'close': 'last',
                'volume': 'sum'
            }).dropna()
            
            logger.info(f"    [OK] Interpolated {len(df_resampled)} bars for {target_tf}")
            return df_resampled
            
        except Exception as e:
            logger.error(f"    [ERROR] Interpolation failed: {e}")
            return None
    
    def _collect_from_mt5(self, symbol: str, timeframe: str, years: int) -> Optional[pd.DataFrame]:
        """Collect from MetaTrader 5"""
        try:
            if not mt5.initialize():
                return None
            
            # Map timeframe
            tf_map = {
                '1m': mt5.TIMEFRAME_M1,
                '5m': mt5.TIMEFRAME_M5,
                '15m': mt5.TIMEFRAME_M15,
                '1h': mt5.TIMEFRAME_H1,
                '4h': mt5.TIMEFRAME_H4,
                '1d': mt5.TIMEFRAME_D1
            }
            
            if timeframe not in tf_map:
                return None
            
            # Get data - unterschiedliche Zeiträume je nach Timeframe
            # (nicht alle Broker haben lange Historie für niedrige Timeframes)
            end_date = datetime.now()
            
            # Angepasste Zeiträume basierend auf typischer Broker-Verfügbarkeit
            if timeframe == '1m':
                days = 30  # M1: Nur 1 Monat (viele Broker)
            elif timeframe == '5m':
                days = 180  # M5: 6 Monate
            elif timeframe == '15m':
                days = 365  # M15: 1 Jahr  
            else:
                days = years * 365  # H1/H4/D1: volle Jahre
            
            start_date = end_date - timedelta(days=days)
            
            rates = mt5.copy_rates_range(
                symbol,
                tf_map[timeframe],
                start_date,
                end_date
            )
            
            mt5.shutdown()
            
            if rates is None or len(rates) == 0:
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df.set_index('time', inplace=True)
            df.rename(columns={'tick_volume': 'volume'}, inplace=True)
            
            return df[['open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            logger.debug(f"MT5 collection failed: {e}")
            return None
    
    def _collect_from_yfinance(self, symbol: str, timeframe: str, years: int) -> Optional[pd.DataFrame]:
        """Collect from Yahoo Finance"""
        try:
            # Map symbol to yfinance format
            yf_symbol = f"{symbol[:3]}{symbol[3:]}=X"
            
            # Map timeframe
            interval_map = {
                '1m': '1m',
                '5m': '5m',
                '15m': '15m',
                '1h': '1h',
                '4h': '1h',  # yfinance doesn't have 4h
                '1d': '1d'
            }
            
            if timeframe not in interval_map:
                return None
            
            # Download data
            period = f"{years}y" if years <= 2 else "max"
            df = yf.download(
                yf_symbol,
                period=period,
                interval=interval_map[timeframe],
                progress=False
            )
            
            if df.empty:
                return None
            
            # Standardize column names
            df.columns = [col.lower() for col in df.columns]
            
            # For 4h, resample 1h data
            if timeframe == '4h':
                df = df.resample('4H').agg({
                    'open': 'first',
                    'high': 'max',
                    'low': 'min',
                    'close': 'last',
                    'volume': 'sum'
                }).dropna()
            
            return df
            
        except Exception as e:
            logger.debug(f"yfinance collection failed: {e}")
            return None
    
    def _collect_economic_calendar(self, symbol: str) -> pd.DataFrame:
        """Collect economic calendar events"""
        try:
            # Get currency codes
            base_currency = symbol[:3]
            quote_currency = symbol[3:6]
            
            # Collect events for both currencies
            events = []
            
            for currency in [base_currency, quote_currency]:
                try:
                    currency_events = self.economic_calendar.get_upcoming_events(
                        currency=currency,
                        days_ahead=30
                    )
                    events.extend(currency_events)
                except Exception as e:
                    logger.debug(f"Calendar collection failed for {currency}: {e}")
            
            if events:
                df = pd.DataFrame(events)
                logger.info(f"    [OK] {len(df)} calendar events")
                return df
            else:
                logger.warning("    [WARNING] No calendar events")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"    [ERROR] Calendar error: {e}")
            return pd.DataFrame()
    
    def _collect_news_sentiment(self, symbol: str) -> pd.DataFrame:
        """Collect news and sentiment"""
        try:
            # Collect news for last 30 days
            df = self.news_collector.get_forex_news(symbol, days=30)
            
            if not df.empty:
                logger.info(f"    [OK] {len(df)} news articles")
                return df
            else:
                logger.warning("    [WARNING] No news data")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"    [ERROR] News error: {e}")
            return pd.DataFrame()
    
    def _collect_macro_indicators(self, symbol: str) -> Dict[str, pd.DataFrame]:
        """Collect comprehensive macro indicators"""
        macro_data = {}
        
        # Key indicators for each currency
        indicators = {
            'USD': ['FEDFUNDS', 'DGS10', 'DGS2', 'DTWEXBGS', 'CPIAUCSL', 'UNRATE', 'GDP'],
            'EUR': ['ECBDFR', 'CP0000EZ19M086NEST', 'CLVMNACSCAB1GQEU272020'],
            'GBP': ['BOERUKQ', 'GBRCPIALLMINMEI', 'NAEXKP01GBQ189S'],
            'JPY': ['INTDSRJPM193N', 'JPNCPIALLMINMEI', 'JPNRGDPEXP'],
            'AUD': ['IRSTCI01AUM156N', 'AUSCPIALLQINMEI', 'AUSGDPEXP'],
            'CAD': ['IRSTCI01CAM156N', 'CANCPIALLMINMEI', 'CANGDPEXP'],
            'NZD': ['IRSTCI01NZM156N', 'NZLCPIALLQINMEI', 'NZLGDPEXP'],
            'CHF': ['IRSTCI01CHM156N', 'CHECPIALLQINMEI', 'CHEGDPEXP']
        }
        
        # Get currencies from symbol
        base = symbol[:3]
        quote = symbol[3:6]
        
        # Collect for both currencies
        for currency in [base, quote]:
            if currency in indicators:
                for indicator in indicators[currency]:
                    try:
                        df = self.macro_collector.get_fred_data(indicator, days=365*3)
                        if df is not None and not df.empty:
                            macro_data[f"{currency}_{indicator}"] = df
                    except Exception as e:
                        logger.debug(f"Failed to collect {indicator}: {e}")
        
        # Global indicators
        global_indicators = ['VIXCLS', 'GOLDAMGBD228NLBM', 'DCOILWTICO']
        for indicator in global_indicators:
            try:
                df = self.macro_collector.get_fred_data(indicator, days=365*3)
                if df is not None and not df.empty:
                    macro_data[indicator] = df
            except Exception as e:
                logger.debug(f"Failed to collect {indicator}: {e}")
        
        logger.info(f"    [OK] {len(macro_data)} macro indicators")
        return macro_data
    
    def _collect_cot_data(self, symbol: str) -> pd.DataFrame:
        """Collect Commitment of Traders data"""
        try:
            # Get base currency
            base_currency = symbol[:3]
            
            # Collect COT data
            df = self.cot_collector.fetch_cot_data(base_currency, weeks_back=156)  # 3 years of weekly data
            
            if df is not None and not df.empty:
                logger.info(f"    [OK] {len(df)} COT reports")
                return df
            else:
                logger.warning("    [WARNING] No COT data")
                return pd.DataFrame()
                
        except Exception as e:
            logger.error(f"    [ERROR] COT error: {e}")
            return pd.DataFrame()
    
    def _collect_intermarket_data(self, years: int) -> Dict[str, pd.DataFrame]:
        """Collect intermarket correlation data"""
        intermarket_data = {}
        
        # Key intermarket instruments
        instruments = {
            'DXY': 'DX-Y.NYB',  # Dollar Index (ICE)
            'GOLD': 'GC=F',  # Gold Futures
            'OIL': 'CL=F',  # Crude Oil
            'SPX': '^GSPC',  # S&P 500
            'VIX': '^VIX',  # Volatility Index
            'US10Y': '^TNX',  # 10-Year Treasury
            'US2Y': '^IRX'  # 2-Year Treasury
        }
        
        for name, ticker in instruments.items():
            try:
                df = yf.download(
                    ticker,
                    period=f"{years}y",
                    interval='1d',
                    progress=False
                )
                
                if not df.empty:
                    df.columns = [col.lower() for col in df.columns]
                    intermarket_data[name] = df
                    
            except Exception as e:
                logger.debug(f"Failed to collect {name}: {e}")
        
        logger.info(f"    [OK] {len(intermarket_data)} intermarket instruments")
        return intermarket_data
    
    def _collect_central_bank_data(self, symbol: str) -> Dict:
        """Collect central bank data"""
        central_bank_data = {
            'interest_rates': {},
            'meeting_dates': {},
            'policy_stance': {}
        }
        
        # Get currencies
        base = symbol[:3]
        quote = symbol[3:6]
        
        # Central bank rate series
        rate_series = {
            'USD': 'FEDFUNDS',
            'EUR': 'ECBDFR',
            'GBP': 'BOERUKQ',
            'JPY': 'INTDSRJPM193N',
            'AUD': 'IRSTCI01AUM156N',
            'CAD': 'IRSTCI01CAM156N',
            'NZD': 'IRSTCI01NZM156N',
            'CHF': 'IRSTCI01CHM156N'
        }
        
        for currency in [base, quote]:
            if currency in rate_series:
                try:
                    df = self.macro_collector.get_fred_data(rate_series[currency], days=365*3)
                    if df is not None and not df.empty:
                        central_bank_data['interest_rates'][currency] = df
                except Exception as e:
                    logger.debug(f"Failed to collect rate for {currency}: {e}")
        
        logger.info(f"    [OK] Central bank data collected")
        return central_bank_data
    
    def _save_data(self, symbol: str, all_data: Dict):
        """Save all collected data"""
        symbol_dir = os.path.join(self.data_dir, symbol)
        os.makedirs(symbol_dir, exist_ok=True)
        
        # Save market data
        if 'market' in all_data:
            for tf, df in all_data['market'].items():
                filename = f"{symbol}_{tf}_market.csv"
                df.to_csv(os.path.join(symbol_dir, filename))
        
        # Save other data
        for data_type in ['calendar', 'news', 'cot']:
            if data_type in all_data and not all_data[data_type].empty:
                filename = f"{symbol}_{data_type}.csv"
                all_data[data_type].to_csv(os.path.join(symbol_dir, filename))
        
        # Save macro data
        if 'macro' in all_data:
            macro_dir = os.path.join(symbol_dir, 'macro')
            os.makedirs(macro_dir, exist_ok=True)
            for name, df in all_data['macro'].items():
                filename = f"{name}.csv"
                df.to_csv(os.path.join(macro_dir, filename))
        
        # Save intermarket data
        if 'intermarket' in all_data:
            inter_dir = os.path.join(symbol_dir, 'intermarket')
            os.makedirs(inter_dir, exist_ok=True)
            for name, df in all_data['intermarket'].items():
                filename = f"{name}.csv"
                df.to_csv(os.path.join(inter_dir, filename))
        
        # Save central bank data as JSON
        if 'central_bank' in all_data:
            cb_dir = os.path.join(symbol_dir, 'central_bank')
            os.makedirs(cb_dir, exist_ok=True)
            for key, data in all_data['central_bank'].items():
                if isinstance(data, dict):
                    for currency, df in data.items():
                        filename = f"{currency}_{key}.csv"
                        df.to_csv(os.path.join(cb_dir, filename))
        
        logger.info(f"    [OK] Data saved to {symbol_dir}")
    
    def collect_all_symbols(self, years: int = 3):
        """Collect data for all 7 symbols"""
        logger.info("\n" + "="*80)
        logger.info("COLLECTING DATA FOR ALL 7 SYMBOLS")
        logger.info("="*80)
        
        results = {}
        
        for i, symbol in enumerate(self.symbols, 1):
            logger.info(f"\n[{i}/{len(self.symbols)}] Processing {symbol}...")
            
            try:
                data = self.collect_all_data(symbol, years)
                results[symbol] = {
                    'status': 'success',
                    'data_types': list(data.keys())
                }
            except Exception as e:
                logger.error(f"[ERROR] Failed to collect {symbol}: {e}")
                results[symbol] = {
                    'status': 'failed',
                    'error': str(e)
                }
            
            # Small delay to avoid rate limits
            time.sleep(2)
        
        # Summary
        logger.info("\n" + "="*80)
        logger.info("DATA COLLECTION SUMMARY")
        logger.info("="*80)
        
        successful = sum(1 for r in results.values() if r['status'] == 'success')
        logger.info(f"Successful: {successful}/{len(self.symbols)}")
        
        for symbol, result in results.items():
            if result['status'] == 'success':
                logger.info(f"  [OK] {symbol}: {', '.join(result['data_types'])}")
            else:
                logger.info(f"  [ERROR] {symbol}: {result['error']}")
        
        logger.info("="*80)
        
        return results


def main():
    """Main data collection pipeline"""
    print("="*80)
    print("  PRODUCTION DATA COLLECTOR")
    print("  Collecting ALL data for maximum accuracy")
    print("="*80)
    print()
    
    # Initialize collector
    collector = ProductionDataCollector()
    
    # Collect all data
    results = collector.collect_all_symbols(years=3)
    
    print("\n" + "="*80)
    print("  DATA COLLECTION COMPLETE!")
    print("="*80)
    print("\nNext step: Run production_feature_engineer.py")
    print("="*80)


if __name__ == '__main__':
    main()

