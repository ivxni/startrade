"""
Backtesting Module
Tests trading strategies on historical data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import matplotlib.pyplot as plt
from utils import TradingLogger, PerformanceTracker


class Backtester:
    """Backtest trading strategies on historical data"""
    
    def __init__(self, initial_capital: float = 10000.0, config: Dict = None):
        """
        Initialize backtester
        
        Args:
            initial_capital: Starting capital for backtest
            config: Configuration dictionary
        """
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.config = config or {}
        
        self.logger = TradingLogger("backtester").get_logger()
        self.tracker = PerformanceTracker()
        
        self.positions = []  # Active positions
        self.trades = []  # Completed trades
        self.equity_curve = []  # Capital over time
    
    def reset(self):
        """Reset backtester state"""
        self.capital = self.initial_capital
        self.positions = []
        self.trades = []
        self.equity_curve = []
        self.logger.info("Backtester reset")
    
    def open_position(
        self,
        timestamp: pd.Timestamp,
        symbol: str,
        direction: int,  # 1 for long, -1 for short
        entry_price: float,
        position_size: float,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Dict:
        """
        Open a new position
        
        Args:
            timestamp: Entry timestamp
            symbol: Trading symbol
            direction: 1 for long, -1 for short
            entry_price: Entry price
            position_size: Size of position (in lots or units)
            stop_loss: Stop loss price
            take_profit: Take profit price
            
        Returns:
            Dictionary with position info
        """
        position = {
            'entry_time': timestamp,
            'symbol': symbol,
            'direction': direction,
            'entry_price': entry_price,
            'position_size': position_size,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'current_price': entry_price
        }
        
        self.positions.append(position)
        self.logger.debug(f"Opened {symbol} {'LONG' if direction == 1 else 'SHORT'} at {entry_price}")
        
        return position
    
    def close_position(
        self,
        position: Dict,
        timestamp: pd.Timestamp,
        exit_price: float,
        reason: str = "signal"
    ):
        """
        Close an existing position
        
        Args:
            position: Position dictionary
            timestamp: Exit timestamp
            exit_price: Exit price
            reason: Reason for closing (signal, stop_loss, take_profit)
        """
        # Calculate profit/loss
        if position['direction'] == 1:  # Long
            price_change = exit_price - position['entry_price']
        else:  # Short
            price_change = position['entry_price'] - exit_price
        
        profit = price_change * position['position_size']
        profit_pct = (price_change / position['entry_price']) * 100
        
        # Update capital
        self.capital += profit
        
        # Record trade
        trade = {
            'entry_time': position['entry_time'],
            'exit_time': timestamp,
            'symbol': position['symbol'],
            'direction': 'LONG' if position['direction'] == 1 else 'SHORT',
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'position_size': position['position_size'],
            'profit': profit,
            'profit_pct': profit_pct,
            'reason': reason,
            'duration': (timestamp - position['entry_time']).total_seconds() / 3600  # hours
        }
        
        self.trades.append(trade)
        self.tracker.log_trade(trade)
        
        self.logger.debug(
            f"Closed {trade['symbol']} {trade['direction']} - "
            f"Profit: {profit:.2f} ({profit_pct:.2f}%) - Reason: {reason}"
        )
        
        # Remove from active positions
        self.positions.remove(position)
    
    def update_positions(self, timestamp: pd.Timestamp, current_price: float):
        """
        Update positions and check for stop loss / take profit
        
        Args:
            timestamp: Current timestamp
            current_price: Current market price
        """
        positions_to_close = []
        
        # Get trailing stop settings from config
        trailing_enabled = self.config.get('risk', {}).get('trailing_stop_enabled', False)
        trailing_activation = self.config.get('risk', {}).get('trailing_stop_activation', 30) * 0.0001  # pips to price
        trailing_distance = self.config.get('risk', {}).get('trailing_stop_distance', 15) * 0.0001  # pips to price
        
        for position in self.positions:
            position['current_price'] = current_price
            
            # Initialize trailing stop if enabled
            if trailing_enabled and 'trailing_active' not in position:
                position['trailing_active'] = False
                position['max_profit_price'] = position['entry_price']
            
            # Update trailing stop
            if trailing_enabled:
                profit = (current_price - position['entry_price']) * position['direction']
                
                # Activate trailing stop if profit threshold reached
                if not position['trailing_active'] and profit >= trailing_activation:
                    position['trailing_active'] = True
                    self.logger.debug(f"Trailing stop activated at profit {profit:.5f}")
                
                # Update max profit price
                if position['direction'] == 1:  # Long
                    if current_price > position['max_profit_price']:
                        position['max_profit_price'] = current_price
                        # Move stop loss up
                        new_sl = current_price - trailing_distance
                        if position['stop_loss'] is None or new_sl > position['stop_loss']:
                            position['stop_loss'] = new_sl
                            self.logger.debug(f"Trailing stop moved to {new_sl:.5f}")
                else:  # Short
                    if current_price < position['max_profit_price']:
                        position['max_profit_price'] = current_price
                        # Move stop loss down
                        new_sl = current_price + trailing_distance
                        if position['stop_loss'] is None or new_sl < position['stop_loss']:
                            position['stop_loss'] = new_sl
                            self.logger.debug(f"Trailing stop moved to {new_sl:.5f}")
            
            # Check stop loss
            if position['stop_loss'] is not None:
                if position['direction'] == 1:  # Long
                    if current_price <= position['stop_loss']:
                        positions_to_close.append((position, 'stop_loss'))
                else:  # Short
                    if current_price >= position['stop_loss']:
                        positions_to_close.append((position, 'stop_loss'))
            
            # Check take profit
            if position['take_profit'] is not None:
                if position['direction'] == 1:  # Long
                    if current_price >= position['take_profit']:
                        positions_to_close.append((position, 'take_profit'))
                else:  # Short
                    if current_price <= position['take_profit']:
                        positions_to_close.append((position, 'take_profit'))
        
        # Close positions
        for position, reason in positions_to_close:
            self.close_position(position, timestamp, current_price, reason)
    
    def run_backtest(
        self,
        df: pd.DataFrame,
        signals: pd.Series,
        stop_loss_pips: float = 20,
        take_profit_pips: float = 40,
        position_size: float = 1.0,
        pip_value: float = 0.0001
    ) -> Dict:
        """
        Run backtest on historical data
        
        Args:
            df: DataFrame with OHLC data
            signals: Series with trading signals (1: buy, -1: sell, 0: hold)
            stop_loss_pips: Stop loss in pips
            take_profit_pips: Take profit in pips
            position_size: Position size per trade
            pip_value: Value of one pip
            
        Returns:
            Dictionary with backtest results
        """
        self.reset()
        self.logger.info("Starting backtest...")
        self.logger.info(f"Initial capital: {self.initial_capital}")
        
        max_positions = self.config.get('trading', {}).get('max_positions', 1)
        
        for idx in range(len(df)):
            timestamp = df.index[idx]
            row = df.iloc[idx]
            current_price = row['close']
            
            # Update existing positions
            self.update_positions(timestamp, current_price)
            
            # Record equity
            equity = self.calculate_equity(current_price)
            self.equity_curve.append({
                'timestamp': timestamp,
                'equity': equity
            })
            
            # Check for new signals
            if idx >= len(signals):
                continue
            
            signal = signals.iloc[idx]
            
            # Open new position if signal present and we have available slots
            if signal != 0 and len(self.positions) < max_positions:
                direction = 1 if signal > 0 else -1
                
                # Calculate stop loss and take profit
                if direction == 1:  # Long
                    sl = current_price - (stop_loss_pips * pip_value)
                    tp = current_price + (take_profit_pips * pip_value)
                else:  # Short
                    sl = current_price + (stop_loss_pips * pip_value)
                    tp = current_price - (take_profit_pips * pip_value)
                
                self.open_position(
                    timestamp=timestamp,
                    symbol=self.config.get('trading', {}).get('symbols', ['EURUSD'])[0],
                    direction=direction,
                    entry_price=current_price,
                    position_size=position_size,
                    stop_loss=sl,
                    take_profit=tp
                )
        
        # Close any remaining positions at the end
        if self.positions:
            last_price = df.iloc[-1]['close']
            last_timestamp = df.index[-1]
            for position in self.positions.copy():
                self.close_position(position, last_timestamp, last_price, "backtest_end")
        
        # Calculate final metrics
        results = self._calculate_results()
        
        self.logger.info("Backtest completed")
        self._print_results(results)
        
        return results
    
    def calculate_equity(self, current_price: float) -> float:
        """
        Calculate current equity (capital + unrealized P&L)
        
        Args:
            current_price: Current market price
            
        Returns:
            Current equity
        """
        equity = self.capital
        
        for position in self.positions:
            if position['direction'] == 1:  # Long
                unrealized_pnl = (current_price - position['entry_price']) * position['position_size']
            else:  # Short
                unrealized_pnl = (position['entry_price'] - current_price) * position['position_size']
            
            equity += unrealized_pnl
        
        return equity
    
    def _calculate_results(self) -> Dict:
        """Calculate backtest results and metrics"""
        if not self.trades:
            return {
                'total_trades': 0,
                'final_capital': self.capital,
                'total_return': 0,
                'total_return_pct': 0
            }
        
        df_trades = pd.DataFrame(self.trades)
        
        total_trades = len(df_trades)
        winning_trades = len(df_trades[df_trades['profit'] > 0])
        losing_trades = len(df_trades[df_trades['profit'] < 0])
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_return = self.capital - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100
        
        avg_profit = df_trades['profit'].mean()
        avg_win = df_trades[df_trades['profit'] > 0]['profit'].mean() if winning_trades > 0 else 0
        avg_loss = df_trades[df_trades['profit'] < 0]['profit'].mean() if losing_trades > 0 else 0
        
        gross_profit = df_trades[df_trades['profit'] > 0]['profit'].sum() if winning_trades > 0 else 0
        gross_loss = abs(df_trades[df_trades['profit'] < 0]['profit'].sum()) if losing_trades > 0 else 0
        profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else float('inf')
        
        # Calculate maximum drawdown
        df_equity = pd.DataFrame(self.equity_curve)
        df_equity['peak'] = df_equity['equity'].cummax()
        df_equity['drawdown'] = df_equity['equity'] - df_equity['peak']
        df_equity['drawdown_pct'] = (df_equity['drawdown'] / df_equity['peak']) * 100
        
        max_drawdown = df_equity['drawdown'].min()
        max_drawdown_pct = df_equity['drawdown_pct'].min()
        
        # Calculate Sharpe ratio (simplified)
        returns = df_equity['equity'].pct_change().dropna()
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if len(returns) > 0 and returns.std() > 0 else 0
        
        results = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': round(win_rate, 2),
            'initial_capital': self.initial_capital,
            'final_capital': round(self.capital, 2),
            'total_return': round(total_return, 2),
            'total_return_pct': round(total_return_pct, 2),
            'avg_profit_per_trade': round(avg_profit, 2),
            'avg_win': round(avg_win, 2),
            'avg_loss': round(avg_loss, 2),
            'gross_profit': round(gross_profit, 2),
            'gross_loss': round(gross_loss, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown': round(max_drawdown, 2),
            'max_drawdown_pct': round(max_drawdown_pct, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'avg_trade_duration_hours': round(df_trades['duration'].mean(), 2)
        }
        
        return results
    
    def _print_results(self, results: Dict):
        """Print backtest results"""
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        
        for key, value in results.items():
            label = key.replace('_', ' ').title()
            print(f"{label}: {value}")
        
        print("="*60 + "\n")
    
    def plot_equity_curve(self, save_path: Optional[str] = None):
        """
        Plot equity curve
        
        Args:
            save_path: Optional path to save plot
        """
        if not self.equity_curve:
            self.logger.warning("No equity data to plot")
            return
        
        df_equity = pd.DataFrame(self.equity_curve)
        
        plt.figure(figsize=(12, 6))
        plt.plot(df_equity['timestamp'], df_equity['equity'], label='Equity', linewidth=2)
        plt.axhline(y=self.initial_capital, color='r', linestyle='--', label='Initial Capital')
        plt.xlabel('Time')
        plt.ylabel('Equity ($)')
        plt.title('Equity Curve')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path)
            self.logger.info(f"Equity curve saved to {save_path}")
        
        plt.show()


if __name__ == "__main__":
    # Test backtester
    from data_collector import DataCollector
    from feature_engineer import FeatureEngineer
    from ml_model import MLTradingModel
    from datetime import datetime, timedelta
    
    # Load data
    collector = DataCollector()
    start_date = (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d')
    df = collector.download_forex_data("EURUSD", start_date=start_date, interval="1h")
    
    if not df.empty:
        # Add features
        config = {
            'indicators': {
                'use_rsi': True,
                'use_macd': True,
                'use_bollinger': True,
                'use_ema': True,
                'ema_periods': [9, 21, 50],
                'use_stochastic': True,
                'use_atr': True
            },
            'trading': {
                'symbols': ['EURUSD'],
                'max_positions': 1
            }
        }
        
        engineer = FeatureEngineer(config)
        df_features = engineer.add_all_features(df)
        
        # Create simple signals for testing (buy when RSI < 30, sell when RSI > 70)
        signals = pd.Series(0, index=df_features.index)
        signals[df_features['rsi'] < 30] = 1  # Buy
        signals[df_features['rsi'] > 70] = -1  # Sell
        
        # Run backtest
        backtester = Backtester(initial_capital=10000, config=config)
        results = backtester.run_backtest(
            df=df_features,
            signals=signals,
            stop_loss_pips=20,
            take_profit_pips=40
        )

