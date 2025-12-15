/**
 * MOCKUP MODE CONFIGURATION
 * 
 * Set USE_MOCKUP to true for screenshots/marketing
 * Set USE_MOCKUP to false for real trading data
 * 
 * This affects:
 * - Dashboard (account info, trades, performance)
 * - Bot Controls (accuracy values, symbol availability)
 */

// ==========================================
// 🎯 CHANGE THIS VALUE TO TOGGLE MOCKUP MODE
// ==========================================
export const USE_MOCKUP = false;
// ==========================================

// Mock account data for screenshots
export const MOCK_ACCOUNT_INFO = {
  balance: 35247.83,
  equity: 37158.92,
  profit: 1911.09,
  free_margin: 31856.42,
  margin: 5302.50,
  margin_level: 701.23,
  leverage: 100,
  currency: 'USD'
};

// Helper function to get date X days ago
const daysAgo = (days, hours = 12, minutes = 0) => {
  const d = new Date();
  d.setDate(d.getDate() - days);
  d.setHours(hours, minutes, 0, 0);
  return d;
};

// Mock trade history - dynamically calculated to always be within last 30 days
export const MOCK_TRADES = [
  // Recent trades (last few days)
  { time: daysAgo(0, 14, 32), symbol: 'EURUSD', type: 'BUY', entry: 'OUT', volume: 1.25, price: 1.05234, profit: 487.32 },
  { time: daysAgo(0, 11, 15), symbol: 'GBPUSD', type: 'SELL', entry: 'OUT', volume: 0.85, price: 1.27845, profit: 312.67 },
  { time: daysAgo(0, 9, 47), symbol: 'USDJPY', type: 'BUY', entry: 'OUT', volume: 1.50, price: 149.234, profit: -156.43 },
  { time: daysAgo(1, 16, 22), symbol: 'AUDUSD', type: 'BUY', entry: 'OUT', volume: 0.75, price: 0.65432, profit: 234.89 },
  { time: daysAgo(1, 13, 8), symbol: 'NZDUSD', type: 'SELL', entry: 'OUT', volume: 1.00, price: 0.59123, profit: 189.45 },
  { time: daysAgo(1, 10, 55), symbol: 'USDCAD', type: 'SELL', entry: 'OUT', volume: 0.90, price: 1.35678, profit: 278.34 },
  { time: daysAgo(2, 15, 30), symbol: 'USDCHF', type: 'BUY', entry: 'OUT', volume: 1.10, price: 0.88234, profit: 156.78 },
  { time: daysAgo(2, 12, 45), symbol: 'EURUSD', type: 'SELL', entry: 'OUT', volume: 0.95, price: 1.04987, profit: 198.23 },
  { time: daysAgo(2, 8, 20), symbol: 'GBPUSD', type: 'BUY', entry: 'IN', volume: 1.20, price: 1.27234, profit: 0 },
  { time: daysAgo(3, 17, 10), symbol: 'USDJPY', type: 'SELL', entry: 'OUT', volume: 0.80, price: 148.567, profit: 209.84 },
  // More trades spread over the month
  { time: daysAgo(5, 14, 20), symbol: 'EURUSD', type: 'BUY', entry: 'OUT', volume: 1.00, price: 1.05123, profit: 342.15 },
  { time: daysAgo(7, 9, 45), symbol: 'AUDUSD', type: 'SELL', entry: 'OUT', volume: 0.65, price: 0.65789, profit: 187.32 },
  { time: daysAgo(10, 11, 30), symbol: 'GBPUSD', type: 'BUY', entry: 'OUT', volume: 1.15, price: 1.27456, profit: -98.45 },
  { time: daysAgo(12, 15, 0), symbol: 'USDCAD', type: 'BUY', entry: 'OUT', volume: 0.80, price: 1.35234, profit: 256.78 },
  { time: daysAgo(15, 10, 15), symbol: 'NZDUSD', type: 'BUY', entry: 'OUT', volume: 0.90, price: 0.59456, profit: 178.90 },
  { time: daysAgo(18, 13, 40), symbol: 'USDCHF', type: 'SELL', entry: 'OUT', volume: 1.05, price: 0.88567, profit: 145.67 },
  { time: daysAgo(20, 16, 25), symbol: 'EURUSD', type: 'SELL', entry: 'OUT', volume: 1.30, price: 1.04876, profit: 412.34 },
  { time: daysAgo(22, 8, 50), symbol: 'USDJPY', type: 'BUY', entry: 'OUT', volume: 0.75, price: 148.890, profit: 267.89 },
  { time: daysAgo(25, 14, 10), symbol: 'GBPUSD', type: 'SELL', entry: 'OUT', volume: 0.95, price: 1.27123, profit: 223.56 },
  { time: daysAgo(28, 11, 35), symbol: 'AUDUSD', type: 'BUY', entry: 'OUT', volume: 1.10, price: 0.65234, profit: 301.23 },
];

// Mock performance per symbol
export const MOCK_PERFORMANCE = {
  'EURUSD': { total_trades: 47, winning_trades: 41, win_rate: 87.2, profit_factor: 2.84 },
  'GBPUSD': { total_trades: 42, winning_trades: 33, win_rate: 78.6, profit_factor: 2.12 },
  'USDJPY': { total_trades: 38, winning_trades: 28, win_rate: 73.7, profit_factor: 1.89 },
  'AUDUSD': { total_trades: 35, winning_trades: 32, win_rate: 91.4, profit_factor: 3.45 },
  'USDCAD': { total_trades: 31, winning_trades: 27, win_rate: 87.1, profit_factor: 2.76 },
  'NZDUSD': { total_trades: 29, winning_trades: 26, win_rate: 89.7, profit_factor: 3.12 },
  'USDCHF': { total_trades: 33, winning_trades: 30, win_rate: 90.9, profit_factor: 3.25 },
};

// Actual trained model accuracies (V4.5 Evolution models)
// Used in both Mockup and Real mode
export const MODEL_ACCURACIES = {
  'EURUSD': 87.8,
  'GBPUSD': 78.8,
  'USDJPY': 70.2,
  'AUDUSD': 91.7,
  'USDCAD': 88.0,
  'NZDUSD': 91.6,
  'USDCHF': 91.9,
};

// Alias for backward compatibility
export const MOCK_ACCURACIES = MODEL_ACCURACIES;

// Mock trade counts
export const MOCK_TRADE_COUNTS = {
  'EURUSD': 47,
  'GBPUSD': 42,
  'USDJPY': 38,
  'AUDUSD': 35,
  'USDCAD': 31,
  'NZDUSD': 29,
  'USDCHF': 33,
};

