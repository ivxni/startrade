import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faCheck,
  faArrowLeft,
  faRocket,
  faCrown,
  faBuilding,
  faBolt,
  faShieldAlt,
  faChartLine,
  faHeadset,
  faClock
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardPricing.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const DashboardPricing = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';
  const [billingCycle] = useState('monthly'); // Default billing cycle

  const pricingPlans = [
    {
      id: 'starter',
      name: 'Starter',
      icon: faRocket,
      description: 'Perfect for testing',
      onlyOnce: true,
      features: [
        '3 Trading Pairs (EUR, GBP, USD)',
        'Default Risk Settings (Locked)',
        'Email Support',
        'Standard Analytics',
        'Community Access',
        'Basic Documentation',
        '⚠️ Can only be purchased once'
      ],
      prices: {
        weekly: { amount: 45, savings: null },
        monthly: { amount: null, savings: null },
        yearly: { amount: null, savings: null }
      },
      popular: false,
      color: '#6366f1'
    },
    {
      id: 'professional',
      name: 'Professional',
      icon: faCrown,
      description: 'Most popular',
      renewable: true,
      features: [
        'All 7 Trading Pairs',
        'Advanced Analytics',
        'Priority Support',
        'Custom Risk Management',
        'Strategy Customization',
        'Video Tutorials',
        '✅ Can be renewed anytime'
      ],
      prices: {
        weekly: { amount: null, savings: null },
        monthly: { amount: 139, savings: null },
        yearly: { amount: null, savings: null }
      },
      popular: true,
      color: '#8b5cf6'
    },
    {
      id: 'enterprise',
      name: 'Enterprise',
      icon: faBuilding,
      description: 'Best value',
      renewable: true,
      features: [
        'All 7 Trading Pairs',
        'VIP 1-on-1 Support',
        'Strategy Optimization',
        'Personal Setup Help',
        'Custom Features',
        'Dedicated Manager',
        '✅ Can be renewed anytime'
      ],
      prices: {
        weekly: { amount: null, savings: null },
        monthly: { amount: null, savings: null },
        yearly: { amount: 1199, savings: 'Save 27%' }
      },
      popular: false,
      color: '#06b6d4',
      enterprise: true
    }
  ];

  const handleSelectPlan = (plan) => {
    // Navigate to product details page
    navigate(`/${currentLang}/dashboard/product/${plan.id}?billing=${billingCycle}`);
  };

  const getPriceDisplay = (plan) => {
    // Find the first available price
    let price = null;
    let period = '';
    
    if (plan.prices.weekly?.amount) {
      price = plan.prices.weekly.amount;
      period = 'week';
    } else if (plan.prices.monthly?.amount) {
      price = plan.prices.monthly.amount;
      period = 'month';
    } else if (plan.prices.yearly?.amount) {
      price = plan.prices.yearly.amount;
      period = 'year';
    }
    
    if (!price) {
      return <span className={styles.customPrice}>Contact Sales</span>;
    }
    
    return (
      <>
        <span className={styles.currency}>€</span>
        <span className={styles.amount}>{price}</span>
        <span className={styles.period}>/{period}</span>
      </>
    );
  };

  return (
    <div className={styles.pricingPage}>
      <SEO 
        title="Choose Your Plan - StarTrade AI"
        description="Select the perfect trading bot license for your needs."
        keywords="pricing, trading bot license, subscription plans"
      />

      {/* Background */}
      <div className={styles.pricingBackground}>
        <div className={styles.gradientOrb1} />
        <div className={styles.gradientOrb2} />
        <div className={styles.gridPattern} />
      </div>

      <div className={styles.pricingContainer}>
        {/* Header */}
        <motion.div 
          className={styles.pricingHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <button
            className={styles.backButton}
            onClick={() => navigate(`/${currentLang}/dashboard`)}
          >
            <FontAwesomeIcon icon={faArrowLeft} />
            <span>Back to Dashboard</span>
          </button>

          <div className={styles.headerContent}>
            <h1>Choose Your Trading Plan</h1>
            <p>Unlock the power of AI-driven trading with our flexible license options</p>
          </div>
        </motion.div>

        {/* Pricing Cards */}
        <motion.div 
          className={styles.pricingGrid}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          {pricingPlans.map((plan, index) => (
            <motion.div 
              key={plan.id}
              className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''} ${plan.enterprise ? styles.enterprise : ''}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 + index * 0.1 }}
            >
              {plan.popular && (
                <div className={styles.popularBadge}>
                  <FontAwesomeIcon icon={faBolt} />
                  Most Popular
                </div>
              )}

              <div className={styles.cardHeader}>
                <div 
                  className={styles.planIcon}
                  style={{ backgroundColor: plan.color }}
                >
                  <FontAwesomeIcon icon={plan.icon} />
                </div>
                <h3 className={styles.planName}>{plan.name}</h3>
                <p className={styles.planDescription}>{plan.description}</p>
              </div>

              <div className={styles.priceSection}>
                <div className={styles.priceDisplay}>
                  {getPriceDisplay(plan)}
                </div>
                {plan.prices.yearly?.savings && billingCycle === 'yearly' && (
                  <div className={styles.savings}>
                    {plan.prices.yearly.savings}
                  </div>
                )}
              </div>

              <div className={styles.featuresSection}>
                <ul className={styles.featuresList}>
                  {plan.features.map((feature, idx) => (
                    <li key={idx} className={styles.featureItem}>
                      <FontAwesomeIcon icon={faCheck} className={styles.checkIcon} />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className={styles.cardAction}>
                <Button
                  variant={plan.popular ? "primary" : "secondary"}
                  label={plan.enterprise ? "Contact Sales" : "View Details"}
                  fullWidth
                  onClick={() => plan.enterprise ? window.location.href = `mailto:support@startrade.app` : handleSelectPlan(plan)}
                />
              </div>
            </motion.div>
          ))}
        </motion.div>

        {/* Comparison Features */}
        <motion.div 
          className={styles.comparisonSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <h2>Why Choose StarTrade AI?</h2>
          <div className={styles.comparisonGrid}>
            <div className={styles.comparisonItem}>
              <div className={styles.comparisonIcon}>
                <FontAwesomeIcon icon={faChartLine} />
              </div>
              <h4>86.4% Accuracy</h4>
              <p>Advanced ML models trained on millions of data points</p>
            </div>
            <div className={styles.comparisonItem}>
              <div className={styles.comparisonIcon}>
                <FontAwesomeIcon icon={faShieldAlt} />
              </div>
              <h4>Secure & Reliable</h4>
              <p>Bank-grade security with 99.9% uptime guarantee</p>
            </div>
            <div className={styles.comparisonItem}>
              <div className={styles.comparisonIcon}>
                <FontAwesomeIcon icon={faHeadset} />
              </div>
              <h4>24/7 Support</h4>
              <p>Expert team ready to help you succeed</p>
            </div>
            <div className={styles.comparisonItem}>
              <div className={styles.comparisonIcon}>
                <FontAwesomeIcon icon={faClock} />
              </div>
              <h4>Instant Setup</h4>
              <p>Start trading in minutes with our easy installation</p>
            </div>
          </div>
        </motion.div>

      </div>
    </div>
  );
};

export default DashboardPricing;
