import styles from "./Pricing.module.scss";
import { motion, useInView } from "motion/react";
import { useRef, useState, useCallback, useEffect } from "react";
import { useTranslation } from "react-i18next";
import PriceCard from "../../components/price-card/PriceCard";
import Button from "../../components/button/Button";
import useEmblaCarousel from 'embla-carousel-react';
import { GoldBackground } from "../../components/background-gradient/gold-background/GoldBackground";
import { PlatBackground } from "../../components/background-gradient/plat-background/PlatBackground";
import { useParams } from "react-router-dom";
import { useNavigate } from "react-router-dom";

const Pricing = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const currentLang = lang || i18n.language || 'en';
    const navigate = useNavigate();
    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    // Embla Carousel for Website Development
    const [websiteEmblaRef, websiteEmblaApi] = useEmblaCarousel({
        align: 'center',
        containScroll: 'trimSnaps',
        slidesToScroll: 1,
        startIndex: 1,
        loop: false,
        dragFree: false,
        skipSnaps: false
    });

    // Embla Carousel for Website Maintenance
    const [maintenanceEmblaRef, maintenanceEmblaApi] = useEmblaCarousel({
        align: 'center',
        containScroll: 'trimSnaps',
        slidesToScroll: 1,
        startIndex: 1,
        loop: false,
        dragFree: false,
        skipSnaps: false
    });

    const [websiteSelectedIndex, setWebsiteSelectedIndex] = useState(1);
    const [maintenanceSelectedIndex, setMaintenanceSelectedIndex] = useState(1);

    const onWebsiteSelect = useCallback((emblaApi) => {
        setWebsiteSelectedIndex(emblaApi.selectedScrollSnap());
    }, []);

    const onMaintenanceSelect = useCallback((emblaApi) => {
        setMaintenanceSelectedIndex(emblaApi.selectedScrollSnap());
    }, []);

    useEffect(() => {
        if (!websiteEmblaApi) return;
        onWebsiteSelect(websiteEmblaApi);
        websiteEmblaApi.on('reInit', onWebsiteSelect);
        websiteEmblaApi.on('select', onWebsiteSelect);
    }, [websiteEmblaApi, onWebsiteSelect]);

    useEffect(() => {
        if (!maintenanceEmblaApi) return;
        onMaintenanceSelect(maintenanceEmblaApi);
        maintenanceEmblaApi.on('reInit', onMaintenanceSelect);
        maintenanceEmblaApi.on('select', onMaintenanceSelect);
    }, [maintenanceEmblaApi, onMaintenanceSelect]);

    const websiteCards = [

        <PriceCard key="basic" title={t('pricing.development.basic.title')} price={t('pricing.development.basic.price')} priceType={t('pricing.development.basic.priceType')} description={t('pricing.development.basic.description')} bullets={t('pricing.development.basic.bullets', { returnObjects: true })} projectType="Website development" budgetRange="Under €1,000" />,
        <GoldBackground>
            <PriceCard key="webapp" title={t('pricing.development.webapp.title')} price={t('pricing.development.webapp.price')} priceType={t('pricing.development.webapp.priceType')} description={t('pricing.development.webapp.description')} bullets={t('pricing.development.webapp.bullets', { returnObjects: true })} projectType="Web application" budgetRange="€1,000 - €5,000" />
        </GoldBackground>,
        <PlatBackground>
            <PriceCard key="ecommerce" title={t('pricing.development.ecommerce.title')} price={t('pricing.development.ecommerce.price')} priceType={t('pricing.development.ecommerce.priceType')} description={t('pricing.development.ecommerce.description')} bullets={t('pricing.development.ecommerce.bullets', { returnObjects: true })} projectType="E-commerce store" budgetRange="€1,000 - €5,000" />
        </PlatBackground>
    ];

    const maintenanceCards = [
        <PriceCard key="essential" title={t('pricing.maintenance.essential.title')} price={t('pricing.maintenance.essential.price')} priceType={t('pricing.maintenance.essential.priceType')} description={t('pricing.maintenance.essential.description')} bullets={t('pricing.maintenance.essential.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />,
        <GoldBackground>
            <PriceCard key="business" title={t('pricing.maintenance.business.title')} price={t('pricing.maintenance.business.price')} priceType={t('pricing.maintenance.business.priceType')} description={t('pricing.maintenance.business.description')} bullets={t('pricing.maintenance.business.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />
        </GoldBackground>,
        <PlatBackground>
            <PriceCard key="enterprise" title={t('pricing.maintenance.enterprise.title')} price={t('pricing.maintenance.enterprise.price')} priceType={t('pricing.maintenance.enterprise.priceType')} description={t('pricing.maintenance.enterprise.description')} bullets={t('pricing.maintenance.enterprise.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />
        </PlatBackground>
    ];

    return (
        <div id="pricing" ref={ref} className={styles.Pricing}>
            <div className={styles.Pricing__container}>
                <motion.span
                    className={styles.Pricing__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('pricing.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Pricing__title} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('pricing.title')}
                </motion.h1>
                <motion.span className={styles.Pricing__description} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('pricing.description')}
                </motion.span>
                <div className={styles.Pricing__content}>
                    <motion.span
                        className={styles.Pricing__content__title}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.4
                        }}
                    >
                        {t('pricing.websiteTitle')}
                    </motion.span>

                    {/* Desktop Grid */}
                    <div className={styles.Pricing__content__cards}>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.5
                            }}
                        >
                            <PriceCard title={t('pricing.development.basic.title')} price={t('pricing.development.basic.price')} priceType={t('pricing.development.basic.priceType')} description={t('pricing.development.basic.description')} bullets={t('pricing.development.basic.bullets', { returnObjects: true })} projectType="Website development" budgetRange="Under €1,000" />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.6
                            }}
                        >
                            <GoldBackground>
                                <PriceCard title={t('pricing.development.webapp.title')} price={t('pricing.development.webapp.price')} priceType={t('pricing.development.webapp.priceType')} description={t('pricing.development.webapp.description')} bullets={t('pricing.development.webapp.bullets', { returnObjects: true })} projectType="Web application" budgetRange="€1,000 - €5,000" />
                            </GoldBackground>
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.7
                            }}
                        >
                            <PlatBackground>
                                <PriceCard title={t('pricing.development.ecommerce.title')} price={t('pricing.development.ecommerce.price')} priceType={t('pricing.development.ecommerce.priceType')} description={t('pricing.development.ecommerce.description')} bullets={t('pricing.development.ecommerce.bullets', { returnObjects: true })} projectType="E-commerce store" budgetRange="€1,000 - €5,000" />
                            </PlatBackground>
                        </motion.div>
                    </div>

                    {/* Mobile/Tablet Embla Carousel */}
                    <motion.div 
                        className={styles.Pricing__content__carousel}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.6
                        }}
                    >
                        <div className={styles.embla} ref={websiteEmblaRef}>
                            <div className={styles.embla__container}>
                                {websiteCards.map((card, index) => (
                                    <div className={styles.embla__slide} key={index}>
                                        {card}
                                    </div>
                                ))}
                            </div>
                        </div>
                        <div className={styles.embla__dots}>
                            {websiteCards.map((_, index) => (
                                <button
                                    key={index}
                                    className={`${styles.embla__dot} ${index === websiteSelectedIndex ? styles.embla__dot__selected : ''}`}
                                    type="button"
                                    onClick={() => websiteEmblaApi && websiteEmblaApi.scrollTo(index)}
                                />
                            ))}
                        </div>
                    </motion.div>

                    <motion.span
                        className={styles.Pricing__content__title}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.8
                        }}
                    >
                        {t('pricing.maintenanceTitle')}
                    </motion.span>

                    {/* Desktop Grid */}
                    <div className={styles.Pricing__content__cards}>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.9
                            }}
                        >
                            <PriceCard title={t('pricing.maintenance.essential.title')} price={t('pricing.maintenance.essential.price')} priceType={t('pricing.maintenance.essential.priceType')} description={t('pricing.maintenance.essential.description')} bullets={t('pricing.maintenance.essential.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 1.0
                            }}
                        >
                            <GoldBackground>
                                <PriceCard title={t('pricing.maintenance.business.title')} price={t('pricing.maintenance.business.price')} priceType={t('pricing.maintenance.business.priceType')} description={t('pricing.maintenance.business.description')} bullets={t('pricing.maintenance.business.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />
                            </GoldBackground>
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 1.1
                            }}
                        >
                            <PlatBackground>
                                <PriceCard title={t('pricing.maintenance.enterprise.title')} price={t('pricing.maintenance.enterprise.price')} priceType={t('pricing.maintenance.enterprise.priceType')} description={t('pricing.maintenance.enterprise.description')} bullets={t('pricing.maintenance.enterprise.bullets', { returnObjects: true })} projectType="Website maintenance" budgetRange="Under €1,000" />
                            </PlatBackground>
                        </motion.div>
                    </div>

                    {/* Mobile/Tablet Embla Carousel */}
                    <motion.div 
                        className={styles.Pricing__content__carousel}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 1.2
                        }}
                    >
                        <div className={styles.embla} ref={maintenanceEmblaRef}>
                            <div className={styles.embla__container}>
                                {maintenanceCards.map((card, index) => (
                                    <div className={styles.embla__slide} key={index}>
                                        {card}
                                    </div>
                                ))}
                            </div>
                        </div>
                        <div className={styles.embla__dots}>
                            {maintenanceCards.map((_, index) => (
                                <button
                                    key={index}
                                    className={`${styles.embla__dot} ${index === maintenanceSelectedIndex ? styles.embla__dot__selected : ''}`}
                                    type="button"
                                    onClick={() => maintenanceEmblaApi && maintenanceEmblaApi.scrollTo(index)}
                                />
                            ))}
                        </div>
                    </motion.div>
                </div>
                <motion.div
                    className={styles.Pricing__quote}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 1.2
                    }}
                >
                    <span>{t('pricing.custom.text')}</span>
                    <Button variant="secondary" label={t('pricing.custom.button')} onClick={() => navigate(`/${currentLang}/quote`)} />
                </motion.div>
            </div>
        </div>
    );
};

export default Pricing;