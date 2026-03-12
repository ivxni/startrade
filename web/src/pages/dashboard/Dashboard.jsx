import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { motion } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faKey, 
  faUser, 
  faCopy, 
  faCheck, 
  faPlus,
  faDownload,
  faClock,
  faRobot,
  faChartLine,
  faSignOutAlt
} from "@fortawesome/free-solid-svg-icons";
import styles from "./Dashboard.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const Dashboard = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [user, setUser] = useState(null);
  const [licenses, setLicenses] = useState([]);
  const [stats, setStats] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [copiedKey, setCopiedKey] = useState(null);

  useEffect(() => {
    // Check authentication
    const token = localStorage.getItem('auth_token');
    if (!token) {
      navigate(`/${currentLang}/login`);
      return;
    }

    fetchDashboardData(token);
  }, [navigate, currentLang]);

  const fetchDashboardData = async (token) => {
    try {
      // Fetch user data
      const userResponse = await fetch('http://localhost:8000/api/auth/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (userResponse.ok) {
        const userData = await userResponse.json();
        setUser(userData);
      }

      // Fetch licenses
      const licensesResponse = await fetch('http://localhost:8000/api/licenses/my-licenses', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (licensesResponse.ok) {
        const licensesData = await licensesResponse.json();
        setLicenses(licensesData);
      }

      // Fetch usage stats
      const statsResponse = await fetch('http://localhost:8000/api/licenses/stats', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setStats(statsData);
      }

    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopyKey = (key) => {
    navigator.clipboard.writeText(key);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const handleDownloadBot = () => {
    // Link to download the trading bot software
    window.open('http://localhost:8000/api/download/bot', '_blank');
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

  const getLicenseStatus = (expiresAt) => {
    const now = new Date();
    const expiry = new Date(expiresAt);
    const daysLeft = Math.ceil((expiry - now) / (1000 * 60 * 60 * 24));

    if (daysLeft < 0) return { status: 'expired', color: '#ef4444', text: 'Expired' };
    if (daysLeft <= 7) return { status: 'expiring', color: '#f59e0b', text: `${daysLeft} days left` };
    return { status: 'active', color: '#10b981', text: 'Active' };
  };

  if (isLoading) {
    return (
      <div className={styles.DashboardPage}>
        <div className={styles.Loading}>
          <FontAwesomeIcon icon={faRobot} spin size="3x" />
          <p>Loading your dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className={styles.DashboardPage}>
      <SEO 
        title="Dashboard - AI Trading Bot"
        description="Manage your AI Trading Bot licenses and download the software."
        keywords="dashboard, trading bot, license management"
      />

      <div className={styles.DashboardContainer}>
        {/* Header */}
        <motion.div 
          className={styles.DashboardHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <div className={styles.HeaderLeft}>
            <FontAwesomeIcon icon={faRobot} className={styles.HeaderIcon} />
            <div>
              <h1>Welcome back, {user?.name || 'Trader'}!</h1>
              <p>Manage your licenses and download the bot</p>
            </div>
          </div>
          <div className={styles.HeaderRight}>
            <Button
              variant="secondary"
              icon={faSignOutAlt}
              label="Logout"
              onClick={handleLogout}
            />
          </div>
        </motion.div>

        {/* Stats Cards */}
        {stats && (
          <motion.div 
            className={styles.StatsGrid}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div className={styles.StatCard}>
              <div className={styles.StatIcon}>
                <FontAwesomeIcon icon={faKey} />
              </div>
              <div className={styles.StatContent}>
                <span className={styles.StatValue}>{stats.total_licenses || 0}</span>
                <span className={styles.StatLabel}>Total Licenses</span>
              </div>
            </div>

            <div className={styles.StatCard}>
              <div className={styles.StatIcon} style={{ background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' }}>
                <FontAwesomeIcon icon={faCheck} />
              </div>
              <div className={styles.StatContent}>
                <span className={styles.StatValue}>{stats.active_licenses || 0}</span>
                <span className={styles.StatLabel}>Active Licenses</span>
              </div>
            </div>

            <div className={styles.StatCard}>
              <div className={styles.StatIcon} style={{ background: 'linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)' }}>
                <FontAwesomeIcon icon={faChartLine} />
              </div>
              <div className={styles.StatContent}>
                <span className={styles.StatValue}>{stats.total_trades || 0}</span>
                <span className={styles.StatLabel}>Total Trades</span>
              </div>
            </div>

            <div className={styles.StatCard}>
              <div className={styles.StatIcon} style={{ background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)' }}>
                <FontAwesomeIcon icon={faClock} />
              </div>
              <div className={styles.StatContent}>
                <span className={styles.StatValue}>{stats.uptime_days || 0}d</span>
                <span className={styles.StatLabel}>Bot Uptime</span>
              </div>
            </div>
          </motion.div>
        )}

        {/* Download Section */}
        <motion.div 
          className={styles.DownloadSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <div className={styles.DownloadCard}>
            <div className={styles.DownloadContent}>
              <FontAwesomeIcon icon={faDownload} className={styles.DownloadIcon} />
              <div>
                <h3>Download AI Trading Bot</h3>
                <p>Latest version with all 7 trading pairs and ML models included</p>
              </div>
            </div>
            <Button
              variant="primary"
              icon={faDownload}
              label="Download Now"
              onClick={handleDownloadBot}
            />
          </div>
        </motion.div>

        {/* Licenses Section */}
        <motion.div 
          className={styles.LicensesSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <div className={styles.SectionHeader}>
            <h2>Your License Keys</h2>
            <Button
              variant="primary"
              icon={faPlus}
              label="Buy New License"
              onClick={() => navigate(`/${currentLang}/pricing`)}
            />
          </div>

          {licenses.length === 0 ? (
            <div className={styles.EmptyState}>
              <FontAwesomeIcon icon={faKey} />
              <h3>No licenses yet</h3>
              <p>Purchase a license to start trading with AI</p>
              <Button
                variant="primary"
                label="View Pricing"
                onClick={() => navigate(`/${currentLang}/pricing`)}
              />
            </div>
          ) : (
            <div className={styles.LicensesGrid}>
              {licenses.map((license, index) => {
                const status = getLicenseStatus(license.expires_at);
                return (
                  <motion.div 
                    key={license.id}
                    className={styles.LicenseCard}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.4 + index * 0.1 }}
                  >
                    <div className={styles.LicenseHeader}>
                      <div className={styles.LicenseType}>
                        <FontAwesomeIcon icon={faKey} />
                        <span>{license.plan_type}</span>
                      </div>
                      <div 
                        className={styles.LicenseStatus}
                        style={{ background: status.color }}
                      >
                        {status.text}
                      </div>
                    </div>

                    <div className={styles.LicenseKey}>
                      <code>{license.license_key}</code>
                      <button 
                        onClick={() => handleCopyKey(license.license_key)}
                        className={styles.CopyButton}
                      >
                        <FontAwesomeIcon 
                          icon={copiedKey === license.license_key ? faCheck : faCopy} 
                        />
                      </button>
                    </div>

                    <div className={styles.LicenseDetails}>
                      <div className={styles.DetailRow}>
                        <span className={styles.DetailLabel}>Created:</span>
                        <span className={styles.DetailValue}>
                          {formatDate(license.created_at)}
                        </span>
                      </div>
                      <div className={styles.DetailRow}>
                        <span className={styles.DetailLabel}>Expires:</span>
                        <span className={styles.DetailValue}>
                          {formatDate(license.expires_at)}
                        </span>
                      </div>
                      {license.machine_id && (
                        <div className={styles.DetailRow}>
                          <span className={styles.DetailLabel}>Machine:</span>
                          <span className={styles.DetailValue}>
                            {license.machine_id.substring(0, 8)}...
                          </span>
                        </div>
                      )}
                    </div>

                    {status.status === 'expiring' && (
                      <div className={styles.LicenseWarning}>
                        ⚠️ License expiring soon - Renew now to avoid interruption
                      </div>
                    )}

                    {status.status === 'expired' && (
                      <div className={styles.LicenseWarning} style={{ background: 'rgba(239, 68, 68, 0.1)' }}>
                        ❌ License expired - Purchase a new license to continue trading
                      </div>
                    )}
                  </motion.div>
                );
              })}
            </div>
          )}
        </motion.div>

        {/* Quick Links */}
        <motion.div 
          className={styles.QuickLinks}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <h3>Quick Links</h3>
          <div className={styles.LinksGrid}>
            <a href="#" className={styles.LinkCard}>
              <FontAwesomeIcon icon={faUser} />
              <span>Documentation</span>
            </a>
            <a href="#" className={styles.LinkCard}>
              <FontAwesomeIcon icon={faRobot} />
              <span>Setup Guide</span>
            </a>
            <a href={`/${currentLang}/contact`} className={styles.LinkCard}>
              <FontAwesomeIcon icon={faUser} />
              <span>Support</span>
            </a>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Dashboard;

