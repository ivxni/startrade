import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faCheck,
  faArrowLeft
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardPricing.module.scss";
import Button from "../../components/button/Button";
import SEO from "../../components/seo/SEO";

const DashboardPricing = () => {
  const navigate = useNavigate();

  const pricingPlans = [
    {
      id: 'starter',
      name: 'Starter',
      tagline: 'For small to medium sized business that have a smaller target audience',
      price: 45,
      period: 'week',
      billingCycle: 'weekly',
      features: [
        '3 Trading Pairs (EUR, GBP, USD)',
        'Default Risk Settings (Locked)',
        'Email Support',
        'Standard Analytics',
        'Community Access',
        'Basic Documentation'
      ],
      popular: false
    },
    {
      id: 'professional',
      name: 'Professional',
      tagline: 'For larger more dynamic businesses that have more than 100k active users',
      price: 139,
      period: 'month',
      billingCycle: 'monthly',
      features: [
        'All 7 Trading Pairs',
        'Advanced Analytics',
        'Priority Support',
        'Custom Risk Management',
        'Strategy Customization',
        'Video Tutorials'
      ],
      popular: true
    },
    {
      id: 'enterprise',
      name: 'Enterprise',
      tagline: 'For major institutions that have millions of transactions each month',
      price: 1199,
      period: 'year',
      billingCycle: 'yearly',
      savings: 'Save 27%',
      features: [
        'All 7 Trading Pairs',
        'VIP 1-on-1 Support',
        'Strategy Optimization',
        'Personal Setup Help',
        'Custom Features',
        'Dedicated Manager'
      ],
      popular: false,
      enterprise: true
    }
  ];

  const handleSelectPlan = (plan) => {
    navigate(`/dashboard/product/${plan.id}?billing=${plan.billingCycle}`);
  };

  return (
    <div className={styles.pricingPage}>
      <SEO 
        title="Choose Your Plan - StarTrade AI"
        description="Select the perfect trading bot license for your needs."
        keywords="pricing, trading bot license, subscription plans"
      />

      <div className={styles.pricingContainer}>
        <motion.button
          className={styles.backButton}
          onClick={() => navigate('/dashboard')}
          initial={{ opacity: 0, x: -12 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, ease: "easeOut" }}
        >
          <FontAwesomeIcon icon={faArrowLeft} />
          <span>Back to Dashboard</span>
        </motion.button>

        <motion.div 
          className={styles.pricingHero}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, delay: 0.05, ease: "easeOut" }}
        >
          <div className={styles.badge}>
            <span>AI-Powered Forex Trading</span>
          </div>
          <h1>Choose the perfect plan for your trading needs</h1>
          <p>Get started with StarTrade AI and unlock professional trading automation. No credit card required to explore.</p>
        </motion.div>

        <div className={styles.pricingGrid}>
          {pricingPlans.map((plan, index) => (
            <motion.div 
              key={plan.id}
              className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''}`}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ 
                duration: 0.4, 
                delay: 0.15 + index * 0.05, 
                ease: "easeOut"
              }}
              style={{ willChange: 'auto' }}
            >
              {plan.popular && <span className={styles.popularBadge}>Most Popular</span>}
              {plan.savings && <span className={styles.savingsBadge}>{plan.savings}</span>}

              <div className={styles.cardHeader}>
                <h3>{plan.name}</h3>
                <p className={styles.tagline}>{plan.tagline}</p>
              </div>

              <div className={styles.priceSection}>
                <div className={styles.price}>
                  <span className={styles.currency}>€</span>
                  <span className={styles.amount}>{plan.price}</span>
                  <span className={styles.period}>/ {plan.period}</span>
                </div>
              </div>

              <Button
                variant={plan.popular ? "primary" : "secondary"}
                label="Get Started"
                fullWidth
                onClick={() => handleSelectPlan(plan)}
              />

              <div className={styles.features}>
                <ul>
                  {plan.features.map((feature, idx) => (
                    <li key={idx}>
                      <FontAwesomeIcon icon={faCheck} />
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardPricing;
