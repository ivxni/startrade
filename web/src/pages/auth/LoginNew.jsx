import { useState } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import { motion, AnimatePresence } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faEnvelope, 
  faLock, 
  faEye, 
  faEyeSlash,
  faArrowRight,
  faChartLine,
  faBrain,
  faShieldAlt
} from "@fortawesome/free-solid-svg-icons";
import styles from "./AuthNew.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";
import logoText from "../../assets/img/logotext.png";

const LoginNew = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [formData, setFormData] = useState({
    email: "",
    password: ""
  });
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");

    console.log('[LOGIN] Attempting login with:', formData.email);

    try {
      const response = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: formData.email,
          password: formData.password
        })
      });

      console.log('[LOGIN] Response status:', response.status);
      console.log('[LOGIN] Response headers:', [...response.headers.entries()]);

      const data = await response.json();
      console.log('[LOGIN] Response data:', data);

      if (response.ok) {
        console.log('[LOGIN] Success! Token received');
        // Store token
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        // Redirect to home page
        navigate(`/${currentLang}`);
      } else {
        console.error('[LOGIN] Failed:', data);
        setError(data.detail || 'Invalid email or password');
      }
    } catch (err) {
      console.error('[LOGIN] Error:', err);
      setError('Unable to connect to server. Please make sure the backend is running on http://localhost:8000');
    } finally {
      setIsLoading(false);
    }
  };

  const features = [
    { icon: faChartLine, text: "Real-time trading signals" },
    { icon: faBrain, text: "86.4% AI accuracy" },
    { icon: faShieldAlt, text: "Secure & encrypted" }
  ];

  return (
    <div className={styles.authPage}>
      <SEO 
        title="Login - StarTrade AI"
        description="Access your AI trading dashboard and manage your automated trading strategies."
        keywords="login, AI trading bot, StarTrade"
      />
      
      {/* Background */}
      <div className={styles.authBackground}>
        <div className={styles.gradientOrb1} />
        <div className={styles.gradientOrb2} />
        <div className={styles.gridPattern} />
      </div>

      <div className={styles.authContainer}>
        {/* Left Side - Form */}
        <motion.div 
          className={styles.authFormSection}
          initial={{ opacity: 0, x: -30 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className={styles.formContent}>
            <div className={styles.formHeader}>
              <h1>Welcome back</h1>
              <p>Enter your credentials to access your dashboard</p>
            </div>

            <AnimatePresence mode="wait">
              {error && (
                <motion.div 
                  className={styles.errorMessage}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                >
                  {error}
                </motion.div>
              )}
            </AnimatePresence>

            <form onSubmit={handleSubmit} className={styles.authForm}>
              <div className={styles.formGroup}>
                <label htmlFor="email">Email</label>
                <div className={styles.inputWrapper}>
                  <FontAwesomeIcon icon={faEnvelope} />
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={formData.email}
                    onChange={handleChange}
                    placeholder="you@example.com"
                    required
                    autoComplete="email"
                  />
                </div>
              </div>

              <div className={styles.formGroup}>
                <div className={styles.labelRow}>
                  <label htmlFor="password">Password</label>
                  <Link to="#" className={styles.forgotLink}>
                    Forgot password?
                  </Link>
                </div>
                <div className={styles.inputWrapper}>
                  <FontAwesomeIcon icon={faLock} />
                  <input
                    type={showPassword ? "text" : "password"}
                    id="password"
                    name="password"
                    value={formData.password}
                    onChange={handleChange}
                    placeholder="••••••••"
                    required
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    className={styles.togglePassword}
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    <FontAwesomeIcon icon={showPassword ? faEyeSlash : faEye} />
                  </button>
                </div>
              </div>

              <div className={styles.rememberRow}>
                <label className={styles.checkbox}>
                  <input
                    type="checkbox"
                    checked={rememberMe}
                    onChange={(e) => setRememberMe(e.target.checked)}
                  />
                  <span>Remember me for 30 days</span>
                </label>
              </div>

              <Button
                variant="primary"
                label={isLoading ? "Signing in..." : "Sign In"}
                fullWidth
                disabled={isLoading}
                icon={!isLoading && faArrowRight}
              />
            </form>

            <div className={styles.divider}>
              <span>New to StarTrade?</span>
            </div>

            <Link to={`/${currentLang}/register`} className={styles.altAction}>
              <Button variant="secondary" label="Create Account" fullWidth />
            </Link>
          </div>

          <div className={styles.features}>
            {features.map((feature, index) => (
              <motion.div 
                key={index}
                className={styles.featureItem}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index }}
              >
                <FontAwesomeIcon icon={feature.icon} />
                <span>{feature.text}</span>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Right Side - Info */}
        <motion.div 
          className={styles.authInfoSection}
          initial={{ opacity: 0, x: 30 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <div className={styles.infoContent}>
            <h2>Start Trading with <span className={styles.gradient}>AI Power</span></h2>
            <p>Join thousands of traders using our advanced AI algorithms for automated forex trading.</p>
            
            <div className={styles.statsGrid}>
              <div className={styles.stat}>
                <span className={styles.statValue}>86.4%</span>
                <span className={styles.statLabel}>Win Rate</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>24/7</span>
                <span className={styles.statLabel}>Trading</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>7</span>
                <span className={styles.statLabel}>Pairs</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>500+</span>
                <span className={styles.statLabel}>Users</span>
              </div>
            </div>

            <blockquote className={styles.testimonial}>
              <p>"StarTrade transformed my trading. The AI catches opportunities I would have missed."</p>
              <cite>- Michael Chen, Professional Trader</cite>
            </blockquote>
          </div>

          <div className={styles.decorativeElement}>
            <div className={styles.floatingCard}>
              <div className={styles.cardHeader}>
                <span className={styles.live}>● LIVE</span>
                <span>Trading Active</span>
              </div>
              <div className={styles.cardChart}>
                <svg viewBox="0 0 100 40" preserveAspectRatio="none">
                  <path
                    d="M0,30 L20,25 L40,15 L60,20 L80,10 L100,5"
                    stroke="#10b981"
                    strokeWidth="2"
                    fill="none"
                  />
                </svg>
              </div>
              <div className={styles.cardStats}>
                <div>
                  <span className={styles.value}>+12.8%</span>
                  <span className={styles.label}>Today</span>
                </div>
                <div>
                  <span className={styles.value}>86.4%</span>
                  <span className={styles.label}>Accuracy</span>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default LoginNew;
