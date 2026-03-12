import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';
import { clearAllEncryptedData } from '../services/encryption';

const AuthContext = createContext(null);

// Use environment variable for API URL
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
console.log('[AUTH] Using API Base URL:', API_BASE_URL);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true);
  const [licenseStatus, setLicenseStatus] = useState(null);

  // Load token from localStorage on mount
  useEffect(() => {
    const savedToken = localStorage.getItem('auth_token');
    const savedUser = localStorage.getItem('user');
    
    if (savedToken && savedUser) {
      setToken(savedToken);
      // Load cached user data immediately to prevent flash
      try {
        const cachedUser = JSON.parse(savedUser);
        setUser(cachedUser);
        setLicenseStatus({
          license_active: cachedUser.license_active,
          license_expires_at: cachedUser.license_expires_at,
          license_type: cachedUser.license_type,
          license_tier: cachedUser.license_tier,
        });
      } catch (e) {
        console.error('Failed to parse cached user:', e);
      }
      // Then fetch fresh data
      fetchUserData(savedToken);
    } else {
      setLoading(false);
    }
  }, []);

  // Fetch user data with token
  const fetchUserData = async (authToken) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/auth/me`, {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      console.log('[AUTH] User data received:', response.data);
      
      // Save to state
      setUser(response.data);
      
      // Cache user data in localStorage
      localStorage.setItem('user', JSON.stringify(response.data));
      
      setLicenseStatus({
        license_active: response.data.license_active,
        license_expires_at: response.data.license_expires_at,
        license_type: response.data.license_type,
        license_tier: response.data.license_tier,
      });
      console.log('[AUTH] License status set:', {
        license_active: response.data.license_active,
        license_expires_at: response.data.license_expires_at,
        license_type: response.data.license_type,
      });
    } catch (error) {
      console.error('[AUTH] Failed to fetch user data:', error);
      console.error('[AUTH] Error response:', error.response?.data);
      // Token invalid, clear it
      localStorage.removeItem('auth_token');
      localStorage.removeItem('user');
      setToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  // Login function
  const login = async (username, password) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/api/auth/login`, {
        username,
        password,
      });
      const { access_token } = response.data;
      
      // Save token
      localStorage.setItem('auth_token', access_token);
      setToken(access_token);
      
      // Fetch user data
      await fetchUserData(access_token);
      
      return { success: true };
    } catch (error) {
      console.error('Login error:', error);
      
      // Handle error message
      let errorMessage = 'Login failed';
      if (error.response?.data) {
        const data = error.response.data;
        if (typeof data.detail === 'string') {
          errorMessage = data.detail;
        } else if (Array.isArray(data.detail)) {
          // Validation errors
          errorMessage = data.detail.map(err => err.msg || err).join(', ');
        } else if (data.message) {
          errorMessage = data.message;
        }
      }
      
      return { 
        success: false, 
        error: errorMessage
      };
    }
  };

  // Register function
  const register = async (email, username, password, fullName) => {
    try {
      await axios.post(`${API_BASE_URL}/api/auth/register`, {
        email,
        username,
        password,
        full_name: fullName,
      });
      
      // Auto-login after registration
      return await login(username, password);
    } catch (error) {
      console.error('Registration error:', error);
      
      // Handle error message
      let errorMessage = 'Registration failed';
      if (error.response?.data) {
        const data = error.response.data;
        if (typeof data.detail === 'string') {
          errorMessage = data.detail;
        } else if (Array.isArray(data.detail)) {
          // Validation errors
          errorMessage = data.detail.map(err => err.msg || err).join(', ');
        } else if (data.message) {
          errorMessage = data.message;
        }
      }
      
      return { 
        success: false, 
        error: errorMessage
      };
    }
  };

  // Logout function
  const logout = () => {
    localStorage.removeItem('auth_token');
    clearAllEncryptedData(); // Clear MT5 credentials and risk settings
    setToken(null);
    setUser(null);
    setLicenseStatus(null);
  };

  // Activate license
  const activateLicense = async (licenseKey) => {
    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/license/activate`,
        { license_key: licenseKey },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      // Update license status
      setLicenseStatus(response.data);
      
      // Refresh user data
      await fetchUserData(token);
      
      return { success: true, data: response.data };
    } catch (error) {
      console.error('License activation error:', error);
      
      // Handle error message
      let errorMessage = 'Activation failed';
      if (error.response?.data) {
        const data = error.response.data;
        if (typeof data.detail === 'string') {
          errorMessage = data.detail;
        } else if (Array.isArray(data.detail)) {
          // Validation errors
          errorMessage = data.detail.map(err => err.msg || err).join(', ');
        } else if (data.message) {
          errorMessage = data.message;
        }
      }
      
      return { 
        success: false, 
        error: errorMessage
      };
    }
  };

  // Check if user has valid license
  const hasValidLicense = () => {
    console.log('[AUTH] Checking license validity:', { licenseStatus, license_active: licenseStatus?.license_active });
    if (!licenseStatus) {
      console.log('[AUTH] No license status found');
      return false;
    }
    const isValid = licenseStatus.license_active === true;
    console.log('[AUTH] License is valid:', isValid);
    return isValid;
  };

  const value = {
    user,
    token,
    loading,
    licenseStatus,
    login,
    register,
    logout,
    activateLicense,
    hasValidLicense,
    isAuthenticated: !!token && !!user,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

