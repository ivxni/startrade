import { useState } from "react";
import { useNavigate, useParams, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faArrowLeft,
  faCheck,
  faShieldAlt,
  faRocket,
  faCrown,
  faBuilding,
  faChartLine,
  faClock,
  faHeadset,
  faDownload,
  faLock,
  faBolt,
  faUser,
  faCreditCard,
  faBook
} from "@fortawesome/free-solid-svg-icons";
import styles from "./ProductDetails.module.scss";
import Button from "../../components/button/Button";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";
import FooterNew from "../../components/footer/FooterNew";
import API_URL from "../../config/api";

const ProductDetails = () => {
  const navigate = useNavigate();
  const { planId } = useParams();
  const [searchParams] = useSearchParams();
  const billingCycle = searchParams.get('billing') || 'monthly';
  
  const [isLoading, setIsLoading] = useState(false);

  const plans = {
    starter: {
      name: 'Starter',
      icon: faRocket,
      tagline: 'Perfect for testing',
      description: 'Get started with AI-powered trading. Limited to 3 major pairs. Can only be purchased once per account.',
      color: '#6366f1',
      highlight: 'Try Risk-Free',
      onlyOnce: true,
      restrictions: 'Limited to 3 Trading Pairs (EUR/USD, GBP/USD, USD/JPY)',
      prices: {
        weekly: { amount: 45, period: 'week' },
        monthly: { amount: null, period: 'month' },
        yearly: { amount: null, period: 'year' }
      },
      features: {
        core: [
          { icon: faChartLine, text: '3 Trading Pairs (EUR, GBP, USD)', highlight: true },
          { icon: faShieldAlt, text: 'Default Risk Settings (Locked)', highlight: true },
          { icon: faHeadset, text: 'Email Support' },
          { icon: faChartLine, text: 'Standard Analytics' },
          { icon: faUser, text: 'Community Access' }
        ],
        support: [
          { icon: faDownload, text: 'Software Updates' },
          { icon: faLock, text: 'Secure License System' },
          { icon: faBook, text: 'Basic Documentation' }
        ]
      },
      included: [
        '3 Major Currency Pairs (EUR/USD, GBP/USD, USD/JPY)',
        'Pre-trained ML models',
        'Automated trade execution',
        'MetaTrader 5 integration',
        'Email support',
        'Basic documentation'
      ]
    },
    professional: {
      name: 'Professional',
      icon: faCrown,
      tagline: 'Most popular',
      description: 'Full access to all 7 trading pairs. Monthly subscription that can be renewed anytime.',
      color: '#8b5cf6',
      highlight: 'Best for Growth',
      prices: {
        weekly: { amount: null, period: 'week' },
        monthly: { amount: 139, period: 'month' },
        yearly: { amount: null, period: 'year' }
      },
      features: {
        core: [
          { icon: faChartLine, text: 'All 7 Trading Pairs', highlight: true },
          { icon: faChartLine, text: 'Advanced Analytics', highlight: true },
          { icon: faHeadset, text: 'Priority Support' },
          { icon: faShieldAlt, text: 'Custom Risk Management', highlight: true },
          { icon: faBolt, text: 'Strategy Customization' }
        ],
        support: [
          { icon: faDownload, text: 'Lifetime Software Updates' },
          { icon: faBook, text: 'Video Tutorials', highlight: true },
          { icon: faLock, text: 'Advanced Security' }
        ]
      },
      included: [
        'All 7 Major Currency Pairs (EUR, GBP, USD, AUD, NZD, CAD, CHF)',
        'Pre-trained ML models',
        'Advanced analytics dashboard',
        'Priority email support',
        'Custom risk management settings',
        'Video tutorials'
      ]
    },
    enterprise: {
      name: 'Enterprise',
      icon: faBuilding,
      tagline: 'Best value – Save 27%',
      description: 'Full access to all 7 trading pairs for a whole year with VIP support and priority development.',
      color: '#06b6d4',
      highlight: 'Maximum Returns',
      prices: {
        weekly: { amount: null, period: 'week' },
        monthly: { amount: null, period: 'month' },
        yearly: { amount: 1199, period: 'year', savings: 'Save 27%' }
      },
      features: {
        core: [
          { icon: faChartLine, text: 'All 7 Trading Pairs', highlight: true },
          { icon: faHeadset, text: 'VIP 1-on-1 Support', highlight: true },
          { icon: faChartLine, text: 'Strategy Optimization' },
          { icon: faUser, text: 'Personal Setup Help', highlight: true },
          { icon: faBolt, text: 'Custom Features' }
        ],
        support: [
          { icon: faDownload, text: 'Priority Updates' },
          { icon: faUser, text: 'Dedicated Manager', highlight: true },
          { icon: faLock, text: 'Premium Support' }
        ]
      },
      included: [
        'Everything in Professional, plus:',
        'VIP 1-on-1 support sessions',
        'Custom strategy optimization',
        'Personal onboarding & setup',
        'Priority feature development',
        'Dedicated account manager'
      ]
    }
  };

  const plan = plans[planId] || plans.starter;

  const getFirstAvailablePrice = () => {
    const order = ['weekly', 'monthly', 'yearly'];
    for (const key of order) {
      const price = plan.prices[key];
      if (price?.amount) {
        return price;
      }
    }
    return null;
  };

  const availablePrices = Object.entries(plan.prices)
    .filter(([, value]) => value?.amount)
    .map(([key, value]) => ({ key, ...value }));

  const currentPrice = plan.prices[billingCycle] || getFirstAvailablePrice() || { custom: true };

  const handlePurchase = async () => {
    setIsLoading(true);
    
    try {
      const token = localStorage.getItem('auth_token');
      if (!token) {
        alert('Please login first');
        navigate('/login');
        return;
      }
      
      const response = await fetch(`${API_URL}/api/payment/create-checkout-session`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          plan_id: planId,
          billing_cycle: billingCycle
        })
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        alert(data.detail || 'Failed to create checkout session');
        setIsLoading(false);
        return;
      }
      
      // Redirect to Stripe Checkout or dev URL
      if (data.url) {
        window.location.href = data.url;
      } else {
        alert('Failed to create checkout session');
        setIsLoading(false);
      }
      
    } catch (error) {
      console.error('Payment error:', error);
      alert('An error occurred. Please try again.');
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.productPage}>
      <CleanBackground />
      <SEO 
        title={`${plan.name} Plan - StarTrade AI`}
        description={plan.description}
        keywords={`${plan.name.toLowerCase()} plan, trading bot license, forex trading`}
      />

      <div className={styles.productContainer}>
        {/* Header with Back Button */}
        <motion.div 
          className={styles.pageHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <button
            className={styles.backButton}
            onClick={() => navigate('/dashboard/pricing')}
          >
            <FontAwesomeIcon icon={faArrowLeft} />
            <span>Back to Pricing</span>
          </button>
        </motion.div>

        {/* Main Content Grid */}
        <div className={styles.contentGrid}>
          {/* Left Column - Plan Details */}
          <div className={styles.leftColumn}>
            {/* Plan Header Card */}
            <motion.div
              className={styles.planHeaderCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
            >
              <div className={styles.planIcon} style={{ background: `${plan.color}15` }}>
                <FontAwesomeIcon icon={plan.icon} style={{ color: plan.color }} />
              </div>
              <div className={styles.planInfo}>
                <h1>{plan.name} Plan</h1>
                <p className={styles.planTagline}>{plan.tagline}</p>
              </div>
              {plan.highlight && (
                <span className={styles.planBadge}>{plan.highlight}</span>
              )}
            </motion.div>

            {/* Description Card */}
            <motion.div
              className={styles.descriptionCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.15 }}
            >
              <h3>
                <FontAwesomeIcon icon={faRocket} />
                About this plan
              </h3>
              <p>{plan.description}</p>
              {plan.onlyOnce && (
                <div className={styles.warningNote}>
                  <FontAwesomeIcon icon={faShieldAlt} />
                  <span>Can only be purchased once per account</span>
                </div>
              )}
            </motion.div>

            {/* Features Card */}
            <motion.div
              className={styles.featuresCard}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <h3>
                <FontAwesomeIcon icon={faChartLine} />
                What's included
              </h3>
              <div className={styles.featuresList}>
                {plan.included.map((item, index) => (
                  <div key={index} className={styles.featureItem}>
                    <FontAwesomeIcon icon={faCheck} />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </motion.div>

            {/* All Features Grid */}
            <motion.div
              className={styles.allFeaturesGrid}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.25 }}
            >
              <div className={styles.featureGroup}>
                <h4>
                  <FontAwesomeIcon icon={faBolt} />
                  Core Capabilities
                </h4>
                <ul>
                  {plan.features.core.map((feature, index) => (
                    <li key={index} className={feature.highlight ? styles.highlighted : ''}>
                      <FontAwesomeIcon icon={feature.icon} />
                      <span>{feature.text}</span>
                    </li>
                  ))}
                </ul>
              </div>
              
              <div className={styles.featureGroup}>
                <h4>
                  <FontAwesomeIcon icon={faHeadset} />
                  Support & Services
                </h4>
                <ul>
                  {plan.features.support.map((feature, index) => (
                    <li key={index} className={feature.highlight ? styles.highlighted : ''}>
                      <FontAwesomeIcon icon={feature.icon} />
                      <span>{feature.text}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </motion.div>
          </div>

          {/* Right Column - Purchase Card (Sticky) */}
          <motion.aside
            className={styles.purchaseCard}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div className={styles.purchaseHeader}>
              <h2>Complete Purchase</h2>
              <div className={styles.priceDisplay}>
                {currentPrice.custom ? (
                  <span className={styles.contactPrice}>Contact Sales</span>
                ) : (
                  <>
                    <span className={styles.currency}>€</span>
                    <span className={styles.amount}>{currentPrice.amount}</span>
                    <span className={styles.period}>/{currentPrice.period}</span>
                  </>
                )}
              </div>
              {currentPrice.savings && (
                <span className={styles.savingsBadge}>{currentPrice.savings}</span>
              )}
            </div>

            {availablePrices.length > 0 && (
              <div className={styles.billingOptions}>
                <h4>Available billing cycles</h4>
                <div className={styles.optionsList}>
                  {availablePrices.map((option) => (
                    <div key={option.key} className={styles.billingOption}>
                      <FontAwesomeIcon icon={faCheck} />
                      <span>
                        <strong>{option.key.charAt(0).toUpperCase() + option.key.slice(1)}</strong>
                        <small>€{option.amount} / {option.period}</small>
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <Button
              variant="primary"
              label={isLoading ? "Processing..." : "Proceed to Checkout"}
              fullWidth
              onClick={handlePurchase}
              disabled={isLoading}
            />

            <div className={styles.trustBadges}>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faShieldAlt} />
                <span>Secure Payment</span>
              </div>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faClock} />
                <span>Instant Access</span>
              </div>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faCreditCard} />
                <span>All Cards Accepted</span>
              </div>
            </div>

            <div className={styles.helpSection}>
              <p>Need help?</p>
              <a href="mailto:contact@startrade.app">
                <FontAwesomeIcon icon={faHeadset} />
                Contact Support
              </a>
            </div>
          </motion.aside>
        </div>
      </div>
      
      <FooterNew />
    </div>
  );
};

export default ProductDetails;
