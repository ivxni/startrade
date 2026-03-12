/**
 * useLicense Hook
 * Manages license status and trading pair restrictions
 */

import { useState, useEffect } from 'react';
import API from '../services/api';

// Trading pair restrictions based on license tier
const TIER_RESTRICTIONS = {
  'none': [],  // No license = no trading
  'starter': ['EURUSD', 'GBPUSD', 'USDJPY'],  // Starter: Only 3 pairs
  'monthly': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'],  // All 7 pairs (trained models)
  'yearly': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'],  // All 7 pairs (trained models)
};

export const useLicense = () => {
  // Try to load cached license status from localStorage first
  const [licenseStatus, setLicenseStatus] = useState(() => {
    const cached = localStorage.getItem('licenseStatus');
    if (cached) {
      try {
        return JSON.parse(cached);
      } catch (e) {
        return null;
      }
    }
    return null;
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchLicenseStatus();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const fetchLicenseStatus = async () => {
    try {
      setLoading(true);
      const response = await API.License.getStatus();
      const newStatus = response.data;
      
      // Update state
      setLicenseStatus(newStatus);
      
      // Cache in localStorage for instant load next time
      localStorage.setItem('licenseStatus', JSON.stringify(newStatus));
      
      setError(null);
    } catch (err) {
      console.error('Failed to fetch license status:', err);
      setError(err.response?.data?.detail || 'Failed to load license status');
      
      // Only set default if no cached data exists
      if (!licenseStatus) {
        const defaultStatus = {
          license_active: false,
          license_tier: 'none',
          has_purchased_starter: false,
          days_remaining: 0
        };
        setLicenseStatus(defaultStatus);
        localStorage.setItem('licenseStatus', JSON.stringify(defaultStatus));
      }
    } finally {
      setLoading(false);
    }
  };

  /**
   * Get available trading pairs based on license tier
   * @returns {string[]} Array of available trading symbols
   */
  const getAvailableSymbols = () => {
    if (!licenseStatus) return [];
    const tier = licenseStatus.license_tier || 'none';
    return TIER_RESTRICTIONS[tier] || [];
  };

  /**
   * Check if a specific symbol is available for the current license
   * @param {string} symbol - Trading symbol to check
   * @returns {boolean} True if symbol is available
   */
  const isSymbolAvailable = (symbol) => {
    const available = getAvailableSymbols();
    return available.includes(symbol);
  };

  /**
   * Get license tier display name
   * @returns {string} Display name for current tier
   */
  const getTierName = () => {
    if (!licenseStatus) return 'No License';
    const tier = licenseStatus.license_tier || 'none';
    
    const names = {
      'none': 'No License',
      'starter': 'Starter (3 Pairs)',
      'monthly': 'Monthly (7 Pairs)',
      'yearly': 'Yearly (7 Pairs)'
    };
    
    return names[tier] || 'Unknown';
  };

  /**
   * Check if user can purchase starter license
   * @returns {boolean} True if starter can be purchased
   */
  const canPurchaseStarter = () => {
    if (!licenseStatus) return true;
    return !licenseStatus.has_purchased_starter && licenseStatus.license_tier === 'none';
  };

  /**
   * Check if user can customize risk management settings
   * STARTER users cannot change risk settings (locked to defaults)
   * @returns {boolean} True if risk settings can be customized
   */
  const canCustomizeRiskSettings = () => {
    if (!licenseStatus) return false;
    const tier = licenseStatus.license_tier || 'none';
    // Only MONTHLY and YEARLY can customize risk settings
    return tier === 'monthly' || tier === 'yearly';
  };

  /**
   * Get risk management restriction message
   * @returns {string|null} Restriction message or null if no restrictions
   */
  const getRiskRestrictionMessage = () => {
    if (canCustomizeRiskSettings()) return null;
    const tier = licenseStatus?.license_tier || 'none';
    
    if (tier === 'starter') {
      return 'Risk management is locked to default settings in Starter license. Upgrade to Monthly or Yearly to customize.';
    }
    return 'Risk management requires an active license.';
  };

  /**
   * Activate a license key
   * @param {string} licenseKey - License key to activate
   * @returns {Promise} Activation result
   */
  const activateLicense = async (licenseKey) => {
    try {
      const response = await API.License.activate(licenseKey);
      // Refresh license status after activation
      await fetchLicenseStatus();
      return { success: true, data: response.data };
    } catch (err) {
      return {
        success: false,
        error: err.response?.data?.detail || 'Failed to activate license'
      };
    }
  };

  return {
    licenseStatus,
    loading,
    error,
    getAvailableSymbols,
    isSymbolAvailable,
    getTierName,
    canPurchaseStarter,
    canCustomizeRiskSettings,
    getRiskRestrictionMessage,
    activateLicense,
    refreshLicenseStatus: fetchLicenseStatus,
  };
};

export default useLicense;

