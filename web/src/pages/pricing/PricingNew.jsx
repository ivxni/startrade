import { useRef, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { motion, useInView } from "motion/react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faCheck, 
  faRobot, 
  faStar,
  faCrown
} from "@fortawesome/free-solid-svg-icons";
import styles from "./PricingNew.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const PricingNew = () => {
  const { lang } = useParams();
  const navigate = useNavigate();
  const currentLang = lang || 'en';
  const ref = useRef(null);
  const isInView = useInView(ref, {
    once: true,
    threshold: 0.1,
  });

  const [billingCycle, setBillingCycle] = useState('month');

  const plans = [
    {
      id: 'week',
      name: 'Weekly Trial',
      description: 'Perfect for testing',
      price: {
        week: 29,
        month: 99,
        year: 899
      },
      features: [
        'Full AI Trading Bot Access',
        'All 7 Trading Pairs',
        '86.4% Model Accuracy',
        'Real-time Dashboard',
        'Risk Management Tools',
        'Email Support',
        'Weekly Updates'
      ],
      popular: false,
      type: 'WEEK'
    },
    {
      id: 'month',
      name: 'Monthly Pro',
      description: 'Most popular choice',
      price: {
        week: 29,
        month: 99,
        year: 899
      },
      features: [
        'Everything in Weekly, plus:',
        'Priority Support',
        'Advanced Analytics',
        'Custom Risk Profiles',
        'Strategy Optimization',
        'Performance Reports',
        'API Access'
      ],
      popular: true,
      type: 'MONTH'
    },
    {
      id: 'year',
      name: 'Yearly Premium',
      description: 'Best value - Save 25%',
      price: {
        week: 29,
        month: 99,
        year: 899
      },
      features: [
        'Everything in Monthly, plus:',
        '24/7 Priority Support',
        'Dedicated Account Manager',
        'Custom Model Training',
        'Exclusive Trading Signals',
        'VIP Community Access',
        'Lifetime Updates'
      ],
      popular: false,
      type: 'YEAR'
    }
  ];

  const handlePurchase = async (planType) => {
    // Check if user is logged in
    const token = localStorage.getItem('auth_token');
    
    if (!token) {
      // Redirect to register
      navigate(`/${currentLang}/register`);
      return;
    }

    try {
      // Create license
      const response = await fetch('http://localhost:8000/api/licenses/create', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          plan_type: planType,
          payment_method: 'stripe'
        })
      });

      if (response.ok) {
        // Redirect to dashboard
        navigate(`/${currentLang}/dashboard`);
      } else {
        alert('Failed to create license. Please try again.');
      }
    } catch (error) {
      console.error('Purchase error:', error);
      alert('An error occurred. Please try again.');
    }
  };

  return (
    <div id="pricing" className={styles.PricingPage}>
      <SEO 
        title="Pricing - AI Trading Bot"
        description="Choose your AI Trading Bot license. Weekly trial, monthly pro, or yearly premium plans available."
        keywords="pricing, trading bot license, subscription, AI trading"
      />

      <div ref={ref} className={styles.PricingContainer}>
        {/* Header */}
        <motion.div 
          className={styles.PricingHeader}
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
          transition={{ duration: 0.4 }}
        >
          <span className={styles.Badge}>
            <FontAwesomeIcon icon={faRobot} />
            Choose Your Plan
          </span>
          <h1>Simple, Transparent Pricing</h1>
          <p>Start trading with AI in minutes. No hidden fees, cancel anytime.</p>
        </motion.div>

        {/* Billing Toggle */}
        <motion.div 
          className={styles.BillingToggle}
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
          transition={{ duration: 0.4, delay: 0.1 }}
        >
          <button 
            className={billingCycle === 'week' ? styles.active : ''}
            onClick={() => setBillingCycle('week')}
          >
            Weekly
          </button>
          <button 
            className={billingCycle === 'month' ? styles.active : ''}
            onClick={() => setBillingCycle('month')}
          >
            Monthly
          </button>
          <button 
            className={billingCycle === 'year' ? styles.active : ''}
            onClick={() => setBillingCycle('year')}
          >
            Yearly <span className={styles.SaveBadge}>Save 25%</span>
          </button>
        </motion.div>

        {/* Pricing Cards */}
        <div className={styles.PricingGrid}>
          {plans.map((plan, index) => (
            <motion.div
              key={plan.id}
              className={`${styles.PricingCard} ${plan.popular ? styles.Popular : ''}`}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, delay: 0.2 + index * 0.1 }}
            >
              {plan.popular && (
                <div className={styles.PopularBadge}>
                  <FontAwesomeIcon icon={faStar} />
                  Most Popular
                </div>
              )}
              
              <div className={styles.PlanHeader}>
                <h3>{plan.name}</h3>
                <p>{plan.description}</p>
              </div>

              <div className={styles.PlanPrice}>
                <span className={styles.Currency}>$</span>
                <span className={styles.Amount}>{plan.price[billingCycle]}</span>
                <span className={styles.Period}>
                  /{billingCycle === 'week' ? 'week' : billingCycle === 'month' ? 'month' : 'year'}
                </span>
              </div>

              <Button
                variant={plan.popular ? "primary" : "secondary"}
                label="Get Started"
                fullWidth
                onClick={() => handlePurchase(plan.type)}
              />

              <div className={styles.Features}>
                {plan.features.map((feature, idx) => (
                  <div key={idx} className={styles.Feature}>
                    <FontAwesomeIcon icon={faCheck} className={styles.CheckIcon} />
                    <span>{feature}</span>
                  </div>
                ))}
              </div>
            </motion.div>
          ))}
        </div>

        {/* FAQ Section */}
        <motion.div 
          className={styles.FAQ}
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
          transition={{ duration: 0.4, delay: 0.6 }}
        >
          <h2>Frequently Asked Questions</h2>
          <div className={styles.FAQGrid}>
            <div className={styles.FAQItem}>
              <h3>What payment methods do you accept?</h3>
              <p>We accept all major credit cards, PayPal, and cryptocurrency payments.</p>
            </div>
            <div className={styles.FAQItem}>
              <h3>Can I cancel anytime?</h3>
              <p>Yes! You can cancel your subscription at any time. No questions asked.</p>
            </div>
            <div className={styles.FAQItem}>
              <h3>Is there a money-back guarantee?</h3>
              <p>We offer a 7-day money-back guarantee for all plans. Try risk-free!</p>
            </div>
            <div className={styles.FAQItem}>
              <h3>How do I activate my license?</h3>
              <p>After purchase, you'll receive a license key. Just enter it in the bot software.</p>
            </div>
            <div className={styles.FAQItem}>
              <h3>Can I use one license on multiple machines?</h3>
              <p>Each license is bound to one machine. You can transfer it once every 30 days.</p>
            </div>
            <div className={styles.FAQItem}>
              <h3>Do you offer refunds?</h3>
              <p>Yes, within the first 7 days of purchase, no questions asked.</p>
            </div>
          </div>
        </motion.div>

        {/* CTA Section */}
        <motion.div 
          className={styles.CTA}
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
          transition={{ duration: 0.4, delay: 0.8 }}
        >
          <FontAwesomeIcon icon={faCrown} className={styles.CTAIcon} />
          <h2>Ready to start trading with AI?</h2>
          <p>Join hundreds of traders who are already using our AI bot</p>
          <Button
            variant="primary"
            label="Get Started Now"
            onClick={() => navigate(`/${currentLang}/register`)}
          />
        </motion.div>
      </div>
    </div>
  );
};

export default PricingNew;

