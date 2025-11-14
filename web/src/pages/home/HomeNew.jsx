import { useRef, useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { motion, useInView, AnimatePresence } from "motion/react";
import useEmblaCarousel from 'embla-carousel-react';
import styles from "./HomeNew.module.scss";
import Button from "../../components/button/Button";
import GlowButton from "../../components/button/glow-button/GlowButton";
import Dropdown from "../../components/dropdown/Dropdown";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import SEO from "../../components/seo/SEO";
import API_URL from "../../config/api";
import { 
  faChartLine, 
  faShieldAlt,
  faBrain,
  faRocket,
  faCheck,
  faArrowRight,
  faPlay,
  faStar,
  faQuoteLeft,
  faTrophy,
  faUsers,
  faClock,
  faEnvelope,
  faPlus,
  faMinus,
  faGear,
  faChartPie,
  faBoltLightning,
  faGraduationCap,
  faHeadset,
  faCode,
  faNewspaper,
  faChartArea,
  faMicrochip,
  faComments,
  faDesktop,
  faWallet,
  faInfoCircle
} from "@fortawesome/free-solid-svg-icons";

// Import images
import dashboardImg from "../../assets/preview/dashboard.png";
import botControlImg from "../../assets/preview/bot-control.png";
import riskImg from "../../assets/preview/risk-management.png";
import historyImg from "../../assets/preview/history.png";
import logoText from "../../assets/img/logotext.png";

const HomeNew = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState(0);
  const [activeFaq, setActiveFaq] = useState(null);
  const [consoleSignals, setConsoleSignals] = useState([]);
  const [contactTopic, setContactTopic] = useState('');
  const [activeTech, setActiveTech] = useState(null);
  
  // Contact Form States
  const [contactName, setContactName] = useState('');
  const [contactEmail, setContactEmail] = useState('');
  const [contactMessage, setContactMessage] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  
  // Embla Carousel for Testimonials (Mobile only)
  const [testimonialsEmblaRef, testimonialsEmblaApi] = useEmblaCarousel({
    align: 'center',
    containScroll: 'trimSnaps',
    slidesToScroll: 1,
    loop: true,
    dragFree: false,
  });
  
  const [testimonialsSelectedIndex, setTestimonialsSelectedIndex] = useState(0);
  
  const onTestimonialsSelect = useCallback((emblaApi) => {
    setTestimonialsSelectedIndex(emblaApi.selectedScrollSnap());
  }, []);
  
  useEffect(() => {
    if (!testimonialsEmblaApi) return;
    setTestimonialsSelectedIndex(testimonialsEmblaApi.selectedScrollSnap());
    testimonialsEmblaApi.on('select', onTestimonialsSelect);
    return () => {
      testimonialsEmblaApi.off('select', onTestimonialsSelect);
    };
  }, [testimonialsEmblaApi, onTestimonialsSelect]);
  
  // Embla Carousel for Pricing (Mobile only)
  const [pricingEmblaRef, pricingEmblaApi] = useEmblaCarousel({
    align: 'center',
    containScroll: 'trimSnaps',
    slidesToScroll: 1,
    startIndex: 1, // Start with the middle card (most popular)
    loop: false,
    dragFree: false,
  });
  
  const [pricingSelectedIndex, setPricingSelectedIndex] = useState(1);
  
  const onPricingSelect = useCallback((emblaApi) => {
    setPricingSelectedIndex(emblaApi.selectedScrollSnap());
  }, []);
  
  useEffect(() => {
    if (!pricingEmblaApi) return;
    setPricingSelectedIndex(pricingEmblaApi.selectedScrollSnap());
    pricingEmblaApi.on('select', onPricingSelect);
    return () => {
      pricingEmblaApi.off('select', onPricingSelect);
    };
  }, [pricingEmblaApi, onPricingSelect]);
  
  // Generate mock signals
  useEffect(() => {
    const symbols = ["EUR***", "GBP***", "USD***", "XAU***", "AUD***", "NZD***", "CAD***"];
    const types = ["BUY", "SELL", "HOLD"];
    const confidences = ["85%", "87%", "89%", "91%", "92%", "93%", "94%"];
    
    const generateSignal = () => {
      const now = new Date();
      const time = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`;
      const type = types[Math.floor(Math.random() * types.length)];
      const symbol = symbols[Math.floor(Math.random() * symbols.length)];
      const confidence = confidences[Math.floor(Math.random() * confidences.length)];
      
      return {
        time,
        type,
        symbol,
        lot: type === "HOLD" ? "-" : "0.**",
        tp: type === "HOLD" ? "-" : symbol.startsWith("USD") ? "108.***" : symbol.startsWith("XAU") ? "2***.***" : "1.****",
        sl: type === "HOLD" ? "-" : symbol.startsWith("USD") ? "107.***" : symbol.startsWith("XAU") ? "1***.***" : "1.****",
        confidence
      };
    };
    
    // Initial signals
    const initialSignals = Array(6).fill(null).map(() => generateSignal());
    setConsoleSignals(initialSignals);
    
    // Update every 3 seconds - add to bottom
    const interval = setInterval(() => {
      setConsoleSignals(prev => {
        const newSignal = generateSignal();
        return [...prev.slice(-5), newSignal];
      });
    }, 3000);
    
    return () => clearInterval(interval);
  }, []);
  
  // Contact Form Handler
  const handleContactSubmit = async (e) => {
    e.preventDefault();

    if (!contactName || !contactEmail || !contactTopic || !contactMessage) {
      alert('Please fill in all fields');
      return;
    }

    setIsSubmitting(true);

    try {
      const response = await fetch(`${API_URL}/api/contact/submit`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          name: contactName,
          email: contactEmail,
          subject: contactTopic,
          message: contactMessage
        })
      });

      const data = await response.json();

      if (response.ok) {
        alert(data.message || 'Message sent successfully! Check your email for confirmation.');
        // Reset form
        setContactName('');
        setContactEmail('');
        setContactTopic('');
        setContactMessage('');
      } else {
        alert(data.error || 'Failed to send message. Please try again.');
      }
    } catch (error) {
      console.error('Contact form error:', error);
      alert('Failed to send message. Please try again later.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const heroRef = useRef(null);
  const featuresRef = useRef(null);
  const howItWorksRef = useRef(null);
  const statsRef = useRef(null);
  
  const heroInView = useInView(heroRef, { once: true });
  const featuresInView = useInView(featuresRef, { once: true, threshold: 0.2 });
  const howItWorksInView = useInView(howItWorksRef, { once: true, threshold: 0.2 });
  const statsInView = useInView(statsRef, { once: true, threshold: 0.3 });

  const features = [
    {
      icon: faBrain,
      title: "Advanced AI Models",
      description: "Powered by XGBoost machine learning with 60%+ accuracy across 7 major currency pairs.",
      gradient: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
      stats: "60%+ Accuracy"
    },
    {
      icon: faChartLine,
      title: "Real-Time Trading",
      description: "24/7 automated trading with instant signal execution and performance tracking.",
      gradient: "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
      stats: "<100ms Execution"
    },
    {
      icon: faShieldAlt,
      title: "Risk Management",
      description: "Advanced position sizing, stop-loss protection, and drawdown limits to protect your capital.",
      gradient: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
      stats: "5 Safety Layers"
    },
    {
      icon: faRocket,
      title: "Easy Setup",
      description: "Connect to MT5 and start trading in under 5 minutes. No complex configuration needed.",
      gradient: "linear-gradient(135deg, #fa709a 0%, #fee140 100%)",
      stats: "5 Min Setup"
    },
    {
      icon: faGear,
      title: "Custom Settings",
      description: "Fine-tune every aspect of your trading strategy with intuitive controls and presets.",
      gradient: "linear-gradient(135deg, #667eea 0%, #00f2fe 100%)",
      stats: "50+ Parameters"
    },
    {
      icon: faHeadset,
      title: "Premium Support",
      description: "Get expert help whenever you need it with our dedicated support team and resources.",
      gradient: "linear-gradient(135deg, #f093fb 0%, #fee140 100%)",
      stats: "24/7 Available"
    }
  ];

  const stats = [
    { value: "60%+", label: "Model Accuracy", icon: faTrophy },
    { value: "50+", label: "Active Traders", icon: faUsers },
    { value: "24/7", label: "Trading Hours", icon: faClock },
    { value: "7", label: "Currency Pairs", icon: faChartLine }
  ];

  const testimonials = [
    {
      name: "Michael Chen",
      role: "Professional Trader",
      company: "Chen Capital",
      text: "StarTrade transformed my trading. The AI catches opportunities I would have missed. My portfolio is up 47% this year.",
      rating: 5,
      image: "MC",
      profit: "+47%",
      trades: "2,341"
    },
    {
      name: "Sarah Williams",
      role: "Investment Manager",
      company: "Williams & Co",
      text: "Finally, a bot that actually delivers consistent results. The risk management is exceptional. I've reduced my drawdown by 60%.",
      rating: 5,
      image: "SW",
      profit: "+38%",
      trades: "1,897"
    },
    {
      name: "David Mueller",
      role: "Forex Enthusiast",
      company: "Independent Trader",
      text: "Setup was incredibly easy. I was trading profitably within the first week! The support team is also fantastic.",
      rating: 5,
      image: "DM",
      profit: "+52%",
      trades: "987"
    }
  ];

  const pricingPlans = [
    {
      name: "Starter",
      price: "45",
      period: "week",
      description: "Perfect for testing",
      features: [
        "3 Trading Pairs (EUR, GBP, USD)",
        "Default Risk Settings (Locked)",
        "Email Support",
        "Standard Analytics",
        "Community Access",
        "Basic Documentation"
      ],
      highlight: "Try Risk-Free",
      note: "⚠️ Can only be purchased once"
    },
    {
      name: "Professional",
      price: "139",
      period: "month",
      description: "Most popular",
      features: [
        "All 7 Trading Pairs",
        "Custom Risk Management",
        "Priority Support",
        "Advanced Analytics",
        "Strategy Customization",
        "Video Tutorials"
      ],
      popular: true,
      highlight: "Best for Growth",
      note: "✅ Can be renewed anytime"
    },
    {
      name: "Enterprise",
      price: "1199",
      period: "year",
      description: "Best value",
      features: [
        "All 7 Trading Pairs",
        "VIP 1-on-1 Support",
        "Strategy Optimization",
        "Personal Setup Help",
        "Custom Features",
        "Dedicated Manager"
      ],
      savings: "Save 27%",
      highlight: "Maximum Returns",
      note: "✅ Can be renewed anytime"
    }
  ];

  const aiTechnologies = [
    {
      icon: faCode,
      title: "Python & XGBoost",
      description: "Built with Python and state-of-the-art XGBoost machine learning for maximum prediction accuracy.",
      color: "#3776AB"
    },
    {
      icon: faChartArea,
      title: "300+ Indicators",
      description: "RSI, MACD, Bollinger Bands, Fibonacci, ATR, and 295+ more technical indicators analyzed in real-time.",
      color: "#F7931A"
    },
    {
      icon: faNewspaper,
      title: "News & Sentiment",
      description: "Real-time news analysis and market sentiment tracking to catch major market-moving events.",
      color: "#00D9FF"
    },
    {
      icon: faMicrochip,
      title: "Continuous Learning",
      description: "AI learns from every trade, constantly improving strategies and adapting to changing market conditions.",
      color: "#7C3AED"
    }
  ];

  return (
    <div className={styles.HomePage}>
      <SEO 
        title="StarTrade - AI-Powered Trading Bot for MT5"
        description="Trade smarter with advanced machine learning. 60%+ accuracy across 7 major pairs. Start your automated trading journey today."
        keywords="AI trading bot, forex bot, MT5 automation, algorithmic trading, StarTrade"
      />

      {/* Hero Section */}
      <section ref={heroRef} className={styles.hero}>
        <div className={styles.heroBackground}>
          <div className={styles.gradientOrb1} />
          <div className={styles.gradientOrb2} />
          <div className={styles.gridPattern} />
        </div>

        <div className={styles.heroContent}>
          <motion.div 
            className={styles.heroText}
            initial={{ opacity: 0, y: 30 }}
            animate={heroInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.6 }}
            style={{ opacity: heroInView ? 1 : 0 }}
          >
            <motion.div 
              className={styles.badge}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={heroInView ? { opacity: 1, scale: 1 } : {}}
              transition={{ duration: 0.5, delay: 0.2 }}
            >
              <FontAwesomeIcon icon={faBoltLightning} />
              <span>AI-Powered Trading</span>
            </motion.div>
            
            <h1>
              Trade Smarter,<br />
              <span className={styles.gradient}>Not Harder</span>
            </h1>
            
            <p>
              Let advanced AI handle your forex trading with 60%+ accuracy.
              Trade 7 major pairs 24/7 while you sleep, work, or enjoy life.
            </p>

            <div className={styles.heroButtons}>
              <GlowButton
                label="Start Trading Now"
                icon={faArrowRight}
                onClick={() => navigate('/register')}
              />
              <Button
                variant="secondary"
                label="Watch Demo"
                icon={faPlay}
                onClick={() => document.getElementById('demo').scrollIntoView({ behavior: 'smooth' })}
              />
            </div>

            <div className={styles.trustBadges}>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faCheck} />
                <span>Trade 7 major forex pairs</span>
              </div>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faCheck} />
                <span>Start with just $100</span>
              </div>
              <div className={styles.trustItem}>
                <FontAwesomeIcon icon={faCheck} />
                <span>24/7 automated trading</span>
              </div>
            </div>
          </motion.div>

          <motion.div 
            className={styles.heroImage}
            initial={{ opacity: 0, x: 50 }}
            animate={heroInView ? { opacity: 1, x: 0 } : {}}
            transition={{ duration: 0.8, delay: 0.3 }}
          >
            <div className={styles.imageWrapper}>
              <img src={dashboardImg} alt="StarTrade Dashboard" />
              <div className={styles.floatingCard}>
                <div className={styles.cardHeader}>
                  <span className={styles.live}>● LIVE</span>
                  <span>Real-time Trading</span>
                </div>
                <div className={styles.cardStats}>
                  <div>
                    <span className={styles.value}>+12.8%</span>
                    <span className={styles.label}>Today's Profit</span>
                  </div>
                  <div>
                    <span className={styles.value}>61%</span>
                    <span className={styles.label}>Win Rate</span>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Stats Bar */}
      <section ref={statsRef} className={styles.statsBar}>
        <div className={styles.container}>
          {stats.map((stat, index) => (
            <motion.div 
              key={index}
              className={styles.statItem}
              initial={{ opacity: 0, y: 20 }}
              animate={statsInView ? { opacity: 1, y: 0 } : {}}
              transition={{ duration: 0.5, delay: index * 0.1 }}
            >
              <FontAwesomeIcon icon={stat.icon} />
              <div>
                <span className={styles.statValue}>{stat.value}</span>
                <span className={styles.statLabel}>{stat.label}</span>
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Features Section */}
      <section ref={featuresRef} id="features" className={styles.features}>
        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            animate={featuresInView ? { opacity: 1, y: 0 } : {}}
          >
            <h2>Why Choose <span className={styles.gradient}>StarTrade</span>?</h2>
            <p>Advanced technology meets simplicity</p>
          </motion.div>

          <div className={styles.featureList}>
            <div className={styles.featureColumn}>
              {features.slice(0, 3).map((feature, index) => (
                <motion.div 
                  key={index}
                  className={styles.featureItem}
                  initial={{ opacity: 0, x: -30 }}
                  animate={featuresInView ? { opacity: 1, x: 0 } : {}}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                >
                  <div className={styles.featureIcon} style={{ background: feature.gradient }}>
                    <FontAwesomeIcon icon={feature.icon} />
                  </div>
                  <div className={styles.featureContent}>
                    <h3>{feature.title}</h3>
                    <p>{feature.description}</p>
                    <span className={styles.featureStat}>{feature.stats}</span>
                  </div>
                </motion.div>
              ))}
            </div>
            
            <motion.div 
              className={styles.featureDivider}
              initial={{ scaleY: 0 }}
              animate={featuresInView ? { scaleY: 1 } : {}}
              transition={{ duration: 0.8, delay: 0.3 }}
            />
            
            <div className={styles.featureColumn}>
              {features.slice(3, 6).map((feature, index) => (
                <motion.div 
                  key={index + 3}
                  className={styles.featureItem}
                  initial={{ opacity: 0, x: 30 }}
                  animate={featuresInView ? { opacity: 1, x: 0 } : {}}
                  transition={{ duration: 0.5, delay: (index + 3) * 0.1 }}
                >
                  <div className={styles.featureIcon} style={{ background: feature.gradient }}>
                    <FontAwesomeIcon icon={feature.icon} />
                  </div>
                  <div className={styles.featureContent}>
                    <h3>{feature.title}</h3>
                    <p>{feature.description}</p>
                    <span className={styles.featureStat}>{feature.stats}</span>
                  </div>
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* AI Technology Section */}
      <section className={styles.aiTechnology}>
        <div className={styles.aiTechBackground}>
          <div className={styles.aiTechOrb1} />
          <div className={styles.aiTechOrb2} />
          <div className={styles.aiTechOrb3} />
        </div>

        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2>Powered by <span className={styles.gradient}>Advanced AI</span></h2>
            <p>The technology behind our trading success</p>
          </motion.div>

          <div className={styles.aiTechShowcase}>
            {/* Desktop: Center Circle with rotating elements */}
            <div className={styles.aiTechCenter}>
              <motion.div 
                className={styles.centerCircle}
                initial={{ scale: 0, rotate: 0 }}
                whileInView={{ scale: 1, rotate: 360 }}
                viewport={{ once: true }}
                transition={{ duration: 1, ease: "easeOut" }}
              >
                <div className={styles.centerContent}>
                  <FontAwesomeIcon icon={faBrain} />
                  <span>StarTrade AI</span>
                </div>
                <div className={styles.pulseRing} />
                <div className={styles.pulseRing} style={{ animationDelay: '0.5s' }} />
                <div className={styles.pulseRing} style={{ animationDelay: '1s' }} />
              </motion.div>

              {/* Orbiting Tech Icons */}
              {aiTechnologies.map((tech, index) => (
                <motion.div
                  key={index}
                  className={styles.orbitingTech}
                  style={{
                    '--orbit-delay': `${-index * 5}s`,
                    '--orbit-duration': '20s',
                    '--start-angle': `${(360 / aiTechnologies.length) * index}deg`
                  }}
                  initial={{ opacity: 0, scale: 0 }}
                  whileInView={{ opacity: 1, scale: 1 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.5, delay: 0.3 + index * 0.1 }}
                  onClick={() => setActiveTech(activeTech === index ? null : index)}
                >
                  <div 
                    className={`${styles.techBubble} ${activeTech === index ? styles.active : ''}`}
                    style={{ 
                      backgroundColor: `${tech.color}20`,
                      borderColor: tech.color,
                      boxShadow: `0 0 30px ${tech.color}40`
                    }}
                  >
                    <FontAwesomeIcon icon={tech.icon} style={{ color: tech.color }} />
                  </div>
                  <div className={`${styles.techTooltip} ${activeTech === index ? styles.active : ''}`}>
                    <h4>{tech.title}</h4>
                    <p>{tech.description}</p>
                  </div>
                </motion.div>
              ))}
            </div>


            {/* Animated Stats Grid */}
            <motion.div 
              className={styles.aiTechStatsGrid}
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              transition={{ delay: 0.6 }}
            >
              <motion.div 
                className={styles.statCard}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <div className={styles.statIcon}>
                  <FontAwesomeIcon icon={faChartArea} />
                </div>
                <div className={styles.statContent}>
                  <span className={styles.statNumber}>300+</span>
                  <span className={styles.statLabel}>Indicators</span>
                </div>
                <div className={styles.statGlow} style={{ background: 'radial-gradient(circle, #F7931A30 0%, transparent 70%)' }} />
              </motion.div>

              <motion.div 
                className={styles.statCard}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <div className={styles.statIcon}>
                  <FontAwesomeIcon icon={faClock} />
                </div>
                <div className={styles.statContent}>
                  <span className={styles.statNumber}>24/7</span>
                  <span className={styles.statLabel}>Monitoring</span>
                </div>
                <div className={styles.statGlow} style={{ background: 'radial-gradient(circle, #00D9FF30 0%, transparent 70%)' }} />
              </motion.div>

              <motion.div 
                className={styles.statCard}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <div className={styles.statIcon}>
                  <FontAwesomeIcon icon={faBoltLightning} />
                </div>
                <div className={styles.statContent}>
                  <span className={styles.statNumber}>100ms</span>
                  <span className={styles.statLabel}>Execution</span>
                </div>
                <div className={styles.statGlow} style={{ background: 'radial-gradient(circle, #7C3AED30 0%, transparent 70%)' }} />
              </motion.div>

              <motion.div 
                className={styles.statCard}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <div className={styles.statIcon}>
                  <FontAwesomeIcon icon={faTrophy} />
                </div>
                <div className={styles.statContent}>
                  <span className={styles.statNumber}>60%+</span>
                  <span className={styles.statLabel}>Win Rate</span>
                </div>
                <div className={styles.statGlow} style={{ background: 'radial-gradient(circle, #6366f130 0%, transparent 70%)' }} />
              </motion.div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Demo Console Section */}
      <section id="demo" className={styles.demoSection}>
        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2>See StarTrade <span className={styles.gradient}>In Action</span></h2>
            <p>Watch live trading signals being generated by our AI</p>
          </motion.div>

          <motion.div 
            className={styles.demoContainer}
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <div className={styles.consoleHeader}>
              <div className={styles.consoleDots}>
                <span></span>
                <span></span>
                <span></span>
              </div>
              <span className={styles.consoleTitle}>StarTrade AI Console</span>
              <div className={styles.consoleStatus}>
                <span className={styles.statusDot}></span>
                LIVE
              </div>
            </div>
            
            <div className={styles.consoleBody}>
              <div className={styles.consoleContent}>
                {consoleSignals.map((signal, index) => (
                  <motion.div 
                    key={`${signal.time}-${index}`}
                    className={`${styles.signalLine} ${styles[signal.type.toLowerCase()]}`}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                  >
                    <span className={styles.timestamp}>[{signal.time}]</span>
                    <span className={styles.signalType}>{signal.type}</span>
                    <span className={styles.signalData}>
                      {signal.symbol} | Lot: {signal.lot} | TP: {signal.tp} | SL: {signal.sl}
                    </span>
                    <span className={styles.confidence}>
                      <FontAwesomeIcon icon={faBrain} /> {signal.confidence}
                    </span>
                  </motion.div>
                ))}
                <motion.div 
                  className={styles.cursor}
                  animate={{ opacity: [1, 0] }}
                  transition={{ duration: 0.8, repeat: Infinity }}
                >_</motion.div>
              </div>
            </div>
            
            <div className={styles.consoleFooter}>
              <p>* Values are hidden for demo purposes</p>
              <Button
                variant="primary"
                label="Start Real Trading"
                icon={faRocket}
                onClick={() => navigate('/register')}
              />
            </div>
          </motion.div>
        </div>
      </section>

      {/* How It Works */}
      <section ref={howItWorksRef} id="process" className={styles.howItWorks}>
        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            animate={howItWorksInView ? { opacity: 1, y: 0 } : {}}
          >
            <h2>How It <span className={styles.gradient}>Works</span></h2>
            <p>Get started in 3 simple steps</p>
          </motion.div>

          <div className={styles.processFlow}>
            {[
              {
                number: "01",
                title: "Sign Up & Get License",
                description: "Create your account and choose a plan that fits your needs. Instant activation with secure payment.",
                icon: faGraduationCap
              },
              {
                number: "02",
                title: "Connect MT5",
                description: "Download the bot and connect it to your MetaTrader 5 account. One-click setup with video guide.",
                icon: faGear
              },
              {
                number: "03",
                title: "Start Trading",
                description: "Activate the bot and watch it trade 24/7 with AI precision. Real-time monitoring included.",
                icon: faRocket
              }
            ].map((step, index) => (
              <motion.div 
                key={index}
                className={styles.processStep}
                initial={{ opacity: 0 }}
                animate={howItWorksInView ? { opacity: 1 } : {}}
                transition={{ duration: 0.5, delay: 0.2 + index * 0.15 }}
              >
                <div className={styles.stepIndicator}>
                  <span className={styles.stepNumber}>{step.number}</span>
                  <div className={styles.stepIcon}>
                    <FontAwesomeIcon icon={step.icon} />
                  </div>
                </div>
                <div className={styles.stepContent}>
                  <h3>{step.title}</h3>
                  <p>{step.description}</p>
                </div>
                {index < 2 && (
                  <motion.div 
                    className={styles.stepLine}
                    initial={{ scaleX: 0 }}
                    animate={howItWorksInView ? { scaleX: 1 } : {}}
                    transition={{ duration: 0.5, delay: 0.4 + index * 0.2 }}
                  />
                )}
              </motion.div>
            ))}
          </div>
          
          <motion.div 
            className={styles.processAction}
            initial={{ opacity: 0, y: 20 }}
            animate={howItWorksInView ? { opacity: 1, y: 0 } : {}}
            transition={{ duration: 0.5, delay: 0.8 }}
          >
            <Button
              variant="primary"
              label="Start Trading Now"
              icon={faArrowRight}
              onClick={() => navigate('/register')}
            />
          </motion.div>
        </div>
      </section>

      {/* Requirements Section */}
      <section className={styles.requirements}>
        <div className={styles.requirementsContainer}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <div className={styles.badge}>
              <FontAwesomeIcon icon={faRocket} />
              <span>Ready to Launch</span>
            </div>
            <h2>What You'll <span className={styles.gradient}>Need</span></h2>
            <p>Quick checklist to get your AI trading bot running in minutes</p>
          </motion.div>

          {/* Central Hub Design */}
          <div className={styles.requirementsHub}>
            {/* Center Circle */}
            <motion.div 
              className={styles.centerHub}
              initial={{ scale: 0, opacity: 0 }}
              whileInView={{ scale: 1, opacity: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.8, type: "spring" }}
            >
              <div className={styles.centerContent}>
                <div className={styles.centerIcon}>
                  <FontAwesomeIcon icon={faRocket} />
                </div>
                <h3>StarTrade AI</h3>
                <p>Ready to Trade</p>
              </div>
              <div className={styles.pulseRing} />
              <div className={styles.pulseRing2} />
            </motion.div>

            {/* Requirement Nodes */}
            {[
              {
                icon: faDesktop,
                title: "System",
                items: ["Windows 10/11", "4GB RAM", "Stable Internet"],
                position: "top"
              },
              {
                icon: faChartLine,
                title: "MT5",
                items: ["Platform Installed", "Broker Account", "API Access"],
                position: "right"
              },
              {
                icon: faWallet,
                title: "Capital",
                items: ["$100+ Deposit", "Forex Broker", "Low Spreads"],
                position: "bottom"
              },
              {
                icon: faShieldAlt,
                title: "Security",
                items: ["Firewall Config", "Antivirus Exception", "Updates"],
                position: "left"
              }
            ].map((req, index) => (
              <motion.div
                key={index}
                className={styles.reqNode}
                data-position={req.position}
                initial={{ opacity: 0, scale: 0 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ 
                  duration: 0.6, 
                  delay: 0.3 + index * 0.15,
                  type: "spring",
                  stiffness: 80
                }}
              >
                <div className={styles.nodeConnector} />
                <div className={styles.nodeCard}>
                  <div className={styles.nodeIcon}>
                    <FontAwesomeIcon icon={req.icon} />
                  </div>
                  <h4>{req.title}</h4>
                  <ul>
                    {req.items.map((item, i) => (
                      <motion.li
                        key={i}
                        initial={{ opacity: 0, x: -5 }}
                        whileInView={{ opacity: 1, x: 0 }}
                        viewport={{ once: true }}
                        transition={{ delay: 0.5 + index * 0.15 + i * 0.05 }}
                      >
                        <FontAwesomeIcon icon={faCheck} />
                        {item}
                      </motion.li>
                    ))}
                  </ul>
                </div>
              </motion.div>
            ))}
          </div>

          {/* Bottom CTA */}
          <motion.div 
            className={styles.requirementsCTA}
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 1 }}
          >
            <div className={styles.ctaContent}>
              <div className={styles.ctaText}>
                <h4>All Set? Let's Get Started!</h4>
                <p>Our step-by-step guide will walk you through the complete setup process</p>
              </div>
              <div className={styles.ctaButtons}>
                <button 
                  className={styles.primaryCTA}
                  onClick={() => navigate('/docs')}
                >
                  <FontAwesomeIcon icon={faCode} />
                  Setup Guide
                </button>
                <button 
                  className={styles.secondaryCTA}
                  onClick={() => document.getElementById('contact')?.scrollIntoView({ behavior: 'smooth' })}
                >
                  <FontAwesomeIcon icon={faHeadset} />
                  Get Help
                </button>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Product Showcase */}
      <section className={styles.showcase}>
        <div className={styles.container}>
          <div className={styles.showcaseContent}>
            <div className={styles.showcaseText}>
              <h2>See StarTrade in Action</h2>
              <p>Powerful features designed for serious traders</p>
              
              <div className={styles.tabs}>
                {['Dashboard', 'Bot Control', 'Risk Management', 'History'].map((tab, index) => (
                  <button
                    key={index}
                    className={`${styles.tab} ${activeTab === index ? styles.active : ''}`}
                    onClick={() => setActiveTab(index)}
                  >
                    {tab}
                  </button>
                ))}
              </div>

              <AnimatePresence mode="wait">
                <motion.div 
                  key={activeTab}
                  className={styles.tabContent}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.3 }}
                >
                  {activeTab === 0 && (
                    <div>
                      <h3>Real-Time Dashboard</h3>
                      <p>Monitor your portfolio performance, track profits, and analyze trading patterns all in one place.</p>
                      <ul>
                        <li><FontAwesomeIcon icon={faCheck} /> Live P&L tracking</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Performance analytics</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Multi-timeframe charts</li>
                      </ul>
                    </div>
                  )}
                  {activeTab === 1 && (
                    <div>
                      <h3>Advanced Bot Control</h3>
                      <p>Fine-tune your trading strategy with powerful controls and AI-optimized settings.</p>
                      <ul>
                        <li><FontAwesomeIcon icon={faCheck} /> One-click activation</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Symbol selection</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Strategy optimization</li>
                      </ul>
                    </div>
                  )}
                  {activeTab === 2 && (
                    <div>
                      <h3>Risk Management Suite</h3>
                      <p>Protect your capital with advanced risk controls and position sizing algorithms.</p>
                      <ul>
                        <li><FontAwesomeIcon icon={faCheck} /> Dynamic position sizing</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Stop-loss protection</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Drawdown limits</li>
                      </ul>
                    </div>
                  )}
                  {activeTab === 3 && (
                    <div>
                      <h3>Trading History</h3>
                      <p>Detailed logs of every trade with comprehensive analytics and insights.</p>
                      <ul>
                        <li><FontAwesomeIcon icon={faCheck} /> Trade journal</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Performance metrics</li>
                        <li><FontAwesomeIcon icon={faCheck} /> Export reports</li>
                      </ul>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            </div>

            <div className={styles.showcaseImage}>
              <AnimatePresence mode="wait">
                <motion.img
                  key={activeTab}
                  src={[dashboardImg, botControlImg, riskImg, historyImg][activeTab]}
                  alt="StarTrade Feature"
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.3 }}
                />
              </AnimatePresence>
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className={styles.testimonials}>
        <div className={styles.testimonialsBackground}>
          <div className={styles.testimonialGradient} />
        </div>
        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2>Trusted by <span className={styles.gradient}>Traders Worldwide</span></h2>
            <p>Real results from real traders using StarTrade</p>
          </motion.div>

          {/* Desktop Grid */}
          <div className={styles.testimonialGrid}>
            {testimonials.map((testimonial, index) => (
              <div 
                key={index}
                className={styles.testimonialCard}
              >
                <div className={styles.testimonialHeader}>
                  <div className={styles.avatar}>
                    <span>{testimonial.image}</span>
                  </div>
                  <div className={styles.authorInfo}>
                    <h4>{testimonial.name}</h4>
                    <span className={styles.role}>{testimonial.role}</span>
                    <span className={styles.company}>{testimonial.company}</span>
                  </div>
                  <div className={styles.quote}>
                    <FontAwesomeIcon icon={faQuoteLeft} />
                  </div>
                </div>
                
                <div className={styles.testimonialContent}>
                  <p>{testimonial.text}</p>
                </div>
                
                <div className={styles.testimonialFooter}>
                  <div className={styles.rating}>
                    {[...Array(5)].map((_, i) => (
                      <FontAwesomeIcon key={i} icon={faStar} />
                    ))}
                  </div>
                  <div className={styles.testimonialStats}>
                    <div className={styles.stat}>
                      <span className={styles.statValue}>{testimonial.profit}</span>
                      <span className={styles.statLabel}>Profit</span>
                    </div>
                    <div className={styles.statDivider} />
                    <div className={styles.stat}>
                      <span className={styles.statValue}>{testimonial.trades}</span>
                      <span className={styles.statLabel}>Trades</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
          
          {/* Mobile Carousel */}
          <div className={styles.testimonialCarousel}>
            <div className={styles.embla} ref={testimonialsEmblaRef}>
              <div className={styles.embla__container}>
                {testimonials.map((testimonial, index) => (
                  <div className={styles.embla__slide} key={index}>
                    <div className={styles.testimonialCard}>
                      <div className={styles.testimonialHeader}>
                        <div className={styles.avatar}>
                          <span>{testimonial.image}</span>
                        </div>
                        <div className={styles.authorInfo}>
                          <h4>{testimonial.name}</h4>
                          <span className={styles.role}>{testimonial.role}</span>
                          <span className={styles.company}>{testimonial.company}</span>
                        </div>
                        <div className={styles.quote}>
                          <FontAwesomeIcon icon={faQuoteLeft} />
                        </div>
                      </div>
                      
                      <div className={styles.testimonialContent}>
                        <p>{testimonial.text}</p>
                      </div>
                      
                      <div className={styles.testimonialFooter}>
                        <div className={styles.rating}>
                          {[...Array(5)].map((_, i) => (
                            <FontAwesomeIcon key={i} icon={faStar} />
                          ))}
                        </div>
                        <div className={styles.testimonialStats}>
                          <div className={styles.stat}>
                            <span className={styles.statValue}>{testimonial.profit}</span>
                            <span className={styles.statLabel}>Profit</span>
                          </div>
                          <div className={styles.statDivider} />
                          <div className={styles.stat}>
                            <span className={styles.statValue}>{testimonial.trades}</span>
                            <span className={styles.statLabel}>Trades</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className={styles.embla__dots}>
              {testimonials.map((_, index) => (
                <button
                  key={index}
                  className={`${styles.embla__dot} ${index === testimonialsSelectedIndex ? styles.embla__dot__selected : ''}`}
                  type="button"
                  onClick={() => testimonialsEmblaApi && testimonialsEmblaApi.scrollTo(index)}
                />
              ))}
            </div>
          </div>
          
          <motion.div 
            className={styles.testimonialsBottom}
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ delay: 0.5 }}
          >
            <p>Join thousands of successful traders</p>
            <div className={styles.trustpilot}>
              <div className={styles.stars}>
                {[...Array(5)].map((_, i) => (
                  <FontAwesomeIcon key={i} icon={faStar} />
                ))}
              </div>
              <span>4.9/5 on Trustpilot</span>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Pricing Preview */}
      <section id="pricing" className={styles.pricingPreview}>
        <div className={styles.container}>
          <div className={styles.sectionHeader}>
            <h2>Simple, Transparent Pricing</h2>
            <p>Choose the plan that fits your trading style</p>
          </div>

          {/* Desktop Grid */}
          <div className={styles.pricingGrid}>
            {pricingPlans.map((plan, index) => (
              <motion.div 
                key={index}
                className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''} ${plan.name === 'Enterprise' ? styles.enterprise : ''}`}
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
              >
                {plan.popular && <span className={styles.popularBadge}>Most Popular</span>}
                {plan.name === 'Enterprise' && <span className={styles.enterpriseBadge}>Best Value</span>}
                {plan.savings && <span className={styles.savingsBadge}>{plan.savings}</span>}
                
                <div className={styles.pricingHeader}>
                  <h3>{plan.name}</h3>
                  <p className={styles.highlight}>{plan.highlight}</p>
                </div>
                
                <div className={styles.price}>
                  <span className={styles.currency}>€</span>
                  <span className={styles.amount}>{plan.price.replace('$', '')}</span>
                  <span className={styles.period}>/{plan.period}</span>
                </div>
                <p className={styles.description}>{plan.description}</p>
                
                <div className={styles.features}>
                  <ul>
                    {plan.features.map((feature, i) => (
                      <li key={i}>
                        <div className={styles.featureIcon}>
                          <FontAwesomeIcon icon={faCheck} />
                        </div>
                        <span>{feature}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                
                <div className={styles.pricingAction}>
                  <Button
                    variant={plan.popular ? "primary" : "secondary"}
                    label="Get Started"
                    fullWidth
                    onClick={() => {
                      const token = localStorage.getItem('auth_token');
                      if (token) {
                        navigate('/dashboard/pricing');
                      } else {
                        navigate('/register');
                      }
                    }}
                  />
                </div>
              </motion.div>
            ))}
          </div>
          
          {/* Mobile Carousel */}
          <div className={styles.pricingCarousel}>
            <div className={styles.embla} ref={pricingEmblaRef}>
              <div className={styles.embla__container}>
                {pricingPlans.map((plan, index) => (
                  <div className={styles.embla__slide} key={index}>
                    <div className={`${styles.pricingCard} ${plan.popular ? styles.popular : ''} ${plan.name === 'Enterprise' ? styles.enterprise : ''}`}>
                      {plan.popular && <span className={styles.popularBadge}>Most Popular</span>}
                      {plan.name === 'Enterprise' && <span className={styles.enterpriseBadge}>Best Value</span>}
                      {plan.savings && <span className={styles.savingsBadge}>{plan.savings}</span>}
                      
                      <div className={styles.pricingHeader}>
                        <h3>{plan.name}</h3>
                        <p className={styles.highlight}>{plan.highlight}</p>
                      </div>
                      
                      <div className={styles.price}>
                        <span className={styles.currency}>$</span>
                        <span className={styles.amount}>{plan.price.replace('$', '')}</span>
                        <span className={styles.period}>/{plan.period}</span>
                      </div>
                      <p className={styles.description}>{plan.description}</p>
                      
                      <div className={styles.features}>
                        <ul>
                          {plan.features.map((feature, i) => (
                            <li key={i}>
                              <div className={styles.featureIcon}>
                                <FontAwesomeIcon icon={faCheck} />
                              </div>
                              <span>{feature}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                      
                      <div className={styles.pricingAction}>
                        <Button
                          variant={plan.popular ? "primary" : "secondary"}
                          label="Get Started"
                          fullWidth
                          onClick={() => {
                            const token = localStorage.getItem('auth_token');
                            if (token) {
                              navigate('/dashboard/pricing');
                            } else {
                              navigate('/register');
                            }
                          }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className={styles.embla__dots}>
              {pricingPlans.map((_, index) => (
                <button
                  key={index}
                  className={`${styles.embla__dot} ${index === pricingSelectedIndex ? styles.embla__dot__selected : ''}`}
                  type="button"
                  onClick={() => pricingEmblaApi && pricingEmblaApi.scrollTo(index)}
                />
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section id="faq" className={styles.faq}>
        <div className={styles.container}>
          <motion.div 
            className={styles.sectionHeader}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <h2>Frequently Asked <span className={styles.gradient}>Questions</span></h2>
            <p>Everything you need to know about StarTrade</p>
          </motion.div>
          
          <div className={styles.faqContainer}>
            <motion.div 
              className={styles.faqAccordion}
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: 0.2 }}
            >
              {[
                {
                  id: 0,
                  icon: faBrain,
                  question: "How does StarTrade AI work?",
                  answer: "StarTrade uses advanced XGBoost machine learning models trained on millions of historical data points. The AI analyzes market patterns, technical indicators, and price movements to generate high-probability trading signals in real-time. Our models are continuously updated to adapt to changing market conditions."
                },
                {
                  id: 1,
                  icon: faChartPie,
                  question: "What is the minimum capital required?",
                  answer: "We recommend starting with at least $1,000 for optimal risk management. However, you can test the system with smaller amounts. Remember, proper position sizing is crucial for long-term success. Our risk management system automatically adjusts position sizes based on your account balance."
                },
                {
                  id: 2,
                  icon: faChartLine,
                  question: "Which currency pairs does it trade?",
                  answer: "StarTrade specializes in 7 major forex pairs: EUR/USD, GBP/USD, USD/JPY, XAU/USD (Gold), AUD/USD, USD/CAD, and NZD/USD. Each pair has its own optimized AI model specifically trained for that pair's unique characteristics and volatility patterns."
                },
                {
                  id: 3,
                  icon: faBoltLightning,
                  question: "Can I use it with any broker?",
                  answer: "Yes! StarTrade works with any broker that supports MetaTrader 5. Simply connect your MT5 account and the bot will start trading according to your settings. We support both demo and live accounts, and provide detailed setup instructions for all major brokers."
                },
                {
                  id: 4,
                  icon: faShieldAlt,
                  question: "How do I control risk?",
                  answer: "StarTrade includes comprehensive risk management features: adjustable position sizing, maximum drawdown limits, stop-loss protection, and daily loss limits. You have full control over your risk parameters. Our system also includes automatic equity protection to prevent catastrophic losses."
                },
                {
                  id: 5,
                  icon: faHeadset,
                  question: "What kind of support do you offer?",
                  answer: "We provide email support for all users, priority support for Professional plans, and VIP 1-on-1 support for Enterprise customers. Plus, comprehensive documentation, video tutorials, and access to our exclusive Telegram community where you can connect with other traders."
                }
              ].map((item) => (
                <motion.div
                  key={item.id}
                  className={`${styles.faqItem} ${activeFaq === item.id ? styles.active : ''}`}
                  initial={{ y: 20 }}
                  whileInView={{ y: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.3, delay: item.id * 0.1 }}
                  onClick={() => setActiveFaq(activeFaq === item.id ? null : item.id)}
                >
                  <div className={styles.faqHeader}>
                    <div className={styles.faqIcon}>
                      <FontAwesomeIcon icon={item.icon} />
                    </div>
                    <h3>{item.question}</h3>
                    <div className={styles.faqToggle}>
                      <FontAwesomeIcon icon={activeFaq === item.id ? faMinus : faPlus} />
                    </div>
                  </div>
                  <AnimatePresence>
                    {activeFaq === item.id && (
                      <motion.div
                        className={styles.faqContent}
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.3 }}
                      >
                        <p>{item.answer}</p>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </motion.div>
              ))}
            </motion.div>
            
            <motion.div 
              className={styles.faqCta}
              initial={{ opacity: 0, scale: 0.95 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: 0.5 }}
            >
              <div className={styles.faqCtaContent}>
                <h3>Still have questions?</h3>
                <p>Our support team is here to help you succeed</p>
                <Button
                  variant="primary"
                  label="Contact Support"
                  icon={faEnvelope}
                  onClick={() => document.getElementById('contact').scrollIntoView({ behavior: 'smooth' })}
                />
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Contact Section */}
      <section id="contact" className={styles.contact}>
        <div className={styles.container}>
          <div className={styles.contactContent}>
            <div className={styles.contactInfo}>
              <h2>Get in Touch</h2>
              <p>Have questions? We're here to help you succeed with AI trading.</p>
              
              <div className={styles.contactMethods}>
                <div className={styles.contactMethod}>
                  <div className={styles.iconWrapper}>
                    <FontAwesomeIcon icon={faEnvelope} />
                  </div>
                  <div>
                    <h4>Email Support</h4>
                    <a href="mailto:support@startrade.app">support@startrade.app</a>
                    <p>Response within 24 hours</p>
                  </div>
                </div>
                
                <div className={styles.contactMethod}>
                  <div className={styles.iconWrapper}>
                    <FontAwesomeIcon icon={faComments} />
                  </div>
                  <div>
                    <h4>Live Chat</h4>
                    <a href="#contact">Available 24/7</a>
                    <p>Instant responses</p>
                  </div>
                </div>
                
                <div className={styles.contactMethod}>
                  <div className={styles.iconWrapper}>
                    <FontAwesomeIcon icon={faHeadset} />
                  </div>
                  <div>
                    <h4>Support Center</h4>
                    <a href="#faq">Help & FAQ</a>
                    <p>Quick answers to common questions</p>
                  </div>
                </div>
              </div>
            </div>
            
            <form className={styles.contactForm} onSubmit={handleContactSubmit}>
              <h3>Send us a message</h3>
              <div className={styles.formGroup}>
                <input 
                  type="text" 
                  placeholder="Your Name" 
                  value={contactName}
                  onChange={(e) => setContactName(e.target.value)}
                  required 
                />
              </div>
              <div className={styles.formGroup}>
                <input 
                  type="email" 
                  placeholder="Your Email" 
                  value={contactEmail}
                  onChange={(e) => setContactEmail(e.target.value)}
                  required 
                />
              </div>
              <div className={styles.formGroup}>
                <Dropdown
                  placeholder="Select Topic"
                  value={contactTopic}
                  onChange={(e) => setContactTopic(e.target.value)}
                  options={[
                    'General Inquiry',
                    'Technical Support',
                    'Billing Question',
                    'Partnership'
                  ]}
                  required
                />
              </div>
              <div className={styles.formGroup}>
                <textarea 
                  placeholder="Your Message" 
                  rows="5" 
                  value={contactMessage}
                  onChange={(e) => setContactMessage(e.target.value)}
                  required
                ></textarea>
              </div>
              <Button 
                variant="primary" 
                label={isSubmitting ? "Sending..." : "Send Message"} 
                fullWidth 
                disabled={isSubmitting}
              />
            </form>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className={styles.cta}>
        <div className={styles.ctaBackground}>
          <div className={styles.ctaGradient} />
        </div>
        <div className={styles.container}>
          <motion.div 
            className={styles.ctaContent}
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
          >
            <img src={logoText} alt="StarTrade" className={styles.ctaLogo} />
            <h2>Ready to Start Your AI Trading Journey?</h2>
            <p>Join thousands of traders who are already profiting with StarTrade</p>
            
            <div className={styles.ctaButtons}>
              <GlowButton
                label="Get Started"
                icon={faRocket}
                onClick={() => navigate('/register')}
              />
              <Button
                variant="secondary"
                label="Contact Sales"
                onClick={() => document.getElementById('contact').scrollIntoView({ behavior: 'smooth' })}
              />
            </div>
            
            <div className={styles.ctaStats}>
              <div>
                <span>50+</span>
                <p>Active Traders</p>
              </div>
              <div>
                <span>$100K+</span>
                <p>Monthly Volume</p>
              </div>
              <div>
                <span>4.9/5</span>
                <p>User Rating</p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>
    </div>
  );
};

export default HomeNew;
