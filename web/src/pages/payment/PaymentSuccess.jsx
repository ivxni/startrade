import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faCheckCircle, faSpinner } from "@fortawesome/free-solid-svg-icons";
import styles from "./Payment.module.scss";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";
import API_URL from "../../config/api";

const PaymentSuccess = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState("loading"); // loading, success, error
  const [licenseKey, setLicenseKey] = useState("");

  useEffect(() => {
    const sessionId = searchParams.get("session_id");
    const tier = searchParams.get("tier");
    
    if (tier) {
      // Development mode or direct activation - subscription activated
      setStatus("success");
      return;
    }
    
    if (!sessionId) {
      setStatus("error");
      return;
    }
    
    // Fetch session status from backend
    const fetchSessionStatus = async () => {
      try {
        const token = localStorage.getItem("auth_token");
        const response = await fetch(
          `${API_URL}/api/payment/session-status/${sessionId}`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );
        
        const data = await response.json();
        
        if (response.ok && data.payment_status === "paid") {
          setStatus("success");
          // Subscription is now active!
        } else {
          setStatus("error");
        }
      } catch (error) {
        console.error("Error fetching session status:", error);
        setStatus("error");
      }
    };
    
    fetchSessionStatus();
  }, [searchParams]);

  const handleGoToDashboard = () => {
    navigate("/dashboard");
  };

  return (
    <div className={styles.paymentPage}>
      <CleanBackground />
      <SEO
        title="Payment Successful - StarTrade"
        description="Your payment was successful"
      />

      <div className={styles.container}>
        <div className={styles.card}>
          {status === "loading" && (
            <>
              <div className={styles.iconWrapper}>
                <FontAwesomeIcon icon={faSpinner} spin className={styles.icon} />
              </div>
              <h1>Processing Payment...</h1>
              <p>Please wait while we confirm your payment.</p>
            </>
          )}

          {status === "success" && (
            <>
              <div className={styles.iconWrapper}>
                <FontAwesomeIcon icon={faCheckCircle} className={styles.successIcon} />
              </div>
              <h1>Payment Successful!</h1>
              <p>Thank you for your purchase. Your subscription is now active!</p>
              <p className={styles.subtitle}>
                You can now access all features of your plan.
              </p>
              
              <button onClick={handleGoToDashboard} className={styles.primaryButton}>
                Go to Dashboard
              </button>
            </>
          )}

          {status === "error" && (
            <>
              <div className={styles.iconWrapper}>
                <FontAwesomeIcon icon={faCheckCircle} className={styles.errorIcon} />
              </div>
              <h1>Payment Processing</h1>
              <p>
                Your payment is being processed. Please check your email and dashboard
                for your license key.
              </p>
              <button onClick={handleGoToDashboard} className={styles.primaryButton}>
                Go to Dashboard
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default PaymentSuccess;
