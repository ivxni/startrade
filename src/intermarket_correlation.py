"""
INTERMARKET CORRELATIONS
Analyzes correlations between Forex pairs and other assets (DXY, Gold, Oil, Stocks, Bonds)

Key Relationships:
- DXY ↑ → EURUSD ↓ (inverse correlation)
- Gold ↑ → USD ↓ (risk-on)
- S&P500 ↑ → USD ↓ (risk appetite)
- VIX ↑ → USD ↑ (safe haven)
- Oil ↑ → CAD ↑, NOK ↑ (commodity currencies)

These correlations help confirm/reject trading signals.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os
from utils import TradingLogger


class IntermarketAnalyzer:
    """
    Analyzes correlations between Forex and other asset classes
    """
    
    def __init__(self, lookback_days: int = 60):
        """
        Initialize Intermarket Analyzer
        
        Args:
            lookback_days: Days of history to analyze correlations (default: 60)
        """
        self.logger = TradingLogger("intermarket").get_logger()
        self.lookback_days = lookback_days
        self.cache_dir = "data/intermarket_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
        
        # Related assets to track
        self.related_assets = {
            'DXY': 'DX-Y.NYB',      # US Dollar Index
            'GOLD': 'GC=F',         # Gold Futures
            'OIL': 'CL=F',          # WTI Crude Oil
            'SPX': '^GSPC',         # S&P 500
            'VIX': '^VIX',          # Volatility Index
            'BONDS': 'TLT',         # 20+ Year Treasury Bonds
            'COPPER': 'HG=F',       # Copper (industrial metal - growth indicator)
        }
        
        # Expected correlations with major Forex pairs
        self.expected_correlations = {
            'EURUSD': {
                'DXY': -0.9,    # Strong inverse
                'GOLD': 0.6,    # Positive
                'SPX': 0.4,     # Positive (risk-on)
                'VIX': -0.5,    # Negative (fear)
            },
            'USDJPY': {
                'DXY': 0.7,     # Positive
                'SPX': -0.3,    # Negative (carry trade)
                'VIX': 0.4,     # Positive (safe haven)
            },
            'GBPUSD': {
                'DXY': -0.85,   # Strong inverse
                'GOLD': 0.5,    # Positive
                'SPX': 0.3,     # Positive
            },
            'XAUUSD': {  # Gold
                'DXY': -0.8,    # Strong inverse
                'VIX': 0.3,     # Positive (fear)
                'BONDS': 0.4,   # Positive (safe haven)
            }
        }
    
    def fetch_intermarket_data(self, days_back: Optional[int] = None) -> Dict[str, pd.DataFrame]:
        """
        Fetch data for all related assets
        
        Args:
            days_back: Days of history (default: self.lookback_days)
            
        Returns:
            Dictionary of DataFrames for each asset
        """
        if days_back is None:
            days_back = self.lookback_days
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back + 10)  # Extra buffer
        
        data = {}
        
        for name, ticker in self.related_assets.items():
            try:
                self.logger.info(f"Fetching {name} ({ticker})...")
                
                df = yf.download(
                    ticker,
                    start=start_date.strftime('%Y-%m-%d'),
                    end=end_date.strftime('%Y-%m-%d'),
                    progress=False,
                    auto_adjust=False  # Explicit to avoid FutureWarning
                )
                
                if not df.empty:
                    # Keep only Close price
                    data[name] = df[['Close']].rename(columns={'Close': name})
                    self.logger.info(f"  [OK] {len(df)} bars for {name}")
                else:
                    self.logger.warning(f"  [WARNING] No data for {name}")
                    
            except Exception as e:
                self.logger.error(f"Error fetching {name}: {e}")
                continue
        
        return data
    
    def calculate_correlations(self, symbol: str, forex_data: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate correlations between a Forex pair and related assets
        
        Args:
            symbol: Forex symbol (e.g., 'EURUSD')
            forex_data: DataFrame with Forex price data
            
        Returns:
            Dictionary of correlations
        """
        # Get intermarket data
        intermarket_data = self.fetch_intermarket_data()
        
        if not intermarket_data:
            self.logger.warning("No intermarket data available")
            return {}
        
        # Prepare Forex returns
        forex_returns = forex_data['close'].pct_change().dropna()
        
        correlations = {}
        
        for asset_name, asset_df in intermarket_data.items():
            try:
                # Align dates
                common_dates = forex_returns.index.intersection(asset_df.index)
                
                if len(common_dates) < 20:  # Need minimum data
                    continue
                
                # Calculate returns for asset
                asset_returns = asset_df.loc[common_dates, asset_name].pct_change().dropna()
                forex_aligned = forex_returns.loc[asset_returns.index]
                
                # Calculate correlation
                corr = forex_aligned.corr(asset_returns)
                correlations[asset_name] = corr
                
                self.logger.debug(f"{symbol} vs {asset_name}: {corr:.2f}")
                
            except Exception as e:
                self.logger.error(f"Error calculating correlation with {asset_name}: {e}")
                continue
        
        return correlations
    
    def get_current_intermarket_signals(self, symbol: str) -> Dict[str, float]:
        """
        Get current intermarket signals (momentum of related assets)
        
        Args:
            symbol: Forex symbol
            
        Returns:
            Dictionary with asset momentum signals
        """
        # Fetch intermarket data
        intermarket_data = self.fetch_intermarket_data(days_back=30)
        
        if not intermarket_data:
            return {}
        
        signals = {}
        
        for asset_name, asset_df in intermarket_data.items():
            try:
                # Calculate short-term momentum (last 5 days)
                if len(asset_df) < 10:
                    continue
                
                recent_change = (
                    (asset_df[asset_name].iloc[-1] - asset_df[asset_name].iloc[-5]) /
                    asset_df[asset_name].iloc[-5]
                ) * 100
                
                signals[f'{asset_name}_momentum_5d'] = recent_change
                
                # Calculate medium-term momentum (last 20 days)
                if len(asset_df) >= 20:
                    medium_change = (
                        (asset_df[asset_name].iloc[-1] - asset_df[asset_name].iloc[-20]) /
                        asset_df[asset_name].iloc[-20]
                    ) * 100
                    
                    signals[f'{asset_name}_momentum_20d'] = medium_change
                
            except Exception as e:
                self.logger.error(f"Error calculating momentum for {asset_name}: {e}")
                continue
        
        return signals
    
    def add_intermarket_features(self, df: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Add intermarket features to DataFrame
        
        Args:
            df: DataFrame with market data
            symbol: Trading symbol
            
        Returns:
            DataFrame with added features
        """
        # Get current intermarket signals
        signals = self.get_current_intermarket_signals(symbol)
        
        # List of ALL expected assets (must match training data!)
        all_assets = ['DXY', 'GOLD', 'OIL', 'SPX', 'VIX', 'BONDS', 'COPPER']
        
        if not signals:
            self.logger.warning(f"No intermarket signals for {symbol}")
            # Add zeros as placeholders for ALL assets
            for asset in all_assets:
                df[f'{asset}_momentum_5d'] = 0.0
                df[f'{asset}_momentum_20d'] = 0.0
            return df
        
        # Add momentum signals as features (same for all rows - current market state)
        for signal_name, signal_value in signals.items():
            df[signal_name] = signal_value
        
        # CRITICAL: Fill missing assets with neutral values (e.g., if BONDS timeout)
        for asset in all_assets:
            if f'{asset}_momentum_5d' not in df.columns:
                df[f'{asset}_momentum_5d'] = 0.0
                self.logger.warning(f"Missing {asset}_momentum_5d - filled with 0.0")
            if f'{asset}_momentum_20d' not in df.columns:
                df[f'{asset}_momentum_20d'] = 0.0
                self.logger.warning(f"Missing {asset}_momentum_20d - filled with 0.0")
        
        # Add correlation-weighted signals if we have expected correlations
        if symbol in self.expected_correlations:
            expected = self.expected_correlations[symbol]
            
            for asset, expected_corr in expected.items():
                momentum_key = f'{asset}_momentum_5d'
                
                if momentum_key in signals:
                    # Weight the signal by expected correlation
                    # Positive correlation: asset up = currency up
                    # Negative correlation: asset up = currency down
                    weighted_signal = signals[momentum_key] * expected_corr
                    df[f'{asset}_weighted_signal'] = weighted_signal
        
        self.logger.info(f"Added {len(signals)} intermarket features for {symbol}")
        
        return df
    
    def check_correlation_divergence(
        self,
        symbol: str,
        forex_signal: int,
        intermarket_signals: Dict[str, float]
    ) -> tuple[bool, str]:
        """
        Check if Forex signal agrees with intermarket correlations
        
        Args:
            symbol: Forex symbol
            forex_signal: Trading signal (1=buy, -1=sell, 0=neutral)
            intermarket_signals: Current intermarket momentum
            
        Returns:
            Tuple of (agrees, reason)
        """
        if symbol not in self.expected_correlations:
            return True, "No expected correlations defined"
        
        if forex_signal == 0:
            return True, "Neutral signal"
        
        expected = self.expected_correlations[symbol]
        agreements = 0
        disagreements = 0
        
        for asset, expected_corr in expected.items():
            momentum_key = f'{asset}_momentum_5d'
            
            if momentum_key not in intermarket_signals:
                continue
            
            asset_momentum = intermarket_signals[momentum_key]
            
            # Check if asset momentum agrees with Forex signal
            # Buy signal (1): expect positive corr assets to be up, negative to be down
            # Sell signal (-1): expect positive corr assets to be down, negative to be up
            
            expected_direction = forex_signal * np.sign(expected_corr)
            actual_direction = np.sign(asset_momentum)
            
            if expected_direction == actual_direction:
                agreements += 1
            else:
                disagreements += 1
        
        total = agreements + disagreements
        
        if total == 0:
            return True, "No comparable assets"
        
        agreement_pct = agreements / total * 100
        
        if agreement_pct >= 70:
            return True, f"Strong intermarket confirmation ({agreement_pct:.0f}%)"
        elif agreement_pct >= 50:
            return True, f"Moderate intermarket confirmation ({agreement_pct:.0f}%)"
        else:
            return False, f"Intermarket divergence detected ({agreement_pct:.0f}% agreement)"


if __name__ == "__main__":
    """Test intermarket analyzer"""
    print("="*80)
    print("TESTING INTERMARKET CORRELATIONS")
    print("="*80)
    
    analyzer = IntermarketAnalyzer()
    
    # Fetch intermarket data
    print("\n[1/2] Fetching intermarket data...")
    data = analyzer.fetch_intermarket_data(days_back=30)
    
    if data:
        print(f"  [OK] Fetched data for {len(data)} assets:")
        for name, df in data.items():
            print(f"    - {name}: {len(df)} bars")
        
        # Get current signals
        print("\n[2/2] Current intermarket momentum (last 5 days):")
        signals = analyzer.get_current_intermarket_signals('EURUSD')
        
        for signal_name, signal_value in sorted(signals.items()):
            if '_5d' in signal_name:
                asset = signal_name.replace('_momentum_5d', '')
                direction = "↑" if signal_value > 0 else "↓"
                print(f"  {asset}: {direction} {signal_value:+.2f}%")
        
        # Test correlation check
        print("\n[3/3] Testing correlation check for EURUSD BUY signal:")
        agrees, reason = analyzer.check_correlation_divergence('EURUSD', 1, signals)
        
        if agrees:
            print(f"  [OK] {reason}")
        else:
            print(f"  [WARNING] {reason}")
    else:
        print("  [ERROR] Failed to fetch data")
    
    print("\n" + "="*80)

