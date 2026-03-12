"""
Multi-Asset Feature Engineering Module
Calculates correlations and cross-asset features between multiple trading pairs
"""

import pandas as pd
import numpy as np
from typing import Dict, List
import os
from utils import TradingLogger
from data_collector import DataCollector


class MultiAssetFeatureEngineer:
    """Create multi-asset correlation features"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize multi-asset feature engineer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.logger = TradingLogger("multi_asset_features").get_logger()
        self.symbols = self.config.get('trading', {}).get('symbols', [])
        self.data_dir = self.config.get('data', {}).get('data_dir', 'data')
    
    def load_all_symbols_data(self, timeframe: str = '1h') -> Dict[str, pd.DataFrame]:
        """
        Load market data for all symbols from disk
        
        Args:
            timeframe: Timeframe to load
            
        Returns:
            Dictionary of {symbol: DataFrame}
        """
        all_data = {}
        
        for symbol in self.symbols:
            # Try multiple filename patterns
            patterns = [
                f"{symbol}_{timeframe}.csv",
                f"{symbol}_*_{timeframe}.csv"
            ]
            
            found = False
            for pattern in patterns:
                filepath = os.path.join(self.data_dir, pattern)
                
                # If pattern contains wildcard, find matching files
                if '*' in pattern:
                    import glob
                    matching_files = glob.glob(filepath)
                    if matching_files:
                        filepath = matching_files[0]  # Use first match
                    else:
                        continue
                
                if os.path.exists(filepath):
                    try:
                        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
                        all_data[symbol] = df
                        self.logger.info(f"Loaded {symbol}: {len(df)} rows from {os.path.basename(filepath)}")
                        found = True
                        break
                    except Exception as e:
                        self.logger.warning(f"Could not load {symbol}: {e}")
            
            if not found:
                self.logger.warning(f"No data file found for {symbol} with timeframe {timeframe}")
        
        return all_data
    
    def align_dataframes(self, all_data: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Align all dataframes to common datetime index
        
        Args:
            all_data: Dictionary of {symbol: DataFrame}
            
        Returns:
            Dictionary of aligned dataframes
        """
        if not all_data:
            return {}
        
        # Find common datetime index (intersection of all indices)
        common_index = None
        for symbol, df in all_data.items():
            if common_index is None:
                common_index = df.index
            else:
                common_index = common_index.intersection(df.index)
        
        self.logger.info(f"Common index length: {len(common_index)}")
        
        # Align all dataframes to common index
        aligned_data = {}
        for symbol, df in all_data.items():
            aligned_data[symbol] = df.loc[common_index]
        
        return aligned_data
    
    def calculate_rolling_correlation(
        self,
        df1: pd.Series,
        df2: pd.Series,
        window: int = 20
    ) -> pd.Series:
        """
        Calculate rolling correlation between two series
        
        Args:
            df1: First series
            df2: Second series
            window: Rolling window size
            
        Returns:
            Series with correlation values
        """
        return df1.rolling(window=window).corr(df2)
    
    def add_correlation_features(
        self,
        target_symbol: str,
        target_df: pd.DataFrame,
        all_data: Dict[str, pd.DataFrame],
        windows: List[int] = [10, 20, 50]
    ) -> pd.DataFrame:
        """
        Add correlation features between target symbol and all other symbols
        
        Args:
            target_symbol: Symbol to add features for
            target_df: DataFrame for target symbol
            all_data: Dictionary of all symbols data (aligned)
            windows: List of rolling window sizes
            
        Returns:
            DataFrame with correlation features added
        """
        df = target_df.copy()
        
        # Get returns for target symbol
        target_returns = df['close'].pct_change()
        
        # Calculate correlations with all other symbols
        for other_symbol, other_df in all_data.items():
            if other_symbol == target_symbol:
                continue
            
            # Get returns for other symbol
            other_returns = other_df['close'].pct_change()
            
            # Calculate rolling correlations for different windows
            for window in windows:
                corr_col = f'corr_{other_symbol}_w{window}'
                df[corr_col] = self.calculate_rolling_correlation(
                    target_returns,
                    other_returns,
                    window=window
                )
        
        # Calculate average correlation with majors (portfolio diversification)
        # ONLY use symbols that were actually loaded in all_data!
        loaded_symbols = [sym for sym in all_data.keys() if sym != target_symbol]
        for window in windows:
            corr_cols = [f'corr_{sym}_w{window}' for sym in loaded_symbols 
                        if f'corr_{sym}_w{window}' in df.columns]  # Only use columns that exist!
            if corr_cols:
                df[f'avg_corr_majors_w{window}'] = df[corr_cols].mean(axis=1)
        
        # DXY-like index (USD strength) - weighted average of USD pairs
        # Note: This is a simplified version. Real DXY uses specific weights.
        if target_symbol in ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD', 'USDCAD']:
            usd_pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD']
            usd_strength_components = []
            
            for pair in usd_pairs:
                if pair in all_data and pair != target_symbol:
                    # Invert pairs where USD is quote currency
                    if pair in ['EURUSD', 'GBPUSD', 'AUDUSD', 'NZDUSD']:
                        usd_strength_components.append(-all_data[pair]['close'].pct_change())
                    else:  # USDJPY, USDCHF, USDCAD
                        usd_strength_components.append(all_data[pair]['close'].pct_change())
            
            if usd_strength_components:
                df['usd_strength_index'] = pd.concat(usd_strength_components, axis=1).mean(axis=1)
                df['usd_strength_index_ma20'] = df['usd_strength_index'].rolling(window=20).mean()
        
        # Gold correlation (risk-off indicator)
        if 'GC=F' in all_data and target_symbol != 'GC=F':
            gold_returns = all_data['GC=F']['close'].pct_change()
            for window in windows:
                df[f'corr_gold_w{window}'] = self.calculate_rolling_correlation(
                    target_returns,
                    gold_returns,
                    window=window
                )
        
        return df
    
    def add_relative_strength_features(
        self,
        target_symbol: str,
        target_df: pd.DataFrame,
        all_data: Dict[str, pd.DataFrame],
        periods: List[int] = [5, 10, 20]
    ) -> pd.DataFrame:
        """
        Add relative strength features (performance vs other pairs)
        
        Args:
            target_symbol: Symbol to add features for
            target_df: DataFrame for target symbol
            all_data: Dictionary of all symbols data (aligned)
            periods: List of lookback periods
            
        Returns:
            DataFrame with relative strength features
        """
        df = target_df.copy()
        
        # Calculate returns for target
        for period in periods:
            target_return = df['close'].pct_change(period)
            
            # Compare with other symbols
            for other_symbol, other_df in all_data.items():
                if other_symbol == target_symbol:
                    continue
                
                other_return = other_df['close'].pct_change(period)
                # Relative strength: positive means target outperforms
                df[f'rel_strength_{other_symbol}_p{period}'] = target_return - other_return
            
            # Average relative strength vs majors
            major_pairs = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF']
            rel_strength_cols = [f'rel_strength_{sym}_p{period}' for sym in major_pairs 
                                if sym != target_symbol and sym in self.symbols]
            if rel_strength_cols:
                df[f'avg_rel_strength_majors_p{period}'] = df[rel_strength_cols].mean(axis=1)
        
        return df
    
    def add_cross_asset_volatility(
        self,
        target_symbol: str,
        target_df: pd.DataFrame,
        all_data: Dict[str, pd.DataFrame],
        window: int = 20
    ) -> pd.DataFrame:
        """
        Add cross-asset volatility features
        
        Args:
            target_symbol: Symbol to add features for
            target_df: DataFrame for target symbol
            all_data: Dictionary of all symbols data (aligned)
            window: Rolling window for volatility calculation
            
        Returns:
            DataFrame with volatility features
        """
        df = target_df.copy()
        
        # Target volatility
        target_vol = df['close'].pct_change().rolling(window=window).std()
        
        # Calculate average market volatility
        all_vols = []
        for other_symbol, other_df in all_data.items():
            if other_symbol != target_symbol:
                vol = other_df['close'].pct_change().rolling(window=window).std()
                all_vols.append(vol)
        
        if all_vols:
            avg_market_vol = pd.concat(all_vols, axis=1).mean(axis=1)
            df['relative_volatility'] = target_vol / (avg_market_vol + 1e-10)
            df['volatility_rank'] = target_vol.rank(pct=True)
        
        return df
    
    def process_symbol(
        self,
        target_symbol: str,
        target_df: pd.DataFrame,
        timeframe: str = '1h'
    ) -> pd.DataFrame:
        """
        Process a single symbol and add all multi-asset features
        
        Args:
            target_symbol: Symbol to process
            target_df: DataFrame for target symbol
            timeframe: Timeframe
            
        Returns:
            DataFrame with multi-asset features added
        """
        self.logger.info(f"Adding multi-asset features for {target_symbol}...")
        
        # Load all symbols data
        all_data = self.load_all_symbols_data(timeframe)
        
        if len(all_data) < 2:
            self.logger.warning("Not enough symbols loaded for multi-asset features")
            return target_df
        
        # Align dataframes
        all_data = self.align_dataframes(all_data)
        
        # Align target_df to common index
        if target_symbol in all_data:
            common_index = all_data[target_symbol].index
            target_df = target_df.loc[target_df.index.isin(common_index)]
        
        # Add correlation features
        target_df = self.add_correlation_features(target_symbol, target_df, all_data)
        
        # Add relative strength features
        target_df = self.add_relative_strength_features(target_symbol, target_df, all_data)
        
        # Add cross-asset volatility
        target_df = self.add_cross_asset_volatility(target_symbol, target_df, all_data)
        
        self.logger.info(f"Added {len(target_df.columns)} total columns")
        
        return target_df


if __name__ == "__main__":
    # Test multi-asset features
    import yaml
    
    with open('../config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    engineer = MultiAssetFeatureEngineer(config)
    
    # Test on EURUSD
    timeframe = config.get('trading', {}).get('timeframe', '1h')
    data_dir = config.get('data', {}).get('data_dir', 'data')
    symbol = 'EURUSD'
    
    filepath = os.path.join(data_dir, f"{symbol}_{timeframe}.csv")
    if os.path.exists(filepath):
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
        df_enhanced = engineer.process_symbol(symbol, df, timeframe)
        
        print(f"\nOriginal shape: {df.shape}")
        print(f"Enhanced shape: {df_enhanced.shape}")
        print(f"\nNew columns:")
        new_cols = [col for col in df_enhanced.columns if col not in df.columns]
        print(new_cols[:20])  # Print first 20

