import { useState, useEffect } from "react";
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
  faInfinity,
  faBolt,
  faUser,
  faCreditCard
} from "@fortawesome/free-solid-svg-icons";
import styles from "./ProductDetails.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const ProductDetails = () => {
  const navigate = useNavigate();
  const { lang, planId } = useParams();
  const [searchParams] = useSearchParams();
  const currentLang = lang || 'en';
  const billingCycle = searchParams.get('billing') || 'monthly';
  
  const [isLoading, setIsLoading] = useState(false);

  const plans = {
    starter: {
      name: 'Starter',
      icon: faRocket,
      tagline: 'Perfect for Individual Traders',
      description: 'Get started with AI-powered trading and experience the power of machine learning in forex markets.',
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      prices: {
        weekly: { amount: 19, period: 'week' },
        monthly: { amount: 59, period: 'month', savings: '20%' },
        yearly: { amount: 499, period: 'year', savings: '30%' }
      },
      features: {
        core: [
          { icon: faUser, text: '1 Trading License', highlight: true },
          { icon: faChartLine, text: 'All 7 Major Currency Pairs', highlight: true },
          { icon: faDownload, text: 'Lifetime Software Updates' },
          { icon: faShieldAlt, text: 'ML Model Updates' },
          { icon: faClock, text: 'Trade History (30 days)' }
        ],
        support: [
          { icon: faHeadset, text: 'Email Support', description: 'Response within 24 hours' },
          { icon: faLock, text: 'Secure License System' },
          { icon: faShieldAlt, text: 'Basic Risk Management' }
        ]
      },
      included: [
        'EURUSD, GBPUSD, USDJPY, USDCHF',
        'AUDUSD, USDCAD, NZDUSD pairs',
        'Pre-trained ML models',
        'Automated trade execution',
        'MetaTrader 5 integration',
        'Installation guide & documentation'
      ]
    },
    professional: {
      name: 'Professional',
      icon: faCrown,
      tagline: 'Most Popular for Serious Traders',
      description: 'Scale your trading with multiple licenses and advanced features designed for professional traders.',
      gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
      popular: true,
      prices: {
        weekly: { amount: 39, period: 'week' },
        monthly: { amount: 119, period: 'month', savings: '25%' },
        yearly: { amount: 999, period: 'year', savings: '35%' }
      },
      features: {
        core: [
          { icon: faUser, text: '3 Trading Licenses', highlight: true },
          { icon: faChartLine, text: 'All 7 Major Currency Pairs', highlight: true },
          { icon: faDownload, text: 'Lifetime Software Updates' },
          { icon: faShieldAlt, text: 'ML Model Updates' },
          { icon: faInfinity, text: 'Unlimited Trade History', highlight: true }
        ],
        support: [
          { icon: faHeadset, text: 'Priority Support 24/7', description: 'Live chat & phone support', highlight: true },
          { icon: faBolt, text: 'Telegram Notifications', highlight: true },
          { icon: faShieldAlt, text: 'Advanced Risk Management' },
          { icon: faClock, text: 'Custom Trading Hours' }
        ]
      },
      included: [
        'Everything in Starter, plus:',
        'Multi-account management',
        'Advanced risk profiles',
        'Custom trading schedules',
        'Real-time notifications',
        'Performance analytics dashboard',
        'Priority model updates'
      ]
    },
    enterprise: {
      name: 'Enterprise',
      icon: faBuilding,
      tagline: 'For Trading Firms and Teams',
      description: 'Custom solutions for institutional traders with unlimited licenses and dedicated support.',
      gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
      enterprise: true,
      prices: {
        weekly: { custom: true },
        monthly: { custom: true },
        yearly: { custom: true }
      },
      features: {
        core: [
          { icon: faInfinity, text: 'Unlimited Trading Licenses', highlight: true },
          { icon: faChartLine, text: 'All Currency Pairs + Custom', highlight: true },
          { icon: faDownload, text: 'Priority Updates & Features' },
          { icon: faShieldAlt, text: 'Custom ML Model Training', highlight: true },
          { icon: faInfinity, text: 'Unlimited Everything' }
        ],
        support: [
          { icon: faHeadset, text: 'Dedicated Account Manager', highlight: true },
          { icon: faUser, text: 'Team Management Portal', highlight: true },
          { icon: faShieldAlt, text: 'White Label Options' },
          { icon: faChartLine, text: 'API Access', highlight: true },
          { icon: faClock, text: 'Custom Integration Support' }
        ]
      },
      included: [
        'Everything in Professional, plus:',
        'Dedicated infrastructure',
        'Custom model training',
        'White label branding',
        'API for custom integrations',
        'Team collaboration tools',
        'Compliance reporting',
        'SLA guarantee'
      ]
    }
  };

  const plan = plans[planId] || plans.starter;
  const currentPrice = plan.prices[billingCycle];

  const handlePurchase = () => {
    setIsLoading(true);
    // Simulate redirect to Stripe
    setTimeout(() => {
      if (plan.enterprise) {
        window.location.href = 'mailto:sales@startrade.ai?subject=Enterprise%20Plan%20Inquiry';
      } else {
        // In production, this would redirect to Stripe checkout
        alert(`Redirecting to Stripe checkout for ${plan.name} plan - ${billingCycle} billing`);
      }
      setIsLoading(false);
    }, 1000);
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
        <div 
          className={styles.gradientOrb}
          style={{ background: `${plan.gradient.replace('linear-gradient', 'radial-gradient').replace('135deg', 'circle')}, transparent 70%)` }}
        />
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
            onClick={() => navigate(`/${currentLang}/dashboard/pricing`)}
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
              style={{ background: plan.gradient }}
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
              
              <div className={styles.billingCycle}>
                <span>Billing Cycle:</span>
                <select 
                  value={billingCycle}
                  onChange={(e) => navigate(`/${currentLang}/dashboard/product/${planId}?billing=${e.target.value}`)}
                  className={styles.billingSelect}
                >
                  <option value="weekly">Weekly</option>
                  <option value="monthly">Monthly (Save 20%)</option>
                  <option value="yearly">Yearly (Save 30%)</option>
                </select>
              </div>

              <div className={styles.priceDisplay}>
                {currentPrice.custom ? (
                  <span className={styles.customPrice}>Contact Sales</span>
                ) : (
                  <>
                    <span className={styles.currency}>$</span>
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

            <div className={styles.guarantee}>
              <FontAwesomeIcon icon={faShieldAlt} />
              <div>
                <strong>30-Day Money Back Guarantee</strong>
                <p>Try risk-free. Full refund if not satisfied.</p>
              </div>
            </div>

            <div className={styles.needHelp}>
              <p>Need help choosing?</p>
              <a href={`/${currentLang}/contact`}>Contact our sales team</a>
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
