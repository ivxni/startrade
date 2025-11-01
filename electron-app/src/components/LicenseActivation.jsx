import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faKey, faExclamationTriangle, faCheckCircle, faClock } from '@fortawesome/free-solid-svg-icons';
import GlowButton from './GlowButton';
import styles from './LicenseActivation.module.scss';
import logoText from '../assets/img/logotext.png';

const LicenseActivation = () => {
  const { user, licenseStatus, activateLicense, logout } = useAuth();
  const [licenseKey, setLicenseKey] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  const handleActivate = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!licenseKey || licenseKey.trim().length < 10) {
      setError('Please enter a valid license key');
      return;
    }

    setLoading(true);

    const result = await activateLicense(licenseKey.trim().toUpperCase());

    if (result.success) {
      setSuccess('License activated successfully! Redirecting...');
      setLicenseKey('');
      // Will automatically redirect to dashboard via App.jsx
    } else {
      setError(result.error);
    }

    setLoading(false);
  };

  const handleLogout = () => {
    logout();
  };

  return (
    <div className={styles.licenseContainer}>
      <div className={styles.licenseCard}>
        <div className={styles.logoSection}>
          <img src={logoText} alt="StarTrade" className={styles.logo} />
          <p className={styles.tagline}>AI-Powered Trading Bot</p>
        </div>

        <div className={styles.licenseForm}>
          <div className={styles.header}>
            <div className={styles.iconBox}>
              <FontAwesomeIcon icon={faKey} />
            </div>
            <h2 className={styles.title}>Activate License</h2>
            <p className={styles.subtitle}>
              Welcome, <strong>{user?.username}</strong>! Enter your license key to continue.
            </p>
          </div>

          {licenseStatus && !licenseStatus.license_active && licenseStatus.license_expires_at && (
            <div className={styles.infoBox}>
              <FontAwesomeIcon icon={faClock} />
              <div>
                <strong>License Expired</strong>
                <p>Your license has expired. Please activate a new license key to continue using StarTrade.</p>
              </div>
            </div>
          )}

          {error && (
            <div className={styles.errorBox}>
              <FontAwesomeIcon icon={faExclamationTriangle} />
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div className={styles.successBox}>
              <FontAwesomeIcon icon={faCheckCircle} />
              <span>{success}</span>
            </div>
          )}

          <form onSubmit={handleActivate}>
            <div className={styles.formGroup}>
              <label htmlFor="licenseKey">
                <FontAwesomeIcon icon={faKey} className={styles.inputIcon} />
                License Key
              </label>
              <input
                id="licenseKey"
                type="text"
                value={licenseKey}
                onChange={(e) => setLicenseKey(e.target.value.toUpperCase())}
                placeholder="STARTRADE-XXXX-XXXXXXXX"
                disabled={loading}
                autoComplete="off"
                className={styles.licenseInput}
              />
              <p className={styles.hint}>
                Enter the license key you received after purchase
              </p>
            </div>

            <div className={styles.buttonGroup}>
              <GlowButton
                label={loading ? 'Activating...' : 'Activate License'}
                onClick={handleActivate}
                disabled={loading || !licenseKey}
              />
            </div>
          </form>

          <div className={styles.footer}>
            <p>Don't have a license key?</p>
            <a href="https://weblabs.com/startrade" target="_blank" rel="noopener noreferrer" className={styles.purchaseLink}>
              Purchase License
            </a>
          </div>

          <div className={styles.logoutSection}>
            <button onClick={handleLogout} className={styles.logoutButton} disabled={loading}>
              Sign Out
            </button>
          </div>
        </div>

        <div className={styles.bottomFooter}>
          <span>© 2025 WebLabs. All rights reserved.</span>
        </div>
      </div>
    </div>
  );
};

export default LicenseActivation;

