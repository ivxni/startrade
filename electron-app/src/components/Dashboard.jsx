import React, { useState, useEffect } from 'react';
import API from '../services/api';
import styles from './Dashboard.module.scss';

/**
 * Dashboard Component
 * Displays account info, performance stats, and recent trades
 */
const Dashboard = () => {
  const [accountInfo, setAccountInfo] = useState(null);
  const [trades, setTrades] = useState([]);
  const [performance, setPerformance] = useState({});
  const [loading, setLoading] = useState(true);

  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']; // 24/7 TRADING!
  const UPDATE_INTERVAL = 5000; // 5 seconds

  useEffect(() => {
    fetchData();
    
    // Update data every 5 seconds
    const interval = setInterval(fetchData, UPDATE_INTERVAL);
    
    // Cleanup on unmount
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  /**
   * Fetch all dashboard data from API
   */
  const fetchData = async () => {
    try {
      // Fetch account info
      const accountRes = await API.Account.getAccountInfo();
      setAccountInfo(accountRes.data);

      // Fetch recent trades
      const tradesRes = await API.Trades.getRecentTrades(10);
      setTrades(tradesRes.data);

      // Fetch performance for each symbol
      const perfData = {};

      for (const symbol of TRADING_SYMBOLS) {
        try {
          const perfRes = await API.Performance.getPerformanceStats(symbol);
          perfData[symbol] = perfRes.data;
        } catch (err) {
          // Use default values if fetch fails
          perfData[symbol] = { total_trades: 0, win_rate: 0, profit_factor: 0 };
        }
      }

      setPerformance(perfData);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className={styles.dashboard}>
        <div className={styles.loading}>Loading...</div>
      </div>
    );
  }

  const pnl = accountInfo ? accountInfo.equity - accountInfo.balance : 0;
  const pnlPercent = accountInfo ? (pnl / accountInfo.balance) * 100 : 0;

  return (
    <div className={styles.dashboard}>
      <div className={styles.dashboardHeader}>
        <h1>Dashboard</h1>
        <div className={styles.lastUpdate}>
          Last Update: {new Date().toLocaleTimeString()}
        </div>
      </div>

      {/* Account Stats */}
      <div className={styles.statsGrid}>
        <div className={styles.statCard}>
          <div className={styles.statLabel}>Balance</div>
          <div className={styles.statValue}>
            ${accountInfo?.balance.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>{accountInfo?.currency || 'EUR'}</div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>Equity</div>
          <div className={styles.statValue}>
            ${accountInfo?.equity.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>Leverage: 1:{accountInfo?.leverage || 50}</div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>P&L</div>
          <div className={`${styles.statValue} ${pnl >= 0 ? styles.profit : styles.loss}`}>
            ${pnl.toFixed(2)}
          </div>
          <div className={`${styles.statSub} ${pnl >= 0 ? styles.profit : styles.loss}`}>
            {pnlPercent >= 0 ? '+' : ''}{pnlPercent.toFixed(2)}%
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>Free Margin</div>
          <div className={styles.statValue}>
            ${accountInfo?.free_margin?.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>Available</div>
        </div>
      </div>

      {/* Performance by Symbol */}
      <div className={styles.performanceSection}>
        <h2>Performance by Symbol</h2>
        <div className={styles.performanceGrid}>
          {Object.entries(performance).map(([symbol, data]) => (
            <div key={symbol} className={styles.performanceCard}>
              <h3>{symbol}</h3>
              <div className={styles.perfStats}>
                <div className={styles.perfItem}>
                  <span className={styles.perfLabel}>Trades:</span>
                  <span className={styles.perfValue}>{data.total_trades || 0}</span>
                </div>
                <div className={styles.perfItem}>
                  <span className={styles.perfLabel}>Win Rate:</span>
                  <span className={styles.perfValue}>{(data.win_rate || 0).toFixed(1)}%</span>
                </div>
                <div className={styles.perfItem}>
                  <span className={styles.perfLabel}>Profit Factor:</span>
                  <span className={styles.perfValue}>{(data.profit_factor || 0).toFixed(2)}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recent Trades */}
      <div className={styles.tradesSection}>
        <h2>Recent Trades</h2>
        {trades.length === 0 ? (
          <div className={styles.noTrades}>No trades yet. Start the bot to begin trading!</div>
        ) : (
          <div className={styles.tradesTable}>
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Symbol</th>
                  <th>Direction</th>
                  <th>Entry</th>
                  <th>Exit</th>
                  <th>P&L</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {trades.map((trade, index) => (
                  <tr key={index}>
                    <td>{new Date(trade.timestamp).toLocaleTimeString()}</td>
                    <td>{trade.symbol}</td>
                    <td>
                      <span className={`${styles.badge} ${trade.direction === 'BUY' ? styles.buy : styles.sell}`}>
                        {trade.direction}
                      </span>
                    </td>
                    <td>{trade.entry_price?.toFixed(5) || '-'}</td>
                    <td>{trade.exit_price?.toFixed(5) || '-'}</td>
                    <td className={trade.profit_loss >= 0 ? styles.profit : styles.loss}>
                      {trade.profit_loss ? `$${trade.profit_loss.toFixed(2)}` : '-'}
                    </td>
                    <td>
                      <span className={`${styles.badge} ${trade.status === 'CLOSED' ? styles.closed : styles.open}`}>
                        {trade.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;

