"""
ADAPTIVE MACHINE LEARNING OPTIMIZER
Bot that learns from its own trades and optimizes parameters automatically!

This is ADVANCED - the bot becomes better over time!

Features:
- Tracks win rate per parameter combination
- A/B tests different settings
- Automatically adapts to changing market conditions
- Reinforcement Learning lite

This is what separates amateurs from professionals!
"""

import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict
from utils import TradingLogger


class AdaptiveOptimizer:
    """
    Self-optimizing trading system that learns from results
    """
    
    def __init__(self, config_file: str = "data/adaptive_config.json"):
        """
        Initialize Adaptive Optimizer
        
        Args:
            config_file: Path to save/load adaptive configuration
        """
        self.logger = TradingLogger("adaptive").get_logger()
        self.config_file = config_file
        
        # Parameter space to optimize
        self.param_space = {
            'min_confidence': [0.45, 0.50, 0.55, 0.60, 0.65],
            'risk_per_trade': [0.015, 0.020, 0.025, 0.030, 0.035, 0.040],
            'stop_loss_multiplier': [1.0, 1.2, 1.5, 1.8, 2.0],
            'take_profit_multiplier': [2.0, 2.5, 3.0, 3.5, 4.0],
        }
        
        # Load existing configuration or start fresh
        self.performance_history = self.load_performance_history()
        
        # Current best parameters
        self.best_params = self.get_best_parameters()
        
        # Trade log for learning
        self.trade_log = []
    
    def load_performance_history(self) -> Dict:
        """Load performance history from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                self.logger.info(f"Loaded performance history: {len(data)} parameter combinations tested")
                return data
            except Exception as e:
                self.logger.error(f"Error loading config: {e}")
                return {}
        else:
            return {}
    
    def save_performance_history(self):
        """Save performance history to file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as f:
                json.dump(self.performance_history, f, indent=2)
            self.logger.debug("Saved performance history")
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
    
    def params_to_key(self, params: Dict) -> str:
        """Convert parameter dict to string key"""
        return json.dumps(params, sort_keys=True)
    
    def get_best_parameters(self) -> Dict:
        """
        Get currently best-performing parameters
        
        Returns:
            Dictionary of optimal parameters
        """
        if not self.performance_history:
            # No history yet, use defaults
            return {
                'min_confidence': 0.55,
                'risk_per_trade': 0.020,
                'stop_loss_multiplier': 1.5,
                'take_profit_multiplier': 3.0
            }
        
        # Find best performing combination
        best_key = None
        best_score = -float('inf')
        
        for key, stats in self.performance_history.items():
            if stats['trades'] < 10:  # Need minimum trades for statistical significance
                continue
            
            # Score = Win Rate * Profit Factor * (1 - Drawdown)
            win_rate = stats['wins'] / stats['trades']
            profit_factor = stats['profit_factor']
            max_dd = min(stats.get('max_drawdown', 0.2), 0.5)  # Cap at 50%
            
            score = win_rate * profit_factor * (1 - max_dd)
            
            if score > best_score:
                best_score = score
                best_key = key
        
        if best_key:
            params = json.loads(best_key)
            self.logger.info(f"Best parameters (score: {best_score:.2f}): {params}")
            return params
        else:
            # Fall back to defaults
            return {
                'min_confidence': 0.55,
                'risk_per_trade': 0.020,
                'stop_loss_multiplier': 1.5,
                'take_profit_multiplier': 3.0
            }
    
    def record_trade(
        self,
        params: Dict,
        result: str,  # 'win' or 'loss'
        profit: float,
        balance_after: float
    ):
        """
        Record a trade result for learning
        
        Args:
            params: Parameters used for this trade
            result: 'win' or 'loss'
            profit: Profit/loss amount
            balance_after: Account balance after trade
        """
        key = self.params_to_key(params)
        
        # Initialize if first time seeing these params
        if key not in self.performance_history:
            self.performance_history[key] = {
                'trades': 0,
                'wins': 0,
                'losses': 0,
                'total_profit': 0.0,
                'total_loss': 0.0,
                'profit_factor': 1.0,
                'max_drawdown': 0.0,
                'balance_peak': balance_after
            }
        
        stats = self.performance_history[key]
        
        # Update stats
        stats['trades'] += 1
        
        if result == 'win':
            stats['wins'] += 1
            stats['total_profit'] += profit
        else:
            stats['losses'] += 1
            stats['total_loss'] += abs(profit)
        
        # Update profit factor
        if stats['total_loss'] > 0:
            stats['profit_factor'] = stats['total_profit'] / stats['total_loss']
        else:
            stats['profit_factor'] = stats['total_profit'] if stats['total_profit'] > 0 else 1.0
        
        # Update max drawdown
        if balance_after > stats['balance_peak']:
            stats['balance_peak'] = balance_after
        
        drawdown = (stats['balance_peak'] - balance_after) / stats['balance_peak']
        stats['max_drawdown'] = max(stats['max_drawdown'], drawdown)
        
        # Save
        self.save_performance_history()
        
        # Log
        win_rate = stats['wins'] / stats['trades'] * 100
        self.logger.info(
            f"Recorded {result}: Params={key[:50]}... | "
            f"WinRate={win_rate:.1f}% | PF={stats['profit_factor']:.2f}"
        )
    
    def should_test_new_params(self, current_trades: int) -> bool:
        """
        Decide if we should test a new parameter combination
        
        Uses epsilon-greedy strategy: mostly use best params, sometimes explore
        
        Args:
            current_trades: Number of trades executed today
            
        Returns:
            True if should explore new params
        """
        # Epsilon-greedy: 10% exploration, 90% exploitation
        epsilon = 0.10
        
        # But reduce exploration as we get more confident
        if len(self.performance_history) > 20:
            epsilon = 0.05  # Only 5% exploration
        
        return np.random.random() < epsilon
    
    def get_random_params(self) -> Dict:
        """Get random parameter combination for exploration"""
        return {
            'min_confidence': np.random.choice(self.param_space['min_confidence']),
            'risk_per_trade': np.random.choice(self.param_space['risk_per_trade']),
            'stop_loss_multiplier': np.random.choice(self.param_space['stop_loss_multiplier']),
            'take_profit_multiplier': np.random.choice(self.param_space['take_profit_multiplier']),
        }
    
    def get_recommended_params(self) -> Dict:
        """
        Get recommended parameters for next trade
        
        Uses epsilon-greedy: mostly best params, sometimes random for exploration
        
        Returns:
            Dictionary of recommended parameters
        """
        if self.should_test_new_params(len(self.trade_log)):
            params = self.get_random_params()
            self.logger.info("🔬 EXPLORING: Testing new parameters")
            return params
        else:
            self.logger.debug("✅ EXPLOITING: Using best known parameters")
            return self.best_params
    
    def get_performance_report(self) -> str:
        """
        Generate performance report showing learning progress
        
        Returns:
            String report
        """
        if not self.performance_history:
            return "No performance data yet"
        
        report = []
        report.append("="*80)
        report.append("ADAPTIVE LEARNING REPORT")
        report.append("="*80)
        
        report.append(f"\nParameter combinations tested: {len(self.performance_history)}")
        
        # Sort by performance
        sorted_params = sorted(
            self.performance_history.items(),
            key=lambda x: (
                x[1]['wins'] / x[1]['trades'] * x[1]['profit_factor'] 
                if x[1]['trades'] >= 10 else 0
            ),
            reverse=True
        )
        
        report.append("\nTOP 5 PERFORMING COMBINATIONS:")
        report.append("-"*80)
        
        for i, (key, stats) in enumerate(sorted_params[:5], 1):
            if stats['trades'] < 10:
                continue
            
            params = json.loads(key)
            win_rate = stats['wins'] / stats['trades'] * 100
            
            report.append(f"\n#{i}:")
            report.append(f"  Confidence: {params['min_confidence']:.2f}")
            report.append(f"  Risk/Trade: {params['risk_per_trade']:.1%}")
            report.append(f"  SL Mult: {params['stop_loss_multiplier']:.1f}x")
            report.append(f"  TP Mult: {params['take_profit_multiplier']:.1f}x")
            report.append(f"  Win Rate: {win_rate:.1f}%")
            report.append(f"  Profit Factor: {stats['profit_factor']:.2f}")
            report.append(f"  Trades: {stats['trades']}")
            report.append(f"  Max DD: {stats['max_drawdown']:.1%}")
        
        report.append("\n" + "="*80)
        
        return "\n".join(report)


if __name__ == "__main__":
    """Test adaptive optimizer"""
    print("="*80)
    print("TESTING ADAPTIVE OPTIMIZER")
    print("="*80)
    
    opt = AdaptiveOptimizer()
    
    # Simulate some trades
    print("\n[1/2] Simulating trades with different parameters...")
    
    for i in range(50):
        # Get recommended params
        params = opt.get_recommended_params()
        
        # Simulate trade result (random for demo)
        result = 'win' if np.random.random() > 0.4 else 'loss'
        profit = np.random.uniform(20, 40) if result == 'win' else -np.random.uniform(8, 15)
        balance = 500 + np.random.uniform(-50, 100)
        
        # Record
        opt.record_trade(params, result, profit, balance)
    
    print(f"  [OK] Simulated 50 trades")
    
    # Show report
    print("\n[2/2] Performance Report:")
    print(opt.get_performance_report())
    
    # Best params
    print("\nCURRENT BEST PARAMETERS:")
    print(opt.get_best_parameters())
    
    print("\n" + "="*80)
    print("The bot has learned from trades and identified optimal parameters!")
    print("="*80)

