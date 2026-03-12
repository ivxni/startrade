/**
 * Encryption Service
 * Handles secure storage of sensitive data in localStorage using AES-256
 */

import CryptoJS from 'crypto-js';

// Generate a unique key per user session (derived from user credentials)
// In production, this should be more sophisticated
const getEncryptionKey = () => {
  const userToken = localStorage.getItem('auth_token');
  if (!userToken) {
    throw new Error('No auth token found for encryption');
  }
  // Use token as base for encryption key
  return CryptoJS.SHA256(userToken).toString();
};

/**
 * Encrypt data before storing in localStorage
 * @param {Object} data - Data to encrypt
 * @returns {string} Encrypted string
 */
export const encryptData = (data) => {
  try {
    const key = getEncryptionKey();
    const encrypted = CryptoJS.AES.encrypt(JSON.stringify(data), key).toString();
    return encrypted;
  } catch (error) {
    console.error('Encryption error:', error);
    throw error; // Throw original error with message
  }
};

/**
 * Decrypt data from localStorage
 * @param {string} encryptedData - Encrypted string
 * @returns {Object} Decrypted data
 */
export const decryptData = (encryptedData) => {
  try {
    const key = getEncryptionKey();
    const decrypted = CryptoJS.AES.decrypt(encryptedData, key);
    const decryptedStr = decrypted.toString(CryptoJS.enc.Utf8);
    if (!decryptedStr) {
      // Empty decryption result, possibly wrong key
      return null;
    }
    return JSON.parse(decryptedStr);
  } catch (error) {
    // Silent fail for decryption errors - they're expected when no data exists
    // or when token changes
    return null;
  }
};

/**
 * Securely store MT5 credentials in localStorage (encrypted)
 * @param {Object} credentials - MT5 credentials
 */
export const storeMT5Credentials = (credentials) => {
  try {
    const encrypted = encryptData(credentials);
    localStorage.setItem('mt5_credentials_encrypted', encrypted);
    return { success: true };
  } catch (error) {
    console.error('Failed to store MT5 credentials:', error);
    const errorMsg = error?.message || String(error) || 'Failed to store credentials';
    return { success: false, error: errorMsg };
  }
};

/**
 * Retrieve MT5 credentials from localStorage (decrypted)
 * @returns {Object|null} Decrypted credentials or null
 */
export const getMT5Credentials = () => {
  try {
    // Check if auth token exists first
    const userToken = localStorage.getItem('auth_token');
    if (!userToken) {
      // No token means user not logged in, return null silently
      return null;
    }
    
    const encrypted = localStorage.getItem('mt5_credentials_encrypted');
    if (!encrypted) {
      return null;
    }
    return decryptData(encrypted);
  } catch (error) {
    // Silent fail - expected when credentials don't exist yet
    return null;
  }
};

/**
 * Remove MT5 credentials from localStorage
 */
export const clearMT5Credentials = () => {
  localStorage.removeItem('mt5_credentials_encrypted');
};

/**
 * Store risk settings locally (encrypted)
 * @param {Object} settings - Risk settings
 */
export const storeRiskSettings = (settings) => {
  try {
    const encrypted = encryptData(settings);
    localStorage.setItem('risk_settings_encrypted', encrypted);
    return { success: true };
  } catch (error) {
    console.error('Failed to store risk settings:', error);
    const errorMsg = error?.message || String(error) || 'Failed to store settings';
    return { success: false, error: errorMsg };
  }
};

/**
 * Retrieve risk settings from localStorage (decrypted)
 * @returns {Object|null} Decrypted settings or null
 */
export const getRiskSettings = () => {
  try {
    const encrypted = localStorage.getItem('risk_settings_encrypted');
    if (!encrypted) {
      return null;
    }
    return decryptData(encrypted);
  } catch (error) {
    console.error('Failed to retrieve risk settings:', error);
    return null;
  }
};

/**
 * Clear all encrypted local data (on logout)
 */
export const clearAllEncryptedData = () => {
  clearMT5Credentials();
  localStorage.removeItem('risk_settings_encrypted');
};

