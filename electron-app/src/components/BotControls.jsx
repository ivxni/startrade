import React, { useState } from 'react';
import { useData } from '../context/DataContext';
import API from '../services/api';
import GlowButton from './GlowButton';
import styles from './BotControls.module.scss';

/**
 * Bot Controls Component
 * Manage trading bot start/stop, symbol selection, and adaptive parameters
 */
const BotControls = () => {
  const { adaptiveParams, botStatus, refreshData } = useData();
  const [symbols] = useState(['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']); // 24/7 TRADING! All 5 symbols
  const [activeSymbols, setActiveSymbols] = useState(['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']);
  const [hours, setHours] = useState(4);
  const [loading, setLoading] = useState(false);

  const isRunning = botStatus.running;

  /**
   * Start the trading bot
   */
  const startBot = async () => {
    if (activeSymbols.length === 0) {
      alert('Please select at least one symbol to trade');
      return;
    }

    setLoading(true);
    try {
      const res = await API.Bot.start({
        symbols: activeSymbols,
        hours: hours
      });
      
      if (res.data.success) {
        alert(`✅ ${res.data.message}\nTrading ${activeSymbols.join(', ')}`);
        refreshData(); // Refresh all data after starting
      }
    } catch (error) {
      const errorMsg = error.response?.data?.detail || error.message || 'Unknown error';
      alert(`❌ Error starting bot: ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Stop the trading bot
   */
  const stopBot = async () => {
    setLoading(true);
    try {
      const res = await API.Bot.stop();
      
      if (res.data.success) {
        alert(`✅ ${res.data.message}`);
        refreshData(); // Refresh all data after stopping
      }
    } catch (error) {
      const errorMsg = error.response?.data?.detail || error.message || 'Unknown error';
      alert(`❌ Error stopping bot: ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Toggle symbol selection
   * @param {string} symbol - Symbol to toggle
   */
  const toggleSymbol = (symbol) => {
    if (activeSymbols.includes(symbol)) {
      setActiveSymbols(activeSymbols.filter(s => s !== symbol));
    } else {
      setActiveSymbols([...activeSymbols, symbol]);
    }
  };


  // Helper function for accuracy color
  const getAccuracyColor = (acc) => {
    if (acc < 50) return '#d83b01'; // Red
    if (acc < 55) return '#ff8c00'; // Orange
    if (acc < 65) return '#ffd700'; // Yellow-Gold
    if (acc < 75) return '#90ee90'; // Light Green
    return '#10b981'; // Full Green (success)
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
              
              // Show stats if we have params data
              const hasStats = params && (trades > 0 || accuracy > 0);
              
              return (
                <button
                  key={symbol}
                  className={`${styles.symbolChip} ${isActive ? styles.active : ''} ${!isEnabled ? styles.disabled : ''}`}
                  onClick={() => toggleSymbol(symbol)}
                  disabled={!isEnabled}
                >
                  <div className={styles.symbolName}>{symbol}</div>
                  {hasStats && (
                    <div className={styles.symbolStats}>
                      {trades > 0 && <span>{trades} trades</span>}
                      {accuracy > 0 && (
                        <span 
                          className={styles.accuracyStat}
                          style={{ color: getAccuracyColor(accuracy) }}
                        >
                          {accuracy.toFixed(0)}%
                        </span>
                      )}
                    </div>
                  )}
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
                  disabled={loading || activeSymbols.length === 0}
                />
              ) : (
                <button
                  className={`${styles.btn} ${styles.btnDanger}`}
                  onClick={stopBot}
                  disabled={loading}
                >
                  {loading ? 'Stopping...' : '■ Stop Bot'}
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BotControls;
