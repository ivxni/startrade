import { useState } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import { motion } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faEnvelope, faLock, faUser, faRobot } from "@fortawesome/free-solid-svg-icons";
import styles from "./Auth.module.scss";
import Button from "../../components/button/Button";
import Input from "../../components/input/Input";
import SEO from "../../components/seo/SEO";

const Register = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [formData, setFormData] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: ""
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

    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError("Passwords do not match");
      setIsLoading(false);
      return;
    }

    if (formData.password.length < 8) {
      setError("Password must be at least 8 characters long");
      setIsLoading(false);
      return;
    }

    try {
      // TODO: Replace with actual API call
      const response = await fetch('http://localhost:8000/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: formData.name,
          email: formData.email,
          password: formData.password
        })
      });

      const data = await response.json();

      if (response.ok) {
        // Store token
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        // Redirect to dashboard
        navigate(`/${currentLang}/dashboard`);
      } else {
        setError(data.message || 'Registration failed. Please try again.');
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
        title="Sign Up - AI Trading Bot"
        description="Create your AI Trading Bot account. Start automated forex trading with machine learning today."
        keywords="sign up, register, AI trading bot, create account"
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
            <h1>Get Started</h1>
            <p>Create your account and start trading with AI</p>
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
              <label htmlFor="name">
                <FontAwesomeIcon icon={faUser} />
                Full Name
              </label>
              <Input
                type="text"
                id="name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="John Doe"
                required
              />
            </div>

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
                placeholder="At least 8 characters"
                required
                minLength={8}
              />
            </div>

            <div className={styles.InputGroup}>
              <label htmlFor="confirmPassword">
                <FontAwesomeIcon icon={faLock} />
                Confirm Password
              </label>
              <Input
                type="password"
                id="confirmPassword"
                name="confirmPassword"
                value={formData.confirmPassword}
                onChange={handleChange}
                placeholder="Repeat your password"
                required
              />
            </div>

            <div className={styles.Terms}>
              <label className={styles.Checkbox}>
                <input type="checkbox" required />
                <span>
                  I agree to the{" "}
                  <Link to={`/${currentLang}/terms-of-service`}>Terms of Service</Link>
                  {" "}and{" "}
                  <Link to={`/${currentLang}/privacy-policy`}>Privacy Policy</Link>
                </span>
              </label>
            </div>

            <Button
              type="submit"
              variant="primary"
              label={isLoading ? "Creating Account..." : "Create Account"}
              disabled={isLoading}
              fullWidth
            />
          </form>

          <div className={styles.AuthFooter}>
            <p>
              Already have an account?{" "}
              <Link to={`/${currentLang}/login`}>Log in</Link>
            </p>
          </div>
        </motion.div>

        <motion.div 
          className={styles.AuthSidebar}
          initial={{ opacity: 0, x: 50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.4, delay: 0.2 }}
        >
          <h2>Why Choose Our Bot?</h2>
          <ul>
            <li>✓ Advanced XGBoost ML models</li>
            <li>✓ Symbol-specific strategies</li>
            <li>✓ Instant setup in 5 minutes</li>
            <li>✓ Comprehensive risk controls</li>
            <li>✓ Real-time dashboard</li>
            <li>✓ Expert support included</li>
          </ul>
          <div className={styles.SidebarStats}>
            <div className={styles.StatItem}>
              <span className={styles.StatNumber}>86.4%</span>
              <span className={styles.StatLabel}>Model Accuracy</span>
            </div>
            <div className={styles.StatItem}>
              <span className={styles.StatNumber}>24/7</span>
              <span className={styles.StatLabel}>Auto Trading</span>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default Register;

