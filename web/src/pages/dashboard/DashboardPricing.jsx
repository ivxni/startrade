import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faCheck,
  faArrowLeft
} from "@fortawesome/free-solid-svg-icons";
import useEmblaCarousel from 'embla-carousel-react';
import styles from "./DashboardPricing.module.scss";
import Button from "../../components/button/Button";
import CleanBackground from "../../components/CleanBackground/CleanBackground";
import SEO from "../../components/seo/SEO";
import FooterNew from "../../components/footer/FooterNew";
import API_URL from "../../config/api";

const DashboardPricing = () => {
  const navigate = useNavigate();
  const [userStatus, setUserStatus] = useState(null);

  // Load user status on mount
  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    if (token) {
      fetch(`${API_URL}/api/license/status`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
        .then(res => res.json())
        .then(data => setUserStatus(data))
        .catch(err => console.error('Failed to load user status:', err));
    }
  }, []);

  // Embla Carousel for Mobile
  const [emblaRef, emblaApi] = useEmblaCarousel({
    align: 'center',
    containScroll: 'trimSnaps',
    slidesToScroll: 1,
    startIndex: 1, // Start with Professional (most popular)
    loop: false,
    dragFree: false,
  });

  const [selectedIndex, setSelectedIndex] = useState(1);

  const onSelect = useCallback((emblaApi) => {
    setSelectedIndex(emblaApi.selectedScrollSnap());
  }, []);

  useEffect(() => {
    if (!emblaApi) return;
    setSelectedIndex(emblaApi.selectedScrollSnap());
    emblaApi.on('select', onSelect);
    return () => {
      emblaApi.off('select', onSelect);
    };
  }, [emblaApi, onSelect]);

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

  // Check if Starter plan should be disabled
  const isStarterDisabled = () => {
    if (!userStatus) return false;
    
    // Starter disabled if:
    // 1. User already purchased Starter
    // 2. User has/had Professional or Enterprise
    return userStatus.has_purchased_starter || 
           ['monthly', 'yearly'].includes(userStatus.license_tier);
  };

  const getStarterDisabledMessage = () => {
    if (!userStatus) return '';
    
    if (userStatus.has_purchased_starter) {
      return 'Already purchased - Starter can only be bought once';
    }
    if (['monthly', 'yearly'].includes(userStatus.license_tier)) {
      return 'Starter is only available for new users';
    }
    return '';
  };

  // Check if user is already subscribed to this plan
  const isCurrentPlan = (planId) => {
    if (!userStatus) return false;
    
    const planTierMap = {
      'starter': 'starter',
      'professional': 'monthly',
      'enterprise': 'yearly'
    };
    
    return userStatus.license_tier === planTierMap[planId];
  };

  const handleSelectPlan = (plan) => {
    // Block Starter if user already has it or has higher tier
    if (plan.id === 'starter' && isStarterDisabled()) {
      alert(getStarterDisabledMessage());
      return;
    }
    
    navigate(`/dashboard/product/${plan.id}?billing=${plan.billingCycle}`);
  };

  return (
    <div className={styles.pricingPage}>
      <CleanBackground />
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
          transition={{ duration: 0.4, ease: "easeOut" }}
          style={{ willChange: 'auto' }}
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
          
          {userStatus?.license_active && (
            <div className={styles.upgradeNotice}>
              <strong>💡 Upgrade Notice:</strong> When upgrading to a higher-tier plan, you start a fresh billing cycle immediately. Remaining time from your current plan is not carried over.
            </div>
          )}
        </motion.div>

        {/* Desktop Grid */}
        <div className={styles.pricingGrid}>
          {pricingPlans.map((plan, index) => {
            const isDisabled = plan.id === 'starter' && isStarterDisabled();
            const isCurrent = isCurrentPlan(plan.id);
            
            return (
              <motion.div 
                key={plan.id}
                className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''} ${isDisabled ? styles.disabled : ''}`}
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
                {isDisabled && <span className={styles.disabledBadge}>Not Available</span>}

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
                  label={isCurrent ? "✓ Current Plan" : isDisabled ? "Not Available" : "Get Started"}
                  fullWidth
                  onClick={() => handleSelectPlan(plan)}
                  disabled={isDisabled || isCurrent}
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
            );
          })}
        </div>

        {/* Mobile Carousel */}
        <div className={styles.pricingCarousel}>
          <div className={styles.embla} ref={emblaRef}>
            <div className={styles.embla__container}>
              {pricingPlans.map((plan, index) => {
                const isDisabled = plan.id === 'starter' && isStarterDisabled();
                const isCurrent = isCurrentPlan(plan.id);
                
                return (
                  <div className={styles.embla__slide} key={plan.id}>
                    <div className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''} ${isDisabled ? styles.disabled : ''}`}>
                      {plan.popular && <span className={styles.popularBadge}>Most Popular</span>}
                      {isDisabled && <span className={styles.disabledBadge}>Not Available</span>}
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
                      label={isCurrent ? "Current Plan" : isDisabled ? "Not Available" : "Get Started"}
                      fullWidth
                      onClick={() => handleSelectPlan(plan)}
                      disabled={isDisabled || isCurrent}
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
                  </div>
                </div>
                );
              })}
            </div>
          </div>

          {/* Carousel Dots */}
          <div className={styles.embla__dots}>
            {pricingPlans.map((_, index) => (
              <button
                key={index}
                className={`${styles.embla__dot} ${index === selectedIndex ? styles.is_selected : ''}`}
                type="button"
                onClick={() => emblaApi && emblaApi.scrollTo(index)}
              />
            ))}
          </div>
        </div>
      </div>
      
      <FooterNew />
    </div>
  );
};

export default DashboardPricing;
