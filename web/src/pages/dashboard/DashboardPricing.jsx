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
  faClock,
  faInfinity
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardPricing.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const DashboardPricing = () => {
  const navigate = useNavigate();
  const { lang } = useParams();
  const currentLang = lang || 'en';
  const [billingCycle, setBillingCycle] = useState('monthly');

  const pricingPlans = [
    {
      id: 'starter',
      name: 'Starter',
      icon: faRocket,
      description: 'Perfect for individual traders',
      features: [
        '1 Trading License',
        'All 7 Currency Pairs',
        'ML Model Updates',
        'Email Support',
        'Basic Risk Management',
        'Trade History (30 days)'
      ],
      prices: {
        weekly: { amount: 19, savings: null },
        monthly: { amount: 59, savings: '20%' },
        yearly: { amount: 499, savings: '30%' }
      },
      popular: false,
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
    },
    {
      id: 'professional',
      name: 'Professional',
      icon: faCrown,
      description: 'Most popular for serious traders',
      features: [
        '3 Trading Licenses',
        'All 7 Currency Pairs',
        'ML Model Updates',
        'Priority Support 24/7',
        'Advanced Risk Management',
        'Trade History (Unlimited)',
        'Custom Trading Hours',
        'Telegram Notifications'
      ],
      prices: {
        weekly: { amount: 39, savings: null },
        monthly: { amount: 119, savings: '25%' },
        yearly: { amount: 999, savings: '35%' }
      },
      popular: true,
      gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
    },
    {
      id: 'enterprise',
      name: 'Enterprise',
      icon: faBuilding,
      description: 'For trading firms and teams',
      features: [
        'Unlimited Licenses',
        'All 7 Currency Pairs',
        'ML Model Updates',
        'Dedicated Support',
        'Custom Risk Profiles',
        'Trade History (Unlimited)',
        'API Access',
        'White Label Options',
        'Team Management',
        'Performance Analytics'
      ],
      prices: {
        weekly: { amount: null, savings: null },
        monthly: { amount: null, savings: null },
        yearly: { amount: null, savings: null }
      },
      popular: false,
      gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      enterprise: true
    }
  ];

  const handleSelectPlan = (plan) => {
    // Navigate to product details page
    navigate(`/${currentLang}/dashboard/product/${plan.id}?billing=${billingCycle}`);
  };

  const getPriceDisplay = (plan) => {
    if (plan.enterprise) {
      return 'Contact Sales';
    }
    
    const price = plan.prices[billingCycle];
    if (!price.amount) return 'Contact Sales';
    
    return (
      <>
        <span className={styles.currency}>$</span>
        <span className={styles.amount}>{price.amount}</span>
        <span className={styles.period}>/{billingCycle === 'yearly' ? 'year' : billingCycle === 'monthly' ? 'month' : 'week'}</span>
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

          {/* Billing Toggle */}
          <div className={styles.billingToggle}>
            <button
              className={`${styles.toggleOption} ${billingCycle === 'weekly' ? styles.active : ''}`}
              onClick={() => setBillingCycle('weekly')}
            >
              Weekly
            </button>
            <button
              className={`${styles.toggleOption} ${billingCycle === 'monthly' ? styles.active : ''}`}
              onClick={() => setBillingCycle('monthly')}
            >
              Monthly
              {billingCycle === 'monthly' && <span className={styles.saveBadge}>Save 20%</span>}
            </button>
            <button
              className={`${styles.toggleOption} ${billingCycle === 'yearly' ? styles.active : ''}`}
              onClick={() => setBillingCycle('yearly')}
            >
              Yearly
              {billingCycle === 'yearly' && <span className={styles.saveBadge}>Save 30%</span>}
            </button>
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
                  style={{ background: plan.gradient }}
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
                {plan.prices[billingCycle]?.savings && (
                  <div className={styles.savings}>
                    Save {plan.prices[billingCycle].savings} vs weekly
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
                  onClick={() => plan.enterprise ? window.location.href = `mailto:support@startrade.ai` : handleSelectPlan(plan)}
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

        {/* Money Back Guarantee */}
        <motion.div 
          className={styles.guaranteeSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <div className={styles.guaranteeContent}>
            <FontAwesomeIcon icon={faShieldAlt} />
            <div>
              <h3>30-Day Money Back Guarantee</h3>
              <p>Try StarTrade AI risk-free. If you're not satisfied, we'll refund your purchase.</p>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default DashboardPricing;
