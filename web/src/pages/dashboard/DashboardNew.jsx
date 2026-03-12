import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faRobot,
  faKey,
  faChartLine,
  faDownload,
  faPlus,
  faCopy,
  faCheck,
  faSignOutAlt,
  faUser,
  faBook,
  faHeadset,
  faShieldAlt,
  faStar,
  faArrowRight,
  faCrown,
  faChevronDown,
  faDesktop,
  faRocket
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardNew.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const DashboardNew = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [user, setUser] = useState(null);
  const [licenses, setLicenses] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [copiedKey, setCopiedKey] = useState(null);
  const [expandedLicense, setExpandedLicense] = useState(null);
  const [redeemKey, setRedeemKey] = useState("");
  const [isRedeeming, setIsRedeeming] = useState(false);
  const [redeemError, setRedeemError] = useState("");
  const [redeemSuccess, setRedeemSuccess] = useState("");

  useEffect(() => {
    // Check authentication
    const token = localStorage.getItem('auth_token');
    const userStr = localStorage.getItem('user');
    
    if (!token || !userStr) {
      navigate(`/${currentLang}/login`);
      return;
    }

    // Set user from localStorage
    try {
      const userData = JSON.parse(userStr);
      setUser(userData);
    } catch (e) {
      console.error('Failed to parse user data');
    }

    // Fetch licenses from backend
    fetchLicenses(token);
  }, [navigate, currentLang]);

  const fetchLicenses = async (token) => {
    try {
      const response = await fetch('http://localhost:8000/api/licenses/my-licenses', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const data = await response.json();
        // Sort licenses by created_at date (newest first)
        const sortedLicenses = data.sort((a, b) => 
          new Date(b.created_at) - new Date(a.created_at)
        );
        setLicenses(sortedLicenses);
      }
    } catch (error) {
      console.error('Failed to fetch licenses:', error);
    } finally {
      setIsLoading(false);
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
    navigate(`/${currentLang}/login`);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getLicenseStatus = (expiresAt, isActive) => {
    if (!isActive) {
      return { status: 'deactivated', label: 'Deactivated', color: '#475569' };
    }
    
    const now = new Date();
    const expiry = new Date(expiresAt);
    const daysLeft = Math.ceil((expiry - now) / (1000 * 60 * 60 * 24));
    
    if (daysLeft < 0) {
      return { status: 'expired', label: 'Expired', color: '#dc2626', daysLeft: 0 };
    } else if (daysLeft <= 7) {
      return { status: 'expiring', label: `${daysLeft} days left`, color: '#f59e0b', daysLeft };
    } else {
      return { status: 'active', label: 'Active', color: '#10b981', daysLeft };
    }
  };

  const getPlanIcon = (planType) => {
    const type = planType?.toUpperCase();
    if (type === 'YEARLY' || type === 'YEAR') return faCrown;
    if (type === 'MONTHLY' || type === 'MONTH') return faRocket;
    if (type === 'WEEKLY' || type === 'WEEK') return faKey;
    return faKey;
  };

  const handleRedeemLicense = async () => {
    if (!redeemKey.trim()) {
      setRedeemError("Please enter a license key");
      return;
    }

    setIsRedeeming(true);
    setRedeemError("");
    setRedeemSuccess("");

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
        setRedeemSuccess(`Success! ${data.duration_added_days} days added to your license. Total: ${data.time_remaining_days} days remaining.`);
        setRedeemKey("");
        // Refresh licenses
        fetchLicenses(token);
      } else {
        setRedeemError(data.detail || "Failed to redeem license key");
      }
    } catch (error) {
      console.error('Failed to redeem license:', error);
      setRedeemError("Failed to redeem license. Please try again.");
    } finally {
      setIsRedeeming(false);
    }
  };

  if (isLoading) {
    return (
      <div className={styles.dashboardPage}>
        <div className={styles.loading}>
          <div className={styles.loadingIcon}>
            <FontAwesomeIcon icon={faRobot} />
          </div>
          <p>Loading your dashboard...</p>
        </div>
      </div>
    );
  }

  const activeLicenses = licenses.filter(l => {
    const status = getLicenseStatus(l.expires_at, l.is_active);
    return status.status === 'active' || status.status === 'expiring';
  });

  const stats = [
    {
      icon: faChartLine,
      value: "86.4%",
      label: "Model Accuracy",
      color: "#6366f1"
    },
    {
      icon: faKey,
      value: `${activeLicenses.length}/${licenses.length}`,
      label: "Active Licenses",
      color: "#8b5cf6"
    },
    {
      icon: faShieldAlt,
      value: "24/7",
      label: "Bot Protection",
      color: "#06b6d4"
    },
    {
      icon: faStar,
      value: "7",
      label: "Trading Pairs",
      color: "#10b981"
    }
  ];

  return (
    <div className={styles.dashboardPage}>
      <SEO 
        title="Dashboard - StarTrade AI"
        description="Manage your AI trading bot licenses and access trading tools."
        keywords="dashboard, trading bot, license management"
      />

      {/* Background */}
      <div className={styles.dashboardBackground}>
        <div className={styles.gradientOrb1} />
        <div className={styles.gradientOrb2} />
        <div className={styles.gridPattern} />
      </div>

      <div className={styles.dashboardContainer}>
        {/* Header */}
        <motion.div 
          className={styles.dashboardHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className={styles.headerContent}>
            <div className={styles.headerInfo}>
              <h1>Welcome back, {user?.name || 'Trader'}!</h1>
              <p>Manage your licenses and access your trading tools</p>
            </div>
            <div className={styles.headerActions}>
              <Button
                variant="secondary"
                icon={faSignOutAlt}
                label="Logout"
                onClick={handleLogout}
              />
            </div>
          </div>
        </motion.div>

        {/* Stats Grid */}
        <motion.div 
          className={styles.statsGrid}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          {stats.map((stat, index) => (
            <motion.div 
              key={index}
              className={styles.statCard}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.1 + index * 0.05 }}
            >
              <div 
                className={styles.statIcon}
                style={{ backgroundColor: stat.color }}
              >
                <FontAwesomeIcon icon={stat.icon} />
              </div>
              <div className={styles.statContent}>
                <span className={styles.statValue}>{stat.value}</span>
                <span className={styles.statLabel}>{stat.label}</span>
              </div>
            </motion.div>
          ))}
        </motion.div>

        <div className={styles.mainContent}>
          {/* Left Column */}
          <div className={styles.leftColumn}>
            {/* License History */}
            <motion.div 
              className={styles.licenseHistoryCard}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
            >
              <div className={styles.cardHeader}>
                <div className={styles.cardTitle}>
                  <FontAwesomeIcon icon={faKey} />
                  <h2>License History</h2>
                </div>
                <span className={styles.licenseCount}>{licenses.length} total</span>
              </div>

              {licenses.length > 0 ? (
                <div className={styles.licensesList}>
                  {licenses.map((license, index) => {
                    const status = getLicenseStatus(license.expires_at, license.is_active);
                    const isExpanded = expandedLicense === license.id;
                    
                    return (
                      <motion.div 
                        key={license.id}
                        className={`${styles.licenseItem} ${styles[status.status]}`}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.1 + index * 0.05 }}
                      >
                        <div 
                          className={styles.licenseHeader}
                          onClick={() => setExpandedLicense(isExpanded ? null : license.id)}
                        >
                          <div className={styles.licenseInfo}>
                            <div className={styles.licenseMain}>
                              <FontAwesomeIcon icon={getPlanIcon(license.plan_type)} />
                              <span className={styles.licenseType}>
                                {license.plan_type === 'YEARLY' || license.plan_type === 'YEAR' ? 'Yearly' : 
                                 license.plan_type === 'MONTHLY' || license.plan_type === 'MONTH' ? 'Monthly' :
                                 license.plan_type === 'WEEKLY' || license.plan_type === 'WEEK' ? 'Weekly' : license.plan_type} Plan
                              </span>
                              <span 
                                className={styles.statusDot}
                                style={{ backgroundColor: status.color }}
                              />
                              <span className={styles.statusLabel}>{status.label}</span>
                            </div>
                            <div className={styles.licenseDates}>
                              <span>Purchased: {formatDate(license.created_at)}</span>
                              <span className={styles.separator}>•</span>
                              <span>Expires: {formatDate(license.expires_at)}</span>
                            </div>
                          </div>
                          <FontAwesomeIcon 
                            icon={faChevronDown} 
                            className={`${styles.expandIcon} ${isExpanded ? styles.expanded : ''}`}
                          />
                        </div>
                        
                        {isExpanded && (
                          <motion.div 
                            className={styles.licenseExpanded}
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: 'auto', opacity: 1 }}
                            exit={{ height: 0, opacity: 0 }}
                          >
                            <div className={styles.licenseKeyBox}>
                              <label>License Key:</label>
                              <div className={styles.keyWrapper}>
                                <code>{license.license_key}</code>
                                <button 
                                  onClick={() => handleCopyKey(license.license_key)}
                                  className={styles.copyButton}
                                >
                                  <FontAwesomeIcon 
                                    icon={copiedKey === license.license_key ? faCheck : faCopy} 
                                  />
                                </button>
                              </div>
                            </div>
                            
                            {license.machine_id && (
                              <div className={styles.machineInfo}>
                                <FontAwesomeIcon icon={faDesktop} />
                                <span>Machine ID: {license.machine_id}</span>
                              </div>
                            )}
                            
                            {(status.status === 'active' || status.status === 'expiring') && (
                              <Button
                                variant="secondary"
                                label="Renew License"
                                size="small"
                                onClick={() => navigate(`/${currentLang}/dashboard/pricing`)}
                              />
                            )}
                          </motion.div>
                        )}
                      </motion.div>
                    );
                  })}
                </div>
              ) : (
                <div className={styles.noLicense}>
                  <FontAwesomeIcon icon={faKey} />
                  <h3>No License History</h3>
                  <p>Purchase your first license to start automated trading</p>
                  <Button
                    variant="primary"
                    label="View Plans"
                    icon={faArrowRight}
                    fullWidth
                    onClick={() => navigate(`/${currentLang}/dashboard/pricing`)}
                  />
                </div>
              )}
            </motion.div>

            {/* Redeem License Key */}
            <motion.div 
              className={styles.redeemCard}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.25 }}
            >
              <div className={styles.redeemHeader}>
                <FontAwesomeIcon icon={faKey} />
                <h3>Redeem License Key</h3>
              </div>
              <p className={styles.redeemDescription}>
                Have a license key? Redeem it here to extend your subscription.
              </p>
              
              {redeemError && (
                <div className={styles.redeemError}>
                  {redeemError}
                </div>
              )}
              
              {redeemSuccess && (
                <div className={styles.redeemSuccess}>
                  {redeemSuccess}
                </div>
              )}
              
              <div className={styles.redeemInput}>
                <input
                  type="text"
                  placeholder="Enter license key (e.g., STARTRADE-XXXX-XXXX)"
                  value={redeemKey}
                  onChange={(e) => setRedeemKey(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleRedeemLicense()}
                  disabled={isRedeeming}
                />
                <Button
                  variant="primary"
                  label={isRedeeming ? "Redeeming..." : "Redeem"}
                  onClick={handleRedeemLicense}
                  disabled={isRedeeming || !redeemKey.trim()}
                />
              </div>
            </motion.div>

            {/* Quick Actions */}
            <motion.div 
              className={styles.quickActions}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <h3>Quick Actions</h3>
              <div className={styles.actionsList}>
                <button className={styles.actionItem} onClick={() => {}}>
                  <div className={styles.actionIcon}>
                    <FontAwesomeIcon icon={faBook} />
                  </div>
                  <div className={styles.actionContent}>
                    <span className={styles.actionTitle}>Documentation</span>
                    <span className={styles.actionDesc}>Setup guides & tutorials</span>
                  </div>
                  <FontAwesomeIcon icon={faArrowRight} className={styles.actionArrow} />
                </button>

                <button className={styles.actionItem} onClick={() => {}}>
                  <div className={styles.actionIcon}>
                    <FontAwesomeIcon icon={faHeadset} />
                  </div>
                  <div className={styles.actionContent}>
                    <span className={styles.actionTitle}>Support Center</span>
                    <span className={styles.actionDesc}>Get help from our team</span>
                  </div>
                  <FontAwesomeIcon icon={faArrowRight} className={styles.actionArrow} />
                </button>

                <button className={styles.actionItem} onClick={() => {}}>
                  <div className={styles.actionIcon}>
                    <FontAwesomeIcon icon={faUser} />
                  </div>
                  <div className={styles.actionContent}>
                    <span className={styles.actionTitle}>Account Settings</span>
                    <span className={styles.actionDesc}>Manage your profile</span>
                  </div>
                  <FontAwesomeIcon icon={faArrowRight} className={styles.actionArrow} />
                </button>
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
              transition={{ delay: 0.25 }}
            >
              <div className={styles.downloadHeader}>
                <FontAwesomeIcon icon={faRobot} />
                <h3>Download Trading Bot</h3>
              </div>
              <div className={styles.downloadContent}>
                <p>Get the latest version of StarTrade AI Bot with all features and models included.</p>
                <div className={styles.downloadFeatures}>
                  <span>✓ 7 Major Pairs</span>
                  <span>✓ ML Models Included</span>
                  <span>✓ Auto Updates</span>
                </div>
                <Button
                  variant="primary"
                  icon={faDownload}
                  label="Download v2.1.0"
                  fullWidth
                  onClick={() => window.open('http://localhost:8000/api/download/bot', '_blank')}
                />
              </div>
            </motion.div>

            {/* Buy New License Card */}
            <motion.div 
              className={styles.buyLicenseCard}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.3 }}
            >
              <div className={styles.buyLicenseContent}>
                <div className={styles.buyLicenseIcon}>
                  <FontAwesomeIcon icon={faPlus} />
                </div>
                <div className={styles.buyLicenseText}>
                  <h3>Need More Licenses?</h3>
                  <p>Expand your trading operation with additional bot instances</p>
                </div>
              </div>
              <Button
                variant="primary"
                label="Buy New License"
                icon={faKey}
                fullWidth
                onClick={() => navigate(`/${currentLang}/dashboard/pricing`)}
              />
            </motion.div>

            {/* Trading Tips */}
            <motion.div 
              className={styles.tipsCard}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.35 }}
            >
              <div className={styles.tipsHeader}>
                <FontAwesomeIcon icon={faChartLine} />
                <h3>Trading Tips</h3>
              </div>
              <div className={styles.tipsList}>
                <div className={styles.tipItem}>
                  <span className={styles.tipNumber}>1</span>
                  <span>Start with recommended risk settings (0.75%)</span>
                </div>
                <div className={styles.tipItem}>
                  <span className={styles.tipNumber}>2</span>
                  <span>Monitor your first week closely</span>
                </div>
                <div className={styles.tipItem}>
                  <span className={styles.tipNumber}>3</span>
                  <span>Keep your MT5 connection stable</span>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardNew;
