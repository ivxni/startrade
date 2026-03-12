import { lazy, Suspense, useRef, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { motion, useInView, AnimatePresence } from "motion/react";
import styles from "./Home.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import Button from "../../components/button/Button";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import GlowButton from "../../components/button/glow-button/GlowButton";
import SEO from "../../components/seo/SEO";

import {
  faBolt,
  faStar,
  faRobot,
  faChevronRight,
  faChartLine,
  faBrain,
  faShieldHalved,
  faGaugeHigh,
  faClock,
  faChevronLeft,
} from "@fortawesome/free-solid-svg-icons";

// Import preview images
import dashboardPreview from "../../assets/preview/dashboard.png";
import botControlPreview from "../../assets/preview/bot-control.png";
import riskManagementPreview from "../../assets/preview/risk-management.png";
import historyPreview from "../../assets/preview/history.png";

// Lazy load sections
const Services = lazy(() => import("../services/Services"));
const Process = lazy(() => import("../process/Process"));
const Pricing = lazy(() => import("../pricing/Pricing"));
const Testimonials = lazy(() => import("../testimonials/Testimonials"));
const Faq = lazy(() => import("../faq/Faq"));
const Contact = lazy(() => import("../contact/Contact"));

const Home = () => {
  const { lang } = useParams();
  const navigate = useNavigate();
  const currentLang = lang || 'en';
  
  const ref = useRef(null);
  const isInView = useInView(ref, {
    once: true,
    threshold: 0.1,
    margin: "-100px 0px -100px 0px"
  });

  // Preview carousel state
  const [currentPreview, setCurrentPreview] = useState(0);
  const previews = [
    { img: dashboardPreview, title: "Real-time Dashboard", desc: "Monitor your trading performance live" },
    { img: botControlPreview, title: "Bot Control Center", desc: "Manage AI trading strategies" },
    { img: riskManagementPreview, title: "Risk Management", desc: "Advanced position sizing & stops" },
    { img: historyPreview, title: "Trading History", desc: "Detailed trade analysis" }
  ];

  const nextPreview = () => {
    setCurrentPreview((prev) => (prev + 1) % previews.length);
  };

  const prevPreview = () => {
    setCurrentPreview((prev) => (prev - 1 + previews.length) % previews.length);
  };

  // Navigate to pricing page
  const handlePricingClick = () => {
    navigate(`/${currentLang}/pricing`);
  };

  // Scroll to features section
  const handleFeaturesClick = () => {
    const element = document.getElementById('services');
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <div className={styles.HomePage}>
      <SEO 
        title="AI Trading Bot - Automated Forex & Gold Trading"
        description="Professional AI-powered trading bot for MT5. Trade 7 currency pairs with machine learning algorithms. 89.4% model accuracy. Start your automated trading journey today."
        keywords="AI trading bot, forex trading bot, automated trading, MT5 bot, machine learning trading, algorithmic trading, EURUSD, GBPUSD, XAUUSD, forex robot"
      />
      <div ref={ref} className={styles.Home}>
        {/* Clean Background Effect */}
        <CleanBackground />

        {/* Foreground content */}
        <div className={styles.Home__container}>
          <div className={styles.Home__container__content}>
            <motion.div
              className={styles.Home__container__content__header}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.1 }}
            >
              <FontAwesomeIcon icon={faBolt} />
              <span>AI-Powered Trading</span>
            </motion.div>
            <motion.h1
              className={styles.Home__container__content__title}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.2 }}
            >
              <FontAwesomeIcon icon={faRobot} className={styles.titleIcon} />
              Your Personal AI Trading Assistant
            </motion.h1>
            <motion.span
              className={styles.Home__container__content__subtitle}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.3 }}
            >
              Trade Smarter with Machine Learning
            </motion.span>
            <motion.span
              className={styles.Home__container__content__description}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.4 }}
            >
              Advanced XGBoost + LSTM ML models trained on 6 months of real data. Trade 7 major pairs (EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, NZDUSD, USDCHF) with 89.4% average model accuracy. Automated risk management, real-time signals, and MT5 integration.
            </motion.span>
            <motion.div
              className={styles.Home__container__content__buttons}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.5 }}
            >
              <GlowButton 
                label="Get Started" 
                icon={faChevronRight}
                onClick={handlePricingClick}
              />
              <Button
                variant="secondary"
                icon={faChartLine}
                label="View Features"
                onClick={handleFeaturesClick}
              />
            </motion.div>
            <motion.div
              className={styles.Home__container__content__clients}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.6 }}
            >
              <div className={styles.Home__container__content__clients__stats}>
                <div className={styles.statItem}>
                  <span className={styles.statNumber}>86.4%</span>
                  <span className={styles.statLabel}>Model Accuracy</span>
                </div>
                <div className={styles.statDivider}></div>
                <div className={styles.statItem}>
                  <span className={styles.statNumber}>7</span>
                  <span className={styles.statLabel}>Trading Pairs</span>
                </div>
                <div className={styles.statDivider}></div>
                <div className={styles.statItem}>
                  <span className={styles.statNumber}>24/7</span>
                  <span className={styles.statLabel}>Auto Trading</span>
                </div>
              </div>
            </motion.div>
            <motion.div
              className={styles.Home__container__content__separator}
              initial={{ opacity: 0, scaleX: 0 }}
              animate={isInView ? { opacity: 1, scaleX: 1 } : { opacity: 0, scaleX: 0 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 1.1 }}
            ></motion.div>
            <motion.div
              className={styles.Home__container__content__items}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 1.2 }}
            >
              <motion.div
                className={styles.Home__container__content__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.4, ease: "easeOut", delay: 1.3 }}
              >
                <span>Instant Setup</span>
                <span>Ready in 5 minutes</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__content__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.4, ease: "easeOut", delay: 1.4 }}
              >
                <span>Risk Control</span>
                <span>Advanced position sizing</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__content__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.4, ease: "easeOut", delay: 1.5 }}
              >
                <span>Live Support</span>
                <span>Expert assistance</span>
              </motion.div>
            </motion.div>
          </div>

          {/* Preview Carousel */}
          <motion.div
            className={styles.Home__container__preview}
            initial={{ opacity: 0, x: 50 }}
            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: 50 }}
            transition={{ duration: 0.4, ease: "easeOut", delay: 0.8 }}
          >
            <div className={styles.previewCarousel}>
              <AnimatePresence mode="wait">
                <motion.div
                  key={currentPreview}
                  className={styles.previewCard}
                  initial={{ opacity: 0, rotateY: 90 }}
                  animate={{ opacity: 1, rotateY: 0 }}
                  exit={{ opacity: 0, rotateY: -90 }}
                  transition={{ duration: 0.5 }}
                >
                  <div className={styles.previewCardInner}>
                    <img 
                      src={previews[currentPreview].img} 
                      alt={previews[currentPreview].title}
                      className={styles.previewImage}
                    />
                    <div className={styles.previewOverlay}>
                      <h3>{previews[currentPreview].title}</h3>
                      <p>{previews[currentPreview].desc}</p>
                    </div>
                  </div>
                </motion.div>
              </AnimatePresence>
              
              {/* Navigation buttons */}
              <button 
                className={`${styles.navButton} ${styles.navButtonLeft}`}
                onClick={prevPreview}
                aria-label="Previous preview"
              >
                <FontAwesomeIcon icon={faChevronLeft} />
              </button>
              <button 
                className={`${styles.navButton} ${styles.navButtonRight}`}
                onClick={nextPreview}
                aria-label="Next preview"
              >
                <FontAwesomeIcon icon={faChevronRight} />
              </button>

              {/* Dots indicator */}
              <div className={styles.dotsContainer}>
                {previews.map((_, index) => (
                  <button
                    key={index}
                    className={`${styles.dot} ${index === currentPreview ? styles.dotActive : ''}`}
                    onClick={() => setCurrentPreview(index)}
                    aria-label={`Go to preview ${index + 1}`}
                  />
                ))}
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      {/* AI Features Section */}
      <motion.div 
        className={styles.AIFeatures}
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        viewport={{ once: true }}
      >
        <div className={styles.AIFeatures__container}>
          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.2 }}
          >
            Why Choose Our AI Trading Bot?
          </motion.h2>
          <div className={styles.AIFeatures__grid}>
            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.3 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faBrain} />
              </div>
              <h3>Machine Learning Models</h3>
              <p>Advanced XGBoost + LSTM algorithms trained on 6 months of real market data. 89.4% average accuracy across all 7 symbols.</p>
            </motion.div>

            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.4 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faChartLine} />
              </div>
              <h3>7 Major Trading Pairs</h3>
              <p>Trade EURUSD, GBPUSD, USDJPY, XAUUSD, AUDUSD, USDCAD, NZDUSD with optimized strategies for each.</p>
            </motion.div>

            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.5 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faShieldHalved} />
              </div>
              <h3>Advanced Risk Management</h3>
              <p>Intelligent position sizing, stop losses, and drawdown protection. Your capital is protected.</p>
            </motion.div>

            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.6 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faGaugeHigh} />
              </div>
              <h3>Real-time Performance</h3>
              <p>Live dashboard with real-time P&L, win rates, and performance metrics. Monitor everything.</p>
            </motion.div>

            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.7 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faClock} />
              </div>
              <h3>24/7 Automated Trading</h3>
              <p>Never miss an opportunity. The bot trades while you sleep. Full automation with MT5 integration.</p>
            </motion.div>

            <motion.div
              className={styles.featureCard}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.8 }}
            >
              <div className={styles.featureIcon}>
                <FontAwesomeIcon icon={faRobot} />
              </div>
              <h3>Adaptive Algorithms</h3>
              <p>Symbol-specific thresholds and strategies. Each pair has optimized parameters for best performance.</p>
            </motion.div>
          </div>
        </div>
      </motion.div>

      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Services />
      </Suspense>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Process />
      </Suspense>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Pricing />
      </Suspense>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Testimonials />
      </Suspense>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Faq />
      </Suspense>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <Contact />
      </Suspense>
    </div>
  );
};

export default Home;
