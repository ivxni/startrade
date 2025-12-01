"""
Performance Tracker
===================
Tracks and calculates trading performance metrics in real-time
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json
import numpy as np


class PerformanceTracker:
    """
    Tracks performance metrics for the trading bot
    """
    
    def __init__(self):
        """Initialize performance tracker"""
        self.session_start = datetime.now()
        self.trades_history = []  # List of completed trades
        self.daily_stats = {}  # {date: stats}
        
        print("[PERFORMANCE TRACKER] Initialized")
    
    def print_json_log(self, level: str, message: str, data: dict = None):
        """Print JSON-formatted log"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
        }
        if data:
            log_entry["data"] = data
        print(json.dumps(log_entry), flush=True)
    
    def update_from_mt5(self, days: int = 7):
        """
        Update performance metrics from MT5 history
        
        Args:
            days: How many days of history to fetch
        """
        try:
            # Get deals from last N days
            from_date = datetime.now() - timedelta(days=days)
            deals = mt5.history_deals_get(from_date, datetime.now())
            
            if not deals:
                return
            
            # Clear old data
            self.trades_history = []
            
            # Process deals
            for deal in deals:
                # Only track exit deals (IN deals don't show profit)
                if deal.entry != mt5.DEAL_ENTRY_OUT:
                    continue
                
                # Skip non-trade deals (deposits, balance operations)
                if not deal.symbol:
                    continue
                
                trade = {
                    'ticket': deal.ticket,
                    'time': datetime.fromtimestamp(deal.time),
                    'symbol': deal.symbol,
                    'type': 'BUY' if deal.type == mt5.DEAL_TYPE_BUY else 'SELL',
                    'volume': deal.volume,
                    'price': deal.price,
                    'profit': deal.profit,
                    'commission': deal.commission,
                    'swap': deal.swap,
                    'comment': deal.comment or ''
                }
                
                self.trades_history.append(trade)
            
            print(f"[PERFORMANCE TRACKER] Loaded {len(self.trades_history)} trades from last {days} days")
            
        except Exception as e:
            print(f"[PERFORMANCE TRACKER] Error updating from MT5: {e}")
    
    def get_metrics(self, period: str = 'all') -> Dict:
        """
        Calculate performance metrics
        
        Args:
            period: 'all', 'today', 'week', 'month'
            
        Returns:
            Dict with metrics
        """
        try:
            # Filter trades by period
            if period == 'today':
                trades = [t for t in self.trades_history if t['time'].date() == datetime.now().date()]
            elif period == 'week':
                week_ago = datetime.now() - timedelta(days=7)
                trades = [t for t in self.trades_history if t['time'] >= week_ago]
            elif period == 'month':
                month_ago = datetime.now() - timedelta(days=30)
                trades = [t for t in self.trades_history if t['time'] >= month_ago]
            else:  # 'all'
                trades = self.trades_history
            
            if not trades:
                return self._empty_metrics()
            
            # Calculate basic stats
            total_trades = len(trades)
            profits = [t['profit'] for t in trades]
            winning_trades = [t for t in trades if t['profit'] > 0]
            losing_trades = [t for t in trades if t['profit'] < 0]
            
            num_wins = len(winning_trades)
            num_losses = len(losing_trades)
            
            total_profit = sum(profits)
            gross_profit = sum(t['profit'] for t in winning_trades)
            gross_loss = abs(sum(t['profit'] for t in losing_trades))
            
            # Win Rate
            win_rate = (num_wins / total_trades * 100) if total_trades > 0 else 0
            
            # Profit Factor
            profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0
            
            # Average Win/Loss
            avg_win = (gross_profit / num_wins) if num_wins > 0 else 0
            avg_loss = (gross_loss / num_losses) if num_losses > 0 else 0
            
            # Best/Worst Trades
            best_trade = max(profits) if profits else 0
            worst_trade = min(profits) if profits else 0
            
            # Max Drawdown (approximate)
            cumulative_profits = np.cumsum(profits)
            running_max = np.maximum.accumulate(cumulative_profits)
            drawdowns = running_max - cumulative_profits
            max_drawdown = np.max(drawdowns) if len(drawdowns) > 0 else 0
            max_drawdown_pct = (max_drawdown / running_max[np.argmax(drawdowns)] * 100) if len(running_max) > 0 and running_max[np.argmax(drawdowns)] > 0 else 0
            
            # Sharpe Ratio (simplified - assumes risk-free rate = 0)
            if len(profits) > 1:
                returns = np.array(profits)
                sharpe_ratio = (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0
            else:
                sharpe_ratio = 0
            
            # Performance by Symbol
            symbols = {}
            for trade in trades:
                symbol = trade['symbol']
                if symbol not in symbols:
                    symbols[symbol] = {
                        'trades': 0,
                        'wins': 0,
                        'losses': 0,
                        'profit': 0
                    }
                
                symbols[symbol]['trades'] += 1
                symbols[symbol]['profit'] += trade['profit']
                
                if trade['profit'] > 0:
                    symbols[symbol]['wins'] += 1
                else:
                    symbols[symbol]['losses'] += 1
            
            # Calculate win rate per symbol
            for symbol in symbols:
                total = symbols[symbol]['trades']
                wins = symbols[symbol]['wins']
                symbols[symbol]['win_rate'] = (wins / total * 100) if total > 0 else 0
            
            # Expectancy (average profit per trade)
            expectancy = total_profit / total_trades if total_trades > 0 else 0
            
            # Recovery Factor (Net Profit / Max Drawdown)
            recovery_factor = (total_profit / max_drawdown) if max_drawdown > 0 else 0
            
            return {
                'total_trades': total_trades,
                'winning_trades': num_wins,
                'losing_trades': num_losses,
                'win_rate': round(win_rate, 2),
                'total_profit': round(total_profit, 2),
                'gross_profit': round(gross_profit, 2),
                'gross_loss': round(gross_loss, 2),
                'profit_factor': round(profit_factor, 2),
                'avg_win': round(avg_win, 2),
                'avg_loss': round(avg_loss, 2),
                'best_trade': round(best_trade, 2),
                'worst_trade': round(worst_trade, 2),
                'max_drawdown': round(max_drawdown, 2),
                'max_drawdown_pct': round(max_drawdown_pct, 2),
                'sharpe_ratio': round(sharpe_ratio, 2),
                'expectancy': round(expectancy, 2),
                'recovery_factor': round(recovery_factor, 2),
                'by_symbol': symbols,
                'period': period
            }
            
        except Exception as e:
            print(f"[PERFORMANCE TRACKER] Error calculating metrics: {e}")
            return self._empty_metrics()
    
    def _empty_metrics(self) -> Dict:
        """Return empty metrics dict"""
        return {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0,
            'total_profit': 0,
            'gross_profit': 0,
            'gross_loss': 0,
            'profit_factor': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'best_trade': 0,
            'worst_trade': 0,
            'max_drawdown': 0,
            'max_drawdown_pct': 0,
            'sharpe_ratio': 0,
            'expectancy': 0,
            'recovery_factor': 0,
            'by_symbol': {},
            'period': 'all'
        }
    
    def print_performance_report(self, period: str = 'all'):
        """Print a formatted performance report"""
        metrics = self.get_metrics(period)
        
        print("\n" + "="*80)
        print(f"PERFORMANCE REPORT - {period.upper()}")
        print("="*80)
        
        print(f"\n[STATS] TRADING STATISTICS:")
        print(f"   Total Trades: {metrics['total_trades']}")
        print(f"   Winning: {metrics['winning_trades']} | Losing: {metrics['losing_trades']}")
        print(f"   Win Rate: {metrics['win_rate']:.2f}%")
        
        print(f"\n[PROFIT] PROFIT & LOSS:")
        print(f"   Total Profit: ${metrics['total_profit']:.2f}")
        print(f"   Gross Profit: ${metrics['gross_profit']:.2f}")
        print(f"   Gross Loss: ${metrics['gross_loss']:.2f}")
        print(f"   Profit Factor: {metrics['profit_factor']:.2f}")
        
        print(f"\n[TRAILING] TRADE QUALITY:")
        print(f"   Avg Win: ${metrics['avg_win']:.2f}")
        print(f"   Avg Loss: ${metrics['avg_loss']:.2f}")
        print(f"   Best Trade: ${metrics['best_trade']:.2f}")
        print(f"   Worst Trade: ${metrics['worst_trade']:.2f}")
        
        print(f"\n[WARNING] RISK METRICS:")
        print(f"   Max Drawdown: ${metrics['max_drawdown']:.2f} ({metrics['max_drawdown_pct']:.2f}%)")
        print(f"   Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
        print(f"   Expectancy: ${metrics['expectancy']:.2f}")
        print(f"   Recovery Factor: {metrics['recovery_factor']:.2f}")
        
        if metrics['by_symbol']:
            print(f"\n PERFORMANCE BY SYMBOL:")
            for symbol, stats in sorted(metrics['by_symbol'].items(), key=lambda x: x[1]['profit'], reverse=True):
                print(f"   {symbol:10s} | Trades: {stats['trades']:3d} | Win Rate: {stats['win_rate']:5.1f}% | Profit: ${stats['profit']:8.2f}")
        
        print("\n" + "="*80 + "\n")
    
    def get_json_report(self, period: str = 'all') -> str:
        """Get performance report as JSON string"""
        metrics = self.get_metrics(period)
        return json.dumps(metrics, indent=2)


# Test function
def test_performance_tracker():
    """Test the performance tracker"""
    print("\n" + "="*80)
    print("TESTING PERFORMANCE TRACKER")
    print("="*80 + "\n")
    
    # Initialize MT5
    if not mt5.initialize():
        print("Failed to initialize MT5")
        return
    
    tracker = PerformanceTracker()
    
    # Update from MT5
    tracker.update_from_mt5(days=7)
    
    # Print reports for different periods
    for period in ['today', 'week', 'all']:
        tracker.print_performance_report(period)
    
    mt5.shutdown()


if __name__ == "__main__":
    test_performance_tracker()

