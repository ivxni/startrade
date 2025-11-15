/**
 * Application Configuration
 * Centralized config for Electron app
 */

// API Configuration
export const API_CONFIG = {
  BASE_URL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  TIMEOUT: 10000,
};

// Environment
export const ENV = {
  isDev: process.env.NODE_ENV === 'development',
  isProd: process.env.NODE_ENV === 'production',
};

// App Info
export const APP_INFO = {
  name: 'StarTrade AI',
  version: '1.0.0',
  author: 'WebLabs',
};

// Log config on load
console.log('[CONFIG] Environment:', process.env.NODE_ENV);
console.log('[CONFIG] API URL:', API_CONFIG.BASE_URL);
console.log('[CONFIG] Is Dev:', ENV.isDev);
console.log('[CONFIG] Is Prod:', ENV.isProd);

export default {
  API_CONFIG,
  ENV,
  APP_INFO,
};

