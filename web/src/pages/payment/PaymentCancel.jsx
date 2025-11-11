import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import styles from "./PaymentCancel.module.scss";
import SEO from "../../components/seo/SEO";

const PaymentCancel = () => {
  const navigate = useNavigate();

  return (
    <div className={styles.paymentPage}>
      <SEO 
        title="Payment Cancelled - StarTrade AI"
        description="Your payment was cancelled"
      />

      <div className={styles.container}>
        <motion.div 
          className={styles.cancelCard}
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
        >
          <div className={styles.cancelIcon}>
            <svg width="80" height="80" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="#f59e0b" strokeWidth="2"/>
              <path d="M12 8v4M12 16h.01" stroke="#f59e0b" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>

          <h1>Payment Cancelled</h1>
          <p className={styles.subtitle}>
            Your payment was not processed. No charges have been made to your account.
          </p>

          <div className={styles.infoBox}>
            <h3>What happened?</h3>
            <p>
              The payment process was cancelled before completion. This could be because:
            </p>
            <ul>
              <li>You clicked the back button during checkout</li>
              <li>The payment window was closed</li>
              <li>You decided not to proceed with the purchase</li>
            </ul>
          </div>

          <div className={styles.actions}>
            <button 
              className={styles.primaryBtn}
              onClick={() => navigate('/dashboard/pricing')}
            >
              Try Again
            </button>
            <button 
              className={styles.secondaryBtn}
              onClick={() => navigate('/dashboard')}
            >
              Back to Dashboard
            </button>
          </div>

          <div className={styles.helpSection}>
            <p>Need help choosing a plan?</p>
            <button 
              className={styles.linkBtn}
              onClick={() => window.location.href = "mailto:support@startrade.app"}
            >
              Contact Support →
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default PaymentCancel;

