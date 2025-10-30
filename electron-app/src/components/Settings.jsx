import React, { useState } from 'react';
import styles from './Settings.module.scss';

/**
 * Settings Component
 * Configure MT5 connection, risk management, API keys, and AI settings
 */
const Settings = () => {
  const [mt5Account, setMt5Account] = useState('702816');
  const [mt5Server, setMt5Server] = useState('BlackBullMarkets-Demo');
  const [tradingMode, setTradingMode] = useState('demo');
  
  const handleSave = () => {
    alert('Settings saved! (Note: This would update mt5_config.yaml in a real implementation)');
  };

  return (
    <div className={styles.settings}>
      <h1>Settings</h1>

      {/* MT5 Connection */}
      <div className={styles.settingsCard}>
        <h2>MT5 Connection</h2>
        <p className={styles.cardDescription}>MetaTrader 5 account settings</p>
        
        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Account Number</label>
          <input
            type="text"
            className={styles.formInput}
            value={mt5Account}
            onChange={(e) => setMt5Account(e.target.value)}
            placeholder="Enter MT5 account number"
          />
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Server</label>
          <input
            type="text"
            className={styles.formInput}
            value={mt5Server}
            onChange={(e) => setMt5Server(e.target.value)}
            placeholder="Enter MT5 server"
          />
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Password</label>
          <input
            type="password"
            className={styles.formInput}
            placeholder="Enter MT5 password"
          />
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Trading Mode</label>
          <div className={styles.toggleGroup}>
            <div className={styles.toggleLabel}>
              <span>Demo Account</span>
              <span>Safe for testing</span>
            </div>
            <div 
              className={`${styles.toggle} ${tradingMode === 'demo' ? styles.active : ''}`}
              onClick={() => setTradingMode(tradingMode === 'demo' ? 'live' : 'demo')}
            />
          </div>
          {tradingMode === 'live' && (
            <div className={`${styles.infoBox} ${styles.warning}`}>
              <p><strong>⚠️ Live Trading Enabled!</strong> Real money at risk.</p>
            </div>
          )}
        </div>
      </div>

      {/* Risk Management */}
      <div className={styles.settingsCard}>
        <h2>Risk Management</h2>
        <p className={styles.cardDescription}>Configure risk parameters</p>
        
        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Max Risk per Trade (%)</label>
          <input
            type="number"
            className={styles.formInput}
            defaultValue="4.0"
            min="0.5"
            max="10"
            step="0.5"
          />
          <span className={styles.formHint}>Recommended: 1-5%</span>
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Max Daily Loss (%)</label>
          <input
            type="number"
            className={styles.formInput}
            defaultValue="15.0"
            min="5"
            max="30"
            step="1"
          />
          <span className={styles.formHint}>Bot stops after reaching this limit</span>
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Max Positions</label>
          <input
            type="number"
            className={styles.formInput}
            defaultValue="5"
            min="1"
            max="10"
            step="1"
          />
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Min Confidence (%)</label>
          <input
            type="number"
            className={styles.formInput}
            defaultValue="50"
            min="40"
            max="80"
            step="5"
          />
          <span className={styles.formHint}>Higher = fewer but better trades</span>
        </div>
      </div>

      {/* API Keys */}
      <div className={styles.settingsCard}>
        <h2>API Keys</h2>
        <p className={styles.cardDescription}>External data sources</p>
        
        <div className={styles.formGroup}>
          <label className={styles.formLabel}>FRED API Key</label>
          <input
            type="text"
            className={styles.formInput}
            defaultValue="3f6f79f2788c8d1c39f91e8574cc6ac1"
            placeholder="Enter FRED API key"
          />
          <span className={styles.formHint}>For macroeconomic data</span>
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>NewsAPI Key</label>
          <input
            type="text"
            className={styles.formInput}
            defaultValue="e6498bc9d12948f49ef23747d684fe21"
            placeholder="Enter NewsAPI key"
          />
          <span className={styles.formHint}>For news sentiment analysis</span>
        </div>
      </div>

      {/* AI Settings */}
      <div className={styles.settingsCard}>
        <h2>AI Settings</h2>
        <p className={styles.cardDescription}>Machine learning configuration</p>
        
        <div className={styles.toggleGroup}>
          <div className={styles.toggleLabel}>
            <span>Adaptive Learning</span>
            <span>AI learns from trades</span>
          </div>
          <div className={`${styles.toggle} ${styles.active}`} />
        </div>

        <div className={styles.toggleGroup}>
          <div className={styles.toggleLabel}>
            <span>Reinforcement Learning</span>
            <span>Real-time optimization</span>
          </div>
          <div className={`${styles.toggle} ${styles.active}`} />
        </div>

        <div className={styles.toggleGroup}>
          <div className={styles.toggleLabel}>
            <span>V3 Ultimate Models</span>
            <span>Use latest trained models</span>
          </div>
          <div className={`${styles.toggle} ${styles.active}`} />
        </div>

        <div className={styles.toggleGroup}>
          <div className={styles.toggleLabel}>
            <span>Auto-disable Losing Symbols</span>
            <span>Disable underperforming pairs</span>
          </div>
          <div className={`${styles.toggle} ${styles.active}`} />
        </div>
      </div>

      {/* Actions */}
      <div className={styles.btnGroup}>
        <button className={`${styles.btn} ${styles.btnPrimary}`} onClick={handleSave}>
          💾 Save Settings
        </button>
        <button className={`${styles.btn} ${styles.btnSecondary}`}>
          ↺ Reset to Defaults
        </button>
      </div>

      {/* About */}
      <div className={styles.settingsCard}>
        <h2>About</h2>
        <div className={styles.infoBox}>
          <p><strong>StarTrade AI Trading Bot</strong></p>
          <p>Version 1.0.0 | © 2024 StarTrade</p>
          <br />
          <p>🤖 Self-Learning AI Trading System</p>
          <p>📊 Multi-Symbol Support (EURUSD, GBPUSD, USDJPY)</p>
          <p>🧠 Adaptive Parameters & Reinforcement Learning</p>
          <p>⚡ Real-time MT5 Integration</p>
        </div>
      </div>
    </div>
  );
};

export default Settings;
