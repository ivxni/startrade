import React, { useState } from 'react';
import { useData } from '../context/DataContext';
import API from '../services/api';
import GlowButton from './GlowButton';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faGem, faRobot, faChartLine, faFileLines, faTrash, faStop } from '@fortawesome/free-solid-svg-icons';
import { getMT5Credentials } from '../services/encryption';
import styles from './BotControls.module.scss';

/**
 * Bot Controls Component
 * Manage trading bot start/stop, symbol selection, and adaptive parameters
 */
const BotControls = () => {
  const { adaptiveParams, botStatus, refreshData } = useData();
  const [symbols] = useState(['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']); // 24/7 TRADING! All 7 symbols
  
  // Load saved symbols from localStorage or use default
  const [activeSymbols, setActiveSymbols] = useState(() => {
    const saved = localStorage.getItem('activeSymbols');
    if (saved) {
      try {
        return JSON.parse(saved);
      } catch (e) {
        return ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD'];
      }
    }
    return ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD'];
  });
  
  const [hours, setHours] = useState(4);
  const [loading, setLoading] = useState(false);
  const [autoTrade, setAutoTrade] = useState(() => {
    const saved = localStorage.getItem('autoTrade');
    return saved ? JSON.parse(saved) : true; // Default: Auto-Trade enabled
  });
  const [consoleLogs, setConsoleLogs] = useState([]);
  const consoleEndRef = React.useRef(null);

  const isRunning = botStatus.running;

  // Auto-scroll to bottom when new logs arrive
  React.useEffect(() => {
    if (consoleEndRef.current) {
      consoleEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [consoleLogs]);

  // Poll for bot logs when bot is running
  React.useEffect(() => {
    let interval;
    
    if (isRunning) {
      // Fetch logs immediately
      fetchBotLogs();
      
      // Then fetch every 3 seconds
      interval = setInterval(fetchBotLogs, 3000);
    }
    
    return () => {
      if (interval) {
        clearInterval(interval);
      }
    };
  }, [isRunning]);

  const fetchBotLogs = async () => {
    try {
      const response = await API.Bot.getLogs(100);
      if (response.data.success && response.data.logs) {
        setConsoleLogs(response.data.logs);
      }
    } catch (error) {
      console.error('Failed to fetch bot logs:', error);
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
  const addLog = (message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString();
    setConsoleLogs(prev => [...prev, { timestamp, message, type }].slice(-50)); // Keep last 50 logs
  };

  /**
   * Start the trading bot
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
      const res = await API.Bot.start({
        mt5_credentials: mt5Creds, // Send credentials from localStorage
        symbols: activeSymbols,
        hours: hours,
        auto_execute: autoTrade
      });
      
      if (res.data.success) {
        addLog(`Bot started successfully - Running for ${hours}h`, 'success');
        refreshData();
      }
    } catch (error) {
      const errorMsg = error.response?.data?.detail || error.message || 'Unknown error';
      addLog(`Error: ${errorMsg}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Stop the trading bot
   */
  const stopBot = async () => {
    setLoading(true);
    addLog('Stopping bot...', 'info');
    
    try {
      const res = await API.Bot.stop();
      
      if (res.data.success) {
        addLog('Bot stopped successfully', 'success');
        refreshData();
      }
    } catch (error) {
      const errorMsg = error.response?.data?.detail || error.message || 'Unknown error';
      addLog(`Error: ${errorMsg}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Toggle symbol selection
   * @param {string} symbol - Symbol to toggle
   */
  const toggleSymbol = (symbol) => {
    let newSymbols;
    if (activeSymbols.includes(symbol)) {
      newSymbols = activeSymbols.filter(s => s !== symbol);
    } else {
      newSymbols = [...activeSymbols, symbol];
    }
    setActiveSymbols(newSymbols);
    // Save to localStorage
    localStorage.setItem('activeSymbols', JSON.stringify(newSymbols));
  };


  // Helper function for accuracy color
  const getAccuracyColor = (acc) => {
    if (acc < 50) return '#d83b01'; // Red
    if (acc < 55) return '#ff8c00'; // Orange
    if (acc < 65) return '#ffd700'; // Yellow-Gold
    if (acc < 75) return '#90ee90'; // Light Green
    return '#10b981'; // Full Green (success)
  };

  // Helper function to get symbol icon
  const getSymbolIcon = (symbol) => {
    if (symbol === 'XAUUSD') {
      return <FontAwesomeIcon icon={faGem} />;
    }
    
    const icons = {
      'EURUSD': '€',
      'GBPUSD': '£',
      'USDJPY': '¥',
      'AUDUSD': 'A$',
      'USDCAD': 'C$',
      'NZDUSD': 'NZ$'
    };
    return icons[symbol] || '$';
  };

  return (
    <div className={styles.botControls}>
      <div className={styles.header}>
        <h1>Bot Control</h1>
        <div className={`${styles.statusBadge} ${isRunning ? styles.running : styles.stopped}`}>
          <span className={styles.dot}></span>
          {isRunning ? 'Running' : 'Stopped'}
        </div>
      </div>

      {/* Main Control Container */}
      <div className={styles.mainControl}>
        {/* Active Symbols */}
        <div className={styles.section}>
          <h2>Active Symbols</h2>
          <p className={styles.sectionDescription}>Select which symbols to trade</p>
          
          <div className={styles.symbolGrid}>
            {symbols.map(symbol => {
              const params = adaptiveParams[symbol];
              const isEnabled = params?.enabled !== false;
              const isActive = activeSymbols.includes(symbol);
              const trades = params?.total_trades || 0;
              const accuracy = params?.accuracy || params?.win_rate || 0;
              
              return (
                <button
                  key={symbol}
                  className={`${styles.symbolChip} ${isActive ? styles.active : ''} ${!isEnabled ? styles.disabled : ''}`}
                  onClick={() => toggleSymbol(symbol)}
                  disabled={!isEnabled}
                >
                  <div className={styles.symbolName}>
                    <span className={styles.symbolIcon}>{getSymbolIcon(symbol)}</span>
                    {symbol}
                  </div>
                  <div className={styles.symbolStats}>
                    <span>{trades > 0 ? `${trades} trades` : 'No trades'}</span>
                    {accuracy > 0 && (
                      <span className={styles.accuracyContainer}>
                        <span className={styles.accuracyLabel}>Accuracy:</span>{' '}
                        <span 
                          className={styles.accuracyStat}
                          style={{ color: getAccuracyColor(accuracy) }}
                          title={trades > 0 ? 'Live accuracy from trades' : 'Model accuracy from training'}
                        >
                          {accuracy.toFixed(1)}%
                        </span>
                      </span>
                    )}
                  </div>
                  {!isEnabled && <div className={styles.symbolDisabledBadge}>DISABLED</div>}
                </button>
              );
            })}
          </div>
        </div>

        {/* Duration & Start/Stop */}
        <div className={styles.section}>
          <div className={styles.controlRow}>
            <div className={styles.durationSection}>
              <h2>Duration</h2>
              <div className={styles.durationControl}>
                <input
                  type="range"
                  min="1"
                  max="24"
                  value={hours}
                  onChange={(e) => setHours(parseInt(e.target.value))}
                  disabled={isRunning}
                />
                <div className={styles.durationValue}>{hours}h</div>
              </div>
            </div>

            <div className={styles.actionSection}>
              {!isRunning ? (
                <GlowButton
                  label={loading ? 'Starting...' : 'Start Bot'}
                  onClick={startBot}
                  disabled={loading || isRunning || activeSymbols.length === 0}
                />
              ) : (
                <button
                  className={`${styles.btn} ${styles.btnDanger}`}
                  onClick={stopBot}
                  disabled={loading}
                >
                  <FontAwesomeIcon icon={faStop} className={styles.btnIcon} />
                  {loading ? 'Stopping...' : 'Stop Bot'}
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Auto-Trade Toggle */}
        <div className={styles.section}>
          <h2>Trading Mode</h2>
          <p className={styles.sectionDescription}>
            Choose between automatic trading or signals only
          </p>
          
          <div className={styles.modeToggle}>
            <button
              className={`${styles.modeButton} ${autoTrade ? styles.active : ''}`}
              onClick={() => !autoTrade && toggleAutoTrade()}
              disabled={isRunning}
            >
              <span className={styles.modeIcon}>
                <FontAwesomeIcon icon={faRobot} />
              </span>
              <div className={styles.modeContent}>
                <span className={styles.modeTitle}>Auto-Trade</span>
                <span className={styles.modeDesc}>Execute trades automatically</span>
              </div>
            </button>
            
            <button
              className={`${styles.modeButton} ${!autoTrade ? styles.active : ''}`}
              onClick={() => autoTrade && toggleAutoTrade()}
              disabled={isRunning}
            >
              <span className={styles.modeIcon}>
                <FontAwesomeIcon icon={faChartLine} />
              </span>
              <div className={styles.modeContent}>
                <span className={styles.modeTitle}>Signals Only</span>
                <span className={styles.modeDesc}>Show signals without trading</span>
              </div>
            </button>
          </div>
        </div>
      </div>

      {/* Trading Console */}
      <div className={styles.consoleSection}>
        <div className={styles.consoleHeader}>
          <h2>Trading Console</h2>
          <button 
            className={styles.clearButton}
            onClick={() => setConsoleLogs([])}
            disabled={consoleLogs.length === 0}
          >
            <FontAwesomeIcon icon={faTrash} />
            Clear
          </button>
        </div>
        
        <div className={styles.consoleOutput}>
          {consoleLogs.length === 0 ? (
            <div className={styles.consoleEmpty}>
              <FontAwesomeIcon icon={faFileLines} className={styles.consoleEmptyIcon} />
              <span>No logs yet. Start the bot to see activity...</span>
            </div>
          ) : (
            <>
              {consoleLogs.map((log, index) => {
                // Format timestamp to show only time (HH:MM:SS)
                const time = log.timestamp ? new Date(log.timestamp).toLocaleTimeString() : '';
                
                return (
                  <div key={index} className={`${styles.consoleLog} ${styles[log.level]}`}>
                    <span className={styles.consoleTimestamp}>{time}</span>
                    <span className={styles.consoleMessage}>{log.message}</span>
                  </div>
                );
              })}
              <div ref={consoleEndRef} />
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default BotControls;
