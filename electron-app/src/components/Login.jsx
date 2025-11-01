import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faUser, faLock, faExclamationTriangle } from '@fortawesome/free-solid-svg-icons';
import GlowButton from './GlowButton';
import styles from './Login.module.scss';
import logoText from '../assets/img/logotext.png';

const Login = ({ onSwitchToRegister }) => {
  const { login } = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!username || !password) {
      setError('Please fill in all fields');
      setLoading(false);
      return;
    }

    const result = await login(username, password);
    
    if (!result.success) {
      setError(result.error);
    }
    
    setLoading(false);
  };

  return (
    <div className={styles.authContainer}>
      <div className={styles.authCard}>
        <div className={styles.logoSection}>
          <img src={logoText} alt="StarTrade" className={styles.logo} />
          <p className={styles.tagline}>AI-Powered Trading Bot</p>
        </div>

        <form onSubmit={handleSubmit} className={styles.authForm}>
          <h2 className={styles.title}>Welcome Back</h2>
          <p className={styles.subtitle}>Sign in to your account</p>

          {error && (
            <div className={styles.errorBox}>
              <FontAwesomeIcon icon={faExclamationTriangle} />
              <span>{error}</span>
            </div>
          )}

          <div className={styles.formGroup}>
            <label htmlFor="username">
              <FontAwesomeIcon icon={faUser} className={styles.inputIcon} />
              Username
            </label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter your username"
              disabled={loading}
              autoComplete="username"
            />
          </div>

          <div className={styles.formGroup}>
            <label htmlFor="password">
              <FontAwesomeIcon icon={faLock} className={styles.inputIcon} />
              Password
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              disabled={loading}
              autoComplete="current-password"
            />
          </div>

          <div className={styles.buttonGroup}>
            <GlowButton
              label={loading ? 'Signing in...' : 'Sign In'}
              onClick={handleSubmit}
              disabled={loading}
            />
          </div>

          <div className={styles.switchAuth}>
            <span>Don't have an account?</span>
            <button
              type="button"
              onClick={onSwitchToRegister}
              className={styles.switchButton}
              disabled={loading}
            >
              Create Account
            </button>
          </div>
        </form>

        <div className={styles.footer}>
          <span>© 2025 WebLabs. All rights reserved.</span>
        </div>
      </div>
    </div>
  );
};

export default Login;

