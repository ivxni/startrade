import React, { createContext, useContext, useState, useEffect } from 'react';
import API from '../services/api';
import { getMT5Credentials } from '../services/encryption';

const DataContext = createContext();

export const useData = () => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within DataProvider');
  }
  return context;
};

export const DataProvider = ({ children }) => {
  const [accountInfo, setAccountInfo] = useState(null);
  const [mt5Trades, setMt5Trades] = useState([]);
  const [performance, setPerformance] = useState({});
  const [adaptiveParams, setAdaptiveParams] = useState({});
  const [botStatus, setBotStatus] = useState({ running: false, symbols: [], message: '' });
  const [initialLoading, setInitialLoading] = useState(true);

  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']; // All 7 trained models
  const UPDATE_INTERVAL = 5000; // 5 seconds

  useEffect(() => {
    // Initial data fetch
    fetchAllData();
    
    // Update data every 5 seconds
    const interval = setInterval(fetchAllData, UPDATE_INTERVAL);
    
    return () => clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const fetchAllData = async () => {
    try {
      // Get MT5 credentials from localStorage
      const mt5Creds = getMT5Credentials();
      
      if (!mt5Creds) {
        console.log('⚠️ No MT5 credentials found - user needs to connect MT5');
        setInitialLoading(false);
        return;
      }

      // Check if we're in Electron environment
      if (!window.electron) {
        console.log('⚠️ Not running in Electron - MT5 features disabled');
        setInitialLoading(false);
        return;
      }

      // Get LOCAL bot status (from Electron IPC, not backend)
      try {
        const localBotStatus = await window.electron.botStatus();
        console.log('🤖 Local bot status:', localBotStatus);
        setBotStatus(localBotStatus);
      } catch (err) {
        console.log('❌ Could not get local bot status:', err);
        setBotStatus({ running: false, symbols: [], message: 'Bot not available' });
      }

      // TODO: Get account info, trades, performance from LOCAL Python bot
      // For now, just set initial state
      setAccountInfo(null);
      setMt5Trades([]);
      setPerformance({});
      setAdaptiveParams({});

      setInitialLoading(false);
    } catch (error) {
      console.error('❌ Error fetching data:', error);
      setInitialLoading(false);
    }
  };

  const refreshData = () => {
    fetchAllData();
  };

  const value = {
    accountInfo,
    mt5Trades,
    performance,
    adaptiveParams,
    botStatus,
    initialLoading,
    refreshData,
    TRADING_SYMBOLS,
  };

  return <DataContext.Provider value={value}>{children}</DataContext.Provider>;
};

