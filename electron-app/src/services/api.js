/**
 * API Service
 * Centralized API calls for StarTrade Dashboard
 */

import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor to include auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Add response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    
    // If 401 Unauthorized, clear token and redirect to login
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      // Trigger app to redirect to login (will be handled by AuthContext)
      window.location.reload();
    }
    
    return Promise.reject(error);
  }
);

/**
 * Account API
 */
export const AccountAPI = {
  /**
   * Get MT5 account information
   * @returns {Promise} Account data (balance, equity, leverage, etc.)
   */
  getAccountInfo: () => apiClient.get('/api/account'),

  /**
   * Get MT5 settings
   * @returns {Promise} MT5 connection settings
   */
  getMT5Settings: () => apiClient.get('/api/settings/mt5'),

  /**
   * Update MT5 settings
   * @param {Object} settings - MT5 settings (mt5_account, mt5_password, mt5_server)
   * @returns {Promise} Updated settings
   */
  updateMT5Settings: (settings) => apiClient.post('/api/settings/mt5', settings),

  /**
   * Test MT5 connection
   * @param {Object} credentials - MT5 credentials (mt5_account, mt5_password, mt5_server)
   * @returns {Promise} Connection test result
   */
  testMT5Connection: (credentials) => apiClient.post('/api/settings/test-connection', credentials),

  /**
   * Get risk management settings
   * @returns {Promise} Risk settings
   */
  getRiskSettings: () => apiClient.get('/api/settings/risk'),

  /**
   * Update risk management settings
   * @param {Object} settings - Risk settings (max_risk_per_trade, max_daily_loss, etc.)
   * @returns {Promise} Updated settings
   */
  updateRiskSettings: (settings) => apiClient.post('/api/settings/risk', settings),
};

/**
 * Trades API
 */
export const TradesAPI = {
  /**
   * Get recent trades from database (bot trades only)
   * @param {number} limit - Number of trades to fetch
   * @returns {Promise} Array of recent trades
   */
  getRecentTrades: (limit = 50) => apiClient.get(`/api/trades/recent?limit=${limit}`),

  /**
   * Get trades for specific symbol from database
   * @param {string} symbol - Trading symbol (EURUSD, GBPUSD, USDJPY)
   * @param {number} limit - Number of trades to fetch
   * @returns {Promise} Array of trades for symbol
   */
  getTradesBySymbol: (symbol, limit = 50) => 
    apiClient.get(`/api/trades/${symbol}?limit=${limit}`),

  /**
   * Get ALL trades directly from MT5 account (includes manual trades!)
   * @param {number} days - Number of days to look back (default: 7)
   * @returns {Promise} MT5 trade history with all deals
   */
  getMT5History: (days = 7) => apiClient.get(`/api/trades/mt5/history?days=${days}`),
};

/**
 * Performance API
 */
export const PerformanceAPI = {
  /**
   * Get performance stats for symbol
   * @param {string} symbol - Trading symbol
   * @param {number} days - Number of days to look back
   * @returns {Promise} Performance stats (win rate, profit factor, etc.)
   */
  getPerformanceStats: (symbol, days = 7) => 
    apiClient.get(`/api/performance/${symbol}?days=${days}`),
};

/**
 * Bot Control API
 */
export const BotAPI = {
  /**
   * Get bot status
   * @returns {Promise} Bot status (running/stopped)
   */
  getStatus: () => apiClient.get('/api/bot/status'),

  /**
   * Start trading bot
   * @param {Object} config - Bot configuration
   * @param {string[]} config.symbols - Symbols to trade
   * @param {number} config.hours - Hours to run
   * @returns {Promise} Start response
   */
  start: (config) => apiClient.post('/api/bot/start', config),

  /**
   * Stop trading bot
   * @returns {Promise} Stop response
   */
  stop: () => apiClient.post('/api/bot/stop'),
};

/**
 * Adaptive Parameters API
 */
export const AdaptiveAPI = {
  /**
   * Get adaptive parameters for all symbols
   * @returns {Promise} Object with parameters for each symbol
   */
  getAllParams: () => apiClient.get('/api/adaptive-params'),

  /**
   * Get adaptive parameters for specific symbol
   * @param {string} symbol - Trading symbol
   * @returns {Promise} Symbol parameters
   */
  getParamsBySymbol: (symbol) => apiClient.get(`/api/adaptive-params/${symbol}`),

  /**
   * Manually update adaptive parameters
   * @returns {Promise} Updated parameters
   */
  updateParams: () => apiClient.post('/api/adaptive-params/update'),
};

const API = {
  Account: AccountAPI,
  Trades: TradesAPI,
  Performance: PerformanceAPI,
  Bot: BotAPI,
  Adaptive: AdaptiveAPI,
};

export default API;

