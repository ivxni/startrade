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
  faMicrochip,
  faLock,
  faGem
} from '@fortawesome/free-solid-svg-icons';
import { useLicense } from '../hooks/useLicense';
import { 
  storeMT5Credentials, 
  getMT5Credentials, 
  storeRiskSettings, 
  getRiskSettings 
} from '../services/encryption';
import styles from './Settings.module.scss';

/**
 * Settings Component
 * Customer-ready settings for MT5 connection and risk management
 * APIs are handled server-side
 */
const Settings = () => {
  const { canCustomizeRiskSettings, getRiskRestrictionMessage, getTierName } = useLicense();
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
  const [saveSuccess, setSaveSuccess] = useState(false);
  
  const canEditRisk = canCustomizeRiskSettings();
  const riskRestrictionMsg = getRiskRestrictionMessage();
  
  // Load settings on component mount
  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      // Load MT5 credentials from encrypted localStorage
      const mt5Creds = getMT5Credentials();
      if (mt5Creds) {
        setMt5Account(mt5Creds.account || '');
        setMt5Server(mt5Creds.server || '');
        setMt5Password(mt5Creds.password || '');
        setConnectionStatus('connected');
      }

      // Load risk settings from encrypted localStorage
      const riskSettings = getRiskSettings();
      if (riskSettings) {
        setMaxRiskPerTrade(riskSettings.max_risk_per_trade?.toString() || '0.75');
        setMaxDailyLoss(riskSettings.max_daily_loss?.toString() || '8.0');
        setMaxPositions(riskSettings.max_positions?.toString() || '5');
        setMinConfidence(riskSettings.min_confidence?.toString() || '40');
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
      // Check if we're in Electron environment
      if (!window.electron) {
        setConnectionStatus('error');
        setMessage('❌ MT5 is only available in the desktop app!');
        setLoading(false);
        return;
      }

      // Save credentials locally first
      const credentials = {
        account: String(mt5Account).trim(),
        password: String(mt5Password).trim(),
        server: String(mt5Server).trim(),
      };

      const saveResult = storeMT5Credentials(credentials);
      
      if (!saveResult.success) {
        setConnectionStatus('error');
        setMessage(`❌ Failed to save credentials: ${saveResult.error}`);
        setLoading(false);
        return;
      }

      // Test actual MT5 connection (only works in dev mode with Python)
      try {
        const accountInfo = await window.electron.mt5GetAccountInfo(credentials);
        
        // Check if this is production mode (test not available)
        if (accountInfo && accountInfo.isProduction) {
          setConnectionStatus('connected');
          setMessage('✅ MT5 credentials saved! Connection will be verified when you start the trading bot.');
          return;
        }
        
        // Check for errors in response
        if (accountInfo && accountInfo.error) {
          setConnectionStatus('error');
          setMessage(`❌ ${accountInfo.error}`);
          return;
        }
        
        // Success - show balance
        if (accountInfo && accountInfo.balance !== undefined) {
          setConnectionStatus('connected');
          setMessage(`✅ MT5 Connected! Balance: $${accountInfo.balance.toFixed(2)} | Equity: $${accountInfo.equity?.toFixed(2) || '0.00'}`);
        } else {
          setConnectionStatus('error');
          setMessage('❌ Failed to connect to MT5. Check your credentials and ensure MT5 is running.');
        }
      } catch (error) {
        console.error('[SETTINGS] Test connection error:', error);
        setConnectionStatus('error');
        setMessage(`❌ Connection test failed: ${error.message || 'Unknown error'}. Ensure MT5 is installed and running.`);
      }
      
    } catch (error) {
      setConnectionStatus('error');
      let errorMsg = 'Failed to save credentials';
      
      if (error?.message) {
        errorMsg = error.message;
      }
      
      console.error('Connection Error:', errorMsg);
      setMessage(`❌ ${errorMsg}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    setLoading(true);
    setMessage('');
    
    try {
      // Save MT5 credentials LOCALLY (encrypted in localStorage)
      const mt5CredsResult = storeMT5Credentials({
        account: mt5Account,
        server: mt5Server,
        password: mt5Password,
      });

      if (!mt5CredsResult.success) {
        let errorMsg = 'Failed to save MT5 credentials';
        if (mt5CredsResult.error) {
          errorMsg = typeof mt5CredsResult.error === 'string' 
            ? mt5CredsResult.error 
            : JSON.stringify(mt5CredsResult.error);
        }
        console.error('MT5 Save Error:', errorMsg);
        setMessage(`❌ ${errorMsg}`);
        setLoading(false);
        return;
      }

      // Save risk settings LOCALLY (encrypted)
      const riskSettingsResult = storeRiskSettings({
        max_risk_per_trade: parseFloat(maxRiskPerTrade),
        max_daily_loss: parseFloat(maxDailyLoss),
        max_positions: parseInt(maxPositions),
        min_confidence: parseFloat(minConfidence),
      });

      if (!riskSettingsResult.success) {
        let errorMsg = 'Failed to save risk settings';
        if (riskSettingsResult.error) {
          errorMsg = typeof riskSettingsResult.error === 'string' 
            ? riskSettingsResult.error 
            : JSON.stringify(riskSettingsResult.error);
        }
        console.error('Risk Save Error:', errorMsg);
        setMessage(`❌ ${errorMsg}`);
        setLoading(false);
        return;
      }
      
      // Also store in plain localStorage for bot to read easily
      localStorage.setItem('maxRisk', maxRiskPerTrade);
      localStorage.setItem('maxDailyLoss', maxDailyLoss);
      localStorage.setItem('maxPositions', maxPositions);
      localStorage.setItem('minConfidence', minConfidence);

      setMessage('✅ Settings saved locally (encrypted)!');
      setConnectionStatus('connected');
      
      // Trigger success animation
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 2000);
    } catch (error) {
      console.error('Failed to save settings:', error);
      const errorMsg = error?.message || String(error) || 'Unknown error';
      setMessage(`❌ Failed to save settings: ${errorMsg}`);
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
    
    // Save defaults to localStorage immediately
    const defaultRisk = {
      max_risk_per_trade: 0.75,
      max_daily_loss: 8.0,
      max_positions: 5,
      min_confidence: 40,
    };
    storeRiskSettings(defaultRisk);
    localStorage.setItem('maxRisk', '0.75');
    localStorage.setItem('maxDailyLoss', '8.0');
    localStorage.setItem('maxPositions', '5');
    localStorage.setItem('minConfidence', '40');
    
    setMessage('✅ Reset to default values');
  };

  // Format message for display (ensure it's always a string)
  const getMessageText = () => {
    if (!message) return '';
    if (typeof message === 'string') return message;
    return String(message);
  };

  const messageText = getMessageText();

  return (
    <div className={styles.settings}>
      <div className={styles.settingsHeader}>
        <h1>Settings</h1>
        <p className={styles.subtitle}>Configure your trading bot</p>
      </div>

      {/* MT5 Connection */}
      <div className={styles.settingsCard}>
        <div className={styles.cardHeader}>
          <div>
            <h2>MT5 Connection</h2>
            <p className={styles.cardDescription}>Connect your MetaTrader 5 account</p>
          </div>
          {/* Status Badge - nur hier anzeigen */}
          {messageText && messageText.includes('✅') && (
            <div className={styles.statusBadge}>
              <FontAwesomeIcon icon={faCheckCircle} />
              <span>Connected</span>
            </div>
          )}
          {messageText && messageText.includes('❌') && (
            <div className={styles.statusBadge} style={{background: 'rgba(216, 59, 1, 0.15)', color: '#d83b01', borderColor: 'rgba(216, 59, 1, 0.4)'}}>
              <FontAwesomeIcon icon={faExclamationTriangle} />
              <span>{String(messageText).replace('❌ ', '').substring(0, 50)}</span>
            </div>
          )}
          {!messageText && connectionStatus === 'connected' && (
            <div className={styles.statusBadge}>
              <FontAwesomeIcon icon={faCheckCircle} />
              <span>Connected</span>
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
              placeholder="e.g., 12345678"
            />
          </div>

          <div className={styles.formGroup}>
            <label className={styles.formLabel}>Server</label>
            <input
              type="text"
              className={styles.formInput}
              value={mt5Server}
              onChange={(e) => setMt5Server(e.target.value)}
              placeholder="e.g., YourBroker-Demo"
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
          <span className={styles.formHint}>Your password is encrypted and stored locally on your device</span>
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
        <h2>
          Risk Management
          {!canEditRisk && (
            <span className={styles.lockedBadge}>
              <FontAwesomeIcon icon={faLock} /> Locked ({getTierName()})
            </span>
          )}
        </h2>
        <p className={styles.cardDescription}>
          Control how much the bot risks per trade
          {!canEditRisk && ' • Default settings'}
        </p>
        
        {!canEditRisk && riskRestrictionMsg && (
          <div className={styles.restrictionNotice}>
            <FontAwesomeIcon icon={faGem} />
            <span>{riskRestrictionMsg}</span>
          </div>
        )}
        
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
              onChange={(e) => canEditRisk && setMaxRiskPerTrade(e.target.value)}
              min="0.25"
              max="5"
              step="0.25"
              disabled={!canEditRisk}
              style={{ opacity: canEditRisk ? 1 : 0.5, cursor: canEditRisk ? 'pointer' : 'not-allowed' }}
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
              onChange={(e) => canEditRisk && setMaxDailyLoss(e.target.value)}
              min="3"
              max="20"
              step="0.5"
              disabled={!canEditRisk}
              style={{ opacity: canEditRisk ? 1 : 0.5, cursor: canEditRisk ? 'pointer' : 'not-allowed' }}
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
              onChange={(e) => canEditRisk && setMaxPositions(e.target.value)}
              min="1"
              max="10"
              step="1"
              disabled={!canEditRisk}
              style={{ opacity: canEditRisk ? 1 : 0.5, cursor: canEditRisk ? 'pointer' : 'not-allowed' }}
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
              onChange={(e) => canEditRisk && setMinConfidence(e.target.value)}
              min="30"
              max="80"
              step="5"
              disabled={!canEditRisk}
              style={{ opacity: canEditRisk ? 1 : 0.5, cursor: canEditRisk ? 'pointer' : 'not-allowed' }}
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
        <button 
          className={`${styles.btn} ${styles.btnPrimary} ${saveSuccess ? styles.btnSuccess : ''}`}
          onClick={handleSave}
          disabled={loading || saveSuccess}
        >
          {loading ? "Saving..." : saveSuccess ? "✓ Saved!" : "Save Settings"}
        </button>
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
