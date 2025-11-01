import React, { useState, useEffect } from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { 
  faCheckCircle, 
  faExclamationTriangle, 
  faBrain,
  faRobot,
  faChartLine,
  faBolt,
  faClock,
  faCoins,
  faMicrochip
} from '@fortawesome/free-solid-svg-icons';
import GlowButton from './GlowButton';
import API from '../services/api';
import styles from './Settings.module.scss';

/**
 * Settings Component
 * Customer-ready settings for MT5 connection and risk management
 * APIs are handled server-side
 */
const Settings = () => {
  const [mt5Account, setMt5Account] = useState('');
  const [mt5Password, setMt5Password] = useState('');
  const [mt5Server, setMt5Server] = useState('');
  const [maxRiskPerTrade, setMaxRiskPerTrade] = useState('0.75');
  const [maxDailyLoss, setMaxDailyLoss] = useState('8.0');
  const [maxPositions, setMaxPositions] = useState('5');
  const [minConfidence, setMinConfidence] = useState('40');
  const [connectionStatus, setConnectionStatus] = useState('disconnected'); // disconnected, connected, error
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  
  // Load settings on component mount
  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      // Load MT5 settings
      const mt5Response = await API.Account.getMT5Settings();
      if (mt5Response.data) {
        setMt5Account(mt5Response.data.mt5_account || '');
        setMt5Server(mt5Response.data.mt5_server || '');
        // Password is not returned for security
      }

      // Load risk settings
      const riskResponse = await API.Account.getRiskSettings();
      if (riskResponse.data) {
        setMaxRiskPerTrade(riskResponse.data.max_risk_per_trade.toString());
        setMaxDailyLoss(riskResponse.data.max_daily_loss.toString());
        setMaxPositions(riskResponse.data.max_positions.toString());
        setMinConfidence(riskResponse.data.min_confidence.toString());
      }
    } catch (error) {
      console.error('Failed to load settings:', error);
    }
  };
  
  const handleTestConnection = async () => {
    if (!mt5Account || !mt5Password || !mt5Server) {
      setMessage('❌ Please fill in all MT5 credentials');
      return;
    }

    setLoading(true);
    setMessage('');
    
    try {
      const response = await API.Account.testMT5Connection({
        mt5_account: mt5Account,
        mt5_password: mt5Password,
        mt5_server: mt5Server,
      });
      
      if (response.data.success) {
        setConnectionStatus('connected');
        setMessage('✅ Connection successful!');
      } else {
        setConnectionStatus('error');
        setMessage(`❌ ${response.data.message}`);
      }
    } catch (error) {
      setConnectionStatus('error');
      const errorMsg = error.response?.data?.detail || 'Connection failed';
      setMessage(`❌ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setLoading(true);
    setMessage('');
    
    try {
      // Save MT5 settings
      await API.Account.updateMT5Settings({
        mt5_account: mt5Account,
        mt5_password: mt5Password,
        mt5_server: mt5Server,
      });

      // Save risk settings
      await API.Account.updateRiskSettings({
        max_risk_per_trade: parseFloat(maxRiskPerTrade),
        max_daily_loss: parseFloat(maxDailyLoss),
        max_positions: parseInt(maxPositions),
        min_confidence: parseFloat(minConfidence),
      });

      setMessage('✅ Settings saved successfully!');
      setMt5Password(''); // Clear password after save
    } catch (error) {
      console.error('Failed to save settings:', error);
      setMessage('❌ Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    // Reset to defaults
    setMaxRiskPerTrade('0.75');
    setMaxDailyLoss('8.0');
    setMaxPositions('5');
    setMinConfidence('40');
    setMessage('Reset to default values');
  };

  return (
    <div className={styles.settings}>
      <div className={styles.settingsHeader}>
        <h1>Settings</h1>
        <p className={styles.subtitle}>Configure your trading bot</p>
      </div>

      {/* Success/Error Message (only for Save, not for Connection) */}
      {message && !message.includes('Connection') && (
        <div className={`${styles.messageBox} ${message.includes('❌') ? styles.error : styles.success}`}>
          <span>{message}</span>
        </div>
      )}

      {/* MT5 Connection */}
      <div className={styles.settingsCard}>
        <div className={styles.cardHeader}>
          <div>
            <h2>MT5 Connection</h2>
            <p className={styles.cardDescription}>Connect your MetaTrader 5 account</p>
          </div>
          {connectionStatus === 'connected' && (
            <div className={styles.statusBadge}>
              <FontAwesomeIcon icon={faCheckCircle} />
              <span>Connected</span>
            </div>
          )}
          {connectionStatus === 'error' && message && (
            <div className={styles.statusBadge} style={{background: 'rgba(216, 59, 1, 0.15)', color: '#d83b01', borderColor: 'rgba(216, 59, 1, 0.4)'}}>
              <FontAwesomeIcon icon={faExclamationTriangle} />
              <span>{message.replace('❌ ', '')}</span>
            </div>
          )}
        </div>
        
        <div className={styles.formRow}>
          <div className={styles.formGroup}>
            <label className={styles.formLabel}>Account Number</label>
            <input
              type="text"
              className={styles.formInput}
              value={mt5Account}
              onChange={(e) => setMt5Account(e.target.value)}
              placeholder="e.g., 702816"
            />
          </div>

          <div className={styles.formGroup}>
            <label className={styles.formLabel}>Server</label>
            <input
              type="text"
              className={styles.formInput}
              value={mt5Server}
              onChange={(e) => setMt5Server(e.target.value)}
              placeholder="e.g., BlackBullMarkets-Demo"
            />
          </div>
        </div>

        <div className={styles.formGroup}>
          <label className={styles.formLabel}>Password</label>
          <input
            type="password"
            className={styles.formInput}
            value={mt5Password}
            onChange={(e) => setMt5Password(e.target.value)}
            placeholder="Enter your MT5 password"
          />
          <span className={styles.formHint}>Your password is encrypted and stored securely</span>
        </div>

        <div className={`${styles.infoBox} ${styles.warning}`}>
          <FontAwesomeIcon icon={faExclamationTriangle} />
          <div>
            <strong>Live Trading Warning</strong>
            <p>Your MT5 credentials determine whether you're trading on a demo or live account. Always verify your account type before starting the bot.</p>
          </div>
        </div>

        <button 
          className={`${styles.btn} ${styles.btnSecondary}`} 
          onClick={handleTestConnection}
          disabled={loading}
        >
          {loading ? 'Testing...' : 'Test Connection'}
        </button>
      </div>

      {/* Risk Management */}
      <div className={styles.settingsCard}>
        <h2>Risk Management</h2>
        <p className={styles.cardDescription}>Control how much the bot risks per trade</p>
        
        <div className={styles.formRow}>
          <div className={styles.formGroup}>
            <label className={styles.formLabel}>
              Max Risk per Trade
              <span className={styles.labelBadge}>{maxRiskPerTrade}%</span>
            </label>
            <input
              type="range"
              className={styles.formSlider}
              value={maxRiskPerTrade}
              onChange={(e) => setMaxRiskPerTrade(e.target.value)}
              min="0.25"
              max="5"
              step="0.25"
            />
            <span className={styles.formHint}>Recommended: 0.5-2% for conservative trading</span>
          </div>

          <div className={styles.formGroup}>
            <label className={styles.formLabel}>
              Max Daily Loss
              <span className={styles.labelBadge}>{maxDailyLoss}%</span>
            </label>
            <input
              type="range"
              className={styles.formSlider}
              value={maxDailyLoss}
              onChange={(e) => setMaxDailyLoss(e.target.value)}
              min="3"
              max="20"
              step="0.5"
            />
            <span className={styles.formHint}>Bot stops trading after reaching this limit</span>
          </div>
        </div>

        <div className={styles.formRow}>
          <div className={styles.formGroup}>
            <label className={styles.formLabel}>
              Max Positions
              <span className={styles.labelBadge}>{maxPositions}</span>
            </label>
            <input
              type="range"
              className={styles.formSlider}
              value={maxPositions}
              onChange={(e) => setMaxPositions(e.target.value)}
              min="1"
              max="10"
              step="1"
            />
            <span className={styles.formHint}>Maximum concurrent open trades</span>
          </div>

          <div className={styles.formGroup}>
            <label className={styles.formLabel}>
              Min AI Confidence
              <span className={styles.labelBadge}>{minConfidence}%</span>
            </label>
            <input
              type="range"
              className={styles.formSlider}
              value={minConfidence}
              onChange={(e) => setMinConfidence(e.target.value)}
              min="30"
              max="80"
              step="5"
            />
            <span className={styles.formHint}>Higher = fewer but higher quality trades</span>
          </div>
        </div>
      </div>

      {/* Trading Preferences */}
      <div className={styles.settingsCard}>
        <h2>Trading Preferences</h2>
        <p className={styles.cardDescription}>Advanced settings powered by AI</p>
        
        <div className={styles.infoBox}>
          <FontAwesomeIcon icon={faCheckCircle} />
          <div className={styles.infoBoxContent}>
            <strong>AI Systems Active</strong>
            <p>All AI trading systems are optimized and running automatically.</p>
            <p>Our advanced algorithms handle market analysis, risk management, and adaptive learning for optimal performance.</p>
          </div>
        </div>

        <div className={styles.featuresList}>
          <div className={styles.featureItem}>
            <div className={styles.featureIcon}>
              <FontAwesomeIcon icon={faRobot} />
            </div>
            <div>
              <div className={styles.featureTitle}>Adaptive Learning</div>
              <div className={styles.featureDesc}>AI continuously learns from market behavior</div>
            </div>
          </div>

          <div className={styles.featureItem}>
            <div className={styles.featureIcon}>
              <FontAwesomeIcon icon={faBrain} />
            </div>
            <div>
              <div className={styles.featureTitle}>V3 Ultimate Models</div>
              <div className={styles.featureDesc}>Latest generation trading algorithms</div>
            </div>
          </div>

          <div className={styles.featureItem}>
            <div className={styles.featureIcon}>
              <FontAwesomeIcon icon={faChartLine} />
            </div>
            <div>
              <div className={styles.featureTitle}>Multi-Asset Analysis</div>
              <div className={styles.featureDesc}>Analyzes correlations across 5 currency pairs</div>
            </div>
          </div>

          <div className={styles.featureItem}>
            <div className={styles.featureIcon}>
              <FontAwesomeIcon icon={faBolt} />
            </div>
            <div>
              <div className={styles.featureTitle}>Real-time Optimization</div>
              <div className={styles.featureDesc}>Adjusts strategy based on market conditions</div>
            </div>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className={styles.actionButtons}>
        <GlowButton 
          label={loading ? "Saving..." : "Save Settings"} 
          onClick={handleSave}
          disabled={loading}
        />
        <button 
          className={`${styles.btn} ${styles.btnSecondary}`} 
          onClick={handleReset}
          disabled={loading}
        >
          Reset to Defaults
        </button>
      </div>

      {/* About */}
      <div className={`${styles.settingsCard} ${styles.aboutCard}`}>
        <div className={styles.aboutHeader}>
          <div>
            <h2>About StarTrade</h2>
            <p className={styles.aboutSubtitle}>AI-Powered Trading Bot</p>
          </div>
          <div className={styles.aboutVersion}>v1.0.0</div>
        </div>
        
        <div className={styles.aboutDivider}></div>
        
        <div className={styles.aboutFeatures}>
          <div className={styles.aboutFeature}>
            <div className={styles.aboutIcon}>
              <FontAwesomeIcon icon={faClock} />
            </div>
            <div className={styles.aboutFeatureContent}>
              <span className={styles.aboutFeatureLabel}>24/7 Trading</span>
              <span className={styles.aboutFeatureDesc}>Continuous market monitoring</span>
            </div>
          </div>
          
          <div className={styles.aboutFeature}>
            <div className={styles.aboutIcon}>
              <FontAwesomeIcon icon={faCoins} />
            </div>
            <div className={styles.aboutFeatureContent}>
              <span className={styles.aboutFeatureLabel}>5 Currency Pairs</span>
              <span className={styles.aboutFeatureDesc}>Diversified portfolio trading</span>
            </div>
          </div>
          
          <div className={styles.aboutFeature}>
            <div className={styles.aboutIcon}>
              <FontAwesomeIcon icon={faMicrochip} />
            </div>
            <div className={styles.aboutFeatureContent}>
              <span className={styles.aboutFeatureLabel}>AI Powered</span>
              <span className={styles.aboutFeatureDesc}>Advanced machine learning</span>
            </div>
          </div>
        </div>

        <div className={styles.aboutFooter}>
          <span>© 2025 WebLabs. All rights reserved.</span>
        </div>
      </div>
    </div>
  );
};

export default Settings;
