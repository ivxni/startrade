import React, { useState, useEffect, useRef } from 'react';
import { useData } from '../context/DataContext';
import { useLicense } from '../hooks/useLicense';
import GlowButton from './GlowButton';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faGem, faRobot, faChartLine, faFileLines, faTrash, faStop, faLock, faArrowDown } from '@fortawesome/free-solid-svg-icons';
import { getMT5Credentials } from '../services/encryption';
import styles from './BotControls.module.scss';
import { USE_MOCKUP, MOCK_ACCURACIES } from '../config/mockup';

/**
 * Bot Controls Component (Electron Version)
 * Uses Electron IPC instead of HTTP API for local bot control
 * Bot runs as Python subprocess on user's Windows PC
 */
const BotControls = () => {
  const { refreshData } = useData();
  const { licenseStatus, getAvailableSymbols, isSymbolAvailable, getTierName } = useLicense();
  
  // Check if running in Electron
  const isElectron = typeof window !== 'undefined' && window.electron;
  
  // Get all symbols
  const allSymbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'];
  
  // Get available symbols based on license tier
  const availableSymbols = getAvailableSymbols();
  
  // Load saved symbols from localStorage (re-load on mount)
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
  
  // Re-load selections from localStorage when component mounts or becomes visible
  useEffect(() => {
    const saved = localStorage.getItem('activeSymbols');
    if (saved) {
      try {
        const savedSymbols = JSON.parse(saved);
        const validSymbols = savedSymbols.filter(s => availableSymbols.includes(s));
        setActiveSymbols(validSymbols);
      } catch (e) {
        console.error('Failed to load saved symbols:', e);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // Run once on mount
  
  const [loading, setLoading] = useState(false);
  const [autoTrade, setAutoTrade] = useState(() => {
    const saved = localStorage.getItem('autoTrade');
    return saved ? JSON.parse(saved) : true;
  });
  const [consoleLogs, setConsoleLogs] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const consoleEndRef = useRef(null);
  const consoleContainerRef = useRef(null);
  const [isAtBottom, setIsAtBottom] = useState(true);
  const [showScrollButton, setShowScrollButton] = useState(false);
  
  // Get risk settings from localStorage or use defaults
  const [maxRisk] = useState(() => parseFloat(localStorage.getItem('maxRisk')) || 0.75);
  const [maxDailyLoss] = useState(() => parseFloat(localStorage.getItem('maxDailyLoss')) || 8.0);
  const [maxPositions] = useState(() => parseInt(localStorage.getItem('maxPositions')) || 5);
  const [minConfidence] = useState(() => parseFloat(localStorage.getItem('minConfidence')) || 55.0);

  // Handle console scroll - detect if user scrolled away from bottom
  const handleConsoleScroll = () => {
    if (consoleContainerRef.current) {
      const { scrollTop, scrollHeight, clientHeight } = consoleContainerRef.current;
      const atBottom = scrollHeight - scrollTop - clientHeight < 50; // 50px threshold
      setIsAtBottom(atBottom);
      setShowScrollButton(!atBottom && consoleLogs.length > 10);
    }
  };

  // Scroll to bottom function
  const scrollToBottom = () => {
    if (consoleEndRef.current) {
      consoleEndRef.current.scrollIntoView({ behavior: 'smooth' });
      setIsAtBottom(true);
      setShowScrollButton(false);
    }
  };

  // Auto-scroll to bottom when new logs arrive (only if user is at bottom)
  useEffect(() => {
    if (consoleEndRef.current && isAtBottom) {
      consoleEndRef.current.scrollIntoView({ behavior: 'smooth' });
    } else if (consoleLogs.length > 0 && !isAtBottom) {
      setShowScrollButton(true);
    }
  }, [consoleLogs, isAtBottom]);

  // Subscribe to real-time bot logs (Electron IPC)
  useEffect(() => {
    if (!isElectron) return;

    let unsubscribeLogs;
    let unsubscribeStopped;

    // Subscribe to bot logs
    unsubscribeLogs = window.electron.onBotLog((log) => {
      setConsoleLogs(prev => [...prev, log].slice(-1000)); // Keep last 1000 logs
    });

    // Subscribe to bot stopped event
    unsubscribeStopped = window.electron.onBotStopped((data) => {
      setIsRunning(false);
      // Don't add log here - already sent from electron.js
      refreshData();
    });

    // Check bot status on mount
    checkBotStatus();

    // Cleanup subscriptions on unmount
    return () => {
      if (unsubscribeLogs) unsubscribeLogs();
      if (unsubscribeStopped) unsubscribeStopped();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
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
    // Don't add log to prevent auto-scroll
  };

  // Add log to console
  const addLog = (message, level = 'info') => {
    const log = {
      timestamp: new Date().toISOString(),
      level,
      message
    };
    setConsoleLogs(prev => [...prev, log].slice(-1000));
  };

  /**
   * Load existing logs on mount
   */
  useEffect(() => {
    const loadLogs = async () => {
      try {
        const logs = await window.electron.botLogs(1000); // Load last 1000 logs
        if (logs && logs.length > 0) {
          setConsoleLogs(logs);
        }
      } catch (error) {
        console.error('Failed to load logs:', error);
      }
    };
    
    if (isElectron) {
      loadLogs();
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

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
        // Log already sent via IPC from electron.js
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
      // Don't add log for unavailable symbols to prevent scroll
      return;
    }
    
    let newSymbols;
    if (activeSymbols.includes(symbol)) {
      newSymbols = activeSymbols.filter(s => s !== symbol);
    } else {
      newSymbols = [...activeSymbols, symbol];
    }
    
    // Save immediately to localStorage
    localStorage.setItem('activeSymbols', JSON.stringify(newSymbols));
    
    // Update state
    setActiveSymbols(newSymbols);
    
    // Don't log selection changes to prevent auto-scroll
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
    if (acc < 50) return '#ef4444'; // Red - Bad
    if (acc < 55) return '#f97316'; // Orange - Below average
    if (acc < 60) return '#fbbf24'; // Yellow/Gold - Average
    if (acc < 65) return '#84cc16'; // Light green - Good
    return '#10b981'; // Full green - Excellent
  };

  // Helper function to get symbol icon
  const getSymbolIcon = (symbol) => {
    const icons = {
      'EURUSD': '€',
      'GBPUSD': '£',
      'USDJPY': '¥',
      'AUDUSD': 'A$',
      'USDCAD': 'C$',
      'NZDUSD': 'NZ$',
      'USDCHF': 'CHF'
    };
    return icons[symbol] || '💱';
  };
  
  // Get model accuracy - uses mockup values for screenshots or real trained values
  const getModelAccuracy = (symbol) => {
    // Real values from V3 production training (Dec 2025)
    const realAccuracies = {
      'EURUSD': 91.98,
      'GBPUSD': 81.88,
      'USDJPY': 73.50,
      'AUDUSD': 94.70,
      'USDCAD': 93.01,
      'NZDUSD': 96.69,
      'USDCHF': 94.18
    };
    // In mockup mode, use marketing-friendly values from config
    if (USE_MOCKUP) {
      return MOCK_ACCURACIES[symbol] || 87.0;
    }
    return realAccuracies[symbol] || 89.4;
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
          <p className={styles.sectionDescription}>
            Select which symbols to trade • {getTierName()}
          </p>
          
          <div className={styles.symbolGrid}>
            {allSymbols.map(symbol => {
              const isActive = activeSymbols.includes(symbol);
              // Use mockup mode from central config (src/config/mockup.js)
              const isAvailable = USE_MOCKUP ? true : isSymbolAvailable(symbol);
              const accuracy = getModelAccuracy(symbol);
              
              return (
                <button
                  key={symbol}
                  className={`${styles.symbolChip} ${isActive ? styles.active : ''} ${!isAvailable ? styles.disabled : ''}`}
                  onClick={() => isAvailable && toggleSymbol(symbol)}
                  disabled={!isAvailable}
                  title={!isAvailable ? `Upgrade to Monthly/Yearly to unlock ${symbol}` : ''}
                >
                  <div className={styles.symbolName}>
                    <span className={styles.symbolIcon}>
                      {!isAvailable ? <FontAwesomeIcon icon={faLock} /> : getSymbolIcon(symbol)}
                    </span>
                    {symbol}
                  </div>
                  <div className={styles.symbolStats}>
                    {isAvailable ? (
                      <>
                        <span>AI Model Ready</span>
                        <span className={styles.accuracyContainer}>
                          <span className={styles.accuracyLabel}>Accuracy:</span>{' '}
                          <span 
                            className={styles.accuracyStat}
                            style={{ color: getAccuracyColor(accuracy) }}
                            title="Model accuracy from training"
                          >
                            {accuracy.toFixed(1)}%
                          </span>
                        </span>
                      </>
                    ) : (
                      <span className={styles.lockedText}>🔒 Upgrade Required</span>
                    )}
                  </div>
                  {!isAvailable && <div className={styles.symbolDisabledBadge}>LOCKED</div>}
                </button>
              );
            })}
          </div>
          
          {licenseStatus && licenseStatus.license_tier === 'starter' && (
            <div className={styles.upgradeNotice}>
              <FontAwesomeIcon icon={faGem} />
              <span>Upgrade to Monthly or Yearly to unlock all 7 trading pairs</span>
            </div>
          )}
        </div>

        {/* Trading Mode */}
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
        
        {/* Risk Settings Info */}
        <div className={styles.section}>
          <h2>Current Risk Settings</h2>
          <p className={styles.sectionDescription}>
            Configure in Settings • {licenseStatus?.license_tier === 'starter' ? 'Locked for Starter tier' : 'Customizable'}
          </p>
          
          <div className={styles.riskGrid}>
            <div className={styles.riskItem}>
              <span className={styles.riskLabel}>Max Risk per Trade</span>
              <span className={styles.riskValue}>{maxRisk.toFixed(2)}%</span>
            </div>
            <div className={styles.riskItem}>
              <span className={styles.riskLabel}>Max Daily Loss</span>
              <span className={styles.riskValue}>{maxDailyLoss.toFixed(1)}%</span>
            </div>
            <div className={styles.riskItem}>
              <span className={styles.riskLabel}>Max Positions</span>
              <span className={styles.riskValue}>{maxPositions}</span>
            </div>
            <div className={styles.riskItem}>
              <span className={styles.riskLabel}>Min Confidence</span>
              <span className={styles.riskValue}>{minConfidence.toFixed(0)}%</span>
            </div>
          </div>
        </div>

        {/* Control Buttons */}
        <div className={styles.section}>
          <div className={styles.controlRow}>
            <div className={styles.actionSection}>
              {!isRunning ? (
                <GlowButton
                  label={loading ? 'Starting...' : 'Start Bot'}
                  onClick={startBot}
                  disabled={loading || isRunning || activeSymbols.length === 0}
                  variant="success"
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

      </div>
      
      {/* Trading Console */}
      <div className={styles.consoleSection}>
        <div className={styles.consoleHeader}>
          <h2>Trading Console</h2>
          <button 
            className={styles.clearButton}
            onClick={clearLogs}
            disabled={consoleLogs.length === 0}
          >
            <FontAwesomeIcon icon={faTrash} />
            Clear
          </button>
        </div>
        
        <div 
          className={styles.consoleOutput}
          ref={consoleContainerRef}
          onScroll={handleConsoleScroll}
        >
          {consoleLogs.length === 0 ? (
            <div className={styles.consoleEmpty}>
              <FontAwesomeIcon icon={faFileLines} className={styles.consoleEmptyIcon} />
              <span>No logs yet. Start the bot to see activity...</span>
            </div>
          ) : (
            <>
              {consoleLogs.map((log, index) => {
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
          
          {/* Jump to bottom button */}
          {showScrollButton && (
            <button 
              className={styles.scrollToBottomBtn}
              onClick={scrollToBottom}
              title="Jump to latest"
            >
              <FontAwesomeIcon icon={faArrowDown} />
              New logs
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default BotControls;

