import React from 'react';
import { useData } from '../context/DataContext';
import { useLicense } from '../hooks/useLicense';
import BalanceChart from './BalanceChart';
import styles from './DashboardNew.module.scss';
import { USE_MOCKUP, MOCK_ACCOUNT_INFO, MOCK_TRADES, MOCK_PERFORMANCE } from '../config/mockup';

/**
 * Professional Dashboard Component
 * Clean, minimalist design with essential trading metrics
 * All data is filtered to show last 30 days only
 * 
 * Toggle mockup mode in: src/config/mockup.js
 */
const DashboardNew = () => {
  const { accountInfo: realAccountInfo, mt5Trades: realTrades, performance: realPerformance, initialLoading } = useData();
  const { getTierName } = useLicense();
  
  // Use mockup data or real data based on config
  const accountInfo = USE_MOCKUP ? MOCK_ACCOUNT_INFO : realAccountInfo;
  const allTrades = USE_MOCKUP ? MOCK_TRADES : realTrades;
  const rawPerformance = USE_MOCKUP ? MOCK_PERFORMANCE : realPerformance;
  
  // All 7 trained models
  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'];
  
  // Filter trades to last 30 days
  const thirtyDaysAgo = new Date();
  thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);
  
  const mt5Trades = (allTrades || []).filter(trade => {
    if (!trade.time) return false;
    
    // Handle different date formats (Date object, timestamp, or string)
    let tradeDate;
    if (trade.time instanceof Date) {
      tradeDate = trade.time;
    } else if (typeof trade.time === 'number') {
      // Unix timestamp (seconds or milliseconds)
      tradeDate = new Date(trade.time < 10000000000 ? trade.time * 1000 : trade.time);
    } else {
      tradeDate = new Date(trade.time);
    }
    
    // Check if valid date and within last 30 days
    return tradeDate && !isNaN(tradeDate.getTime()) && tradeDate >= thirtyDaysAgo;
  });
  
  // Debug: Log trade counts
  console.log(`📊 Total trades: ${allTrades?.length || 0}, After 30-day filter: ${mt5Trades.length}`);
  
  // Calculate performance from filtered trades (last 30 days)
  // For real MT5 trades: count all trades with profit != 0 (closed trades)
  // For mockup trades: only count entry='OUT' trades
  const performance = {};
  TRADING_SYMBOLS.forEach(symbol => {
    const symbolTrades = mt5Trades.filter(t => {
      if (t.symbol !== symbol) return false;
      // For mockup data, check entry field; for real MT5 data, include all trades with non-zero profit
      if (USE_MOCKUP) {
        return t.entry === 'OUT';
      }
      // Real MT5 deals - all are individual transactions, count those with profit/loss
      return true;
    });
    const wins = symbolTrades.filter(t => t.profit > 0);
    const losses = symbolTrades.filter(t => t.profit < 0);
    const totalProfit = wins.reduce((sum, t) => sum + t.profit, 0);
    const totalLoss = Math.abs(losses.reduce((sum, t) => sum + t.profit, 0));
    
    performance[symbol] = {
      total_trades: symbolTrades.length,
      winning_trades: wins.length,
      win_rate: symbolTrades.length > 0 ? (wins.length / symbolTrades.length) * 100 : 0,
      profit_factor: totalLoss > 0 ? totalProfit / totalLoss : totalProfit > 0 ? 999 : 0
    };
  });
  
  if (initialLoading) {
    return (
      <div className={styles.dashboard}>
        <div className={styles.loading}>
          <div className={styles.spinner}></div>
          <p>Loading Dashboard...</p>
        </div>
      </div>
    );
  }

  const pnl = accountInfo ? accountInfo.equity - accountInfo.balance : 0;
  const pnlPercent = accountInfo ? (pnl / accountInfo.balance) * 100 : 0;
  
  // Get currency symbol
  const getCurrencySymbol = (currency) => {
    const symbols = {
      'USD': '$', 'EUR': '€', 'GBP': '£', 'JPY': '¥',
      'CHF': 'CHF', 'AUD': 'A$', 'CAD': 'C$', 'NZD': 'NZ$'
    };
    return symbols[currency] || currency || '$';
  };
  
  // Format currency
  const formatCurrency = (value, decimals = 2) => {
    if (value === null || value === undefined) return '0.00';
    const locale = accountInfo?.currency === 'EUR' ? 'de-DE' : 'en-US';
    return value.toLocaleString(locale, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals
    });
  };
  
  const currencySymbol = getCurrencySymbol(accountInfo?.currency);

  // Calculate total trades and overall win rate
  const totalStats = TRADING_SYMBOLS.reduce((acc, symbol) => {
    const data = performance[symbol] || {};
    acc.trades += data.total_trades || 0;
    acc.wins += data.winning_trades || 0;
    return acc;
  }, { trades: 0, wins: 0 });
  
  const overallWinRate = totalStats.trades > 0 ? (totalStats.wins / totalStats.trades) * 100 : 0;

  return (
    <div className={styles.dashboard}>
      {/* Header */}
      <div className={styles.header}>
        <div>
          <h1>Dashboard</h1>
          <p className={styles.subtitle}>Real-time trading overview</p>
        </div>
        <div className={styles.headerRight}>
          <div className={styles.licenseBadge}>
            {getTierName()}
          </div>
          <div className={styles.lastUpdate}>
            {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>

      {/* Main Stats Grid */}
      <div className={styles.statsGrid}>
        <div className={styles.statCard}>
          <div className={styles.statHeader}>
            <span className={styles.statLabel}>Balance</span>
            <span className={styles.statCurrency}>{accountInfo?.currency || 'USD'}</span>
          </div>
          <div className={styles.statValue}>
            {currencySymbol}{formatCurrency(accountInfo?.balance)}
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statHeader}>
            <span className={styles.statLabel}>Equity</span>
            <span className={styles.statInfo}>1:{accountInfo?.leverage || 50}</span>
          </div>
          <div className={styles.statValue}>
            {currencySymbol}{formatCurrency(accountInfo?.equity)}
          </div>
        </div>

        <div className={`${styles.statCard} ${pnl >= 0 ? styles.positive : styles.negative}`}>
          <div className={styles.statHeader}>
            <span className={styles.statLabel}>P&L</span>
            <span className={styles.statPercent}>
              {pnlPercent >= 0 ? '+' : ''}{formatCurrency(pnlPercent, 1)}%
            </span>
          </div>
          <div className={styles.statValue}>
            {pnl >= 0 ? '+' : ''}{currencySymbol}{formatCurrency(Math.abs(pnl))}
          </div>
        </div>

        <div className={styles.statCard}>
          <div className={styles.statHeader}>
            <span className={styles.statLabel}>Free Margin</span>
            <span className={`${styles.statInfo} ${accountInfo?.free_margin < 0 ? styles.loss : ''}`}>
              {accountInfo?.free_margin < 0 ? 'Margin Call Risk' : 'Available'}
            </span>
          </div>
          <div className={styles.statValue}>
            {currencySymbol}{formatCurrency(accountInfo?.free_margin)}
          </div>
        </div>
      </div>

      {/* Balance Chart - Last 30 Days */}
      <div className={styles.chartSection}>
        <div className={styles.sectionHeader}>
          <h2>Balance History</h2>
          <span className={styles.tradeCount}>Last 30 Days • {mt5Trades.length} trades</span>
        </div>
        <div className={styles.chartCard}>
          <BalanceChart 
            trades={mt5Trades} 
            currentBalance={accountInfo?.balance || 0} 
          />
        </div>
      </div>

      {/* Trading Stats Overview - Last 30 Days */}
      <div className={styles.overviewSection}>
        <div className={styles.overviewHeader}>
          <span className={styles.periodLabel}>Last 30 Days</span>
        </div>
        <div className={styles.overviewCards}>
          <div className={styles.overviewCard}>
            <span className={styles.overviewLabel}>Total Trades</span>
            <span className={styles.overviewValue}>{totalStats.trades}</span>
          </div>
          <div className={styles.overviewCard}>
            <span className={styles.overviewLabel}>Winning Trades</span>
            <span className={styles.overviewValue}>{totalStats.wins}</span>
          </div>
          <div className={styles.overviewCard}>
            <span className={styles.overviewLabel}>Overall Win Rate</span>
            <span className={`${styles.overviewValue} ${overallWinRate >= 50 ? styles.positive : ''}`}>
              {overallWinRate.toFixed(1)}%
            </span>
          </div>
        </div>
      </div>

      {/* Performance by Symbol - Last 30 Days */}
      <div className={styles.performanceSection}>
        <div className={styles.sectionHeader}>
          <h2>Performance by Currency Pair</h2>
          <span className={styles.periodBadge}>Last 30 Days</span>
        </div>
        <div className={styles.performanceTable}>
          <div className={styles.tableHeader}>
            <div>Symbol</div>
            <div>Trades</div>
            <div>Win Rate</div>
            <div>Profit Factor</div>
          </div>
          {TRADING_SYMBOLS.map(symbol => {
            const data = performance[symbol] || { total_trades: 0, win_rate: 0, profit_factor: 0 };
            const winRate = data.win_rate || 0;
            const profitFactor = data.profit_factor || 0;
            
            return (
              <div key={symbol} className={styles.tableRow}>
                <div className={styles.symbolCell}>
                  <span className={styles.symbolName}>{symbol}</span>
                </div>
                <div className={styles.tradeCell}>{data.total_trades || 0}</div>
                <div className={styles.winRateCell}>
                  <div className={styles.progressBar}>
                    <div 
                      className={styles.progressFill} 
                      style={{ 
                        width: `${winRate}%`,
                        backgroundColor: winRate >= 50 ? '#10b981' : winRate >= 40 ? '#f59e0b' : '#ef4444'
                      }}
                    />
                  </div>
                  <span>{winRate.toFixed(1)}%</span>
                </div>
                <div className={`${styles.pfCell} ${profitFactor >= 1 ? styles.positive : ''}`}>
                  {profitFactor.toFixed(2)}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent Trades - Last 30 Days */}
      <div className={styles.tradesSection}>
        <div className={styles.sectionHeader}>
          <h2>Recent Trades</h2>
          <span className={styles.periodBadge}>Last 30 Days</span>
        </div>
        {mt5Trades.length === 0 ? (
          <div className={styles.emptyState}>
            <p>No trades recorded yet</p>
            <span>Start the bot to see your trading history</span>
          </div>
        ) : (
          <div className={styles.tradesTable}>
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Pair</th>
                  <th>Type</th>
                  <th>Direction</th>
                  <th>Volume</th>
                  <th>Price</th>
                  <th>P&L</th>
                </tr>
              </thead>
              <tbody>
                {mt5Trades.slice(0, 10).map((trade, index) => {
                  // Parse date safely - handle Date objects, timestamps, and ISO strings
                  let tradeDate;
                  if (trade.time instanceof Date) {
                    tradeDate = trade.time;
                  } else if (typeof trade.time === 'number') {
                    tradeDate = new Date(trade.time < 10000000000 ? trade.time * 1000 : trade.time);
                  } else {
                    tradeDate = new Date(trade.time);
                  }
                  
                  const dateStr = tradeDate && !isNaN(tradeDate.getTime()) 
                    ? tradeDate.toLocaleString('en-US', { 
                        month: 'short', 
                        day: 'numeric', 
                        hour: '2-digit', 
                        minute: '2-digit' 
                      })
                    : 'Unknown';
                  
                  // Handle entry field - real MT5 trades don't have it
                  const hasEntry = trade.entry !== undefined;
                  const entryText = hasEntry 
                    ? (trade.entry === 'IN' ? 'ENTRY' : 'EXIT')
                    : 'TRADE';
                  const entryClass = hasEntry 
                    ? (trade.entry === 'IN' ? styles.entry : styles.exit)
                    : styles.exit; // Default to exit style for real trades
                  
                  const typeText = trade.type === 'BUY' ? 'BUY' : (trade.type === 'SELL' ? 'SELL' : '-');
                  
                  return (
                    <tr key={trade.ticket || index}>
                      <td>{dateStr}</td>
                      <td className={styles.symbolCell}>{trade.symbol || '-'}</td>
                      <td>
                        <span className={`${styles.badge} ${entryClass}`}>
                          {entryText}
                        </span>
                      </td>
                      <td>
                        <span className={`${styles.badge} ${trade.type === 'BUY' ? styles.buy : styles.sell}`}>
                          {typeText}
                        </span>
                      </td>
                      <td>{formatCurrency(trade.volume, 2)}</td>
                      <td>{formatCurrency(trade.price, 5)}</td>
                      <td className={trade.profit >= 0 ? styles.profit : styles.loss}>
                        {(hasEntry && trade.entry === 'IN') ? '—' : 
                          `${trade.profit >= 0 ? '+' : ''}${currencySymbol}${formatCurrency(Math.abs(trade.profit))}`
                        }
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

export default DashboardNew;

