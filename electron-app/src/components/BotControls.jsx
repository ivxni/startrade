import React, { useState, useEffect } from 'react';
import API from '../services/api';
import GlowButton from './GlowButton';
import styles from './BotControls.module.scss';

/**
 * Bot Controls Component
 * Manage trading bot start/stop, symbol selection, and adaptive parameters
 */
const BotControls = () => {
  const [isRunning, setIsRunning] = useState(false);
  const [symbols] = useState(['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']); // 24/7 TRADING! All 5 symbols
  const [activeSymbols, setActiveSymbols] = useState(['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']);
  const [hours, setHours] = useState(4);
  const [loading, setLoading] = useState(false);
  const [adaptiveParams, setAdaptiveParams] = useState({});

  const UPDATE_INTERVAL = 5000; // 5 seconds

  useEffect(() => {
    checkBotStatus();
    fetchAdaptiveParams();
    
    // Poll bot status and params every 5 seconds
    const interval = setInterval(() => {
      checkBotStatus();
      fetchAdaptiveParams();
    }, UPDATE_INTERVAL);
    
    // Cleanup on unmount
    return () => clearInterval(interval);
  }, []);

  /**
   * Check if bot is currently running
   */
  const checkBotStatus = async () => {
    try {
      const res = await API.Bot.getStatus();
      setIsRunning(res.data.running);
    } catch (error) {
      console.error('Error checking bot status:', error);
      setIsRunning(false);
    }
  };

  /**
   * Fetch adaptive parameters for all symbols
   */
  const fetchAdaptiveParams = async () => {
    try {
      const res = await API.Adaptive.getAllParams();
      setAdaptiveParams(res.data);
    } catch (error) {
      // Adaptive params not critical, just log
      console.log('Adaptive params not available');
    }
  };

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
        setIsRunning(true);
        alert(`✅ ${res.data.message}\nTrading ${activeSymbols.join(', ')}`);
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
        setIsRunning(false);
        alert(`✅ ${res.data.message}`);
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

  /**
   * Manually update adaptive parameters
   */
  const updateAdaptiveParams = async () => {
    setLoading(true);
    try {
      await API.Adaptive.updateParams();
      alert('Adaptive parameters updated successfully!');
      fetchAdaptiveParams();
    } catch (error) {
      alert(`Error updating params: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.botControls}>
      <h1>Bot Control</h1>

      {/* Bot Status */}
      <div className={styles.statusCard}>
        <div className={styles.statusHeader}>
          <h2>Status</h2>
          <div className={`${styles.statusIndicator} ${isRunning ? styles.running : styles.stopped}`}>
            <span className={styles.dot}></span>
            {isRunning ? 'Running' : 'Stopped'}
          </div>
        </div>
      </div>

      {/* Symbol Selection */}
      <div className={styles.controlCard}>
        <h2>Active Symbols</h2>
        <p className={styles.cardDescription}>Select which symbols to trade</p>
        
        <div className={styles.symbolGrid}>
          {symbols.map(symbol => {
            const params = adaptiveParams[symbol];
            const isEnabled = params?.enabled !== false;
            const isActive = activeSymbols.includes(symbol);
            
            // Calculate color based on accuracy
            const accuracy = params?.accuracy || 50;
            const getAccuracyColor = (acc) => {
              if (acc < 50) return '#d83b01'; // Red
              if (acc < 55) return '#ff8c00'; // Orange
              if (acc < 65) return '#ffd700'; // Yellow-Gold
              if (acc < 75) return '#90ee90'; // Light Green
              return '#10b981'; // Full Green (success)
            };
            
            return (
              <button
                key={symbol}
                className={`${styles.symbolChip} ${isActive ? styles.active : ''} ${!isEnabled ? styles.disabled : ''}`}
                onClick={() => toggleSymbol(symbol)}
                disabled={!isEnabled}
              >
                <div className={styles.symbolName}>{symbol}</div>
                {params && (
                  <div className={styles.symbolStats}>
                    <span>Trades: {params.total_trades || 0}</span>
                    <span 
                      className={styles.accuracyStat}
                      style={{ color: getAccuracyColor(accuracy) }}
                    >
                      {accuracy.toFixed(0)}% Acc
                    </span>
                  </div>
                )}
                {!isEnabled && <div className={styles.symbolDisabledBadge}>DISABLED</div>}
              </button>
            );
          })}
        </div>
      </div>

      {/* Duration */}
      <div className={styles.controlCard}>
        <h2>Trading Duration</h2>
        <p className={styles.cardDescription}>How many hours should the bot run?</p>
        
        <div className={styles.durationControl}>
          <input
            type="range"
            min="1"
            max="24"
            value={hours}
            onChange={(e) => setHours(parseInt(e.target.value))}
            disabled={isRunning}
          />
          <div className={styles.durationValue}>{hours} hours</div>
        </div>
      </div>

      {/* Actions */}
      <div className={`${styles.controlCard} ${styles.actions}`}>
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

        <button
          className={`${styles.btn} ${styles.btnSecondary}`}
          onClick={updateAdaptiveParams}
          disabled={loading}
        >
          🧠 Update Adaptive Parameters
        </button>
      </div>

      {/* Adaptive Parameters Display */}
      <div className={styles.controlCard}>
        <h2>Adaptive Parameters</h2>
        <p className={styles.cardDescription}>AI-learned parameters for each symbol</p>
        
        <div className={styles.paramsGrid}>
          {Object.entries(adaptiveParams).map(([symbol, params]) => (
            <div key={symbol} className={styles.paramCard}>
              <h3>{symbol}</h3>
              <div className={styles.paramItems}>
                <div className={styles.paramItem}>
                  <span className={styles.paramLabel}>Min Confidence:</span>
                  <span className={styles.paramValue}>{(params.min_confidence * 100).toFixed(0)}%</span>
                </div>
                <div className={styles.paramItem}>
                  <span className={styles.paramLabel}>Position Size:</span>
                  <span className={styles.paramValue}>{params.position_size_multiplier.toFixed(2)}x</span>
                </div>
                <div className={styles.paramItem}>
                  <span className={styles.paramLabel}>Max Risk:</span>
                  <span className={styles.paramValue}>{params.max_risk_pct.toFixed(1)}%</span>
                </div>
                <div className={styles.paramItem}>
                  <span className={styles.paramLabel}>Status:</span>
                  <span className={`${styles.paramValue} ${params.enabled ? styles.enabled : styles.disabled}`}>
                    {params.enabled ? '✓ Enabled' : '✗ Disabled'}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default BotControls;
