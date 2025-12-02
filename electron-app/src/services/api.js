/**
 * API Service
 * Centralized API calls for StarTrade Dashboard
 */

import axios from 'axios';

// Determine API URL based on environment
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

console.log('[API] process.env.REACT_APP_API_URL:', process.env.REACT_APP_API_URL);
console.log('[API] Final API_BASE_URL:', API_BASE_URL);

console.log('[API] Using API Base URL:', API_BASE_URL);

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
    console.log('[API] Request interceptor - Token:', token ? `${token.substring(0, 20)}...` : 'NO TOKEN');
    console.log('[API] Request URL:', config.url);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('[API] Authorization header set');
    } else {
      console.warn('[API] No auth token found in localStorage!');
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
    console.error('API Error Response Data:', error.response?.data);
    console.error('API Error Response Status:', error.response?.status);
    console.error('API Error Response Headers:', error.response?.headers);
    
    // If 401 Unauthorized, clear token and redirect to login
    // BUT: Only if it's an auth endpoint, not settings/data endpoints
    if (error.response?.status === 401) {
      const url = error.config?.url || '';
      // Only logout on auth-related 401s
      if (url.includes('/api/auth/') || url.includes('/login') || url.includes('/register')) {
        console.log('[API] Auth endpoint returned 401, logging out...');
        localStorage.removeItem('auth_token');
        window.location.reload();
      } else {
        // For other endpoints, just log and let the component handle it
        console.warn('[API] Non-auth endpoint returned 401:', url);
        console.warn('[API] 401 Response detail:', error.response?.data);
      }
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
   * NOTE: Now requires MT5 credentials (from localStorage)
   * @param {Object} credentials - MT5 credentials (account, password, server)
   * @returns {Promise} Account data (balance, equity, leverage, etc.)
   */
  getAccountInfo: (credentials) => apiClient.post('/api/account', credentials),

  /**
   * Test MT5 connection
   * NOTE: Credentials come from frontend, never stored in DB
   * @param {Object} credentials - MT5 credentials (account, password, server)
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
   * Get recent trades from MongoDB (bot trades + closed trades)
   * FAST & works even when bot is running!
   * @param {number} limit - Max number of trades to return (default: 100)
   * @returns {Promise} Recent trades from database
   */
  getRecent: (limit = 100) => apiClient.get(`/api/trades/recent/dashboard?limit=${limit}`),

  /**
   * Get ALL trades directly from MT5 account (includes manual trades!)
   * NOTE: Now requires MT5 credentials (from localStorage)
   * WARNING: May fail if bot is running (MT5 connection conflict)
   * @param {Object} credentials - MT5 credentials (account, password, server)
   * @param {number} days - Number of days to look back (default: 7)
   * @returns {Promise} MT5 trade history with all deals
   */
  getMT5History: (credentials, days = 7) => apiClient.post(`/api/trades/mt5/history?days=${days}`, credentials),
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

  /**
   * Get MT5 trade history from bot's connection (NO CONFLICT!)
   * Works even while bot is running
   * @param {number} days - Number of days to look back (default: 7)
   * @returns {Promise} MT5 trade history
   */
  getMT5History: (days = 7) => apiClient.get(`/api/bot/mt5/history?days=${days}`),

  /**
   * Get bot console logs for live monitoring
   * @param {number} limit - Max number of logs to return (default: 50)
   * @returns {Promise} Bot console logs
   */
  getLogs: (limit = 50) => apiClient.get(`/api/bot/logs?limit=${limit}`),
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

/**
 * License API
 */
export const LicenseAPI = {
  /**
   * Get current user's license status
   * @returns {Promise} License status with tier and restrictions
   */
  getStatus: () => apiClient.get('/api/license/status'),

  /**
   * Activate a license key
   * @param {string} licenseKey - License key to activate
   * @returns {Promise} Activation response
   */
  activate: (licenseKey) => apiClient.post('/api/license/activate', { license_key: licenseKey }),
};

const API = {
  Account: AccountAPI,
  Trades: TradesAPI,
  Performance: PerformanceAPI,
  Bot: BotAPI,
  Adaptive: AdaptiveAPI,
  License: LicenseAPI,
};

export default API;

