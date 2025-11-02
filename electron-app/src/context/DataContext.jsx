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

      // Fetch MT5 history
      // Strategy: Try bot's MT5 connection first (if running), then direct MT5
      try {
        // Check if bot is running
        const botStatus = await API.Bot.getStatus();
        
        if (botStatus.data.running) {
          // Bot is running - use bot's MT5 connection (NO CONFLICT!)
          console.log('🤖 Bot is running - using bot\'s MT5 connection');
          try {
            const botMt5Res = await API.Bot.getMT5History(7);
            console.log('📊 MT5 History from Bot:', botMt5Res.data);
            if (botMt5Res.data.success) {
              console.log(`✅ Loaded ${botMt5Res.data.trades.length} trades from bot's MT5`);
              if (botMt5Res.data.trades.length > 0) {
                console.log('📅 Newest trade:', botMt5Res.data.trades[0]);
              }
              setMt5Trades(botMt5Res.data.trades);
            }
          } catch (botErr) {
            console.error('❌ Bot MT5 history failed:', botErr);
            setMt5Trades([]);
          }
        } else {
          // Bot not running - use direct MT5 connection
          console.log('🔌 Bot not running - using direct MT5 connection');
          const mt5Res = await API.Trades.getMT5History(mt5Creds, 7);
          console.log('📊 MT5 History Response:', mt5Res.data);
          if (mt5Res.data.success) {
            console.log(`✅ Loaded ${mt5Res.data.trades.length} trades from MT5`);
            if (mt5Res.data.trades.length > 0) {
              console.log('📅 Newest trade:', mt5Res.data.trades[0]);
            }
            setMt5Trades(mt5Res.data.trades);
          }
        }
      } catch (err) {
        console.error('❌ MT5 history error:', err.message);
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

