import React from 'react';
import { useData } from '../context/DataContext';
import BalanceChart from './BalanceChart';
import styles from './Dashboard.module.scss';

/**
 * Dashboard Component
 * Displays account info, performance stats, and recent trades
 */
const Dashboard = () => {
  const { accountInfo, mt5Trades, performance, initialLoading } = useData();
  
  // 24/7 TRADING! All 7 symbols
  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD'];

  if (initialLoading) {
    return (
      <div className={styles.dashboard}>
        <div className={styles.loading}>Loading...</div>
      </div>
    );
  }

  const pnl = accountInfo ? accountInfo.equity - accountInfo.balance : 0;
  const pnlPercent = accountInfo ? (pnl / accountInfo.balance) * 100 : 0;
  
  // Get currency symbol based on account currency
  const getCurrencySymbol = (currency) => {
    const symbols = {
      'USD': '$',
      'EUR': '€',
      'GBP': '£',
      'JPY': '¥',
      'CHF': 'CHF',
      'AUD': 'A$',
      'CAD': 'C$',
      'NZD': 'NZ$'
    };
    return symbols[currency] || currency || '$';
  };
  
  const currencySymbol = getCurrencySymbol(accountInfo?.currency);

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
            {currencySymbol}{accountInfo?.balance.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>{accountInfo?.currency || 'EUR'}</div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>Equity</div>
          <div className={styles.statValue}>
            {currencySymbol}{accountInfo?.equity.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>Leverage: 1:{accountInfo?.leverage || 50}</div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>P&L</div>
          <div className={`${styles.statValue} ${pnl >= 0 ? styles.profit : styles.loss}`}>
            {currencySymbol}{pnl.toFixed(2)}
          </div>
          <div className={`${styles.statSub} ${pnl >= 0 ? styles.profit : styles.loss}`}>
            {pnlPercent >= 0 ? '+' : ''}{pnlPercent.toFixed(2)}%
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statLabel}>Free Margin</div>
          <div className={styles.statValue}>
            {currencySymbol}{accountInfo?.free_margin?.toFixed(2) || '0.00'}
          </div>
          <div className={styles.statSub}>Available</div>
        </div>
      </div>

      {/* Balance Chart */}
      <div className={styles.balanceChartSection}>
        <h2>Account Balance History</h2>
        <div className={styles.balanceChartCard}>
          <BalanceChart 
            trades={mt5Trades} 
            currentBalance={accountInfo?.balance || 0} 
          />
        </div>
      </div>

      {/* Performance by Symbol */}
      <div className={styles.performanceSection}>
        <h2>Performance by Symbol</h2>
        <div className={styles.performanceGrid}>
          {TRADING_SYMBOLS.map(symbol => {
            const data = performance[symbol] || { total_trades: 0, win_rate: 0, profit_factor: 0 };
            return (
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
            );
          })}
        </div>
      </div>

      {/* Recent Trades - MT5 Account History */}
      <div className={styles.tradesSection}>
        <h2>Recent Trades</h2>
        
        {mt5Trades.length === 0 ? (
          <div className={styles.noTrades}>No trade history found.</div>
        ) : (
          <div className={styles.tradesTable}>
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Symbol</th>
                  <th>Type</th>
                  <th>Direction</th>
                  <th>Volume</th>
                  <th>Price</th>
                  <th>P&L</th>
                  <th>Comment</th>
                </tr>
              </thead>
              <tbody>
                {mt5Trades.map((trade, index) => (
                  <tr key={index}>
                    <td>{new Date(trade.timestamp).toLocaleString()}</td>
                    <td>{trade.symbol}</td>
                    <td>
                      <span className={`${styles.badge} ${trade.entry_type === 'ENTRY' ? styles.entry : styles.exit}`}>
                        {trade.entry_type}
                      </span>
                    </td>
                    <td>
                      <span className={`${styles.badge} ${trade.direction === 'BUY' ? styles.buy : styles.sell}`}>
                        {trade.direction}
                      </span>
                    </td>
                    <td>{trade.volume.toFixed(2)}</td>
                    <td>{trade.price.toFixed(5)}</td>
                    <td className={trade.profit >= 0 ? styles.profit : styles.loss}>
                      {trade.entry_type === 'ENTRY' ? '-' : `${currencySymbol}${trade.profit.toFixed(2)}`}
                    </td>
                    <td className={styles.comment}>{trade.comment || '-'}</td>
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

