import { useNavigate } from "react-router-dom";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faTimesCircle } from "@fortawesome/free-solid-svg-icons";
import styles from "./Payment.module.scss";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";

const PaymentCancel = () => {
  const navigate = useNavigate();

  const handleTryAgain = () => {
    navigate("/dashboard/pricing");
  };

  const handleGoToDashboard = () => {
    navigate("/dashboard");
  };

  return (
    <div className={styles.paymentPage}>
      <CleanBackground />
      <SEO
        title="Payment Cancelled - StarTrade"
        description="Your payment was cancelled"
      />

      <div className={styles.container}>
        <div className={styles.card}>
          <div className={styles.iconWrapper}>
            <FontAwesomeIcon icon={faTimesCircle} className={styles.cancelIcon} />
          </div>
          <h1>Payment Cancelled</h1>
          <p>
            Your payment was cancelled. No charges were made to your account.
          </p>
          <p className={styles.subtitle}>
            If you experienced any issues during checkout, please contact our support team.
          </p>

          <div className={styles.actions}>
            <button onClick={handleTryAgain} className={styles.primaryButton}>
              Try Again
            </button>
            <button onClick={handleGoToDashboard} className={styles.secondaryButton}>
              Back to Dashboard
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PaymentCancel;
