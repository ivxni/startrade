import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faDownload,
  faBook,
  faHeadset,
  faHistory,
  faShieldAlt,
  faTags,
  faCalendarAlt,
  faGem,
  faLock,
  faRocket,
  faCog,
  faSpinner,
  faCheckCircle
} from "@fortawesome/free-solid-svg-icons";
import { faWindows } from "@fortawesome/free-brands-svg-icons";
import styles from "./DashboardProfessional.module.scss";
import DashboardSidebar from "../../components/DashboardSidebar/DashboardSidebar";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import API_URL from "../../config/api";
import SEO from "../../components/seo/SEO";

const DashboardProfessional = () => {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [licenseStatus, setLicenseStatus] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  
  // Download state with spam protection
  const [isDownloading, setIsDownloading] = useState(false);
  const [downloadCooldown, setDownloadCooldown] = useState(0);
  const [downloadSuccess, setDownloadSuccess] = useState(false);
  
  // Download URL - adjust as needed
  const DOWNLOAD_URL = 'https://startrade.app/downloads/Startrade-AI-Trading-Bot.zip';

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

  // Download cooldown timer
  useEffect(() => {
    let timer;
    if (downloadCooldown > 0) {
      timer = setInterval(() => {
        setDownloadCooldown(prev => prev - 1);
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [downloadCooldown]);

  // Load cooldown from localStorage on mount
  useEffect(() => {
    const lastDownload = localStorage.getItem('lastDownloadTime');
    if (lastDownload) {
      const timeSince = (Date.now() - parseInt(lastDownload)) / 1000;
      if (timeSince < 60) {
        setDownloadCooldown(Math.ceil(60 - timeSince));
      }
    }
  }, []);

  // Handle download with spam protection
  const handleDownload = () => {
    if (!licenseStatus?.license_active || downloadCooldown > 0 || isDownloading) return;
    
    setIsDownloading(true);
    
    // Save download time for spam protection
    localStorage.setItem('lastDownloadTime', Date.now().toString());
    setDownloadCooldown(60); // 60 second cooldown
    
    // Simulate brief loading then trigger download
    setTimeout(() => {
      const link = document.createElement('a');
      link.href = DOWNLOAD_URL;
      link.download = 'Startrade-AI-Trading-Bot.zip';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      setIsDownloading(false);
      setDownloadSuccess(true);
      setTimeout(() => setDownloadSuccess(false), 3000);
    }, 1000);
  };

  const fetchDashboardData = async (token) => {
    try {
      // Fetch user data from backend (includes purchased_licenses)
      const userResponse = await fetch(`${API_URL}/api/auth/me`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (userResponse.ok) {
        const freshUserData = await userResponse.json();
        setUser(freshUserData);  // Update user state with fresh data from DB
        // Update localStorage too
        localStorage.setItem('user', JSON.stringify(freshUserData));
      }
      
      // Fetch license status
      const statusResponse = await fetch(`${API_URL}/api/license/status`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (statusResponse.ok) {
        const statusData = await statusResponse.json();
        setLicenseStatus(statusData);
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  const handleManageSubscription = async () => {
    try {
      const token = localStorage.getItem('auth_token');
      const response = await fetch(`${API_URL}/api/payment/create-portal-session`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        // Redirect to Stripe Customer Portal
        window.location.href = data.url;
      } else {
        const error = await response.json();
        alert(error.detail || 'Failed to open subscription management');
      }
    } catch (error) {
      console.error('Error opening subscription management:', error);
      alert('Failed to open subscription management. Please try again.');
    }
  };

  if (isLoading) {
    return (
      <div className={styles.dashboard}>
        <CleanBackground />
        <DashboardSidebar user={{...user, license_tier: licenseStatus?.license_tier}} />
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
  const tier = licenseStatus?.license_tier || 'none';
  const expiresAt = licenseStatus?.license_expires_at;

  // Format tier name properly
  const getTierName = (tier) => {
    const tierMap = {
      'starter': 'Starter',
      'monthly': 'Professional',
      'yearly': 'Enterprise',
      'none': 'No License'
    };
    return tierMap[tier] || 'No License';
  };

  // Get total days for each plan
  const getTotalDays = (tier) => {
    const daysMap = {
      'starter': 7,      // Weekly
      'monthly': 30,     // Monthly
      'yearly': 365,     // Yearly
      'none': 0
    };
    return daysMap[tier] || 30; // Default to 30 if unknown
  };

  const tierName = getTierName(tier);
  const totalDays = getTotalDays(tier);

  // Get dynamic greeting based on time
  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 18) return 'Good afternoon';
    return 'Good evening';
  };

  return (
    <div className={styles.dashboard}>
      <CleanBackground />
      <SEO 
        title="Dashboard - StarTrade AI"
        description="Manage your AI trading bot"
      />

      <DashboardSidebar user={{...user, license_tier: licenseStatus?.license_tier}} />

      <div className={styles.mainContent}>
        <div className={styles.container}>
          {/* Header */}
          <motion.div 
            className={styles.dashboardHeader}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <p className={styles.greeting}>{getGreeting()}</p>
            <h1>Welcome Back, {user?.username || 'Trader'}!</h1>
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
                {tier === 'starter' ? '3' : tier !== 'none' ? '7' : '0'}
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
                      {tier === 'starter' ? '3' : tier !== 'none' ? '7' : '0'}
                    </div>
                  </div>
                </div>
              </div>

              <div className={styles.progressBarModern}>
                <div className={styles.progressLabels}>
                  <span>License Duration</span>
                  <span>{totalDays > 0 ? Math.min(Math.round((daysRemaining / totalDays) * 100), 100) : 0}%</span>
                </div>
                <div className={styles.progressTrack}>
                  <div 
                    className={styles.progressFillModern}
                    style={{ width: `${totalDays > 0 ? Math.min((daysRemaining / totalDays) * 100, 100) : 0}%` }}
                  />
                </div>
              </div>

              <div className={styles.expiryInfo}>
                <FontAwesomeIcon icon={faCalendarAlt} />
                {expiresAt ? `Expires on ${formatDate(expiresAt)}` : 'No expiry date'}
              </div>

              {/* Manage Subscription Button - Only shown when user has active subscription */}
              {isActive && (
                <button 
                  className={styles.manageSubscriptionBtn}
                  onClick={handleManageSubscription}
                >
                  <FontAwesomeIcon icon={faCog} />
                  Manage Subscription
                </button>
              )}

              {/* Purchase History */}
              <div className={styles.historySection}>
                <h3>
                  <FontAwesomeIcon icon={faHistory} />
                  Purchase History
                </h3>
                <div className={styles.purchaseHistory}>
                  {user?.purchased_licenses && user.purchased_licenses.length > 0 ? (
                    user.purchased_licenses.slice(0, 3).map((purchase, index) => (
                      <div key={index} className={styles.purchaseItem}>
                        <div className={styles.purchaseInfo}>
                          <div className={styles.purchaseTier}>
                            {purchase.tier?.charAt(0).toUpperCase() + purchase.tier?.slice(1) || 'Plan'}
                          </div>
                          <div className={styles.purchaseDate}>
                            {formatDate(purchase.purchased_at)}
                          </div>
                        </div>
                        <div className={styles.purchasePrice}>
                          €{purchase.price?.toFixed(2) || '0.00'}
                        </div>
                      </div>
                    ))
                  ) : (
                    <div className={styles.historyEmpty}>
                      <FontAwesomeIcon icon={faHistory} />
                      <p>No purchases yet</p>
                    </div>
                  )}
                </div>
              </div>
            </motion.div>

            {/* Right Column - Stacked Cards */}
            <div className={styles.rightColumn}>
              {/* Download Card - Enhanced */}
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
                
                {/* Platform Badge */}
                <div className={styles.platformBadge}>
                  <FontAwesomeIcon icon={faWindows} className={styles.windowsIcon} />
                  <div className={styles.platformInfo}>
                    <span className={styles.platformName}>Windows</span>
                    <span className={styles.platformVersion}>10 / 11</span>
                  </div>
                </div>
                
                <p className={styles.downloadDesc}>
                  StarTrade AI Trading Bot v1.3.0
                </p>
                
                <button 
                  className={`${styles.downloadBtn} ${downloadSuccess ? styles.success : ''} ${downloadCooldown > 0 ? styles.cooldown : ''}`}
                  disabled={!isActive || isDownloading || downloadCooldown > 0}
                  onClick={handleDownload}
                >
                  {isDownloading ? (
                    <>
                      <FontAwesomeIcon icon={faSpinner} spin />
                      Preparing...
                    </>
                  ) : downloadSuccess ? (
                    <>
                      <FontAwesomeIcon icon={faCheckCircle} />
                      Download Started!
                    </>
                  ) : downloadCooldown > 0 ? (
                    <>
                      <FontAwesomeIcon icon={faDownload} />
                      Wait {downloadCooldown}s
                    </>
                  ) : !isActive ? (
                    <>
                      <FontAwesomeIcon icon={faLock} />
                      License Required
                    </>
                  ) : (
                    <>
                      <FontAwesomeIcon icon={faDownload} />
                      Download for Windows
                    </>
                  )}
                </button>
                
                {/* Security badges */}
                {isActive && (
                  <div className={styles.securityBadges}>
                    <span><FontAwesomeIcon icon={faShieldAlt} /> Secure</span>
                    <span><FontAwesomeIcon icon={faCheckCircle} /> Portable</span>
                  </div>
                )}
                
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
