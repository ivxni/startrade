"""
Adaptive Parameter Manager
Learns optimal parameters from performance
"""

from typing import Dict, Optional
from datetime import datetime, timedelta
import json
import os
from utils import TradingLogger
from trade_database import TradeDatabase


class AdaptiveParameterManager:
    """
    Manages adaptive trading parameters
    Learns from performance and adjusts parameters
    """
    
    def __init__(self, db: TradeDatabase):
        """
        Initialize adaptive parameter manager
        
        Args:
            db: Trade database instance
        """
        self.logger = TradingLogger("adaptive").get_logger()
        self.db = db
        
        # Default parameters per symbol
        self.parameters = {
            'EURUSD': {
                'min_confidence': 0.50,
                'max_risk_pct': 4.0,
                'position_size_multiplier': 1.0,
                'min_adx': 20,
                'enabled': True
            },
            'GBPUSD': {
                'min_confidence': 0.50,
                'max_risk_pct': 4.0,
                'position_size_multiplier': 1.0,
                'min_adx': 20,
                'enabled': True
            },
            'USDJPY': {
                'min_confidence': 0.50,
                'max_risk_pct': 4.0,
                'position_size_multiplier': 1.0,
                'min_adx': 20,
                'enabled': True
            }
        }
        
        # Learning thresholds
        self.min_trades_for_learning = 10  # Minimum trades before adapting
        self.target_win_rate = 55.0  # Target win rate (%)
        self.min_profit_factor = 1.5  # Minimum acceptable profit factor
        
        self.logger.info("Adaptive Parameter Manager initialized")
    
    def get_parameters(self, symbol: str) -> Dict:
        """
        Get current parameters for symbol
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Parameter dictionary
        """
        if symbol not in self.parameters:
            self.logger.warning(f"No parameters for {symbol}, using defaults")
            return self.parameters['USDJPY'].copy()
        
        return self.parameters[symbol].copy()
    
    def update_parameters(self, symbol: str):
        """
        Update parameters based on recent performance
        
        Args:
            symbol: Trading symbol
        """
        self.logger.info(f"[{symbol}] Updating adaptive parameters...")
        
        # Get recent trades
        df_trades = self.db.get_recent_trades(symbol, limit=50)
        
        if df_trades.empty:
            self.logger.warning(f"[{symbol}] No trades yet")
            return
        
        # Only closed trades
        df_closed = df_trades[df_trades['status'] == 'CLOSED']
        
        if len(df_closed) < self.min_trades_for_learning:
            self.logger.info(f"[{symbol}] Only {len(df_closed)} trades, need {self.min_trades_for_learning} for learning")
            return
        
        # Calculate performance metrics
        total_trades = len(df_closed)
        winning_trades = len(df_closed[df_closed['profit_loss'] > 0])
        losing_trades = len(df_closed[df_closed['profit_loss'] < 0])
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_profit = df_closed[df_closed['profit_loss'] > 0]['profit_loss'].sum()
        total_loss = abs(df_closed[df_closed['profit_loss'] < 0]['profit_loss'].sum())
        profit_factor = (total_profit / total_loss) if total_loss > 0 else 0
        
        avg_profit = total_profit / winning_trades if winning_trades > 0 else 0
        avg_loss = total_loss / losing_trades if losing_trades > 0 else 0
        
        self.logger.info(f"[{symbol}] Performance:")
        self.logger.info(f"  Trades: {total_trades}, Win Rate: {win_rate:.1f}%")
        self.logger.info(f"  Profit Factor: {profit_factor:.2f}")
        self.logger.info(f"  Avg Win: ${avg_profit:.2f}, Avg Loss: ${avg_loss:.2f}")
        
        # Get current parameters
        current_params = self.parameters[symbol]
        old_params = current_params.copy()
        
        # ADAPTIVE LOGIC
        
        # 1. Adjust confidence threshold based on win rate
        if win_rate < self.target_win_rate - 5:
            # Win rate too low → increase confidence threshold (be more selective)
            current_params['min_confidence'] = min(0.70, current_params['min_confidence'] + 0.05)
            self.logger.info(f"  ⬆️ Min Confidence: {old_params['min_confidence']:.2f} → {current_params['min_confidence']:.2f} (Win Rate too low)")
        
        elif win_rate > self.target_win_rate + 10:
            # Win rate very high → can decrease confidence (trade more)
            current_params['min_confidence'] = max(0.45, current_params['min_confidence'] - 0.02)
            self.logger.info(f"  ⬇️ Min Confidence: {old_params['min_confidence']:.2f} → {current_params['min_confidence']:.2f} (Win Rate excellent)")
        
        # 2. Adjust position size based on profit factor
        if profit_factor >= 2.0 and win_rate >= self.target_win_rate:
            # Excellent performance → increase position size
            current_params['position_size_multiplier'] = min(2.0, current_params['position_size_multiplier'] * 1.2)
            self.logger.info(f"  ⬆️ Position Size: {old_params['position_size_multiplier']:.2f}x → {current_params['position_size_multiplier']:.2f}x (Excellent PF)")
        
        elif profit_factor < self.min_profit_factor:
            # Poor profit factor → decrease position size or disable
            if profit_factor < 1.0:
                # Losing money → disable temporarily
                current_params['enabled'] = False
                self.logger.warning(f"  🛑 DISABLED {symbol} (Profit Factor < 1.0)")
            else:
                current_params['position_size_multiplier'] = max(0.5, current_params['position_size_multiplier'] * 0.8)
                self.logger.info(f"  ⬇️ Position Size: {old_params['position_size_multiplier']:.2f}x → {current_params['position_size_multiplier']:.2f}x (Low PF)")
        
        # 3. Adjust ADX threshold based on recent trend strength
        if 'adx' in df_closed.columns:
            avg_adx = df_closed['adx'].mean()
            
            if avg_adx < 15 and win_rate < self.target_win_rate:
                # Trading in low ADX (range) and losing → increase ADX threshold
                current_params['min_adx'] = min(30, current_params['min_adx'] + 5)
                self.logger.info(f"  ⬆️ Min ADX: {old_params['min_adx']} → {current_params['min_adx']} (Avoid range markets)")
        
        # 4. Re-enable if was disabled and recent performance improved
        if not current_params['enabled']:
            # Check last 5 trades
            recent_5 = df_closed.head(5)
            if len(recent_5) >= 5:
                recent_win_rate = len(recent_5[recent_5['profit_loss'] > 0]) / len(recent_5) * 100
                
                if recent_win_rate >= 60:
                    current_params['enabled'] = True
                    current_params['position_size_multiplier'] = 0.5  # Start small
                    self.logger.info(f"  ✅ RE-ENABLED {symbol} (Recent Win Rate: {recent_win_rate:.1f}%)")
        
        # Save to database
        self._save_parameters(symbol, current_params, f"Win Rate: {win_rate:.1f}%, PF: {profit_factor:.2f}")
        
        # Update in memory
        self.parameters[symbol] = current_params
        
        self.logger.info(f"[{symbol}] ✅ Parameters updated")
    
    def _save_parameters(self, symbol: str, params: Dict, reason: str):
        """
        Save parameters to database
        
        Args:
            symbol: Trading symbol
            params: Parameter dictionary
            reason: Reason for change
        """
        import sqlite3
        
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().date().isoformat()
        
        for param_name, param_value in params.items():
            if isinstance(param_value, bool):
                param_value = 1.0 if param_value else 0.0
            elif not isinstance(param_value, (int, float)):
                continue  # Skip non-numeric values
            
            cursor.execute("""
                INSERT INTO adaptive_parameters (
                    symbol, parameter_name, parameter_value, date, reason
                ) VALUES (?, ?, ?, ?, ?)
            """, (symbol, param_name, float(param_value), today, reason))
        
        conn.commit()
        conn.close()
    
    def should_trade_symbol(self, symbol: str) -> bool:
        """
        Check if symbol is enabled for trading
        
        Args:
            symbol: Trading symbol
            
        Returns:
            True if enabled, False otherwise
        """
        if symbol not in self.parameters:
            return True  # Default: enabled
        
        return self.parameters[symbol].get('enabled', True)
    
    def update_all_symbols(self):
        """Update parameters for all symbols"""
        self.logger.info("="*80)
        self.logger.info("ADAPTIVE PARAMETER UPDATE - ALL SYMBOLS")
        self.logger.info("="*80)
        
        for symbol in self.parameters.keys():
            try:
                self.update_parameters(symbol)
            except Exception as e:
                self.logger.error(f"[{symbol}] Error updating parameters: {e}")
                continue
        
        self.logger.info("="*80)
        self.logger.info("ADAPTIVE UPDATE COMPLETE")
        self.logger.info("="*80)
    
    def save_to_file(self, filepath: str = "config/adaptive_params.json"):
        """
        Save current parameters to JSON file
        
        Args:
            filepath: Path to save file
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(self.parameters, f, indent=2)
        
        self.logger.info(f"✅ Parameters saved to {filepath}")
    
    def load_from_file(self, filepath: str = "config/adaptive_params.json"):
        """
        Load parameters from JSON file
        
        Args:
            filepath: Path to load file
        """
        if not os.path.exists(filepath):
            self.logger.warning(f"No saved parameters found at {filepath}")
            return
        
        with open(filepath, 'r') as f:
            self.parameters = json.load(f)
        
        self.logger.info(f"✅ Parameters loaded from {filepath}")


if __name__ == "__main__":
    """Test adaptive parameter manager"""
    print("="*80)
    print("TESTING ADAPTIVE PARAMETER MANAGER")
    print("="*80)
    
    db = TradeDatabase()
    apm = AdaptiveParameterManager(db)
    
    # Test getting parameters
    params = apm.get_parameters('USDJPY')
    print(f"\n✅ USDJPY Parameters:")
    print(json.dumps(params, indent=2))
    
    # Test updating (needs trades in DB first)
    apm.update_all_symbols()
    
    print("\n" + "="*80)
    print("ADAPTIVE PARAMETER MANAGER TEST COMPLETE!")
    print("="*80)

