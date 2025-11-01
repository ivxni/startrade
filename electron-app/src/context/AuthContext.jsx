import React, { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';
import { clearAllEncryptedData } from '../services/encryption';

const AuthContext = createContext(null);

const API_BASE_URL = 'http://localhost:8000';

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true);
  const [licenseStatus, setLicenseStatus] = useState(null);

  // Load token from localStorage on mount
  useEffect(() => {
    const savedToken = localStorage.getItem('auth_token');
    if (savedToken) {
      setToken(savedToken);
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
      setUser(response.data);
      setLicenseStatus({
        license_active: response.data.license_active,
        license_expires_at: response.data.license_expires_at,
        license_type: response.data.license_type,
      });
    } catch (error) {
      console.error('Failed to fetch user data:', error);
      // Token invalid, clear it
      localStorage.removeItem('auth_token');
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
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Login failed' 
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
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Registration failed' 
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
      return { 
        success: false, 
        error: error.response?.data?.detail || 'Activation failed' 
      };
    }
  };

  // Check if user has valid license
  const hasValidLicense = () => {
    if (!licenseStatus) return false;
    return licenseStatus.license_active;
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

