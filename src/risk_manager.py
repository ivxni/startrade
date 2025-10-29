"""
Risk Management Module
Manages trading risk, position sizing, and capital protection
"""

from typing import Dict, List, Optional
import pandas as pd
from utils import TradingLogger


class RiskManager:
    """Manage trading risk and position sizing"""
    
    def __init__(self, config: Dict):
        """
        Initialize risk manager
        
        Args:
            config: Configuration dictionary with risk parameters
        """
        self.config = config
        self.risk_config = config.get('risk', {})
        self.logger = TradingLogger("risk_manager").get_logger()
        
        # Risk parameters
        self.max_risk_per_trade = self.risk_config.get('max_risk_per_trade', 0.02)
        self.max_daily_loss = self.risk_config.get('max_daily_loss', 0.05)
        self.max_drawdown = self.risk_config.get('max_drawdown', 0.15)
        self.risk_reward_ratio = self.risk_config.get('risk_reward_ratio', 2.0)
        
        # State tracking
        self.daily_pnl = 0.0
        self.peak_capital = 0.0
        self.current_drawdown = 0.0
        
        self.logger.info("Risk Manager initialized")
        self.logger.info(f"Max risk per trade: {self.max_risk_per_trade * 100}%")
        self.logger.info(f"Max daily loss: {self.max_daily_loss * 100}%")
    
    def calculate_position_size(
        self,
        capital: float,
        entry_price: float,
        stop_loss_price: float,
        pip_value: float = 0.0001
    ) -> float:
        """
        Calculate optimal position size based on risk management rules
        
        Args:
            capital: Available trading capital
            entry_price: Entry price for the trade
            stop_loss_price: Stop loss price
            pip_value: Value of one pip
            
        Returns:
            Position size (in lots)
        """
        # Calculate risk amount (in currency)
        risk_amount = capital * self.max_risk_per_trade
        
        # Calculate stop loss distance in pips
        stop_loss_distance = abs(entry_price - stop_loss_price) / pip_value
        
        if stop_loss_distance == 0:
            self.logger.warning("Stop loss distance is zero, cannot calculate position size")
            return 0.0
        
        # Calculate position size
        # Position size = Risk amount / (Stop loss in pips * Pip value per lot)
        # Assuming standard lot pip value is $10 for major pairs
        pip_value_per_lot = 10.0
        position_size = risk_amount / (stop_loss_distance * pip_value_per_lot / 10000)
        
        # Round to 2 decimal places (standard for forex)
        position_size = round(position_size, 2)
        
        self.logger.debug(
            f"Position size calculation: Capital={capital:.2f}, "
            f"Risk={risk_amount:.2f}, SL_distance={stop_loss_distance:.1f} pips, "
            f"Position={position_size:.2f} lots"
        )
        
        return position_size
    
    def calculate_stop_loss(
        self,
        entry_price: float,
        direction: int,
        atr: Optional[float] = None,
        fixed_pips: Optional[float] = None
    ) -> float:
        """
        Calculate stop loss price
        
        Args:
            entry_price: Entry price
            direction: 1 for long, -1 for short
            atr: Average True Range (optional, for dynamic stop loss)
            fixed_pips: Fixed pip distance (optional)
            
        Returns:
            Stop loss price
        """
        pip_value = 0.0001  # Standard for most forex pairs
        
        if atr is not None:
            # Dynamic stop loss based on ATR (typically 1.5-2x ATR)
            stop_distance = atr * 1.5
        elif fixed_pips is not None:
            # Fixed pip stop loss
            stop_distance = fixed_pips * pip_value
        else:
            # Use configured default
            default_pips = self.risk_config.get('stop_loss_pips', 20)
            stop_distance = default_pips * pip_value
        
        if direction == 1:  # Long position
            stop_loss = entry_price - stop_distance
        else:  # Short position
            stop_loss = entry_price + stop_distance
        
        return round(stop_loss, 5)
    
    def calculate_take_profit(
        self,
        entry_price: float,
        stop_loss: float,
        direction: int,
        risk_reward: Optional[float] = None
    ) -> float:
        """
        Calculate take profit price based on risk/reward ratio
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            direction: 1 for long, -1 for short
            risk_reward: Risk/reward ratio (optional, uses config default)
            
        Returns:
            Take profit price
        """
        if risk_reward is None:
            risk_reward = self.risk_reward_ratio
        
        # Calculate risk (distance from entry to stop loss)
        risk_distance = abs(entry_price - stop_loss)
        
        # Calculate reward (risk * risk_reward_ratio)
        reward_distance = risk_distance * risk_reward
        
        if direction == 1:  # Long position
            take_profit = entry_price + reward_distance
        else:  # Short position
            take_profit = entry_price - reward_distance
        
        return round(take_profit, 5)
    
    def can_open_position(
        self,
        capital: float,
        open_positions: int,
        daily_pnl: float
    ) -> tuple[bool, str]:
        """
        Check if it's safe to open a new position
        
        Args:
            capital: Current capital
            open_positions: Number of currently open positions
            daily_pnl: Today's profit/loss
            
        Returns:
            Tuple of (can_open: bool, reason: str)
        """
        # Check maximum positions
        max_positions = self.config.get('trading', {}).get('max_positions', 3)
        if open_positions >= max_positions:
            return False, f"Maximum positions ({max_positions}) reached"
        
        # Update state
        self.daily_pnl = daily_pnl
        
        # Check if daily loss limit reached
        daily_loss_limit = capital * self.max_daily_loss
        if daily_pnl < -daily_loss_limit:
            return False, f"Daily loss limit ({self.max_daily_loss * 100}%) reached"
        
        # Check maximum drawdown
        if self.peak_capital == 0:
            self.peak_capital = capital
        else:
            self.peak_capital = max(self.peak_capital, capital)
        
        self.current_drawdown = (self.peak_capital - capital) / self.peak_capital
        
        if self.current_drawdown > self.max_drawdown:
            return False, f"Maximum drawdown ({self.max_drawdown * 100}%) exceeded"
        
        return True, "OK"
    
    def validate_trade(
        self,
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        direction: int
    ) -> tuple[bool, str]:
        """
        Validate trade parameters
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            direction: 1 for long, -1 for short
            
        Returns:
            Tuple of (is_valid: bool, reason: str)
        """
        # Check stop loss placement
        if direction == 1:  # Long
            if stop_loss >= entry_price:
                return False, "Stop loss must be below entry price for long position"
            if take_profit <= entry_price:
                return False, "Take profit must be above entry price for long position"
        else:  # Short
            if stop_loss <= entry_price:
                return False, "Stop loss must be above entry price for short position"
            if take_profit >= entry_price:
                return False, "Take profit must be below entry price for short position"
        
        # Check risk/reward ratio
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)
        
        if risk == 0:
            return False, "Risk is zero (stop loss at entry price)"
        
        actual_rr = reward / risk
        min_rr = self.risk_reward_ratio * 0.8  # Allow 20% tolerance
        
        if actual_rr < min_rr:
            return False, f"Risk/Reward ratio ({actual_rr:.2f}) below minimum ({min_rr:.2f})"
        
        return True, "OK"
    
    def adjust_for_correlation(
        self,
        position_size: float,
        symbol: str,
        open_positions: List[Dict]
    ) -> float:
        """
        Adjust position size based on correlation with open positions
        
        Args:
            position_size: Calculated position size
            symbol: Symbol to trade
            open_positions: List of currently open positions
            
        Returns:
            Adjusted position size
        """
        # Simplified correlation check
        # In real implementation, use actual correlation coefficients
        
        correlated_symbols = {
            'EURUSD': ['GBPUSD', 'AUDUSD', 'NZDUSD'],
            'GBPUSD': ['EURUSD', 'GBPJPY'],
            'USDJPY': ['EURJPY', 'GBPJPY'],
        }
        
        correlated_exposure = 0
        
        for position in open_positions:
            pos_symbol = position.get('symbol', '')
            
            # Check if symbols are correlated
            if symbol in correlated_symbols:
                if pos_symbol in correlated_symbols[symbol]:
                    correlated_exposure += 1
        
        # Reduce position size if correlated exposure is high
        if correlated_exposure > 0:
            reduction_factor = 1.0 - (correlated_exposure * 0.3)  # 30% reduction per correlated position
            adjusted_size = position_size * max(reduction_factor, 0.4)  # At least 40% of original
            
            self.logger.info(
                f"Position size adjusted for correlation: "
                f"{position_size:.2f} -> {adjusted_size:.2f}"
            )
            
            return round(adjusted_size, 2)
        
        return position_size
    
    def reset_daily_stats(self):
        """Reset daily statistics (call at start of each trading day)"""
        self.daily_pnl = 0.0
        self.logger.info("Daily statistics reset")


if __name__ == "__main__":
    # Test risk manager
    config = {
        'risk': {
            'max_risk_per_trade': 0.02,
            'stop_loss_pips': 20,
            'take_profit_pips': 40,
            'risk_reward_ratio': 2.0,
            'max_daily_loss': 0.05,
            'max_drawdown': 0.15
        },
        'trading': {
            'max_positions': 3
        }
    }
    
    rm = RiskManager(config)
    
    # Test position sizing
    capital = 10000
    entry_price = 1.1000
    stop_loss = 1.0980
    
    position_size = rm.calculate_position_size(capital, entry_price, stop_loss)
    print(f"\nPosition size: {position_size} lots")
    
    # Test stop loss and take profit calculation
    sl = rm.calculate_stop_loss(entry_price, direction=1, fixed_pips=20)
    tp = rm.calculate_take_profit(entry_price, sl, direction=1)
    
    print(f"\nEntry: {entry_price}")
    print(f"Stop Loss: {sl}")
    print(f"Take Profit: {tp}")
    
    # Validate trade
    is_valid, reason = rm.validate_trade(entry_price, sl, tp, direction=1)
    print(f"\nTrade validation: {is_valid} - {reason}")
    
    # Test position opening check
    can_open, reason = rm.can_open_position(capital, open_positions=0, daily_pnl=0)
    print(f"\nCan open position: {can_open} - {reason}")

