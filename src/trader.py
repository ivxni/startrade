"""
Trading Execution Module
Executes trades on demo or live accounts
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime
import time
from utils import TradingLogger, PerformanceTracker
from risk_manager import RiskManager


class DemoTrader:
    """Demo trading for testing strategies without real money"""
    
    def __init__(self, config: Dict, initial_capital: float = 10000.0):
        """
        Initialize demo trader
        
        Args:
            config: Configuration dictionary
            initial_capital: Starting capital for demo account
        """
        self.config = config
        self.initial_capital = initial_capital
        self.capital = initial_capital
        
        self.logger = TradingLogger("demo_trader").get_logger()
        self.risk_manager = RiskManager(config)
        self.tracker = PerformanceTracker()
        
        self.positions = []  # Active positions
        self.orders = []  # Pending orders
        self.trade_history = []  # Completed trades
        
        self.logger.info("Demo Trader initialized")
        self.logger.info(f"Initial capital: ${self.capital:,.2f}")
    
    def get_account_info(self) -> Dict:
        """
        Get current account information
        
        Returns:
            Dictionary with account details
        """
        total_pnl = sum(trade['profit'] for trade in self.trade_history)
        
        return {
            'capital': self.capital,
            'initial_capital': self.initial_capital,
            'total_pnl': total_pnl,
            'total_return_pct': (total_pnl / self.initial_capital) * 100,
            'open_positions': len(self.positions),
            'total_trades': len(self.trade_history)
        }
    
    def open_position(
        self,
        symbol: str,
        direction: str,  # 'BUY' or 'SELL'
        entry_price: float,
        stop_loss: float,
        take_profit: float,
        comment: str = ""
    ) -> Optional[Dict]:
        """
        Open a new trading position
        
        Args:
            symbol: Trading symbol
            direction: 'BUY' or 'SELL'
            entry_price: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price
            comment: Optional comment
            
        Returns:
            Position dictionary if successful, None otherwise
        """
        # Check if we can open position
        daily_pnl = sum(trade['profit'] for trade in self.trade_history)
        can_open, reason = self.risk_manager.can_open_position(
            self.capital, len(self.positions), daily_pnl
        )
        
        if not can_open:
            self.logger.warning(f"Cannot open position: {reason}")
            return None
        
        # Validate trade
        direction_int = 1 if direction == 'BUY' else -1
        is_valid, reason = self.risk_manager.validate_trade(
            entry_price, stop_loss, take_profit, direction_int
        )
        
        if not is_valid:
            self.logger.warning(f"Invalid trade parameters: {reason}")
            return None
        
        # Calculate position size
        position_size = self.risk_manager.calculate_position_size(
            self.capital, entry_price, stop_loss
        )
        
        # Adjust for correlation
        position_size = self.risk_manager.adjust_for_correlation(
            position_size, symbol, self.positions
        )
        
        if position_size <= 0:
            self.logger.warning("Position size is zero or negative")
            return None
        
        # Create position
        position = {
            'id': len(self.positions) + len(self.trade_history),
            'symbol': symbol,
            'direction': direction,
            'entry_price': entry_price,
            'current_price': entry_price,
            'position_size': position_size,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'open_time': datetime.now(),
            'comment': comment,
            'unrealized_pnl': 0.0
        }
        
        self.positions.append(position)
        
        self.logger.info(
            f"Opened {symbol} {direction} position - "
            f"Entry: {entry_price}, Size: {position_size}, "
            f"SL: {stop_loss}, TP: {take_profit}"
        )
        
        return position
    
    def close_position(
        self,
        position_id: int,
        exit_price: float,
        reason: str = "manual"
    ) -> Optional[Dict]:
        """
        Close an existing position
        
        Args:
            position_id: ID of position to close
            exit_price: Exit price
            reason: Reason for closing
            
        Returns:
            Trade result dictionary if successful, None otherwise
        """
        # Find position
        position = None
        for pos in self.positions:
            if pos['id'] == position_id:
                position = pos
                break
        
        if position is None:
            self.logger.warning(f"Position {position_id} not found")
            return None
        
        # Calculate profit/loss
        if position['direction'] == 'BUY':
            price_change = exit_price - position['entry_price']
        else:  # SELL
            price_change = position['entry_price'] - exit_price
        
        profit = price_change * position['position_size'] * 100000  # Convert to base currency
        profit_pct = (price_change / position['entry_price']) * 100
        
        # Update capital
        self.capital += profit
        
        # Create trade record
        trade = {
            'id': position['id'],
            'symbol': position['symbol'],
            'direction': position['direction'],
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'position_size': position['position_size'],
            'open_time': position['open_time'],
            'close_time': datetime.now(),
            'duration': (datetime.now() - position['open_time']).total_seconds() / 3600,
            'profit': profit,
            'profit_pct': profit_pct,
            'reason': reason,
            'comment': position['comment']
        }
        
        self.trade_history.append(trade)
        self.tracker.log_trade(trade)
        
        # Remove from active positions
        self.positions.remove(position)
        
        self.logger.info(
            f"Closed {trade['symbol']} {trade['direction']} - "
            f"Profit: ${profit:.2f} ({profit_pct:.2f}%) - Reason: {reason}"
        )
        
        return trade
    
    def update_positions(self, symbol: str, current_price: float):
        """
        Update positions and check for stop loss / take profit
        
        Args:
            symbol: Symbol to update
            current_price: Current market price
        """
        positions_to_close = []
        
        for position in self.positions:
            if position['symbol'] != symbol:
                continue
            
            position['current_price'] = current_price
            
            # Calculate unrealized P&L
            if position['direction'] == 'BUY':
                price_change = current_price - position['entry_price']
            else:
                price_change = position['entry_price'] - current_price
            
            position['unrealized_pnl'] = price_change * position['position_size'] * 100000
            
            # Check stop loss
            if position['direction'] == 'BUY':
                if current_price <= position['stop_loss']:
                    positions_to_close.append((position['id'], position['stop_loss'], 'stop_loss'))
            else:  # SELL
                if current_price >= position['stop_loss']:
                    positions_to_close.append((position['id'], position['stop_loss'], 'stop_loss'))
            
            # Check take profit
            if position['direction'] == 'BUY':
                if current_price >= position['take_profit']:
                    positions_to_close.append((position['id'], position['take_profit'], 'take_profit'))
            else:  # SELL
                if current_price <= position['take_profit']:
                    positions_to_close.append((position['id'], position['take_profit'], 'take_profit'))
        
        # Close positions that hit SL or TP
        for pos_id, exit_price, reason in positions_to_close:
            self.close_position(pos_id, exit_price, reason)
    
    def process_signals(
        self,
        symbol: str,
        current_price: float,
        signal: int,  # 1 for buy, -1 for sell, 0 for hold
        atr: Optional[float] = None
    ):
        """
        Process trading signals and execute trades
        
        Args:
            symbol: Trading symbol
            current_price: Current market price
            signal: Trading signal (1: buy, -1: sell, 0: hold)
            atr: Average True Range (optional)
        """
        # Update existing positions first
        self.update_positions(symbol, current_price)
        
        if signal == 0:
            return  # No signal, do nothing
        
        # Check if we already have a position in this symbol
        has_position = any(pos['symbol'] == symbol for pos in self.positions)
        if has_position:
            self.logger.debug(f"Already have position in {symbol}, skipping signal")
            return
        
        # Determine direction
        direction = 'BUY' if signal > 0 else 'SELL'
        direction_int = 1 if signal > 0 else -1
        
        # Calculate stop loss and take profit
        stop_loss = self.risk_manager.calculate_stop_loss(
            current_price, direction_int, atr=atr
        )
        take_profit = self.risk_manager.calculate_take_profit(
            current_price, stop_loss, direction_int
        )
        
        # Open position
        position = self.open_position(
            symbol=symbol,
            direction=direction,
            entry_price=current_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            comment=f"AI Signal: {signal}"
        )
        
        if position:
            self.logger.info(f"Successfully opened {direction} position for {symbol}")
    
    def print_status(self):
        """Print current trading status"""
        account_info = self.get_account_info()
        
        print("\n" + "="*60)
        print("DEMO TRADING STATUS")
        print("="*60)
        print(f"Capital: ${account_info['capital']:,.2f}")
        print(f"Total P&L: ${account_info['total_pnl']:,.2f} ({account_info['total_return_pct']:.2f}%)")
        print(f"Open Positions: {account_info['open_positions']}")
        print(f"Total Trades: {account_info['total_trades']}")
        
        if self.positions:
            print("\nOpen Positions:")
            print("-" * 60)
            for pos in self.positions:
                print(f"{pos['symbol']} {pos['direction']} - "
                      f"Entry: {pos['entry_price']:.5f}, "
                      f"Current: {pos['current_price']:.5f}, "
                      f"P&L: ${pos['unrealized_pnl']:.2f}")
        
        print("="*60 + "\n")
    
    def get_performance_summary(self) -> Dict:
        """Get performance summary"""
        return self.tracker.calculate_metrics()


if __name__ == "__main__":
    # Test demo trader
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
            'symbols': ['EURUSD'],
            'max_positions': 3
        }
    }
    
    trader = DemoTrader(config, initial_capital=10000)
    
    # Simulate some trades
    print("Opening BUY position...")
    position = trader.open_position(
        symbol='EURUSD',
        direction='BUY',
        entry_price=1.1000,
        stop_loss=1.0980,
        take_profit=1.1040,
        comment="Test trade"
    )
    
    if position:
        trader.print_status()
        
        # Simulate price movement to take profit
        print("\nSimulating price movement to take profit...")
        trader.update_positions('EURUSD', 1.1041)
        
        trader.print_status()
        
        # Print performance
        print("\nPerformance Summary:")
        metrics = trader.get_performance_summary()
        for key, value in metrics.items():
            print(f"{key}: {value}")

