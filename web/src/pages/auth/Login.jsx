import { useState } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import { motion } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faEnvelope, faLock, faRobot } from "@fortawesome/free-solid-svg-icons";
import styles from "./Auth.module.scss";
import Button from "../../components/button/Button";
import Input from "../../components/input/Input";
import SEO from "../../components/seo/SEO";

const Login = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [formData, setFormData] = useState({
    email: "",
    password: ""
  });
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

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

    try {
      // TODO: Replace with actual API call
      const response = await fetch('http://localhost:8000/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
      });

      const data = await response.json();

      if (response.ok) {
        // Store token
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        // Redirect to dashboard
        navigate(`/${currentLang}/dashboard`);
      } else {
        setError(data.message || 'Login failed. Please check your credentials.');
      }
    } catch (err) {
      setError('Unable to connect to server. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.AuthPage}>
      <SEO 
        title="Login - AI Trading Bot"
        description="Login to your AI Trading Bot account. Access your dashboard and manage your trading licenses."
        keywords="login, AI trading bot, trading account"
      />
      
      <div className={styles.AuthContainer}>
        <motion.div 
          className={styles.AuthCard}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }}
        >
          <div className={styles.AuthHeader}>
            <FontAwesomeIcon icon={faRobot} className={styles.AuthIcon} />
            <h1>Welcome Back</h1>
            <p>Log in to access your trading dashboard</p>
          </div>

          {error && (
            <motion.div 
              className={styles.AuthError}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              {error}
            </motion.div>
          )}

          <form onSubmit={handleSubmit} className={styles.AuthForm}>
            <div className={styles.InputGroup}>
              <label htmlFor="email">
                <FontAwesomeIcon icon={faEnvelope} />
                Email Address
              </label>
              <Input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="you@example.com"
                required
              />
            </div>

            <div className={styles.InputGroup}>
              <label htmlFor="password">
                <FontAwesomeIcon icon={faLock} />
                Password
              </label>
              <Input
                type="password"
                id="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="Enter your password"
                required
              />
            </div>

            <div className={styles.AuthActions}>
              <label className={styles.Checkbox}>
                <input type="checkbox" />
                <span>Remember me</span>
              </label>
              <Link to={`/${currentLang}/forgot-password`} className={styles.ForgotLink}>
                Forgot password?
              </Link>
            </div>

            <Button
              type="submit"
              variant="primary"
              label={isLoading ? "Logging in..." : "Log In"}
              disabled={isLoading}
              fullWidth
            />
          </form>

          <div className={styles.AuthFooter}>
            <p>
              Don't have an account?{" "}
              <Link to={`/${currentLang}/register`}>Sign up</Link>
            </p>
          </div>
        </motion.div>

        <motion.div 
          className={styles.AuthSidebar}
          initial={{ opacity: 0, x: 50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
        >
          <h2>Start Trading with AI</h2>
          <ul>
            <li>✓ 89.4% average model accuracy</li>
            <li>✓ 7 major trading pairs</li>
            <li>✓ 24/7 automated trading</li>
            <li>✓ Advanced risk management</li>
            <li>✓ Real-time performance tracking</li>
          </ul>
        </motion.div>
      </div>
    </div>
  );
};

export default Login;

