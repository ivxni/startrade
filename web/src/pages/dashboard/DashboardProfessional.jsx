import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faDownload,
  faBook,
  faHeadset,
  faCopy,
  faCheck,
  faDollar,
  faHistory,
  faShieldAlt,
  faKey,
  faTags,
  faCalendarAlt,
  faGem,
  faLock,
  faRocket
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardProfessional.module.scss";
import DashboardSidebar from "../../components/DashboardSidebar/DashboardSidebar";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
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
  const [showAllKeys, setShowAllKeys] = useState(false);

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
      const statusResponse = await fetch('http://localhost:8000/api/license/status', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (statusResponse.ok) {
        const statusData = await statusResponse.json();
        setLicenseStatus(statusData);
      }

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
          text: `Success! ${data.duration_added_days} days added` 
        });
        setRedeemKey("");
        fetchDashboardData(token);
      } else {
        setRedeemMessage({ type: 'error', text: data.detail || 'Failed to redeem key' });
      }
    } catch (error) {
      setRedeemMessage({ type: 'error', text: 'An error occurred' });
    } finally {
      setIsRedeeming(false);
    }
  };

  const handleCopyKey = (key) => {
    navigator.clipboard.writeText(key);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  if (isLoading) {
    return (
      <div className={styles.dashboard}>
        <CleanBackground />
        <DashboardSidebar user={user} />
        <div className={styles.mainContent}>
          <div className={styles.loading}>
            <div className={styles.spinner}></div>
            <p>Loading...</p>
          </div>
        </div>
      </div>
    );
  }

  const isActive = licenseStatus?.license_active || false;
  const daysRemaining = licenseStatus?.days_remaining || 0;
  const tierName = licenseStatus?.license_tier || 'none';
  const expiresAt = licenseStatus?.license_expires_at;

  return (
    <div className={styles.dashboard}>
      <CleanBackground />
      <SEO 
        title="Dashboard - StarTrade AI"
        description="Manage your AI trading bot"
      />

      <DashboardSidebar user={user} />

      <div className={styles.mainContent}>
        <div className={styles.container}>
          {/* Header */}
          <motion.div 
            className={styles.dashboardHeader}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <p className={styles.greeting}>Good morning</p>
            <h1>Welcome Back !</h1>
          </motion.div>

          {/* Stats Row */}
          <motion.div 
            className={styles.statsRow}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.05 }}
          >
            <div className={styles.statCard}>
              <div className={styles.statLabel}>Days Remaining</div>
              <div className={styles.statValue}>
                {daysRemaining}
                <span className={styles.unit}>days</span>
              </div>
            </div>
            <div className={styles.statCard}>
              <div className={styles.statLabel}>Status</div>
              <div className={styles.statValue}>
                {isActive ? 'Active' : 'Inactive'}
              </div>
            </div>
            <div className={styles.statCard}>
              <div className={styles.statLabel}>Plan</div>
              <div className={styles.statValue}>
                {tierName}
              </div>
            </div>
            <div className={styles.statCard}>
              <div className={styles.statLabel}>Pairs</div>
              <div className={styles.statValue}>
                {tierName === 'starter' ? '3' : tierName !== 'none' ? '7' : '0'}
              </div>
            </div>
          </motion.div>

          {/* Buy License Banner */}
          {!isActive && (
            <motion.div 
              className={styles.buyLicenseBanner}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className={styles.bannerContent}>
                <div className={styles.bannerIconWrapper}>
                  <FontAwesomeIcon icon={faLock} />
                </div>
                <div className={styles.bannerText}>
                  <h3>No Active License</h3>
                  <p>Unlock all trading features now</p>
                </div>
              </div>
              <button 
                className={styles.buyNowBtn}
                onClick={() => navigate('/dashboard/pricing')}
              >
                <FontAwesomeIcon icon={faRocket} />
                Get License Now
              </button>
            </motion.div>
          )}

          {/* Main Grid - Creative 2 column layout */}
          <div className={styles.contentGrid}>
            {/* Left Column - License Card (Subtle & Clean) */}
            <motion.div 
              className={`${styles.card} ${styles.licenseCardCreative}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
            >
              <div className={styles.cardHeader}>
                <h2>
                  <FontAwesomeIcon icon={faShieldAlt} />
                  License Management
                </h2>
              </div>

              <div className={styles.licenseHero}>
                <div className={styles.statusBadgeLarge} data-status={isActive ? 'active' : 'inactive'}>
                  <span className={styles.statusDot}></span>
                  {isActive ? 'Active' : 'Inactive'}
                </div>
                <div className={styles.tierDisplay}>{tierName.charAt(0).toUpperCase() + tierName.slice(1)}</div>
              </div>

              <div className={styles.licenseStats}>
                <div className={styles.licenseStat}>
                  <FontAwesomeIcon icon={faCalendarAlt} className={styles.statIcon} />
                  <div>
                    <div className={styles.statLabel}>Days Left</div>
                    <div className={styles.statNumber}>{daysRemaining}</div>
                  </div>
                </div>
                <div className={styles.licenseStat}>
                  <FontAwesomeIcon icon={faGem} className={styles.statIcon} />
                  <div>
                    <div className={styles.statLabel}>Trading Pairs</div>
                    <div className={styles.statNumber}>
                      {tierName === 'starter' ? '3' : tierName !== 'none' ? '7' : '0'}
                    </div>
                  </div>
                </div>
              </div>

              <div className={styles.progressBarModern}>
                <div className={styles.progressLabels}>
                  <span>License Duration</span>
                  <span>{Math.min(Math.round((daysRemaining / 365) * 100), 100)}%</span>
                </div>
                <div className={styles.progressTrack}>
                  <div 
                    className={styles.progressFillModern}
                    style={{ width: `${Math.min((daysRemaining / 365) * 100, 100)}%` }}
                  />
                </div>
              </div>

              <div className={styles.expiryInfo}>
                <FontAwesomeIcon icon={faCalendarAlt} />
                {expiresAt ? `Expires on ${formatDate(expiresAt)}` : 'No expiry date'}
              </div>

              {/* Redeem Key Section */}
              <div className={styles.redeemSection}>
                <h3>
                  <FontAwesomeIcon icon={faKey} />
                  Redeem License Key
                </h3>
                <div className={styles.redeemFormInline}>
                  <input
                    type="text"
                    placeholder="Enter license key..."
                    value={redeemKey}
                    onChange={(e) => setRedeemKey(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleRedeemKey()}
                  />
                  <button 
                    onClick={handleRedeemKey}
                    disabled={isRedeeming}
                  >
                    {isRedeeming ? 'Activating...' : 'Activate'}
                  </button>
                </div>

                {redeemMessage.text && (
                  <div className={`${styles.messageInline} ${styles[redeemMessage.type]}`}>
                    {redeemMessage.text}
                  </div>
                )}
              </div>

              {/* License History - Collapsible */}
              <div className={styles.historySection}>
                <button 
                  className={styles.historyToggle}
                  onClick={() => setShowAllKeys(!showAllKeys)}
                >
                  <FontAwesomeIcon icon={faHistory} />
                  <span>License History ({licenses.length})</span>
                  <FontAwesomeIcon icon={showAllKeys ? faCheck : faKey} />
                </button>

                {showAllKeys && (
                  <div className={styles.historyList}>
                    {licenses.length > 0 ? (
                      licenses.slice(0, 5).map((license) => (
                        <div key={license.id} className={styles.historyItem}>
                          <div className={styles.historyItemInfo}>
                            <div className={styles.historyKey}>{license.key}</div>
                            <div className={styles.historyMeta}>
                              <span className={styles.historyTier}>{license.tier || 'Standard'}</span>
                              <span className={styles.historyDate}>{formatDate(license.created_at)}</span>
                            </div>
                          </div>
                          <div className={styles.historyActions}>
                            <span className={`${styles.historyStatus} ${license.is_active ? styles.active : styles.inactive}`}>
                              {license.is_active ? 'Active' : 'Used'}
                            </span>
                            <button 
                              className={styles.historyCopy}
                              onClick={() => handleCopyKey(license.key)}
                              title="Copy"
                            >
                              <FontAwesomeIcon icon={copiedKey === license.key ? faCheck : faCopy} />
                            </button>
                          </div>
                        </div>
                      ))
                    ) : (
                      <div className={styles.historyEmpty}>
                        <FontAwesomeIcon icon={faKey} />
                        <p>No license keys yet</p>
                      </div>
                    )}
                  </div>
                )}
              </div>
            </motion.div>

            {/* Right Column - Stacked Cards */}
            <div className={styles.rightColumn}>
              {/* Download Card */}
              <motion.div 
                className={`${styles.card} ${styles.downloadCard}`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <div className={styles.cardHeader}>
                  <h2>
                    <FontAwesomeIcon icon={faDownload} />
                    Download Bot
                  </h2>
                </div>
                <p className={styles.downloadDesc}>
                  Get the latest version of StarTrade AI
                </p>
                <button 
                  className={styles.downloadBtn}
                  disabled={!isActive}
                  onClick={() => !isActive ? null : window.open('#', '_blank')}
                >
                  <FontAwesomeIcon icon={faDownload} />
                  {isActive ? 'Download Now' : '🔒 License Required'}
                </button>
                {!isActive && (
                  <p className={styles.lockMessage}>Unlock with an active license</p>
                )}
              </motion.div>

              {/* Pricing Card */}
              <motion.div 
                className={`${styles.card} ${styles.pricingCardDash}`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.25 }}
                onClick={() => navigate('/dashboard/pricing')}
              >
                <div className={styles.cardHeader}>
                  <h2>
                    <FontAwesomeIcon icon={faTags} />
                    Pricing Plans
                  </h2>
                </div>
                <p className={styles.pricingDesc}>
                  View all available plans
                </p>
                <div className={styles.pricingList}>
                  <div className={styles.pricingItem}>
                    <FontAwesomeIcon icon={faGem} />
                    <span>Starter</span>
                  </div>
                  <div className={styles.pricingItem}>
                    <FontAwesomeIcon icon={faGem} />
                    <span>Professional</span>
                  </div>
                  <div className={styles.pricingItem}>
                    <FontAwesomeIcon icon={faGem} />
                    <span>Enterprise</span>
                  </div>
                </div>
                <div className={styles.viewPlansBtn}>
                  View All Plans →
                </div>
              </motion.div>

              {/* Quick Actions Card - Compact */}
              <motion.div 
                className={`${styles.card} ${styles.actionsCardCompact}`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <div className={styles.cardHeader}>
                  <h2>Quick Links</h2>
                </div>
                <div className={styles.quickLinksGrid}>
                  <button onClick={() => navigate('/docs')} className={styles.quickLink}>
                    <FontAwesomeIcon icon={faBook} />
                    <span>Docs</span>
                  </button>
                  <a href="mailto:support@startrade.app" className={styles.quickLink}>
                    <FontAwesomeIcon icon={faHeadset} />
                    <span>Support</span>
                  </a>
                </div>
              </motion.div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

export default DashboardProfessional;
