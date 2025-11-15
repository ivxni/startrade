import React, { useState, useEffect, useRef } from 'react';
import { useData } from '../context/DataContext';
import { useLicense } from '../hooks/useLicense';
import GlowButton from './GlowButton';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faGem, faRobot, faChartLine, faFileLines, faTrash, faStop, faLock } from '@fortawesome/free-solid-svg-icons';
import { getMT5Credentials } from '../services/encryption';
import styles from './BotControls.module.scss';

/**
 * Bot Controls Component (Electron Version)
 * Uses Electron IPC instead of HTTP API for local bot control
 * Bot runs as Python subprocess on user's Windows PC
 */
const BotControls = () => {
  const { adaptiveParams, botStatus, refreshData } = useData();
  const { licenseStatus, getAvailableSymbols, isSymbolAvailable, getTierName } = useLicense();
  
  // Check if running in Electron
  const isElectron = typeof window !== 'undefined' && window.electron;
  
  // Get all symbols
  const allSymbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'];
  
  // Get available symbols based on license tier
  const availableSymbols = getAvailableSymbols();
  
  // Load saved symbols from localStorage
  const [activeSymbols, setActiveSymbols] = useState(() => {
    const saved = localStorage.getItem('activeSymbols');
    if (saved) {
      try {
        const savedSymbols = JSON.parse(saved);
        return savedSymbols.filter(s => availableSymbols.includes(s));
      } catch (e) {
        return availableSymbols;
      }
    }
    return availableSymbols;
  });
  
  const [loading, setLoading] = useState(false);
  const [autoTrade, setAutoTrade] = useState(() => {
    const saved = localStorage.getItem('autoTrade');
    return saved ? JSON.parse(saved) : true;
  });
  const [consoleLogs, setConsoleLogs] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const consoleEndRef = useRef(null);

  // Auto-scroll to bottom when new logs arrive
  useEffect(() => {
    if (consoleEndRef.current) {
      consoleEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [consoleLogs]);

  // Subscribe to real-time bot logs (Electron IPC)
  useEffect(() => {
    if (!isElectron) return;

    let unsubscribeLogs;
    let unsubscribeStopped;

    // Subscribe to bot logs
    unsubscribeLogs = window.electron.onBotLog((log) => {
      setConsoleLogs(prev => [...prev, log].slice(-100)); // Keep last 100 logs
    });

    // Subscribe to bot stopped event
    unsubscribeStopped = window.electron.onBotStopped((data) => {
      setIsRunning(false);
      addLog(`Bot stopped (exit code: ${data.code})`, data.code === 0 ? 'info' : 'error');
      refreshData();
    });

    // Check bot status on mount
    checkBotStatus();

    // Cleanup subscriptions on unmount
    return () => {
      if (unsubscribeLogs) unsubscribeLogs();
      if (unsubscribeStopped) unsubscribeStopped();
    };
  }, [isElectron]);

  // Check bot status
  const checkBotStatus = async () => {
    if (!isElectron) return;
    
    try {
      const status = await window.electron.botStatus();
      setIsRunning(status.running);
    } catch (error) {
      console.error('Failed to check bot status:', error);
    }
  };

  // Save auto-trade preference
  const toggleAutoTrade = () => {
    const newValue = !autoTrade;
    setAutoTrade(newValue);
    localStorage.setItem('autoTrade', JSON.stringify(newValue));
    addLog(`${newValue ? 'Auto-Trade ENABLED' : 'Signals Only Mode'}`, 'info');
  };

  // Add log to console
  const addLog = (message, level = 'info') => {
    const log = {
      timestamp: new Date().toISOString(),
      level,
      message
    };
    setConsoleLogs(prev => [...prev, log].slice(-100));
  };

  /**
   * Start the trading bot (Electron IPC)
   */
  const startBot = async () => {
    if (activeSymbols.length === 0) {
      addLog('Please select at least one symbol to trade', 'error');
      return;
    }

    // Get MT5 credentials from localStorage
    const mt5Creds = getMT5Credentials();
    if (!mt5Creds) {
      addLog('Please configure MT5 credentials in Settings first', 'error');
      return;
    }

    setLoading(true);
    addLog(`Starting bot in ${autoTrade ? 'AUTO-TRADE' : 'SIGNALS ONLY'} mode...`, 'info');
    addLog(`Trading symbols: ${activeSymbols.join(', ')}`, 'info');
    
    try {
      // Get risk settings from localStorage or use defaults
      const maxRisk = parseFloat(localStorage.getItem('maxRisk')) || 0.75;
      const maxDailyLoss = parseFloat(localStorage.getItem('maxDailyLoss')) || 8.0;
      const maxPositions = parseInt(localStorage.getItem('maxPositions')) || 5;
      const minConfidence = parseFloat(localStorage.getItem('minConfidence')) || 55.0;

      const config = {
        symbols: activeSymbols,
        mt5Account: mt5Creds.account,
        mt5Password: mt5Creds.password,
        mt5Server: mt5Creds.server,
        maxRisk,
        maxDailyLoss,
        maxPositions,
        minConfidence
      };

      // Call Electron API to start bot
      const result = await window.electron.botStart(config);
      
      if (result.success) {
        setIsRunning(true);
        addLog('Bot started successfully!', 'success');
        refreshData();
      } else {
        addLog(`Error: ${result.error}`, 'error');
      }
    } catch (error) {
      addLog(`Error: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Stop the trading bot (Electron IPC)
   */
  const stopBot = async () => {
    setLoading(true);
    addLog('Stopping bot...', 'info');
    
    try {
      const result = await window.electron.botStop();
      
      if (result.success) {
        setIsRunning(false);
        addLog('Bot stopped successfully', 'success');
        refreshData();
      } else {
        addLog(`Error: ${result.error}`, 'error');
      }
    } catch (error) {
      addLog(`Error: ${error.message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Toggle symbol selection
   */
  const toggleSymbol = (symbol) => {
    if (!isSymbolAvailable(symbol) && !activeSymbols.includes(symbol)) {
      addLog(`⚠️ ${symbol} is not available in your license tier (${getTierName()})`, 'error');
      return;
    }
    
    let newSymbols;
    if (activeSymbols.includes(symbol)) {
      newSymbols = activeSymbols.filter(s => s !== symbol);
    } else {
      newSymbols = [...activeSymbols, symbol];
    }
    setActiveSymbols(newSymbols);
    localStorage.setItem('activeSymbols', JSON.stringify(newSymbols));
  };

  /**
   * Clear console logs
   */
  const clearLogs = () => {
    setConsoleLogs([]);
    addLog('Console cleared', 'info');
  };

  // Helper function for accuracy color
  const getAccuracyColor = (acc) => {
    if (acc < 50) return '#d83b01';
    if (acc < 55) return '#ff8c00';
    if (acc < 65) return '#ffd700';
    if (acc < 75) return '#90ee90';
    return '#10b981';
  };

  // Helper function to get symbol icon
  const getSymbolIcon = (symbol) => {
    if (symbol === 'XAUUSD') return '🥇';
    return '💱';
  };

  // Show warning if not in Electron
  if (!isElectron) {
    return (
      <div className={styles.botControls}>
        <div className={styles.errorPanel}>
          <h3>⚠️ Electron Mode Required</h3>
          <p>This component requires the Electron app to run the bot locally.</p>
          <p>Please use the desktop application.</p>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.botControls}>
      {/* Header */}
      <div className={styles.header}>
        <div className={styles.titleSection}>
          <FontAwesomeIcon icon={faRobot} className={styles.icon} />
          <h2>Trading Bot</h2>
          {licenseStatus && (
            <span className={`${styles.badge} ${styles[`badge${licenseStatus.license_tier}`]}`}>
              <FontAwesomeIcon icon={faGem} />
              {getTierName()}
            </span>
          )}
        </div>
        <div className={styles.statusIndicator}>
          <div className={`${styles.statusDot} ${isRunning ? styles.running : styles.stopped}`} />
          <span>{isRunning ? 'Running' : 'Stopped'}</span>
        </div>
      </div>

      {/* Symbol Selection */}
      <div className={styles.section}>
        <h3>
          <FontAwesomeIcon icon={faChartLine} />
          Trading Symbols
        </h3>
        <div className={styles.symbolGrid}>
          {allSymbols.map((symbol) => {
            const isActive = activeSymbols.includes(symbol);
            const isAvailable = isSymbolAvailable(symbol);
            const params = adaptiveParams?.[symbol];

            return (
              <div
                key={symbol}
                className={`${styles.symbolCard} ${isActive ? styles.active : ''} ${!isAvailable ? styles.locked : ''}`}
                onClick={() => toggleSymbol(symbol)}
              >
                {!isAvailable && (
                  <div className={styles.lockOverlay}>
                    <FontAwesomeIcon icon={faLock} />
                  </div>
                )}
                <div className={styles.symbolHeader}>
                  <span className={styles.symbolIcon}>{getSymbolIcon(symbol)}</span>
                  <span className={styles.symbolName}>{symbol}</span>
                </div>
                {params && (
                  <div className={styles.stats}>
                    <div className={styles.statRow}>
                      <span>Accuracy:</span>
                      <span style={{ color: getAccuracyColor(params.accuracy * 100) }}>
                        {(params.accuracy * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className={styles.statRow}>
                      <span>Trades:</span>
                      <span>{params.total_trades}</span>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Auto-Trade Toggle */}
      <div className={styles.section}>
        <div className={styles.autoTradeToggle}>
          <label>
            <input
              type="checkbox"
              checked={autoTrade}
              onChange={toggleAutoTrade}
              disabled={isRunning}
            />
            <span>Auto-Execute Trades</span>
          </label>
          <p className={styles.help}>
            {autoTrade
              ? '✓ Bot will automatically execute trades'
              : '⚠️ Signals only mode (no trade execution)'}
          </p>
        </div>
      </div>

      {/* Control Buttons */}
      <div className={styles.controls}>
        {!isRunning ? (
          <GlowButton
            onClick={startBot}
            disabled={loading || activeSymbols.length === 0}
            className={styles.startButton}
          >
            <FontAwesomeIcon icon={faRobot} />
            {loading ? 'Starting...' : 'Start Bot'}
          </GlowButton>
        ) : (
          <button
            onClick={stopBot}
            disabled={loading}
            className={styles.stopButton}
          >
            <FontAwesomeIcon icon={faStop} />
            {loading ? 'Stopping...' : 'Stop Bot'}
          </button>
        )}
      </div>

      {/* Console Logs */}
      <div className={styles.section}>
        <div className={styles.consoleHeader}>
          <h3>
            <FontAwesomeIcon icon={faFileLines} />
            Console
          </h3>
          <button onClick={clearLogs} className={styles.clearButton}>
            <FontAwesomeIcon icon={faTrash} />
            Clear
          </button>
        </div>
        <div className={styles.console}>
          {consoleLogs.length === 0 ? (
            <div className={styles.emptyConsole}>
              <p>No logs yet. Start the bot to see activity.</p>
            </div>
          ) : (
            consoleLogs.map((log, i) => (
              <div key={i} className={`${styles.logLine} ${styles[`log${log.level}`]}`}>
                <span className={styles.timestamp}>
                  {new Date(log.timestamp).toLocaleTimeString()}
                </span>
                <span className={styles.message}>{log.message}</span>
              </div>
            ))
          )}
          <div ref={consoleEndRef} />
        </div>
      </div>
    </div>
  );
};

export default BotControls;

