import styles from "./RecentWork.module.scss";
import diconium from "../../assets/clients/diconium.svg";
import ipekten from "../../assets/clients/IpektenDL.png";
import snapocr from "../../assets/clients/SnapOCR.png";
import { motion, useInView } from "motion/react";
import { useRef, useState, useEffect, useCallback } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import useEmblaCarousel from 'embla-carousel-react';

const RecentWork = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const currentLang = lang || i18n.language || 'en';
    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    // Embla carousel setup
    const [emblaRef, emblaApi] = useEmblaCarousel({
        align: 'center',
        containScroll: 'trimSnaps',
        slidesToScroll: 1,
        startIndex: 0,
        loop: true,
        dragFree: false,
        skipSnaps: false
    });

    const [selectedIndex, setSelectedIndex] = useState(0);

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

    const customers = [
        {
            name: t('recentWork.projects.diconium.name'),
            description: t('recentWork.projects.diconium.description'),
            image: diconium,
            link: "https://diconium.com"
        },
        {
            name: t('recentWork.projects.snapocr.name'),
            description: t('recentWork.projects.snapocr.description'),
            image: snapocr,
        },
        {
            name: t('recentWork.projects.ipekten.name'),
            description: t('recentWork.projects.ipekten.description'),
            image: ipekten
        }
    ];

    return (
        <div ref={ref} className={styles.RecentWork}>
            <motion.span
                className={styles.RecentWork__subtitle}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.1
                }}
            >
                {t('recentWork.subtitle')}
            </motion.span>
            <motion.h2
                className={styles.RecentWork__title}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.2
                }}
            >
                {t('recentWork.title')}
            </motion.h2>
            <motion.span
                className={styles.RecentWork__description}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.3
                }}
            >
                {t('recentWork.description')}
            </motion.span>
            {/* Desktop Grid */}
            <motion.div
                className={styles.RecentWork__customers}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.4
                }}
            >
                {customers.map((customer, index) => (
                    <motion.div
                        key={index}
                        className={styles.RecentWork__customer}
                    >
                        <a href={customer.link}><img src={customer.image} alt={customer.name} loading="lazy" /></a>
                        <span>{customer.name}</span>
                        <span>{customer.description}</span>
                    </motion.div>
                ))}
            </motion.div>

            {/* Mobile/Tablet Carousel */}
            <motion.div 
                className={styles.RecentWork__carousel}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.4
                }}
            >
                <div className={styles.embla} ref={emblaRef}>
                    <div className={styles.embla__container}>
                        {customers.map((customer, index) => (
                            <div className={styles.embla__slide} key={index}>
                                <div className={styles.RecentWork__customer}>
                                    <a href={customer.link}><img src={customer.image} alt={customer.name} loading="lazy" /></a>
                                    <span>{customer.name}</span>
                                    <span>{customer.description}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
                <div className={styles.embla__dots}>
                    {customers.map((_, index) => (
                        <button
                            key={index}
                            className={`${styles.embla__dot} ${index === selectedIndex ? styles.embla__dot__selected : ''}`}
                            type="button"
                            onClick={() => emblaApi && emblaApi.scrollTo(index)}
                        />
                    ))}
                </div>
            </motion.div>
            <motion.div
                className={styles.RecentWork__getStarted}
                initial={{ opacity: 0, y: 20 }}
                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                transition={{
                    duration: 0.4,
                    ease: "easeOut",
                    delay: 0.6
                }}>
                <span>{t('recentWork.cta.text')}</span>
                <Link to={`/${currentLang}/quote`}><span>{t('recentWork.cta.link')}</span></Link>
            </motion.div>
        </div>
    );
}

export default RecentWork;