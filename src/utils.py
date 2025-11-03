"""
Utility functions for the AI Trading Bot
Contains helper functions for logging, file operations, and common tasks
"""

import os
import yaml
import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
import pandas as pd


class TradingLogger:
    """Custom logger for trading operations"""
    
    def __init__(self, name: str, log_dir: str = "logs"):
        """
        Initialize the trading logger
        
        Args:
            name: Name of the logger
            log_dir: Directory to store log files
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create logs directory if it doesn't exist
        os.makedirs(log_dir, exist_ok=True)
        
        # File handler
        log_file = os.path.join(log_dir, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler (ERROR level to reduce noise - only show critical errors)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.ERROR)  # Only show errors in console (suppress warnings)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_logger(self):
        """Return the logger instance"""
        return self.logger


class ConfigLoader:
    """Load and manage configuration files"""
    
    @staticmethod
    def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Dictionary containing configuration
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(
                f"Configuration file not found: {config_path}\n"
                "Please copy config.example.yaml to config.yaml and configure it."
            )
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        return config
    
    @staticmethod
    def save_config(config: Dict[str, Any], config_path: str = "config/config.yaml"):
        """
        Save configuration to YAML file
        
        Args:
            config: Configuration dictionary
            config_path: Path to save configuration
        """
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False)


class PerformanceTracker:
    """Track and analyze trading performance"""
    
    def __init__(self, results_dir: str = "results"):
        """
        Initialize performance tracker
        
        Args:
            results_dir: Directory to store performance results
        """
        self.results_dir = results_dir
        os.makedirs(results_dir, exist_ok=True)
        self.trades = []
    
    def log_trade(self, trade_info: Dict[str, Any]):
        """
        Log a completed trade
        
        Args:
            trade_info: Dictionary containing trade information
        """
        trade_info['timestamp'] = datetime.now().isoformat()
        self.trades.append(trade_info)
    
    def calculate_metrics(self) -> Dict[str, float]:
        """
        Calculate performance metrics
        
        Returns:
            Dictionary containing performance metrics
        """
        if not self.trades:
            return {}
        
        df = pd.DataFrame(self.trades)
        
        total_trades = len(df)
        winning_trades = len(df[df['profit'] > 0])
        losing_trades = len(df[df['profit'] < 0])
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_profit = df['profit'].sum()
        avg_profit = df['profit'].mean()
        
        gross_profit = df[df['profit'] > 0]['profit'].sum() if winning_trades > 0 else 0
        gross_loss = abs(df[df['profit'] < 0]['profit'].sum()) if losing_trades > 0 else 0
        profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else float('inf')
        
        # Calculate maximum drawdown
        cumulative_returns = df['profit'].cumsum()
        running_max = cumulative_returns.cummax()
        drawdown = (cumulative_returns - running_max)
        max_drawdown = drawdown.min()
        
        metrics = {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': round(win_rate, 2),
            'total_profit': round(total_profit, 2),
            'avg_profit_per_trade': round(avg_profit, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown': round(max_drawdown, 2),
            'gross_profit': round(gross_profit, 2),
            'gross_loss': round(gross_loss, 2)
        }
        
        return metrics
    
    def save_results(self, filename: Optional[str] = None):
        """
        Save trading results to file
        
        Args:
            filename: Optional filename for results
        """
        if not filename:
            filename = f"trades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        filepath = os.path.join(self.results_dir, filename)
        
        results = {
            'trades': self.trades,
            'metrics': self.calculate_metrics(),
            'generated_at': datetime.now().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def print_summary(self):
        """Print performance summary to console"""
        metrics = self.calculate_metrics()
        
        print("\n" + "="*50)
        print("TRADING PERFORMANCE SUMMARY")
        print("="*50)
        
        for key, value in metrics.items():
            label = key.replace('_', ' ').title()
            print(f"{label}: {value}")
        
        print("="*50 + "\n")


def validate_symbol(symbol: str) -> bool:
    """
    Validate if a trading symbol is in correct format
    
    Args:
        symbol: Trading symbol (e.g., EURUSD)
        
    Returns:
        True if valid, False otherwise
    """
    # Basic validation - can be extended
    if len(symbol) < 4:
        return False
    
    return symbol.isalpha() and symbol.isupper()


def calculate_position_size(
    capital: float,
    risk_per_trade: float,
    stop_loss_pips: float,
    pip_value: float = 10.0
) -> float:
    """
    Calculate position size based on risk management rules
    
    Args:
        capital: Available trading capital
        risk_per_trade: Percentage of capital to risk (e.g., 0.02 for 2%)
        stop_loss_pips: Stop loss in pips
        pip_value: Value of one pip (depends on instrument and lot size)
        
    Returns:
        Position size in lots
    """
    risk_amount = capital * risk_per_trade
    position_size = risk_amount / (stop_loss_pips * pip_value)
    
    return round(position_size, 2)


def format_currency(amount: float, currency: str = "USD") -> str:
    """
    Format amount as currency string
    
    Args:
        amount: Amount to format
        currency: Currency symbol
        
    Returns:
        Formatted currency string
    """
    return f"{currency} {amount:,.2f}"


if __name__ == "__main__":
    # Test utilities
    logger = TradingLogger("test").get_logger()
    logger.info("Logger test successful")
    
    # Test performance tracker
    tracker = PerformanceTracker()
    tracker.log_trade({'symbol': 'EURUSD', 'profit': 100})
    tracker.log_trade({'symbol': 'GBPUSD', 'profit': -50})
    tracker.log_trade({'symbol': 'EURUSD', 'profit': 75})
    
    tracker.print_summary()

