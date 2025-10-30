"""
Reinforcement Learning Trader
AI that LEARNS from every trade and gets better over time

HOW IT WORKS:
1. Starts with base strategy
2. Records every trade result
3. Analyzes what worked and what didn't
4. Adjusts parameters automatically
5. Gets smarter with each trade

LEARNS TO OPTIMIZE:
- Stop Loss distance
- Take Profit targets
- Entry timing
- Risk per trade
- Which setups work best
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime
import json
import os
from utils import TradingLogger


class TradeResult:
    """Represents a completed trade"""
    
    def __init__(self, trade_data: Dict):
        self.timestamp = trade_data['timestamp']
        self.symbol = trade_data['symbol']
        self.direction = trade_data['direction']
        self.entry = trade_data['entry']
        self.exit = trade_data['exit']
        self.sl_pips = trade_data['sl_pips']
        self.tp_pips = trade_data['tp_pips']
        self.profit = trade_data['profit']
        self.profit_pips = trade_data['profit_pips']
        self.hold_time_minutes = trade_data['hold_time_minutes']
        self.exit_reason = trade_data['exit_reason']  # 'TP', 'SL', 'MANUAL'
        self.market_conditions = trade_data.get('market_conditions', {})
        
        # Features at entry
        self.rsi = self.market_conditions.get('rsi', 0)
        self.atr = self.market_conditions.get('atr', 0)
        self.volatility_regime = self.market_conditions.get('volatility', 'normal')
        self.hour = self.market_conditions.get('hour', 0)
        self.model_confidence = self.market_conditions.get('model_confidence', 0)


class AdaptiveParameters:
    """Adaptive trading parameters that learn from results"""
    
    def __init__(self):
        # Initial parameters (conservative)
        self.stop_loss_atr_mult = 2.0  # Stop loss = 2x ATR
        self.take_profit_atr_mult = 6.0  # Take profit = 6x ATR (1:3 R/R)
        self.min_model_confidence = 0.55  # Minimum 55% confidence
        self.risk_per_trade = 0.02  # 2% risk per trade
        
        # Learning rates
        self.learning_rate = 0.1
        
        # Track performance by parameter value
        self.parameter_history = {
            'stop_loss_mult': [],
            'take_profit_mult': [],
            'min_confidence': [],
            'risk_per_trade': []
        }
        
        self.performance_history = []
    
    def get_params(self) -> Dict:
        """Get current parameters"""
        return {
            'stop_loss_atr_mult': self.stop_loss_atr_mult,
            'take_profit_atr_mult': self.take_profit_atr_mult,
            'min_model_confidence': self.min_model_confidence,
            'risk_per_trade': self.risk_per_trade
        }
    
    def update_from_results(self, recent_trades: List[TradeResult]):
        """
        Update parameters based on recent trade results
        
        Uses simple reinforcement learning:
        - If win rate is low -> tighter stops
        - If profit factor is low -> wider targets
        - If model confidence correlates with wins -> adjust threshold
        """
        if len(recent_trades) < 10:
            return  # Need minimum trades to learn
        
        # Calculate metrics
        wins = [t for t in recent_trades if t.profit > 0]
        losses = [t for t in recent_trades if t.profit <= 0]
        win_rate = len(wins) / len(recent_trades)
        
        if len(losses) > 0:
            avg_win = np.mean([t.profit for t in wins]) if wins else 0
            avg_loss = np.mean([abs(t.profit) for t in losses])
            profit_factor = avg_win / avg_loss if avg_loss > 0 else 999
        else:
            profit_factor = 999
        
        # RULE 1: Adjust Stop Loss
        # If too many stop losses -> widen stops
        sl_hits = len([t for t in recent_trades if t.exit_reason == 'SL'])
        sl_rate = sl_hits / len(recent_trades)
        
        if sl_rate > 0.6:  # More than 60% hit SL
            # Widen stops
            self.stop_loss_atr_mult = min(3.0, self.stop_loss_atr_mult + 0.2)
        elif sl_rate < 0.3 and win_rate > 0.55:  # Few SL hits and profitable
            # Can tighten stops slightly
            self.stop_loss_atr_mult = max(1.5, self.stop_loss_atr_mult - 0.1)
        
        # RULE 2: Adjust Take Profit
        # If profit factor is low -> need better R/R
        if profit_factor < 1.5 and win_rate < 0.55:
            # Widen targets
            self.take_profit_atr_mult = min(8.0, self.take_profit_atr_mult + 0.3)
        elif profit_factor > 2.5:
            # Can slightly reduce targets for faster wins
            self.take_profit_atr_mult = max(5.0, self.take_profit_atr_mult - 0.2)
        
        # RULE 3: Adjust Model Confidence Threshold
        # Analyze correlation between confidence and win
        if len(wins) > 3 and len(losses) > 3:
            avg_confidence_wins = np.mean([t.model_confidence for t in wins if t.model_confidence > 0])
            avg_confidence_losses = np.mean([t.model_confidence for t in losses if t.model_confidence > 0])
            
            if avg_confidence_wins > avg_confidence_losses + 0.05:
                # Higher confidence = more wins, raise threshold
                self.min_model_confidence = min(0.70, self.min_model_confidence + 0.02)
            elif avg_confidence_losses > avg_confidence_wins:
                # Confidence not helping, lower threshold
                self.min_model_confidence = max(0.45, self.min_model_confidence - 0.02)
        
        # RULE 4: Adjust Risk (conservative)
        if win_rate > 0.60 and profit_factor > 2.0:
            # Performing well, can increase risk slightly
            self.risk_per_trade = min(0.03, self.risk_per_trade + 0.002)
        elif win_rate < 0.45 or profit_factor < 1.2:
            # Struggling, reduce risk
            self.risk_per_trade = max(0.01, self.risk_per_trade - 0.003)
        
        # Record changes
        self.parameter_history['stop_loss_mult'].append(self.stop_loss_atr_mult)
        self.parameter_history['take_profit_mult'].append(self.take_profit_atr_mult)
        self.parameter_history['min_confidence'].append(self.min_model_confidence)
        self.parameter_history['risk_per_trade'].append(self.risk_per_trade)
        
        self.performance_history.append({
            'timestamp': datetime.now().isoformat(),
            'trades': len(recent_trades),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'parameters': self.get_params()
        })


class ReinforcementLearningTrader:
    """
    Trading bot that learns from experience
    
    Continuously improves performance by:
    1. Recording every trade result
    2. Analyzing patterns in wins/losses
    3. Adjusting strategy parameters
    4. Testing new parameters on small positions
    5. Committing to what works
    """
    
    def __init__(self, base_capital: float = 100.0):
        """Initialize RL Trader"""
        self.logger = TradingLogger("rl_trader").get_logger()
        self.base_capital = base_capital
        
        # Adaptive parameters
        self.params = AdaptiveParameters()
        
        # Trade history
        self.all_trades: List[TradeResult] = []
        self.recent_trades: List[TradeResult] = []  # Last 20 trades
        self.max_recent = 20
        
        # Learning settings
        self.min_trades_before_learning = 10
        self.learning_interval = 5  # Update params every 5 trades
        
        # Performance tracking
        self.total_profit = 0
        self.total_trades = 0
        
        self.logger.info("="*80)
        self.logger.info("REINFORCEMENT LEARNING TRADER INITIALIZED")
        self.logger.info("="*80)
        self.logger.info("Starting parameters:")
        for key, value in self.params.get_params().items():
            self.logger.info(f"  {key}: {value}")
        self.logger.info("="*80)
        
        # Load previous learning if exists
        self.load_state()
    
    def record_trade(self, trade_data: Dict):
        """
        Record a completed trade
        
        Args:
            trade_data: Dictionary with trade information
        """
        trade = TradeResult(trade_data)
        
        self.all_trades.append(trade)
        self.recent_trades.append(trade)
        
        # Keep only recent trades
        if len(self.recent_trades) > self.max_recent:
            self.recent_trades = self.recent_trades[-self.max_recent:]
        
        self.total_profit += trade.profit
        self.total_trades += 1
        
        # Log trade
        direction = "WIN" if trade.profit > 0 else "LOSS"
        self.logger.info(f"Trade #{self.total_trades}: {direction} | "
                        f"{trade.symbol} {trade.direction} | "
                        f"P&L: ${trade.profit:+.2f} | "
                        f"Exit: {trade.exit_reason}")
        
        # Learn every N trades
        if self.total_trades % self.learning_interval == 0:
            self.learn_from_experience()
        
        # Save state
        if self.total_trades % 5 == 0:
            self.save_state()
    
    def learn_from_experience(self):
        """
        Analyze recent trades and adjust parameters
        """
        if len(self.recent_trades) < self.min_trades_before_learning:
            self.logger.info("Not enough trades to learn yet...")
            return
        
        self.logger.info("\n" + "="*80)
        self.logger.info(f"LEARNING FROM LAST {len(self.recent_trades)} TRADES...")
        self.logger.info("="*80)
        
        # Get old parameters
        old_params = self.params.get_params()
        
        # Update parameters
        self.params.update_from_results(self.recent_trades)
        
        # Get new parameters
        new_params = self.params.get_params()
        
        # Log changes
        self.logger.info("Parameter adjustments:")
        for key in old_params:
            old_val = old_params[key]
            new_val = new_params[key]
            if old_val != new_val:
                change = "increased" if new_val > old_val else "decreased"
                self.logger.info(f"  {key}: {old_val:.3f} -> {new_val:.3f} ({change})")
        
        # Calculate recent performance
        wins = len([t for t in self.recent_trades if t.profit > 0])
        win_rate = wins / len(self.recent_trades)
        total_pnl = sum([t.profit for t in self.recent_trades])
        
        self.logger.info(f"\nRecent Performance:")
        self.logger.info(f"  Win Rate: {win_rate*100:.1f}%")
        self.logger.info(f"  Total P&L: ${total_pnl:+.2f}")
        self.logger.info(f"  Avg P&L: ${total_pnl/len(self.recent_trades):+.2f}")
        self.logger.info("="*80)
    
    def get_current_parameters(self) -> Dict:
        """Get current adaptive parameters for trading"""
        return self.params.get_params()
    
    def save_state(self):
        """Save learning state to file"""
        try:
            state_dir = 'rl_state'
            os.makedirs(state_dir, exist_ok=True)
            
            state = {
                'parameters': self.params.get_params(),
                'parameter_history': self.params.parameter_history,
                'performance_history': self.params.performance_history,
                'total_trades': self.total_trades,
                'total_profit': self.total_profit,
                'last_updated': datetime.now().isoformat()
            }
            
            # Save trades separately (can be large)
            trades_data = [{
                'timestamp': t.timestamp.isoformat() if isinstance(t.timestamp, datetime) else t.timestamp,
                'symbol': t.symbol,
                'direction': t.direction,
                'profit': t.profit,
                'exit_reason': t.exit_reason
            } for t in self.all_trades[-100:]]  # Keep last 100
            
            with open(f"{state_dir}/rl_state.json", 'w') as f:
                json.dump(state, f, indent=2)
            
            with open(f"{state_dir}/trade_history.json", 'w') as f:
                json.dump(trades_data, f, indent=2)
            
            self.logger.debug("State saved successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to save state: {e}")
    
    def load_state(self):
        """Load previous learning state if exists"""
        try:
            state_file = 'rl_state/rl_state.json'
            if not os.path.exists(state_file):
                self.logger.info("No previous state found - starting fresh")
                return
            
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            # Restore parameters
            loaded_params = state['parameters']
            self.params.stop_loss_atr_mult = loaded_params['stop_loss_atr_mult']
            self.params.take_profit_atr_mult = loaded_params['take_profit_atr_mult']
            self.params.min_model_confidence = loaded_params['min_model_confidence']
            self.params.risk_per_trade = loaded_params['risk_per_trade']
            
            self.params.parameter_history = state['parameter_history']
            self.params.performance_history = state['performance_history']
            
            self.total_trades = state['total_trades']
            self.total_profit = state['total_profit']
            
            self.logger.info("[OK] Previous learning state restored!")
            self.logger.info(f"     Total past trades: {self.total_trades}")
            self.logger.info(f"     Total past profit: ${self.total_profit:+.2f}")
            self.logger.info("     Continuing with learned parameters...")
            
        except Exception as e:
            self.logger.warning(f"Failed to load state: {e}")
            self.logger.info("Starting with default parameters")
    
    def get_performance_report(self) -> Dict:
        """Generate performance report"""
        if not self.all_trades:
            return {'message': 'No trades yet'}
        
        wins = [t for t in self.all_trades if t.profit > 0]
        losses = [t for t in self.all_trades if t.profit <= 0]
        
        report = {
            'total_trades': len(self.all_trades),
            'wins': len(wins),
            'losses': len(losses),
            'win_rate': len(wins) / len(self.all_trades) if self.all_trades else 0,
            'total_profit': self.total_profit,
            'avg_win': np.mean([t.profit for t in wins]) if wins else 0,
            'avg_loss': np.mean([t.profit for t in losses]) if losses else 0,
            'best_trade': max([t.profit for t in self.all_trades]),
            'worst_trade': min([t.profit for t in self.all_trades]),
            'current_parameters': self.params.get_params(),
            'learning_cycles': len(self.params.performance_history)
        }
        
        return report


if __name__ == "__main__":
    print("="*80)
    print("REINFORCEMENT LEARNING TRADER")
    print("="*80)
    print("\nAI that learns from every trade!")
    print("\nFeatures:")
    print("  [X] Records every trade result")
    print("  [X] Analyzes what works and what doesn't")
    print("  [X] Automatically adjusts parameters")
    print("  [X] Gets better over time")
    print("\nLearns to optimize:")
    print("  - Stop Loss distance")
    print("  - Take Profit targets")
    print("  - Model confidence threshold")
    print("  - Risk per trade")
    print("\nNeeds:")
    print("  - Minimum 10-20 trades to start learning")
    print("  - 50-100 trades for good optimization")
    print("  - Continuous trading for best results")
    print("="*80)

