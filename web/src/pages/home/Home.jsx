import { lazy, Suspense, useRef } from "react";
import { useTranslation } from "react-i18next";
import { useParams, useNavigate } from "react-router-dom";
import { motion, useInView } from "motion/react";
import styles from "./Home.module.scss";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import Button from "../../components/button/Button";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import GlowButton from "../../components/button/glow-button/GlowButton";
import logo from "../../assets/img/Logo.png";
import SEO from "../../components/seo/SEO";

import {
  faBolt,
  faStar,
  faCompass,
  faChevronRight,
  faCode,
  faPaintBrush,
  faMobileScreen,
  faShieldHalved,
  faGear,
} from "@fortawesome/free-solid-svg-icons";

// Lazy load sections for better performance
const RecentWork = lazy(() => import("../recent-work/RecentWork"));
const Services = lazy(() => import("../services/Services"));
const Process = lazy(() => import("../process/Process"));
const Pricing = lazy(() => import("../pricing/Pricing"));
const Testimonials = lazy(() => import("../testimonials/Testimonials"));
const Faq = lazy(() => import("../faq/Faq"));
const Contact = lazy(() => import("../contact/Contact"));

const Home = () => {
  const { t, i18n } = useTranslation();
  const { lang } = useParams();
  const navigate = useNavigate();
  const currentLang = lang || i18n.language || 'en';
  
  const ref = useRef(null);
  const isInView = useInView(ref, {
    once: true,
    threshold: 0.1,
    margin: "-100px 0px -100px 0px"
  });

  const clientImages = [
    "https://randomuser.me/api/portraits/men/32.jpg",
    "https://randomuser.me/api/portraits/women/12.jpg",
    "https://randomuser.me/api/portraits/men/22.jpg",
    "https://randomuser.me/api/portraits/women/2.jpg",
  ];

  // Navigate to quote page
  const handleQuoteClick = () => {
    navigate(`/${currentLang}/quote`);
  };

  // Scroll to services section
  const handleServicesClick = () => {
    const element = document.getElementById('services');
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <div className={styles.HomePage}>
      <SEO 
        title={t('hero.title')}
        description={t('hero.description')}
        keywords="web development, website design, e-commerce, web applications, React, Next.js, TypeScript, professional websites, custom web development, online stores"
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
              <span>{t("hero.badge")}</span>
            </motion.div>
            <motion.h1
              className={styles.Home__container__content__title}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.2 }}
            ><img src={logo} alt="logo" />
              {t("hero.title")}
            </motion.h1>
            <motion.span
              className={styles.Home__container__content__subtitle}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.3 }}
            >
              {t("hero.subtitle")}
            </motion.span>
            <motion.span
              className={styles.Home__container__content__description}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.4 }}
            >
              {t("hero.description")}
            </motion.span>
            <motion.div
              className={styles.Home__container__content__buttons}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.5 }}
            >
              <GlowButton 
                label={t("hero.cta.primary")} 
                icon={faChevronRight}
                onClick={handleQuoteClick}
              />
              <Button
                variant="secondary"
                icon={faCompass}
                label={t("hero.cta.secondary")}
                onClick={handleServicesClick}
              />
            </motion.div>
            <motion.div
              className={styles.Home__container__content__clients}
              initial={{ opacity: 0, y: 20 }}
              animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
              transition={{ duration: 0.4, ease: "easeOut", delay: 0.6 }}
            >
              {clientImages.map((src, index) => (
                <motion.img
                  key={index}
                  src={src}
                  alt={`Client ${index + 1}`}
                  loading="lazy"
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={isInView ? { opacity: 1, scale: 1 } : { opacity: 0, scale: 0.8 }}
                  transition={{ duration: 0.3, ease: "easeOut", delay: 0.7 + index * 0.1 }}
                />
              ))}
              <div className={styles.Home__container__content__clients__count}>
                <span>{t("hero.clients.count")}</span>
                <span>{t("hero.clients.subtitle")}</span>
              </div>
              <div
                className={styles.Home__container__content__clients__separator}
              ></div>
              <div className={styles.Home__container__content__clients__rating}>
                <div
                  className={
                    styles.Home__container__content__clients__rating__stars
                  }
                >
                  <FontAwesomeIcon
                    icon={faStar}
                    className={
                      styles.Home__container__content__clients__rating__stars__icon
                    }
                  />
                  <FontAwesomeIcon
                    icon={faStar}
                    className={
                      styles.Home__container__content__clients__rating__stars__icon
                    }
                  />
                  <FontAwesomeIcon
                    icon={faStar}
                    className={
                      styles.Home__container__content__clients__rating__stars__icon
                    }
                  />
                  <FontAwesomeIcon
                    icon={faStar}
                    className={
                      styles.Home__container__content__clients__rating__stars__icon
                    }
                  />
                  <FontAwesomeIcon
                    icon={faStar}
                    className={
                      styles.Home__container__content__clients__rating__stars__icon
                    }
                  />
                </div>
                <span
                  className={
                    styles.Home__container__content__clients__rating__score
                  }
                >
                  {t("hero.rating.score")}
                </span>
                <span
                  className={
                    styles.Home__container__content__clients__rating__score__text
                  }
                >
                  {t("hero.rating.text")}
                </span>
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
                <span>{t("hero.stats.delivery.number")}</span>
                <span>{t("hero.stats.delivery.text")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__content__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.4, ease: "easeOut", delay: 1.4 }}
              >
                <span>{t("hero.stats.guarantee.number")}</span>
                <span>{t("hero.stats.guarantee.text")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__content__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.4, ease: "easeOut", delay: 1.5 }}
              >
                <span>{t("hero.stats.support.number")}</span>
                <span>{t("hero.stats.support.text")}</span>
              </motion.div>
            </motion.div>
          </div>
          <motion.div
            className={styles.Home__container__features}
            initial={{ opacity: 0, x: 50 }}
            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: 50 }}
            transition={{ duration: 0.4, ease: "easeOut", delay: 0.8 }}
          >
            <div className={styles.Home__container__features__items}>
              <motion.div
                className={styles.Home__container__features__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94], delay: 1.6 }}
                style={{ willChange: 'auto' }}
              >
                <div className={styles.Home__container__features__items__item__icon}>
                  <FontAwesomeIcon icon={faCode} />
                </div>
                <span className={styles.Home__container__features__items__item__title}>{t("hero.features.techStack.title")}</span>
                <span className={styles.Home__container__features__items__item__description}>{t("hero.features.techStack.description")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__features__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94], delay: 1.7 }}
                style={{ willChange: 'auto' }}
              >
                <div className={styles.Home__container__features__items__item__icon}>
                  <FontAwesomeIcon icon={faPaintBrush} />
                </div>
                <span className={styles.Home__container__features__items__item__title}>{t("hero.features.design.title")}</span>
                <span className={styles.Home__container__features__items__item__description}>{t("hero.features.design.description")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__features__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94], delay: 1.8 }}
                style={{ willChange: 'auto' }}
              >
                <div className={styles.Home__container__features__items__item__icon}>
                  <FontAwesomeIcon icon={faMobileScreen} />
                </div>
                <span className={styles.Home__container__features__items__item__title}>{t("hero.features.responsive.title")}</span>
                <span className={styles.Home__container__features__items__item__description}>{t("hero.features.responsive.description")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__features__items__item}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94], delay: 1.9 }}
                style={{ willChange: 'auto' }}
              >
                <div className={styles.Home__container__features__items__item__icon}>
                  <FontAwesomeIcon icon={faShieldHalved} />
                </div>
                <span className={styles.Home__container__features__items__item__title}>{t("hero.features.security.title")}</span>
                <span className={styles.Home__container__features__items__item__description}>{t("hero.features.security.description")}</span>
              </motion.div>
              <motion.div
                className={styles.Home__container__features__items__item__last}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{ duration: 0.5, ease: [0.25, 0.46, 0.45, 0.94], delay: 2.0 }}
                style={{ willChange: 'auto' }}
              >
                <div className={styles.Home__container__features__items__item__last__icon}>
                  <FontAwesomeIcon icon={faGear} />
                </div>
                <div className={styles.Home__container__features__items__item__last__content}>
                  <span className={styles.Home__container__features__items__item__last__content__title}>{t("hero.features.maintenance.title")}</span>
                  <span className={styles.Home__container__features__items__item__last__content__description}>{t("hero.features.maintenance.description")}</span>
                </div>
              </motion.div>
            </div>
          </motion.div>
        </div>
      </div>
      <Suspense fallback={<div style={{ minHeight: "50vh" }} />}>
        <RecentWork />
      </Suspense>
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
