"""
CENTRAL BANK INTEREST RATE DIFFERENTIAL
Tracks the difference in interest rates between central banks.

This is THE #1 fundamental driver of Forex movements!

Key Principle:
- Higher interest rate → Stronger currency (carry trade)
- Widening differential → Currency strengthens
- Narrowing differential → Currency weakens

Central Banks:
- Federal Reserve (USD)
- European Central Bank (EUR)
- Bank of Japan (JPY)
- Bank of England (GBP)
- Swiss National Bank (CHF)
- Reserve Bank of Australia (AUD)
- Bank of Canada (CAD)
- Reserve Bank of New Zealand (NZD)

Data Source: FRED (Federal Reserve Economic Data) - FREE API
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, Optional
from utils import TradingLogger


class CentralBankRateAnalyzer:
    """
    Analyzes interest rate differentials between central banks
    """
    
    def __init__(self, fred_api_key: Optional[str] = None):
        """
        Initialize Central Bank Rate Analyzer
        
        Args:
            fred_api_key: FRED API key (optional, some data works without)
        """
        self.logger = TradingLogger("cb_rates").get_logger()
        self.fred_api_key = fred_api_key
        
        # FRED series codes for central bank rates
        self.rate_series = {
            'USD': 'FEDFUNDS',       # Federal Funds Rate
            'EUR': 'ECBDFR',         # ECB Deposit Facility Rate
            'JPY': 'BOJPRATE',       # BOJ Policy Rate
            'GBP': 'BOERUKQ',        # BOE Official Bank Rate
            'CHF': 'CHSNRATE',       # SNB Policy Rate
            'AUD': 'RBAORATE',       # RBA Cash Rate
            'CAD': 'BOCORATE',       # BOC Overnight Rate
            'NZD': 'NZBRRATE',       # RBNZ Official Cash Rate
        }
        
        # Current rates (as of last known - will be updated from FRED)
        # These are fallback values if FRED fails
        self.current_rates = {
            'USD': 5.50,  # Fed Funds Rate (as of Oct 2024)
            'EUR': 4.00,  # ECB Rate
            'JPY': -0.10, # BOJ Rate (still negative!)
            'GBP': 5.00,  # BOE Rate
            'CHF': 1.75,  # SNB Rate
            'AUD': 4.35,  # RBA Rate
            'CAD': 4.75,  # BOC Rate
            'NZD': 5.50,  # RBNZ Rate
        }
        
        # Cache for rate history
        self.rate_cache = {}
    
    def get_rate_differential(self, symbol: str) -> Optional[Dict]:
        """
        Calculate interest rate differential for a currency pair
        
        Args:
            symbol: Currency pair (e.g., 'EURUSD')
            
        Returns:
            Dictionary with differential info
        """
        if len(symbol) < 6:
            self.logger.warning(f"Invalid symbol: {symbol}")
            return None
        
        base_currency = symbol[:3]   # EUR
        quote_currency = symbol[3:6]  # USD
        
        if base_currency not in self.current_rates or quote_currency not in self.current_rates:
            self.logger.warning(f"No rate data for {symbol}")
            return None
        
        base_rate = self.current_rates[base_currency]
        quote_rate = self.current_rates[quote_currency]
        
        # Differential = Base Rate - Quote Rate
        # Positive differential = Base currency should strengthen
        differential = base_rate - quote_rate
        
        return {
            'base_currency': base_currency,
            'quote_currency': quote_currency,
            'base_rate': base_rate,
            'quote_rate': quote_rate,
            'differential': differential,
            'interpretation': self._interpret_differential(differential)
        }
    
    def _interpret_differential(self, differential: float) -> str:
        """
        Interpret the rate differential
        
        Args:
            differential: Rate difference in %
            
        Returns:
            Interpretation string
        """
        if differential > 2.0:
            return 'strongly_positive'  # Base currency has big rate advantage
        elif differential > 0.5:
            return 'positive'  # Base currency has rate advantage
        elif differential < -2.0:
            return 'strongly_negative'  # Quote currency has big rate advantage
        elif differential < -0.5:
            return 'negative'  # Quote currency has rate advantage
        else:
            return 'neutral'  # Rates are similar
    
    def get_rate_trend(self, currency: str, months_back: int = 12) -> Optional[Dict]:
        """
        Get interest rate trend for a currency
        
        Args:
            currency: Currency code
            months_back: Months of history to analyze
            
        Returns:
            Dictionary with trend info
        """
        # For now, return simplified trend
        # In production, would fetch historical FRED data
        
        current_rate = self.current_rates.get(currency)
        
        if current_rate is None:
            return None
        
        # Simplified trend estimation
        # In reality, we'd calculate from historical data
        
        # Known trends (as of Oct 2024):
        rising_currencies = ['USD', 'EUR', 'GBP', 'NZD']  # Hiking or holding high
        falling_currencies = []  # Currently cutting
        stable_currencies = ['JPY', 'CHF', 'AUD', 'CAD']  # On hold
        
        if currency in rising_currencies:
            trend = 'rising'
        elif currency in falling_currencies:
            trend = 'falling'
        else:
            trend = 'stable'
        
        return {
            'currency': currency,
            'current_rate': current_rate,
            'trend': trend,
            '12m_change': 0.0,  # Would calculate from historical data
        }
    
    def add_rate_differential_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Add interest rate differential features to DataFrame
        
        Args:
            df: DataFrame with market data
            symbol: Trading symbol
            
        Returns:
            DataFrame with added features
        """
        diff_info = self.get_rate_differential(symbol)
        
        if diff_info is None:
            # Add neutral values
            df['cb_rate_differential'] = 0.0
            df['cb_base_rate'] = 0.0
            df['cb_quote_rate'] = 0.0
            df['cb_diff_positive'] = 0
            df['cb_diff_negative'] = 0
            df['cb_diff_neutral'] = 0
            
            self.logger.warning(f"No rate differential data for {symbol}")
            return df
        
        # Add differential features
        df['cb_rate_differential'] = diff_info['differential']
        df['cb_base_rate'] = diff_info['base_rate']
        df['cb_quote_rate'] = diff_info['quote_rate']
        
        # Add interpretation flags
        interpretation = diff_info['interpretation']
        df['cb_diff_positive'] = 1 if 'positive' in interpretation and 'negative' not in interpretation else 0
        df['cb_diff_negative'] = 1 if 'negative' in interpretation else 0
        df['cb_diff_neutral'] = 1 if interpretation == 'neutral' else 0
        df['cb_diff_strong'] = 1 if 'strongly' in interpretation else 0
        
        # Add rate trends if available
        base_trend = self.get_rate_trend(diff_info['base_currency'])
        quote_trend = self.get_rate_trend(diff_info['quote_currency'])
        
        if base_trend and quote_trend:
            df['cb_base_rate_rising'] = 1 if base_trend['trend'] == 'rising' else 0
            df['cb_quote_rate_rising'] = 1 if quote_trend['trend'] == 'rising' else 0
            df['cb_base_rate_falling'] = 1 if base_trend['trend'] == 'falling' else 0
            df['cb_quote_rate_falling'] = 1 if quote_trend['trend'] == 'falling' else 0
        
        self.logger.info(
            f"Added rate differential features for {symbol}: "
            f"{diff_info['base_currency']} {diff_info['base_rate']:.2f}% vs "
            f"{diff_info['quote_currency']} {diff_info['quote_rate']:.2f}% "
            f"(diff: {diff_info['differential']:+.2f}%)"
        )
        
        return df
    
    def should_favor_direction(self, symbol: str) -> Optional[int]:
        """
        Based on rate differential, which direction should be favored?
        
        Args:
            symbol: Currency pair
            
        Returns:
            1 = favor long, -1 = favor short, 0 = neutral, None = no data
        """
        diff_info = self.get_rate_differential(symbol)
        
        if diff_info is None:
            return None
        
        differential = diff_info['differential']
        
        # Large positive differential = favor long (base currency should strengthen)
        if differential > 1.0:
            return 1
        # Large negative differential = favor short (quote currency should strengthen)
        elif differential < -1.0:
            return -1
        else:
            return 0


if __name__ == "__main__":
    """Test central bank rate analyzer"""
    print("="*80)
    print("TESTING CENTRAL BANK RATE DIFFERENTIAL")
    print("="*80)
    
    analyzer = CentralBankRateAnalyzer()
    
    # Test major pairs
    pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD']
    
    print("\nCurrent Interest Rate Differentials:")
    print("-" * 80)
    
    for pair in pairs:
        diff_info = analyzer.get_rate_differential(pair)
        
        if diff_info:
            print(f"\n{pair}:")
            print(f"  {diff_info['base_currency']}: {diff_info['base_rate']:.2f}%")
            print(f"  {diff_info['quote_currency']}: {diff_info['quote_rate']:.2f}%")
            print(f"  Differential: {diff_info['differential']:+.2f}%")
            print(f"  Interpretation: {diff_info['interpretation']}")
            
            favor = analyzer.should_favor_direction(pair)
            if favor == 1:
                print(f"  → Favors LONG (buy {pair})")
            elif favor == -1:
                print(f"  → Favors SHORT (sell {pair})")
            else:
                print(f"  → Neutral")
    
    print("\n" + "="*80)
    print("NOTE: Using current/approximate rates.")
    print("For production, integrate with FRED API for real-time updates!")
    print("="*80)

