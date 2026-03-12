import React, { useState, useEffect } from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faCookie, faTimes, faCog, faCheck, faShieldAlt } from '@fortawesome/free-solid-svg-icons';
import styles from './CookieConsent.module.scss';

const CookieConsent = () => {
  const [showBanner, setShowBanner] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [preferences, setPreferences] = useState({
    necessary: true, // Always true, can't be disabled
    functional: false,
    analytics: false,
    marketing: false
  });

  useEffect(() => {
    // Check if user has already made a choice
    const consent = localStorage.getItem('cookieConsent');
    if (!consent) {
      // Show banner after a short delay
      setTimeout(() => setShowBanner(true), 1000);
    } else {
      // Load saved preferences
      const savedPreferences = JSON.parse(consent);
      setPreferences(savedPreferences);
      applyCookieSettings(savedPreferences);
    }
  }, []);

  const applyCookieSettings = (prefs) => {
    // Apply Google Analytics based on consent
    if (prefs.analytics) {
      // Enable Google Analytics
      window.gtag && window.gtag('consent', 'update', {
        'analytics_storage': 'granted'
      });
    } else {
      // Disable Google Analytics
      window.gtag && window.gtag('consent', 'update', {
        'analytics_storage': 'denied'
      });
    }

    // Apply marketing cookies
    if (prefs.marketing) {
      window.gtag && window.gtag('consent', 'update', {
        'ad_storage': 'granted'
      });
    } else {
      window.gtag && window.gtag('consent', 'update', {
        'ad_storage': 'denied'
      });
    }
  };

  const handleAcceptAll = () => {
    const allAccepted = {
      necessary: true,
      functional: true,
      analytics: true,
      marketing: true
    };
    setPreferences(allAccepted);
    localStorage.setItem('cookieConsent', JSON.stringify(allAccepted));
    applyCookieSettings(allAccepted);
    setShowBanner(false);
    setShowSettings(false);
  };

  const handleAcceptNecessary = () => {
    const necessaryOnly = {
      necessary: true,
      functional: false,
      analytics: false,
      marketing: false
    };
    setPreferences(necessaryOnly);
    localStorage.setItem('cookieConsent', JSON.stringify(necessaryOnly));
    applyCookieSettings(necessaryOnly);
    setShowBanner(false);
    setShowSettings(false);
  };

  const handleSavePreferences = () => {
    localStorage.setItem('cookieConsent', JSON.stringify(preferences));
    applyCookieSettings(preferences);
    setShowBanner(false);
    setShowSettings(false);
  };

  const togglePreference = (key) => {
    if (key === 'necessary') return; // Can't disable necessary cookies
    setPreferences(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  if (!showBanner) return null;

  return (
    <>
      <div className={styles.cookieOverlay} onClick={() => showSettings && setShowSettings(false)} />
      
      <div className={`${styles.cookieBanner} ${showSettings ? styles.expanded : ''}`}>
        <div className={styles.cookieContent}>
          {!showSettings ? (
            // Main Banner
            <>
              <div className={styles.cookieHeader}>
                <div className={styles.cookieIcon}>
                  <FontAwesomeIcon icon={faCookie} />
                </div>
                <h3>We Use Cookies</h3>
              </div>

              <div className={styles.cookieBody}>
                <p>
                  We use cookies to provide you with the best possible experience. More information in our{' '}
                  <a href="/privacy-policy" target="_blank" rel="noopener noreferrer">
                    Privacy Policy
                  </a>.
                </p>
              </div>

              <div className={styles.cookieActions}>
                <button 
                  className={styles.btnSettings}
                  onClick={() => setShowSettings(true)}
                >
                  <FontAwesomeIcon icon={faCog} />
                  Settings
                </button>
                <button 
                  className={styles.btnNecessary}
                  onClick={handleAcceptNecessary}
                >
                  Necessary Only
                </button>
                <button 
                  className={styles.btnAccept}
                  onClick={handleAcceptAll}
                >
                  <FontAwesomeIcon icon={faCheck} />
                  Accept All
                </button>
              </div>
            </>
          ) : (
            // Settings Panel
            <>
              <div className={styles.settingsHeader}>
                <h3>Cookie Settings</h3>
                <button 
                  className={styles.btnClose}
                  onClick={() => setShowSettings(false)}
                >
                  <FontAwesomeIcon icon={faTimes} />
                </button>
              </div>

              <div className={styles.settingsBody}>
                <p className={styles.settingsIntro}>
                  We use different types of cookies. You can customize your consent for each category individually.
                </p>

                {/* Necessary Cookies */}
                <div className={styles.cookieCategory}>
                  <div className={styles.categoryHeader}>
                    <div className={styles.categoryInfo}>
                      <h4>
                        <FontAwesomeIcon icon={faShieldAlt} />
                        Necessary Cookies
                      </h4>
                      <span className={styles.categoryBadge}>Always Active</span>
                    </div>
                    <label className={`${styles.switch} ${styles.disabled}`}>
                      <input 
                        type="checkbox" 
                        checked={preferences.necessary}
                        disabled
                      />
                      <span className={styles.slider}></span>
                    </label>
                  </div>
                  <p className={styles.categoryDescription}>
                    Required for basic functionality such as navigation and authentication.
                  </p>
                </div>

                {/* Functional Cookies */}
                <div className={styles.cookieCategory}>
                  <div className={styles.categoryHeader}>
                    <div className={styles.categoryInfo}>
                      <h4>Functional Cookies</h4>
                    </div>
                    <label className={styles.switch}>
                      <input 
                        type="checkbox" 
                        checked={preferences.functional}
                        onChange={() => togglePreference('functional')}
                      />
                      <span className={styles.slider}></span>
                    </label>
                  </div>
                  <p className={styles.categoryDescription}>
                    Store your preferences and settings for a better user experience.
                  </p>
                </div>

                {/* Analytics Cookies */}
                <div className={styles.cookieCategory}>
                  <div className={styles.categoryHeader}>
                    <div className={styles.categoryInfo}>
                      <h4>Analytics Cookies</h4>
                    </div>
                    <label className={styles.switch}>
                      <input 
                        type="checkbox" 
                        checked={preferences.analytics}
                        onChange={() => togglePreference('analytics')}
                      />
                      <span className={styles.slider}></span>
                    </label>
                  </div>
                  <p className={styles.categoryDescription}>
                    Help us understand website usage and continuously improve our services.
                  </p>
                </div>

                {/* Marketing Cookies */}
                <div className={styles.cookieCategory}>
                  <div className={styles.categoryHeader}>
                    <div className={styles.categoryInfo}>
                      <h4>Marketing Cookies</h4>
                    </div>
                    <label className={styles.switch}>
                      <input 
                        type="checkbox" 
                        checked={preferences.marketing}
                        onChange={() => togglePreference('marketing')}
                      />
                      <span className={styles.slider}></span>
                    </label>
                  </div>
                  <p className={styles.categoryDescription}>
                    Enable personalized advertising and measurement of campaign effectiveness.
                  </p>
                </div>
              </div>

              <div className={styles.settingsActions}>
                <button 
                  className={styles.btnNecessary}
                  onClick={handleAcceptNecessary}
                >
                  Necessary Only
                </button>
                <button 
                  className={styles.btnSave}
                  onClick={handleSavePreferences}
                >
                  <FontAwesomeIcon icon={faCheck} />
                  Save Selection
                </button>
                <button 
                  className={styles.btnAccept}
                  onClick={handleAcceptAll}
                >
                  Accept All
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </>
  );
};

export default CookieConsent;

