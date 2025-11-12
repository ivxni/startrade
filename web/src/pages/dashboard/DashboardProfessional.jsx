import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import styles from "./DashboardProfessional.module.scss";
import SEO from "../../components/seo/SEO";

const DashboardProfessional = () => {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [licenseStatus, setLicenseStatus] = useState(null);
  const [licenses, setLicenses] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [redeemKey, setRedeemKey] = useState("");
  const [isRedeeming, setIsRedeeming] = useState(false);
  const [redeemMessage, setRedeemMessage] = useState({ type: '', text: '' });
  const [copiedKey, setCopiedKey] = useState(null);
  const [showKeyHistory, setShowKeyHistory] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    const userStr = localStorage.getItem('user');
    
    if (!token || !userStr) {
      navigate('/login');
      return;
    }

    try {
      const userData = JSON.parse(userStr);
      setUser(userData);
    } catch (e) {
      console.error('Failed to parse user data');
    }

    fetchDashboardData(token);
  }, [navigate]);

  const fetchDashboardData = async (token) => {
    try {
      // Fetch license status
      const statusResponse = await fetch('http://localhost:8000/api/license/status', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (statusResponse.ok) {
        const statusData = await statusResponse.json();
        setLicenseStatus(statusData);
      }

      // Fetch license history
      const licensesResponse = await fetch('http://localhost:8000/api/licenses/my-licenses', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (licensesResponse.ok) {
        const licensesData = await licensesResponse.json();
        setLicenses(licensesData.sort((a, b) => new Date(b.created_at) - new Date(a.created_at)));
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRedeemKey = async () => {
    if (!redeemKey.trim()) {
      setRedeemMessage({ type: 'error', text: 'Please enter a license key' });
      return;
    }

    setIsRedeeming(true);
    setRedeemMessage({ type: '', text: '' });

    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch('http://localhost:8000/api/licenses/redeem', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ license_key: redeemKey.trim() })
      });

      const data = await response.json();

      if (response.ok) {
        setRedeemMessage({ 
          type: 'success', 
          text: `Success! ${data.duration_added_days} days added. Total: ${data.time_remaining_days} days` 
        });
        setRedeemKey("");
        fetchDashboardData(token);
      } else {
        setRedeemMessage({ type: 'error', text: data.detail || 'Failed to redeem key' });
      }
    } catch (error) {
      setRedeemMessage({ type: 'error', text: 'An error occurred. Please try again.' });
    } finally {
      setIsRedeeming(false);
    }
  };

  const handleCopyKey = (key) => {
    navigator.clipboard.writeText(key);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getTierDisplay = (tier) => {
    const tiers = {
      'starter': { name: 'Starter', pairs: '3 Pairs', color: '#8b5cf6' },
      'monthly': { name: 'Monthly', pairs: '7 Pairs', color: '#6366f1' },
      'yearly': { name: 'Yearly', pairs: '7 Pairs', color: '#3b82f6' },
      'none': { name: 'No License', pairs: '0 Pairs', color: '#71717a' }
    };
    return tiers[tier] || tiers['none'];
  };

  const getLicenseStatusDisplay = (license) => {
    if (!license.is_active) return { label: 'Inactive', color: '#71717a' };
    
    const expiryDate = new Date(license.expires_at);
    const now = new Date();
    const daysLeft = Math.ceil((expiryDate - now) / (1000 * 60 * 60 * 24));
    
    if (daysLeft < 0) return { label: 'Expired', color: '#ef4444' };
    if (daysLeft <= 7) return { label: `${daysLeft}d left`, color: '#f59e0b' };
    return { label: 'Active', color: '#10b981' };
  };

  if (isLoading) {
    return (
      <div className={styles.dashboard}>
        <div className={styles.loading}>
          <div className={styles.spinner}></div>
          <p>Loading Dashboard...</p>
        </div>
      </div>
    );
  }

  const tierInfo = getTierDisplay(licenseStatus?.license_tier || 'none');
  const isActive = licenseStatus?.license_active || false;
  const daysRemaining = licenseStatus?.days_remaining || 0;

  return (
    <div className={styles.dashboard}>
      <SEO 
        title="Dashboard - StarTrade AI"
        description="Manage your AI trading bot licenses and access trading tools."
        keywords="dashboard, trading bot, license management"
      />

      <div className={styles.container}>
        {/* Header */}
        <motion.div 
          className={styles.header}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div>
            <h1>Dashboard</h1>
            <p className={styles.subtitle}>Welcome back, {user?.name || user?.username || 'Trader'}</p>
          </div>
          <div className={styles.headerActions}>
            <button 
              className={styles.logoutBtn}
              onClick={handleLogout}
            >
              Logout
            </button>
          </div>
        </motion.div>

        {/* No Active License - Buy Now Banner */}
        {!isActive && (
          <motion.div 
            className={styles.buyLicenseBanner}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 }}
          >
            <div className={styles.bannerContent}>
              <div className={styles.bannerIcon}>🚀</div>
              <div className={styles.bannerText}>
                <h3>No Active License</h3>
                <p>Get started with StarTrade AI and unlock all trading features</p>
              </div>
            </div>
            <button 
              className={styles.buyNowBtn}
              onClick={() => navigate('/dashboard/pricing')}
            >
              Buy License Now
            </button>
          </motion.div>
        )}

        {/* Main Grid Layout */}
        <div className={styles.mainGrid}>
          {/* Left Column */}
          <div className={styles.leftColumn}>
            {/* License Status Card */}
            <motion.div 
              className={styles.licenseCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className={styles.licenseHeader}>
                <div>
                  <h2>License Status</h2>
                  <p>{tierInfo.name} Plan • {tierInfo.pairs}</p>
                </div>
                <div className={`${styles.statusBadge} ${isActive ? styles.active : styles.inactive}`}>
                  {isActive ? 'Active' : 'Inactive'}
                </div>
              </div>

              <div className={styles.licenseStats}>
                <div className={styles.stat}>
                  <span className={styles.statLabel}>Days Remaining</span>
                  <span className={styles.statValue}>{daysRemaining}</span>
                </div>
                <div className={styles.stat}>
                  <span className={styles.statLabel}>Expires</span>
                  <span className={styles.statValue}>
                    {licenseStatus?.license_expires_at ? formatDate(licenseStatus.license_expires_at) : '—'}
                  </span>
                </div>
                <div className={styles.stat}>
                  <span className={styles.statLabel}>Trading Pairs</span>
                  <span className={styles.statValue}>{tierInfo.pairs}</span>
                </div>
              </div>

              {daysRemaining <= 7 && isActive && (
                <div className={styles.warningBanner}>
                  Your license expires soon. Extend your subscription to continue trading.
                </div>
              )}
            </motion.div>

            {/* License Keys Management */}
            <motion.div 
              className={styles.keysManagementCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className={styles.keysHeader}>
                <h2>License Keys</h2>
                <button 
                  className={styles.toggleHistoryBtn}
                  onClick={() => setShowKeyHistory(!showKeyHistory)}
                >
                  {showKeyHistory ? 'Hide History' : `View History (${licenses.length})`}
                </button>
              </div>

              {/* Redeem Key Section */}
              <div className={styles.redeemSection}>
                <h3>Redeem New Key</h3>
                <p className={styles.redeemDesc}>Enter your license key to extend your subscription</p>
                
                <div className={styles.redeemInputGroup}>
                  <input
                    type="text"
                    className={styles.keyInput}
                    placeholder="STARTRADE-XXXX-XXXX-XXXX"
                    value={redeemKey}
                    onChange={(e) => setRedeemKey(e.target.value.toUpperCase())}
                    onKeyPress={(e) => e.key === 'Enter' && handleRedeemKey()}
                    disabled={isRedeeming}
                  />
                  <button
                    className={styles.redeemBtn}
                    onClick={handleRedeemKey}
                    disabled={isRedeeming || !redeemKey.trim()}
                  >
                    {isRedeeming ? 'Redeeming...' : 'Redeem'}
                  </button>
                </div>

                {redeemMessage.text && (
                  <div className={`${styles.redeemMessage} ${styles[redeemMessage.type]}`}>
                    {redeemMessage.text}
                  </div>
                )}
              </div>

              {/* Key History */}
              <AnimatePresence>
                {showKeyHistory && (
                  <motion.div 
                    className={styles.keyHistory}
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.3 }}
                  >
                    {licenses.length > 0 ? (
                      <div className={styles.keysList}>
                        {licenses.slice(0, 5).map((license) => {
                          const status = getLicenseStatusDisplay(license);
                          const tierDisplay = getTierDisplay(license.plan_type?.toLowerCase() || 'none');
                          
                          return (
                            <div key={license.id} className={styles.keyItem}>
                              <div className={styles.keyItemHeader}>
                                <span 
                                  className={styles.keyTierBadge}
                                  style={{ backgroundColor: `${tierDisplay.color}15`, color: tierDisplay.color }}
                                >
                                  {tierDisplay.name}
                                </span>
                                <span 
                                  className={styles.keyStatusBadge}
                                  style={{ color: status.color }}
                                >
                                  {status.label}
                                </span>
                              </div>
                              <div className={styles.keyItemBody}>
                                <code className={styles.keyCode}>{license.license_key}</code>
                                <button
                                  className={styles.copyKeyBtn}
                                  onClick={() => handleCopyKey(license.license_key)}
                                >
                                  {copiedKey === license.license_key ? '✓' : '📋'}
                                </button>
                              </div>
                              <div className={styles.keyItemFooter}>
                                <span>Purchased {formatDate(license.created_at)}</span>
                                <span>Expires {formatDate(license.expires_at)}</span>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    ) : (
                      <div className={styles.noKeys}>
                        <p>No license keys found. Purchase one to get started!</p>
                      </div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>

              <button 
                className={styles.buyMoreBtn}
                onClick={() => navigate('/dashboard/pricing')}
              >
                Buy More Licenses →
              </button>
            </motion.div>

            {/* Trading Pairs Info */}
            <motion.div 
              className={styles.tradingPairsCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
            >
              <h2>Available Trading Pairs</h2>
              <p className={styles.pairsSubtitle}>
                {licenseStatus?.license_tier === 'starter' 
                  ? '3 Major currency pairs available in your Starter plan'
                  : licenseStatus?.license_tier === 'monthly' || licenseStatus?.license_tier === 'yearly'
                  ? 'All 7 currency pairs available in your plan'
                  : 'Purchase a license to start trading'}
              </p>
              
              <div className={styles.pairsList}>
                {['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'].map((pair, index) => {
                  const isAvailable = 
                    licenseStatus?.license_tier === 'monthly' ||
                    licenseStatus?.license_tier === 'yearly' ||
                    (licenseStatus?.license_tier === 'starter' && index < 3);
                  
                  return (
                    <div 
                      key={pair}
                      className={`${styles.pairItem} ${isAvailable ? styles.available : styles.locked}`}
                    >
                      <span className={styles.pairName}>{pair}</span>
                      <span className={styles.pairStatus}>
                        {isAvailable ? 'Available' : 'Locked'}
                      </span>
                    </div>
                  );
                })}
              </div>
            </motion.div>
          </div>

          {/* Right Column */}
          <div className={styles.rightColumn}>
            {/* Download Bot Card */}
            <motion.div 
              className={styles.downloadCard}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <h3>Download Trading Bot</h3>
              <p>Get the latest version with all trained ML models included</p>
              
              <div className={styles.downloadFeatures}>
                <div className={styles.feature}>
                  <span className={styles.featureIcon}>✓</span>
                  <span>7 Trading Pairs</span>
                </div>
                <div className={styles.feature}>
                  <span className={styles.featureIcon}>✓</span>
                  <span>XGBoost Models</span>
                </div>
                <div className={styles.feature}>
                  <span className={styles.featureIcon}>✓</span>
                  <span>223 Features</span>
                </div>
                <div className={styles.feature}>
                  <span className={styles.featureIcon}>✓</span>
                  <span>61.4% Accuracy</span>
                </div>
              </div>

              <div className={styles.versionBadge}>
                <span>Version 2.1.0</span>
                <span className={styles.versionDot}>•</span>
                <span>Latest</span>
              </div>

              <button 
                className={styles.downloadBtn}
                onClick={() => window.open('http://localhost:8000/api/download/bot', '_blank')}
              >
                Download Now
              </button>
            </motion.div>

            {/* Documentation Card */}
            <motion.div 
              className={styles.documentationCard}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.25 }}
            >
              <div className={styles.docsHeader}>
                <div className={styles.docsIcon}>
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                  </svg>
                </div>
                <h3>Documentation</h3>
              </div>
              
              <p className={styles.docsDesc}>
                Learn everything you need to know to get started and optimize your bot
              </p>

              <div className={styles.docsList}>
                <div className={styles.docItem}>
                  <span className={styles.docNumber}>01</span>
                  <div>
                    <h4>Quick Start Guide</h4>
                    <p>Setup in 5 minutes</p>
                  </div>
                </div>
                <div className={styles.docItem}>
                  <span className={styles.docNumber}>02</span>
                  <div>
                    <h4>MT5 Integration</h4>
                    <p>Connect your broker</p>
                  </div>
                </div>
                <div className={styles.docItem}>
                  <span className={styles.docNumber}>03</span>
                  <div>
                    <h4>Risk Management</h4>
                    <p>Optimize settings</p>
                  </div>
                </div>
                <div className={styles.docItem}>
                  <span className={styles.docNumber}>04</span>
                  <div>
                    <h4>Troubleshooting</h4>
                    <p>Common issues</p>
                  </div>
                </div>
              </div>

              <button className={styles.docsBtn}>
                View All Docs →
              </button>
            </motion.div>

            {/* Support Card */}
            <motion.div 
              className={styles.supportCard}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <div className={styles.supportContent}>
                <h3>Need Help?</h3>
                <p>Our support team is available to help you get started</p>
              </div>
              <button className={styles.supportBtn}>
                Contact Support
              </button>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardProfessional;
