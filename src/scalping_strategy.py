"""
High-Frequency Scalping Strategy
For 1-minute / 5-minute aggressive trading

⚠️ EXTREME RISK - Can lose everything!
Only use with money you can afford to lose!
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
from utils import TradingLogger


class ScalpingStrategy:
    """
    Ultra-fast scalping strategy
    
    Strategy:
    - EMA Crossover (5/13) for trend
    - RSI(7) for momentum  
    - Volume confirmation
    - Tight stops (3-5 pips)
    - Quick exits (5-10 pips)
    
    Target: 60-100 trades/day, 50-100% daily return
    """
    
    def __init__(self, config: Dict = None):
        """Initialize Scalping Strategy"""
        self.config = config or {}
        self.logger = TradingLogger("scalping").get_logger()
        
        # Scalping parameters
        self.ema_fast = 5
        self.ema_slow = 13
        self.rsi_period = 7
        self.rsi_overbought = 70
        self.rsi_oversold = 30
        
        self.logger.warning("="*80)
        self.logger.warning("⚠️  HIGH-FREQUENCY SCALPING STRATEGY ACTIVE!")
        self.logger.warning("⚠️  EXTREME RISK - Can lose all capital quickly!")
        self.logger.warning("⚠️  Only use with money you can afford to lose!")
        self.logger.warning("="*80)
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate scalping indicators
        
        Args:
            df: OHLC DataFrame
            
        Returns:
            DataFrame with indicators
        """
        df = df.copy()
        
        # EMAs for trend
        df['ema_fast'] = df['close'].ewm(span=self.ema_fast, adjust=False).mean()
        df['ema_slow'] = df['close'].ewm(span=self.ema_slow, adjust=False).mean()
        
        # RSI for momentum
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.rsi_period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Volume (relative)
        df['volume_ma'] = df['volume'].rolling(20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_ma']
        
        # ATR for stops
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        df['atr'] = ranges.max(axis=1).rolling(14).mean()
        
        # Bollinger Bands for mean reversion
        df['bb_middle'] = df['close'].rolling(20).mean()
        bb_std = df['close'].rolling(20).std()
        df['bb_upper'] = df['bb_middle'] + (2 * bb_std)
        df['bb_lower'] = df['bb_middle'] - (2 * bb_std)
        
        return df
    
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        """
        Generate scalping signals
        
        Returns:
            Series with signals: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        df = self.calculate_indicators(df)
        signals = pd.Series(0, index=df.index)
        
        # Strategy 1: EMA Crossover + RSI
        ema_bullish = df['ema_fast'] > df['ema_slow']
        ema_bearish = df['ema_fast'] < df['ema_slow']
        
        rsi_not_overbought = df['rsi'] < self.rsi_overbought
        rsi_not_oversold = df['rsi'] > self.rsi_oversold
        
        # Strategy 2: Bollinger Band Mean Reversion
        price_at_lower = df['close'] <= df['bb_lower']
        price_at_upper = df['close'] >= df['bb_upper']
        
        # Volume confirmation
        high_volume = df['volume_ratio'] > 1.2
        
        # BUY Signals
        buy_ema = ema_bullish & rsi_not_overbought & high_volume
        buy_bb = price_at_lower & (df['rsi'] < 40)  # Oversold bounce
        
        signals[buy_ema | buy_bb] = 1
        
        # SELL Signals  
        sell_ema = ema_bearish & rsi_not_oversold & high_volume
        sell_bb = price_at_upper & (df['rsi'] > 60)  # Overbought reversal
        
        signals[sell_ema | sell_bb] = -1
        
        # Remove consecutive signals (avoid overtrading same setup)
        signals_diff = signals.diff()
        signals[signals_diff == 0] = 0
        
        return signals
    
    def calculate_stops(
        self,
        df: pd.DataFrame,
        signal: int,
        entry_price: float
    ) -> Tuple[float, float]:
        """
        Calculate dynamic stop loss and take profit
        
        Args:
            df: DataFrame with indicators
            signal: 1 (BUY) or -1 (SELL)
            entry_price: Entry price
            
        Returns:
            (stop_loss, take_profit) prices
        """
        # Get current ATR
        current_atr = df['atr'].iloc[-1]
        
        # Scalping stops (very tight!)
        # Stop: 2.5x ATR (about 3-5 pips for EURUSD)
        # Target: 7.5x ATR (about 10-15 pips) = 1:3 R/R
        
        if signal == 1:  # BUY
            stop_loss = entry_price - (2.5 * current_atr)
            take_profit = entry_price + (7.5 * current_atr)
        else:  # SELL
            stop_loss = entry_price + (2.5 * current_atr)
            take_profit = entry_price - (7.5 * current_atr)
        
        return stop_loss, take_profit
    
    def should_trade(self, df: pd.DataFrame) -> bool:
        """
        Check if market conditions are good for scalping
        
        Returns:
            True if should trade
        """
        # Check time (only trade during high-volume sessions)
        if isinstance(df.index, pd.DatetimeIndex):
            hour = df.index[-1].hour
            
            # London: 7-16 UTC, NY: 12-21 UTC
            london_session = (hour >= 7) & (hour < 16)
            ny_session = (hour >= 12) & (hour < 21)
            
            if not (london_session or ny_session):
                return False
        
        # Check volatility (need movement for scalping)
        if 'atr' in df.columns:
            current_atr = df['atr'].iloc[-1]
            avg_atr = df['atr'].rolling(50).mean().iloc[-1]
            
            # Too low volatility = not worth trading
            if current_atr < (0.3 * avg_atr):
                return False
            
            # Too high volatility = too risky
            if current_atr > (2.5 * avg_atr):
                return False
        
        # Check spread (only trade if spread is reasonable)
        # For real implementation, get actual spread from broker
        
        return True
    
    def get_position_size(
        self,
        capital: float,
        risk_per_trade: float = 0.02,
        stop_distance_pips: float = 5.0
    ) -> float:
        """
        Calculate position size for scalping
        
        Args:
            capital: Current capital
            risk_per_trade: Risk per trade (default 2%)
            stop_distance_pips: Stop loss in pips
            
        Returns:
            Position size in lots
        """
        # Risk amount in currency
        risk_amount = capital * risk_per_trade
        
        # For EURUSD: 1 pip = $10 per 1.0 lot
        pip_value = 10.0  # For 1.0 lot
        
        # Position size = Risk / (Stop Distance × Pip Value)
        position_size = risk_amount / (stop_distance_pips * pip_value)
        
        # Cap at reasonable maximum
        max_size = capital * 0.1  # Max 10x leverage effectively
        position_size = min(position_size, max_size)
        
        return round(position_size, 2)


class ScalpingRiskManager:
    """
    Risk management for high-frequency scalping
    
    CRITICAL for preventing blowups!
    """
    
    def __init__(self, config: Dict = None):
        """Initialize Risk Manager"""
        self.config = config or {}
        self.logger = TradingLogger("scalping_risk").get_logger()
        
        # Risk limits
        self.max_daily_loss_pct = 0.20  # Stop at -20%
        self.max_daily_trades = 150  # Max 150 trades/day
        self.max_consecutive_losses = 5  # Stop after 5 losses
        self.cooldown_minutes = 15  # Cooldown after consecutive losses
        
        # Tracking
        self.daily_pnl = 0
        self.daily_trades = 0
        self.consecutive_losses = 0
        self.last_loss_time = None
        
        self.logger.warning("Scalping Risk Manager Active:")
        self.logger.warning(f"  Max Daily Loss: {self.max_daily_loss_pct*100}%")
        self.logger.warning(f"  Max Daily Trades: {self.max_daily_trades}")
        self.logger.warning(f"  Max Consecutive Losses: {self.max_consecutive_losses}")
    
    def can_trade(self, capital: float, initial_capital: float) -> Tuple[bool, str]:
        """
        Check if can continue trading
        
        Returns:
            (can_trade, reason)
        """
        # Check daily loss limit
        current_loss_pct = (initial_capital - capital) / initial_capital
        if current_loss_pct >= self.max_daily_loss_pct:
            return False, f"Daily loss limit reached: {current_loss_pct*100:.1f}%"
        
        # Check daily trade limit
        if self.daily_trades >= self.max_daily_trades:
            return False, f"Daily trade limit reached: {self.daily_trades} trades"
        
        # Check consecutive losses
        if self.consecutive_losses >= self.max_consecutive_losses:
            # Check cooldown
            if self.last_loss_time:
                from datetime import datetime, timedelta
                cooldown_end = self.last_loss_time + timedelta(minutes=self.cooldown_minutes)
                if datetime.now() < cooldown_end:
                    return False, f"Cooldown period after {self.consecutive_losses} losses"
                else:
                    # Reset after cooldown
                    self.consecutive_losses = 0
        
        return True, "OK"
    
    def record_trade(self, profit: float):
        """Record trade result"""
        self.daily_trades += 1
        self.daily_pnl += profit
        
        if profit < 0:
            self.consecutive_losses += 1
            from datetime import datetime
            self.last_loss_time = datetime.now()
        else:
            self.consecutive_losses = 0
    
    def reset_daily(self):
        """Reset daily counters"""
        self.daily_pnl = 0
        self.daily_trades = 0
        self.consecutive_losses = 0
        self.last_loss_time = None
        self.logger.info("Daily counters reset")


if __name__ == "__main__":
    print("="*80)
    print("⚡ SCALPING STRATEGY MODULE")
    print("="*80)
    print("\n⚠️  HIGH-FREQUENCY TRADING - EXTREME RISK!")
    print("\nFeatures:")
    print("  - EMA(5/13) Crossover")
    print("  - RSI(7) Momentum")
    print("  - Bollinger Band Mean Reversion")
    print("  - Volume Confirmation")
    print("  - Dynamic ATR-based Stops")
    print("  - Aggressive Risk Management")
    print("\nTarget: 60-100 trades/day, 50-100% daily return")
    print("Risk: Can lose all capital in minutes!")
    print("="*80)

