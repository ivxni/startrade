import React, { createContext, useContext, useState, useEffect } from 'react';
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
  const [mt5Deals, setMt5Deals] = useState([]);
  const [performance, setPerformance] = useState({});
  const [botStatus, setBotStatus] = useState({ running: false, symbols: [], message: '' });
  const [initialLoading, setInitialLoading] = useState(true);

  const TRADING_SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']; // All 7 trained models
  const UPDATE_INTERVAL = 2000; // 2 seconds - faster updates for trades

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
      let localBotStatus = null;
      try {
        localBotStatus = await window.electron.botStatus();
        console.log('🤖 Local bot status:', localBotStatus);
        setBotStatus(localBotStatus);
      } catch (err) {
        console.log('❌ Could not get local bot status:', err);
        setBotStatus({ running: false, symbols: [], message: 'Bot not available' });
      }

      // Fetch MT5 account info (always, independent of bot status)
      try {
        console.log('📊 Fetching MT5 account info...');
        const accountData = await window.electron.mt5GetAccountInfo({
          account: mt5Creds.account,
          password: mt5Creds.password,
          server: mt5Creds.server
        });
        
        if (accountData.success) {
          console.log('✅ Account info received:', accountData);
          setAccountInfo({
            account_number: accountData.account_number,
            balance: accountData.balance,
            equity: accountData.equity,
            profit: accountData.profit,
            margin: accountData.margin,
            free_margin: accountData.free_margin,
            margin_level: accountData.margin_level,
            leverage: accountData.leverage,
            currency: accountData.currency,
            server: accountData.server,
            name: accountData.name,
            company: accountData.company
          });
        } else {
          console.error('❌ Failed to fetch account info:', accountData.error);
          setAccountInfo({
            balance: 0,
            equity: 0,
            free_margin: 0,
            leverage: 50,
            currency: 'USD'
          });
        }
      } catch (err) {
        console.error('❌ Error fetching account info:', err);
        setAccountInfo({
          balance: 0,
          equity: 0,
          free_margin: 0,
          leverage: 50,
          currency: 'USD'
        });
      }

      // Fetch MT5 trade history (always, independent of bot status)
      try {
        console.log('📈 Fetching MT5 trade history...');
        const tradesData = await window.electron.mt5GetTrades({
          account: mt5Creds.account,
          password: mt5Creds.password,
          server: mt5Creds.server
        }, 30); // Last 30 days
        
        if (tradesData.success) {
          console.log('✅ Trades received:', tradesData.total_trades, 'trades');
          console.log('📊 First trade sample:', tradesData.trades[0]);
          setMt5Trades(tradesData.trades || []);
          setMt5Deals(tradesData.deals || []);
          setPerformance(tradesData.performance || {});
        } else {
          console.error('❌ Failed to fetch trades:', tradesData.error);
          setMt5Trades([]);
          setMt5Deals([]);
          setPerformance({});
        }
      } catch (err) {
        console.error('❌ Error fetching trades:', err);
        setMt5Trades([]);
        setMt5Deals([]);
        setPerformance({});
      }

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
    mt5Deals,
    performance,
    botStatus,
    initialLoading,
    refreshData,
    TRADING_SYMBOLS,
  };

  return <DataContext.Provider value={value}>{children}</DataContext.Provider>;
};

