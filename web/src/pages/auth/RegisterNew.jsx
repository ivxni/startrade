import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { motion, AnimatePresence } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faEnvelope, 
  faLock, 
  faUser,
  faEye, 
  faEyeSlash,
  faArrowRight,
  faChartLine,
  faBrain,
  faShieldAlt,
  faCheck
} from "@fortawesome/free-solid-svg-icons";
import styles from "./AuthNew.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";
import API_URL from "../../config/api";

const RegisterNew = () => {
  const navigate = useNavigate(); 

  // Step management: 1 = Email, 2 = Verify Code, 3 = Complete Registration
  const [step, setStep] = useState(1);
  const [email, setEmail] = useState("");
  const [verificationCode, setVerificationCode] = useState("");
  const [success, setSuccess] = useState("");
  
  const [formData, setFormData] = useState({
    name: "",
    email: "",
    password: "",
    confirmPassword: ""
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [acceptTerms, setAcceptTerms] = useState(false);

  const passwordRequirements = [
    { met: formData.password.length >= 8, text: "At least 8 characters" },
    { met: /[A-Z]/.test(formData.password), text: "One uppercase letter" },
    { met: /[0-9]/.test(formData.password), text: "One number" },
    { met: /[!@#$%^&*]/.test(formData.password), text: "One special character" }
  ];

  const handleChange = (e) => {
    const { name, value } = e.target;
    if (name === 'email') setEmail(value);
    if (name === 'verificationCode') setVerificationCode(value);
    
    setFormData({
      ...formData,
      [name]: value
    });
    setError("");
  };

  // Step 1: Send verification code to email
  const handleEmailSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_URL}/api/auth/send-verification-code`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
      });
      const data = await response.json();

      if (response.ok) {
        setSuccess(data.message);
        setStep(2); // Move to verification step
      } else {
        setError(data.detail || 'Failed to send verification code.');
      }
    } catch (err) {
      setError('Unable to connect to server. Please make sure the backend is running.');
    } finally {
      setIsLoading(false);
    }
  };

  // Step 2: Verify the code
  const handleVerifyCode = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_URL}/api/auth/verify-code`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, code: verificationCode })
      });
      const data = await response.json();

      if (response.ok) {
        setSuccess(data.message);
        setFormData({ ...formData, email }); // Set email in formData
        setStep(3); // Move to registration step
      } else {
        setError(data.detail || 'Failed to verify code.');
      }
    } catch (err) {
      setError('Unable to connect to server.');
    } finally {
      setIsLoading(false);
    }
  };

  // Step 3: Complete registration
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

    if (!acceptTerms) {
      setError("Please accept the terms and conditions");
      setIsLoading(false);
      return;
    }

    const allRequirementsMet = passwordRequirements.every(req => req.met);
    if (!allRequirementsMet) {
      setError("Password does not meet all requirements");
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
          email: email, // Use verified email
          password: formData.password
        })
      });

      const data = await response.json();

      if (response.ok) {
        // Store token
        localStorage.setItem('auth_token', data.token);
        localStorage.setItem('user', JSON.stringify(data.user));
        
        // Redirect to dashboard
        navigate(`/dashboard`);
      } else {
        setError(data.detail || 'Registration failed. Please try again.');
      }
    } catch (err) {
      setError('Unable to connect to server. Please make sure the backend is running.');
      console.error('Registration error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const benefits = [
    { icon: faChartLine, text: "Access to 7 major trading pairs" },
    { icon: faBrain, text: "AI-powered trading signals" },
    { icon: faShieldAlt, text: "Advanced risk management" }
  ];

  return (
    <div className={styles.authPage}>
      <SEO 
        title="Register - StarTrade AI"
        description="Create your account and start automated AI trading with 89.4% accuracy."
        keywords="register, sign up, AI trading bot, StarTrade"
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
              <h1>Create your account</h1>
              <p>Start your AI trading journey today</p>
            </div>

            {/* Step Indicator */}
            {step > 1 && (
              <div className={styles.StepIndicator}>
                <div className={`${styles.Step} ${styles.Active}`}>
                  <span>1</span> Email
                </div>
                <div className={`${styles.Step} ${step >= 2 ? styles.Active : ''}`}>
                  <span>2</span> Verify
                </div>
                <div className={`${styles.Step} ${step >= 3 ? styles.Active : ''}`}>
                  <span>3</span> Complete
                </div>
              </div>
            )}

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
              {success && (
                <motion.div 
                  className={styles.AuthSuccess}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                >
                  {success}
                </motion.div>
              )}
            </AnimatePresence>

            {/* Step 1: Email */}
            {step === 1 && (
              <form onSubmit={handleEmailSubmit} className={styles.authForm}>
                <div className={styles.formGroup}>
                  <label htmlFor="email">Email Address</label>
                  <div className={styles.inputWrapper}>
                    <FontAwesomeIcon icon={faEnvelope} />
                    <input
                      type="email"
                      id="email"
                      name="email"
                      value={email}
                      onChange={handleChange}
                      placeholder="you@example.com"
                      required
                      autoComplete="email"
                    />
                  </div>
                </div>

                <Button
                  variant="primary"
                  label={isLoading ? "Sending Code..." : "Send Verification Code"}
                  fullWidth
                  disabled={isLoading}
                  icon={!isLoading && faArrowRight}
                />
              </form>
            )}

            {/* Step 2: Verify Code */}
            {step === 2 && (
              <form onSubmit={handleVerifyCode} className={styles.authForm}>
                <div className={styles.VerificationInfo}>
                  <p>A 6-digit verification code has been sent to:</p>
                  <strong>{email}</strong>
                  <p className={styles.CodeNote}>Please check your inbox and spam folder.</p>
                </div>
                
                <div className={styles.formGroup}>
                  <label htmlFor="verificationCode">Verification Code</label>
                  <div className={styles.inputWrapper}>
                    <FontAwesomeIcon icon={faLock} />
                    <input
                      type="text"
                      id="verificationCode"
                      name="verificationCode"
                      value={verificationCode}
                      onChange={handleChange}
                      placeholder="Enter 6-digit code"
                      required
                      maxLength={6}
                      autoComplete="off"
                    />
                  </div>
                </div>

                <Button
                  variant="primary"
                  label={isLoading ? "Verifying..." : "Verify Code"}
                  fullWidth
                  disabled={isLoading}
                  icon={!isLoading && faArrowRight}
                />
              </form>
            )}

            {/* Step 3: Complete Registration */}
            {step === 3 && (
              <form onSubmit={handleSubmit} className={styles.authForm}>
              <div className={styles.formGroup}>
                <label htmlFor="name">Full Name</label>
                <div className={styles.inputWrapper}>
                  <FontAwesomeIcon icon={faUser} />
                  <input
                    type="text"
                    id="name"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    placeholder="John Doe"
                    required
                    autoComplete="name"
                  />
                </div>
              </div>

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
                <label htmlFor="password">Password</label>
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
                    autoComplete="new-password"
                  />
                  <button
                    type="button"
                    className={styles.togglePassword}
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    <FontAwesomeIcon icon={showPassword ? faEyeSlash : faEye} />
                  </button>
                </div>
                
                {formData.password && (
                  <motion.div 
                    className={styles.passwordRequirements}
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                  >
                    {passwordRequirements.map((req, index) => (
                      <div 
                        key={index} 
                        className={`${styles.requirement} ${req.met ? styles.met : ''}`}
                      >
                        <FontAwesomeIcon icon={faCheck} />
                        <span>{req.text}</span>
                      </div>
                    ))}
                  </motion.div>
                )}
              </div>

              <div className={styles.formGroup}>
                <label htmlFor="confirmPassword">Confirm Password</label>
                <div className={styles.inputWrapper}>
                  <FontAwesomeIcon icon={faLock} />
                  <input
                    type={showConfirmPassword ? "text" : "password"}
                    id="confirmPassword"
                    name="confirmPassword"
                    value={formData.confirmPassword}
                    onChange={handleChange}
                    placeholder="••••••••"
                    required
                    autoComplete="new-password"
                  />
                  <button
                    type="button"
                    className={styles.togglePassword}
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  >
                    <FontAwesomeIcon icon={showConfirmPassword ? faEyeSlash : faEye} />
                  </button>
                </div>
              </div>

              <div className={styles.rememberRow}>
                <label className={styles.checkbox}>
                  <input
                    type="checkbox"
                    checked={acceptTerms}
                    onChange={(e) => setAcceptTerms(e.target.checked)}
                  />
                  <span>
                    I agree to the{" "}
                    <Link to={`/terms-of-service`}>Terms</Link> and{" "}
                    <Link to={`/privacy-policy`}>Privacy Policy</Link>
                  </span>
                </label>
              </div>

              <Button
                variant="primary"
                label={isLoading ? "Creating account..." : "Create Account"}
                fullWidth
                disabled={isLoading || !acceptTerms}
                icon={!isLoading && faArrowRight}
              />
            </form>
            )}

            <div className={styles.divider}>
              <span>Already have an account?</span>
            </div>

            <Link to={`/login`} className={styles.altAction}>
              <Button variant="secondary" label="Sign In" fullWidth />
            </Link>
          </div>

          <div className={styles.features}>
            {benefits.map((benefit, index) => (
              <motion.div 
                key={index}
                className={styles.featureItem}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * index }}
              >
                <FontAwesomeIcon icon={benefit.icon} />
                <span>{benefit.text}</span>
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
            <h2>Join the <span className={styles.gradient}>AI Revolution</span></h2>
            <p>Experience the future of trading with our advanced machine learning algorithms.</p>
            
            <div className={styles.statsGrid}>
              <div className={styles.stat}>
                <span className={styles.statValue}>$100K+</span>
                <span className={styles.statLabel}>Volume/Month</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>4.9/5</span>
                <span className={styles.statLabel}>User Rating</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>50+</span>
                <span className={styles.statLabel}>Active Users</span>
              </div>
              <div className={styles.stat}>
                <span className={styles.statValue}>99.9%</span>
                <span className={styles.statLabel}>Uptime</span>
              </div>
            </div>

            <blockquote className={styles.testimonial}>
              <p>"Setup was incredibly easy. I was trading profitably within the first week!"</p>
              <cite>- David Mueller, Forex Enthusiast</cite>
            </blockquote>
          </div>

          <div className={styles.decorativeElement}>
            <div className={styles.floatingCard}>
              <div className={styles.cardHeader}>
                <span className={styles.live}>● LIVE</span>
                <span>AI Performance</span>
              </div>
              <div className={styles.cardChart}>
                <svg viewBox="0 0 100 40" preserveAspectRatio="none">
                  <path
                    d="M0,35 L25,30 L50,20 L75,25 L100,15"
                    stroke="#10b981"
                    strokeWidth="2"
                    fill="none"
                  />
                </svg>
              </div>
              <div className={styles.cardStats}>
                <div>
                  <span className={styles.value}>61.4%</span>
                  <span className={styles.label}>Accuracy</span>
                </div>
                <div>
                  <span className={styles.value}>7 Pairs</span>
                  <span className={styles.label}>Supported</span>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default RegisterNew;
