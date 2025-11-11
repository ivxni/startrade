import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import styles from "./PaymentSuccess.module.scss";
import SEO from "../../components/seo/SEO";

const PaymentSuccess = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [licenseKey, setLicenseKey] = useState("");
  const [planName, setPlanName] = useState("");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const key = searchParams.get("license_key");
    const plan = searchParams.get("plan");
    
    if (key) setLicenseKey(key);
    if (plan) setPlanName(plan);
  }, [searchParams]);

  const handleCopyKey = () => {
    navigator.clipboard.writeText(licenseKey);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={styles.paymentPage}>
      <SEO 
        title="Payment Successful - StarTrade AI"
        description="Your payment was successful"
      />

      <div className={styles.container}>
        <motion.div 
          className={styles.successCard}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
        >
          <div className={styles.successIcon}>
            <svg width="80" height="80" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="#10b981" strokeWidth="2"/>
              <path d="M8 12l2 2 4-4" stroke="#10b981" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>

          <h1>Payment Successful!</h1>
          <p className={styles.subtitle}>
            Your {planName} license has been activated successfully
          </p>

          {licenseKey && (
            <div className={styles.licenseSection}>
              <h2>Your License Key</h2>
              <p className={styles.licenseDesc}>
                Save this key for your records. You can also find it in your dashboard.
              </p>
              
              <div className={styles.licenseKeyBox}>
                <code>{licenseKey}</code>
                <button 
                  className={styles.copyBtn}
                  onClick={handleCopyKey}
                >
                  {copied ? "✓ Copied!" : "📋 Copy"}
                </button>
              </div>
            </div>
          )}

          <div className={styles.nextSteps}>
            <h3>Next Steps</h3>
            <ol className={styles.stepsList}>
              <li>
                <span className={styles.stepNumber}>1</span>
                <div>
                  <h4>Download the Trading Bot</h4>
                  <p>Get the latest version from your dashboard</p>
                </div>
              </li>
              <li>
                <span className={styles.stepNumber}>2</span>
                <div>
                  <h4>Install & Activate</h4>
                  <p>Follow the setup guide to get started</p>
                </div>
              </li>
              <li>
                <span className={styles.stepNumber}>3</span>
                <div>
                  <h4>Connect MT5</h4>
                  <p>Link your MetaTrader 5 account and start trading</p>
                </div>
              </li>
            </ol>
          </div>

          <div className={styles.actions}>
            <button 
              className={styles.primaryBtn}
              onClick={() => navigate('/dashboard')}
            >
              Go to Dashboard
            </button>
            <button 
              className={styles.secondaryBtn}
              onClick={() => navigate('/')}
            >
              Back to Home
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default PaymentSuccess;

