import { useState } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import { motion } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faEnvelope, faLock, faUser, faRobot, faKey, faCheckCircle } from "@fortawesome/free-solid-svg-icons";
import styles from "./AuthNew.module.scss";
import Button from "../../components/button/Button";
import Input from "../../components/input/Input";
import SEO from "../../components/seo/SEO";

const Register = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';

  const [step, setStep] = useState(1); // 1: Enter Email, 2: Verify Code, 3: Complete Registration
  const [email, setEmail] = useState("");
  const [verificationCode, setVerificationCode] = useState("");
  const [formData, setFormData] = useState({
    name: "",
    password: "",
    confirmPassword: ""
  });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState({
    length: false,
    uppercase: false,
    number: false,
    special: false
  });

  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const handleEmailSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_URL}/api/auth/send-verification-code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email })
      });

      const data = await response.json();

      if (response.ok) {
        setSuccess("Verification code sent! Please check your email and server console.");
        setTimeout(() => setStep(2), 1500);
      } else {
        setError(data.detail || 'Failed to send verification code');
      }
    } catch (err) {
      setError('Unable to connect to server. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCodeVerification = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_URL}/api/auth/verify-code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          email, 
          code: verificationCode 
        })
      });

      const data = await response.json();

      if (response.ok) {
        setSuccess("Email verified! Please complete your registration.");
        setTimeout(() => setStep(3), 1500);
      } else {
        setError(data.detail || 'Invalid verification code');
      }
    } catch (err) {
      setError('Unable to connect to server. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleRegistrationSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");

    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError("Passwords do not match");
      setIsLoading(false);
      return;
    }

    // Check all password requirements
    if (!passwordStrength.length) {
      setError("Password must be at least 8 characters long");
      setIsLoading(false);
      return;
    }

    if (!passwordStrength.uppercase) {
      setError("Password must contain at least one uppercase letter");
      setIsLoading(false);
      return;
    }

    if (!passwordStrength.number) {
      setError("Password must contain at least one number");
      setIsLoading(false);
      return;
    }

    if (!passwordStrength.special) {
      setError("Password must contain at least one special character (!@#$%^&*)");
      setIsLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_URL}/api/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: formData.name,
          email: email,
          password: formData.password
        })
      });

      const data = await response.json();

      if (response.ok) {
        // Store token
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        setSuccess("Account created successfully! Redirecting...");
        setTimeout(() => navigate(`/${currentLang}/dashboard`), 1500);
      } else {
        setError(data.detail || 'Registration failed. Please try again.');
      }
    } catch (err) {
      setError('Unable to connect to server. Please try again later.');
    } finally {
      setIsLoading(false);
    }
  };

  const checkPasswordStrength = (password) => {
    setPasswordStrength({
      length: password.length >= 8,
      uppercase: /[A-Z]/.test(password),
      number: /[0-9]/.test(password),
      special: /[!@#$%^&*(),.?":{}|<>]/.test(password)
    });
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({
      ...formData,
      [name]: value
    });
    
    // Check password strength in real-time
    if (name === 'password') {
      checkPasswordStrength(value);
    }
    
    setError("");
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
            <p>
              {step === 1 && "Enter your email to begin"}
              {step === 2 && "Verify your email address"}
              {step === 3 && "Complete your registration"}
            </p>
          </div>

          {/* Step Indicator */}
          <div className={styles.StepIndicator}>
            <div className={`${styles.Step} ${step >= 1 ? styles.Active : ''}`}>
              <span>1</span> Email
            </div>
            <div className={`${styles.Step} ${step >= 2 ? styles.Active : ''}`}>
              <span>2</span> Verify
            </div>
            <div className={`${styles.Step} ${step >= 3 ? styles.Active : ''}`}>
              <span>3</span> Register
            </div>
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

          {success && (
            <motion.div 
              className={styles.AuthSuccess}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <FontAwesomeIcon icon={faCheckCircle} /> {success}
            </motion.div>
          )}

          {/* STEP 1: Enter Email */}
          {step === 1 && (
            <form onSubmit={handleEmailSubmit} className={styles.AuthForm}>
              <div className={styles.InputGroup}>
                <label htmlFor="email">
                  <FontAwesomeIcon icon={faEnvelope} />
                  Email Address
                </label>
                <Input
                  type="email"
                  id="email"
                  name="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                />
              </div>

              <Button
                type="submit"
                variant="primary"
                label={isLoading ? "Sending Code..." : "Send Verification Code"}
                disabled={isLoading}
                fullWidth
              />
            </form>
          )}

          {/* STEP 2: Verify Code */}
          {step === 2 && (
            <form onSubmit={handleCodeVerification} className={styles.AuthForm}>
              <div className={styles.VerificationInfo}>
                <p>We sent a 6-digit code to:</p>
                <strong>{email}</strong>
                <p className={styles.CodeNote}>
                  Check your email and server console for the code.
                  Code expires in 10 minutes.
                </p>
              </div>

              <div className={styles.InputGroup}>
                <label htmlFor="code">
                  <FontAwesomeIcon icon={faKey} />
                  Verification Code
                </label>
                <Input
                  type="text"
                  id="code"
                  name="code"
                  value={verificationCode}
                  onChange={(e) => setVerificationCode(e.target.value)}
                  placeholder="123456"
                  required
                  maxLength={6}
                  pattern="\d{6}"
                />
              </div>

              <Button
                type="submit"
                variant="primary"
                label={isLoading ? "Verifying..." : "Verify Code"}
                disabled={isLoading}
                fullWidth
              />

              <Button
                type="button"
                variant="secondary"
                label="← Back"
                onClick={() => setStep(1)}
                fullWidth
              />
            </form>
          )}

          {/* STEP 3: Complete Registration */}
          {step === 3 && (
            <form onSubmit={handleRegistrationSubmit} className={styles.AuthForm}>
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
                
                {/* Password Strength Indicator */}
                {formData.password && (
                  <div className={styles.PasswordStrength} style={{ color: '#fff' }}>
                    <div className={styles.StrengthItem} style={{ color: 'rgba(255, 255, 255, 0.9)' }}>
                      <span className={passwordStrength.length ? styles.Valid : styles.Invalid}>
                        {passwordStrength.length ? '✓' : '○'}
                      </span>
                      <span style={{ color: 'rgba(255, 255, 255, 0.9)' }}>At least 8 characters</span>
                    </div>
                    <div className={styles.StrengthItem} style={{ color: 'rgba(255, 255, 255, 0.9)' }}>
                      <span className={passwordStrength.uppercase ? styles.Valid : styles.Invalid}>
                        {passwordStrength.uppercase ? '✓' : '○'}
                      </span>
                      <span style={{ color: 'rgba(255, 255, 255, 0.9)' }}>One uppercase letter</span>
                    </div>
                    <div className={styles.StrengthItem} style={{ color: 'rgba(255, 255, 255, 0.9)' }}>
                      <span className={passwordStrength.number ? styles.Valid : styles.Invalid}>
                        {passwordStrength.number ? '✓' : '○'}
                      </span>
                      <span style={{ color: 'rgba(255, 255, 255, 0.9)' }}>One number</span>
                    </div>
                    <div className={styles.StrengthItem} style={{ color: 'rgba(255, 255, 255, 0.9)' }}>
                      <span className={passwordStrength.special ? styles.Valid : styles.Invalid}>
                        {passwordStrength.special ? '✓' : '○'}
                      </span>
                      <span style={{ color: 'rgba(255, 255, 255, 0.9)' }}>One special character (!@#$%^&*)</span>
                    </div>
                  </div>
                )}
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

              <Button
                type="button"
                variant="secondary"
                label="← Back"
                onClick={() => setStep(2)}
                fullWidth
              />
            </form>
          )}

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
