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
import SEO from "../../components/seo/SEO";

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
      onlyOnce: true,  // Can only be purchased once
      restrictions: 'Limited to 3 Trading Pairs (EUR/USD, GBP/USD, USD/JPY)',
      prices: {
        weekly: { amount: 45, period: 'week' },
        monthly: { amount: null, period: 'month' },
        yearly: { amount: null, period: 'year' }
      },
      features: {
        core: [
          { icon: faChartLine, text: '3 Trading Pairs (EUR, GBP, USD)', highlight: true, warning: true },
          { icon: faShieldAlt, text: 'Default Risk Settings (Locked)', highlight: true, warning: true },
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
        'Basic documentation',
        '⚠️ Can only be purchased once per account'
      ]
    },
    professional: {
      name: 'Professional',
      icon: faCrown,
      tagline: 'Most popular',
      description: 'Full access to all 7 trading pairs. Monthly subscription that can be renewed anytime.',
      color: '#8b5cf6',
      popular: true,
      renewable: true,  // Can be purchased multiple times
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
        'Video tutorials',
        '✅ Can be renewed/extended anytime'
      ]
    },
    enterprise: {
      name: 'Enterprise',
      icon: faBuilding,
      tagline: 'Best value - Save 27%',
      description: 'Full access to all 7 trading pairs for a whole year. Best value with annual billing and VIP support.',
      color: '#06b6d4',
      enterprise: true,
      renewable: true,  // Can be purchased multiple times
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
        'Dedicated account manager',
        'Best value - Annual billing'
      ]
    }
  };

  const plan = plans[planId] || plans.starter;
  const currentPrice = plan.prices[billingCycle];

  const handlePurchase = async () => {
    setIsLoading(true);
    
    try {
      if (plan.enterprise) {
        window.location.href = 'mailto:sales@startrade.app?subject=Enterprise%20Plan%20Inquiry';
        return;
      }
      
      const token = localStorage.getItem('auth_token');
      if (!token) {
        alert('Please login first');
        navigate('/login');
        return;
      }
      
      // Call backend to create checkout session
      const response = await fetch('http://localhost:8000/api/payment/create-checkout-session', {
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
      
      // In production, redirect to Stripe
      // window.location.href = data.url;
      
      // For development, redirect to success page
      if (data.dev_mode) {
        window.location.href = data.url;
      }
      
    } catch (error) {
      console.error('Payment error:', error);
      alert('An error occurred. Please try again.');
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.productPage}>
      <SEO 
        title={`${plan.name} Plan - StarTrade AI`}
        description={plan.description}
        keywords={`${plan.name.toLowerCase()} plan, trading bot license, forex trading`}
      />

      {/* Background */}
      <div className={styles.productBackground}>
        <div className={styles.gradientOrb} />
        <div className={styles.gridPattern} />
      </div>

      <div className={styles.productContainer}>
        {/* Header */}
        <motion.div 
          className={styles.productHeader}
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <button
            className={styles.backButton}
            onClick={() => navigate('/dashboard/pricing')}
          >
            <FontAwesomeIcon icon={faArrowLeft} />
            <span>Back to Pricing</span>
          </button>

          {plan.popular && (
            <div className={styles.popularBadge}>
              <FontAwesomeIcon icon={faBolt} />
              Most Popular Choice
            </div>
          )}
        </motion.div>

        <div className={styles.productContent}>
          {/* Left Column - Plan Info */}
          <motion.div 
            className={styles.planInfo}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div 
              className={styles.planIcon}
              style={{ backgroundColor: plan.color }}
            >
              <FontAwesomeIcon icon={plan.icon} />
            </div>

            <h1 className={styles.planName}>{plan.name}</h1>
            <p className={styles.planTagline}>{plan.tagline}</p>
            <p className={styles.planDescription}>{plan.description}</p>

            <div className={styles.featuresSection}>
              <h3>Core Features</h3>
              <ul className={styles.featuresList}>
                {plan.features.core.map((feature, index) => (
                  <li key={index} className={`${styles.featureItem} ${feature.highlight ? styles.highlight : ''}`}>
                    <div className={styles.featureIcon}>
                      <FontAwesomeIcon icon={feature.icon} />
                    </div>
                    <span>{feature.text}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className={styles.featuresSection}>
              <h3>Support & Services</h3>
              <ul className={styles.featuresList}>
                {plan.features.support.map((feature, index) => (
                  <li key={index} className={`${styles.featureItem} ${feature.highlight ? styles.highlight : ''}`}>
                    <div className={styles.featureIcon}>
                      <FontAwesomeIcon icon={feature.icon} />
                    </div>
                    <div>
                      <span>{feature.text}</span>
                      {feature.description && (
                        <p className={styles.featureDescription}>{feature.description}</p>
                      )}
                    </div>
                  </li>
                ))}
              </ul>
            </div>

            <div className={styles.includedSection}>
              <h3>What's Included</h3>
              <ul className={styles.includedList}>
                {plan.included.map((item, index) => (
                  <li key={index}>
                    <FontAwesomeIcon icon={faCheck} />
                    <span>{item}</span>
                  </li>
                ))}
              </ul>
            </div>
          </motion.div>

          {/* Right Column - Purchase Card */}
          <motion.div 
            className={styles.purchaseCard}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <div className={styles.priceSection}>
              <h2>Complete Your Purchase</h2>
              
              {(plan.prices.weekly?.amount || plan.prices.monthly?.amount || plan.prices.yearly?.amount) && (
                <div className={styles.billingCycle}>
                  <span>Available:</span>
                  <div className={styles.availablePlan}>
                    {plan.prices.weekly?.amount && <span>Weekly: €{plan.prices.weekly.amount}</span>}
                    {plan.prices.monthly?.amount && <span>Monthly: €{plan.prices.monthly.amount}</span>}
                    {plan.prices.yearly?.amount && (
                      <span>
                        Yearly: €{plan.prices.yearly.amount}
                        {plan.prices.yearly.savings && ` (${plan.prices.yearly.savings})`}
                      </span>
                    )}
                  </div>
                </div>
              )}

              <div className={styles.priceDisplay}>
                {currentPrice.custom ? (
                  <span className={styles.customPrice}>Contact Sales</span>
                ) : (
                  <>
                    <span className={styles.currency}>€</span>
                    <span className={styles.amount}>{currentPrice.amount}</span>
                    <span className={styles.period}>/{currentPrice.period}</span>
                  </>
                )}
              </div>

              {currentPrice.savings && (
                <div className={styles.savings}>
                  You save {currentPrice.savings} with {billingCycle} billing
                </div>
              )}
            </div>

            <div className={styles.purchaseDetails}>
              <div className={styles.detailItem}>
                <FontAwesomeIcon icon={faShieldAlt} />
                <span>Secure checkout with Stripe</span>
              </div>
              <div className={styles.detailItem}>
                <FontAwesomeIcon icon={faClock} />
                <span>Instant activation</span>
              </div>
              <div className={styles.detailItem}>
                <FontAwesomeIcon icon={faCreditCard} />
                <span>All major cards accepted</span>
              </div>
            </div>

            <Button
              variant="primary"
              label={plan.enterprise ? "Contact Sales Team" : isLoading ? "Processing..." : "Proceed to Checkout"}
              fullWidth
              onClick={handlePurchase}
              disabled={isLoading}
            />

            <div className={styles.needHelp}>
              <p>Need help choosing?</p>
              <a href="mailto:support@startrade.app">Contact our sales team</a>
            </div>
          </motion.div>
        </div>

        {/* Testimonial */}
        <motion.div 
          className={styles.testimonialSection}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <div className={styles.testimonialCard}>
            <p>"StarTrade AI has transformed my trading. The {plan.name} plan gives me everything I need to trade confidently with AI assistance."</p>
            <cite>
              <strong>Michael Chen</strong>
              <span>Professional Trader, Singapore</span>
            </cite>
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default ProductDetails;
