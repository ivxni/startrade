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

  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']; // 24/7 TRADING! All 7 symbols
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
        console.log('No MT5 credentials found in localStorage');
        setInitialLoading(false);
        return;
      }

      // Fetch account info (with credentials from localStorage)
      try {
        const accountRes = await API.Account.getAccountInfo(mt5Creds);
        setAccountInfo(accountRes.data);
      } catch (err) {
        console.log('Could not fetch account info:', err);
        setAccountInfo(null);
      }

      // Fetch MT5 history (with credentials from localStorage)
      try {
        const mt5Res = await API.Trades.getMT5History(mt5Creds, 7);
        if (mt5Res.data.success) {
          setMt5Trades(mt5Res.data.trades);
        }
      } catch (err) {
        console.log('MT5 history not available:', err);
        setMt5Trades([]);
      }

      // Fetch performance for each symbol
      const perfData = {};
      for (const symbol of TRADING_SYMBOLS) {
        try {
          const perfRes = await API.Performance.getPerformanceStats(symbol);
          perfData[symbol] = perfRes.data;
        } catch (err) {
          perfData[symbol] = { total_trades: 0, win_rate: 0, profit_factor: 0 };
        }
      }
      setPerformance(perfData);

      // Fetch adaptive params
      try {
        const adaptiveRes = await API.Adaptive.getAllParams();
        setAdaptiveParams(adaptiveRes.data);
      } catch (err) {
        console.log('Adaptive params not available:', err);
      }

      // Fetch bot status
      try {
        const botRes = await API.Bot.getStatus();
        setBotStatus(botRes.data);
      } catch (err) {
        console.log('Bot status not available:', err);
      }

      setInitialLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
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

