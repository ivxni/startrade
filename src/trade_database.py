"""
Trade Database for AI Learning
Tracks all trades, results, and market conditions
"""

import sqlite3
import pandas as pd
from datetime import datetime
from typing import Optional, Dict, List
import os
from utils import TradingLogger


class TradeDatabase:
    """
    Database for storing trades and learning from them
    """
    
    def __init__(self, db_path: str = "data/trades.db"):
        """Initialize trade database"""
        self.logger = TradingLogger("trade_db").get_logger()
        self.db_path = db_path
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Initialize database
        self._init_database()
        
        self.logger.info(f"Trade Database initialized: {db_path}")
    
    def _init_database(self):
        """Create tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Trades Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                trade_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                symbol TEXT NOT NULL,
                direction TEXT NOT NULL,
                entry_price REAL NOT NULL,
                exit_price REAL,
                lot_size REAL NOT NULL,
                stop_loss REAL NOT NULL,
                take_profit REAL NOT NULL,
                model_confidence REAL,
                technical_signal INTEGER,
                rsi REAL,
                atr REAL,
                adx REAL,
                market_regime TEXT,
                session TEXT,
                profit_loss REAL,
                profit_pips REAL,
                duration_seconds INTEGER,
                status TEXT DEFAULT 'OPEN',
                close_timestamp TEXT,
                close_reason TEXT,
                model_version TEXT,
                feature_count INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Performance Stats Table (per symbol)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_stats (
                stat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                date TEXT NOT NULL,
                total_trades INTEGER DEFAULT 0,
                winning_trades INTEGER DEFAULT 0,
                losing_trades INTEGER DEFAULT 0,
                win_rate REAL DEFAULT 0.0,
                total_profit REAL DEFAULT 0.0,
                total_loss REAL DEFAULT 0.0,
                profit_factor REAL DEFAULT 0.0,
                avg_win REAL DEFAULT 0.0,
                avg_loss REAL DEFAULT 0.0,
                max_win REAL DEFAULT 0.0,
                max_loss REAL DEFAULT 0.0,
                sharpe_ratio REAL DEFAULT 0.0,
                max_drawdown REAL DEFAULT 0.0,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)
            )
        """)
        
        # Model Performance Table (track model accuracy over time)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS model_performance (
                model_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                model_version TEXT NOT NULL,
                train_date TEXT NOT NULL,
                train_accuracy REAL,
                test_accuracy REAL,
                feature_count INTEGER,
                training_samples INTEGER,
                test_samples INTEGER,
                profit_factor REAL,
                win_rate REAL,
                sharpe_ratio REAL,
                is_active INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Adaptive Parameters Table (stores learned parameters)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS adaptive_parameters (
                param_id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                parameter_name TEXT NOT NULL,
                parameter_value REAL NOT NULL,
                date TEXT NOT NULL,
                reason TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
        
        self.logger.info("Database tables initialized")
    
    def add_trade(self, trade_data: Dict) -> int:
        """
        Add new trade to database
        
        Args:
            trade_data: Dictionary with trade information
            
        Returns:
            trade_id
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        required_fields = [
            'timestamp', 'symbol', 'direction', 'entry_price',
            'lot_size', 'stop_loss', 'take_profit'
        ]
        
        for field in required_fields:
            if field not in trade_data:
                raise ValueError(f"Missing required field: {field}")
        
        cursor.execute("""
            INSERT INTO trades (
                timestamp, symbol, direction, entry_price, lot_size,
                stop_loss, take_profit, model_confidence, technical_signal,
                rsi, atr, adx, market_regime, session, model_version, feature_count
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            trade_data['timestamp'],
            trade_data['symbol'],
            trade_data['direction'],
            trade_data['entry_price'],
            trade_data['lot_size'],
            trade_data['stop_loss'],
            trade_data['take_profit'],
            trade_data.get('model_confidence'),
            trade_data.get('technical_signal'),
            trade_data.get('rsi'),
            trade_data.get('atr'),
            trade_data.get('adx'),
            trade_data.get('market_regime'),
            trade_data.get('session'),
            trade_data.get('model_version'),
            trade_data.get('feature_count')
        ))
        
        trade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.logger.info(f"Trade #{trade_id} added: {trade_data['symbol']} {trade_data['direction']}")
        
        return trade_id
    
    def close_trade(self, trade_id: int, exit_price: float, close_reason: str = "TP/SL"):
        """
        Close an open trade and calculate profit
        
        Args:
            trade_id: ID of trade to close
            exit_price: Exit price
            close_reason: Reason for closing (TP, SL, MANUAL, etc.)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get trade info
        cursor.execute("SELECT * FROM trades WHERE trade_id = ?", (trade_id,))
        trade = cursor.fetchone()
        
        if not trade:
            self.logger.error(f"Trade #{trade_id} not found")
            conn.close()
            return
        
        # Parse trade data
        columns = [desc[0] for desc in cursor.description]
        trade_dict = dict(zip(columns, trade))
        
        entry_price = trade_dict['entry_price']
        direction = trade_dict['direction']
        lot_size = trade_dict['lot_size']
        symbol = trade_dict['symbol']
        entry_time = datetime.fromisoformat(trade_dict['timestamp'])
        
        # Calculate profit
        if direction == 'BUY':
            profit_pips = (exit_price - entry_price) * 10000  # For Forex
            profit_loss = profit_pips * lot_size * 10  # Simplified
        else:  # SELL
            profit_pips = (entry_price - exit_price) * 10000
            profit_loss = profit_pips * lot_size * 10
        
        # Calculate duration
        close_time = datetime.now()
        duration_seconds = int((close_time - entry_time).total_seconds())
        
        # Update trade
        cursor.execute("""
            UPDATE trades
            SET exit_price = ?,
                profit_loss = ?,
                profit_pips = ?,
                duration_seconds = ?,
                status = 'CLOSED',
                close_timestamp = ?,
                close_reason = ?
            WHERE trade_id = ?
        """, (
            exit_price,
            profit_loss,
            profit_pips,
            duration_seconds,
            close_time.isoformat(),
            close_reason,
            trade_id
        ))
        
        conn.commit()
        conn.close()
        
        self.logger.info(f"Trade #{trade_id} closed: {symbol} P/L: {profit_loss:.2f} ({profit_pips:.1f} pips)")
        
        # Update performance stats
        self.update_performance_stats(symbol)
    
    def update_performance_stats(self, symbol: str):
        """
        Update performance statistics for a symbol
        
        Args:
            symbol: Trading symbol
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().date().isoformat()
        
        # Get all closed trades for symbol
        cursor.execute("""
            SELECT 
                COUNT(*) as total_trades,
                SUM(CASE WHEN profit_loss > 0 THEN 1 ELSE 0 END) as winning_trades,
                SUM(CASE WHEN profit_loss < 0 THEN 1 ELSE 0 END) as losing_trades,
                SUM(CASE WHEN profit_loss > 0 THEN profit_loss ELSE 0 END) as total_profit,
                SUM(CASE WHEN profit_loss < 0 THEN profit_loss ELSE 0 END) as total_loss,
                AVG(CASE WHEN profit_loss > 0 THEN profit_loss ELSE NULL END) as avg_win,
                AVG(CASE WHEN profit_loss < 0 THEN profit_loss ELSE NULL END) as avg_loss,
                MAX(CASE WHEN profit_loss > 0 THEN profit_loss ELSE NULL END) as max_win,
                MIN(CASE WHEN profit_loss < 0 THEN profit_loss ELSE NULL END) as max_loss
            FROM trades
            WHERE symbol = ? AND status = 'CLOSED'
        """, (symbol,))
        
        stats = cursor.fetchone()
        
        if stats[0] == 0:  # No trades yet
            conn.close()
            return
        
        total_trades, winning_trades, losing_trades, total_profit, total_loss, avg_win, avg_loss, max_win, max_loss = stats
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        profit_factor = abs(total_profit / total_loss) if total_loss != 0 else 0
        
        # Insert or update stats
        cursor.execute("""
            INSERT OR REPLACE INTO performance_stats (
                symbol, date, total_trades, winning_trades, losing_trades,
                win_rate, total_profit, total_loss, profit_factor,
                avg_win, avg_loss, max_win, max_loss, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            symbol, today, total_trades, winning_trades, losing_trades,
            win_rate, total_profit or 0, total_loss or 0, profit_factor,
            avg_win or 0, avg_loss or 0, max_win or 0, max_loss or 0,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
        
        self.logger.info(f"Performance stats updated for {symbol}: {win_rate:.1f}% Win Rate")
    
    def get_performance_stats(self, symbol: str, days: int = 7) -> pd.DataFrame:
        """
        Get performance statistics for symbol
        
        Args:
            symbol: Trading symbol
            days: Number of days to look back
            
        Returns:
            DataFrame with performance stats
        """
        conn = sqlite3.connect(self.db_path)
        
        query = """
            SELECT *
            FROM performance_stats
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT ?
        """
        
        df = pd.read_sql_query(query, conn, params=(symbol, days))
        conn.close()
        
        return df
    
    def get_recent_trades(self, symbol: Optional[str] = None, limit: int = 100) -> pd.DataFrame:
        """
        Get recent trades
        
        Args:
            symbol: Filter by symbol (optional)
            limit: Max number of trades
            
        Returns:
            DataFrame with trades
        """
        conn = sqlite3.connect(self.db_path)
        
        if symbol:
            query = """
                SELECT *
                FROM trades
                WHERE symbol = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=(symbol, limit))
        else:
            query = """
                SELECT *
                FROM trades
                ORDER BY timestamp DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=(limit,))
        
        conn.close()
        
        return df
    
    def get_learning_data(self, symbol: str, min_trades: int = 50) -> Optional[pd.DataFrame]:
        """
        Get data for learning (features + results)
        
        Args:
            symbol: Trading symbol
            min_trades: Minimum number of closed trades required
            
        Returns:
            DataFrame with features and results, or None if not enough data
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if we have enough closed trades
        cursor.execute("""
            SELECT COUNT(*)
            FROM trades
            WHERE symbol = ? AND status = 'CLOSED'
        """, (symbol,))
        
        count = cursor.fetchone()[0]
        
        if count < min_trades:
            self.logger.warning(f"Not enough closed trades for {symbol}: {count}/{min_trades}")
            conn.close()
            return None
        
        # Get closed trades with features
        query = """
            SELECT 
                timestamp, direction, entry_price, exit_price,
                model_confidence, technical_signal, rsi, atr, adx,
                market_regime, session, profit_loss, profit_pips,
                duration_seconds
            FROM trades
            WHERE symbol = ? AND status = 'CLOSED'
            ORDER BY timestamp DESC
        """
        
        df = pd.read_sql_query(query, conn, params=(symbol,))
        conn.close()
        
        self.logger.info(f"Retrieved {len(df)} trades for learning: {symbol}")
        
        return df


if __name__ == "__main__":
    """Test trade database"""
    print("="*80)
    print("TESTING TRADE DATABASE")
    print("="*80)
    
    db = TradeDatabase()
    
    # Test adding trade
    trade_data = {
        'timestamp': datetime.now().isoformat(),
        'symbol': 'USDJPY',
        'direction': 'BUY',
        'entry_price': 154.20,
        'lot_size': 0.1,
        'stop_loss': 154.00,
        'take_profit': 154.50,
        'model_confidence': 0.65,
        'technical_signal': 1,
        'rsi': 55.0,
        'atr': 0.15,
        'model_version': 'v3_ultimate'
    }
    
    trade_id = db.add_trade(trade_data)
    print(f"\n✅ Trade added: #{trade_id}")
    
    # Test closing trade
    db.close_trade(trade_id, 154.35, "TP")
    print(f"✅ Trade closed")
    
    # Test getting stats
    stats = db.get_performance_stats('USDJPY')
    print(f"\n✅ Performance stats:")
    print(stats)
    
    print("\n" + "="*80)
    print("DATABASE TEST COMPLETE!")
    print("="*80)

