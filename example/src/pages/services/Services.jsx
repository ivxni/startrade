import styles from "./Services.module.scss";
import { motion, useInView } from "motion/react";
import { useRef, useState, useEffect, useCallback } from "react";
import { useTranslation } from "react-i18next";
import Card from "../../components/card/Card";
import { faGlobe, faCartShopping, faCode, faGear, faServer, faClock } from "@fortawesome/free-solid-svg-icons";
import Button from "../../components/button/Button";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faBolt } from "@fortawesome/free-solid-svg-icons";
import useEmblaCarousel from 'embla-carousel-react';
import { useParams } from "react-router-dom";
import { useNavigate } from "react-router-dom";
const Services = () => {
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

    // Services cards array
    const servicesCards = [
        {
            icon: faGlobe,
            title: t('services.items.website.title'),
            description: t('services.items.website.description'),
            bullets: t('services.items.website.bullets', { returnObjects: true })
        },
        {
            icon: faCartShopping,
            title: t('services.items.ecommerce.title'),
            description: t('services.items.ecommerce.description'),
            bullets: t('services.items.ecommerce.bullets', { returnObjects: true })
        },
        {
            icon: faCode,
            title: t('services.items.webapp.title'),
            description: t('services.items.webapp.description'),
            bullets: t('services.items.webapp.bullets', { returnObjects: true })
        },
        {
            icon: faGear,
            title: t('services.items.maintenance.title'),
            description: t('services.items.maintenance.description'),
            bullets: t('services.items.maintenance.bullets', { returnObjects: true })
        },
        {
            icon: faServer,
            title: t('services.items.cloud.title'),
            description: t('services.items.cloud.description'),
            bullets: t('services.items.cloud.bullets', { returnObjects: true })
        },
        {
            icon: faClock,
            title: t('services.items.support.title'),
            description: t('services.items.support.description'),
            bullets: t('services.items.support.bullets', { returnObjects: true })
        }
    ];

    return (
        <div id="services" ref={ref} className={styles.Services}>

            {/* Foreground content */}
            <div className={styles.Services__container}>
                <motion.span
                    className={styles.Services__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}
                >
                    {t('services.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Services__title}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.2
                    }}>
                    {t('services.title')}
                </motion.h1>
                <motion.span className={styles.Services__description}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.3
                    }}>
                    {t('services.description')}
                </motion.span>

                {/* Desktop Grid */}
                <div className={styles.Services__list}>
                    {servicesCards.map((service, index) => (
                        <motion.div
                            key={index}
                            initial={{ opacity: 0 }}
                            animate={isInView ? { opacity: 1 } : { opacity: 0 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.4 + (index * 0.1)
                            }}
                        >
                            <Card
                                icon={service.icon}
                                title={service.title}
                                description={service.description}
                                bullets={service.bullets}
                            />
                        </motion.div>
                    ))}
                </div>

                {/* Mobile/Tablet Carousel */}
                <motion.div
                    className={styles.Services__carousel}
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
                            {servicesCards.map((service, index) => (
                                <div className={styles.embla__slide} key={index}>
                                    <Card
                                        icon={service.icon}
                                        title={service.title}
                                        description={service.description}
                                        bullets={service.bullets}
                                    />
                                </div>
                            ))}
                        </div>
                    </div>
                    <div className={styles.embla__dots}>
                        {servicesCards.map((_, index) => (
                            <button
                                key={index}
                                className={`${styles.embla__dot} ${index === selectedIndex ? styles.embla__dot__selected : ''}`}
                                type="button"
                                onClick={() => emblaApi && emblaApi.scrollTo(index)}
                            />
                        ))}
                    </div>
                </motion.div>
                <motion.div className={styles.Services__button}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 1
                    }}>
                    <Button variant="primary" onClick={() => navigate(`/${currentLang}/quote`)} label={t('services.cta.button')} />
                    <span>
                        <FontAwesomeIcon icon={faBolt} />
                        {t('services.cta.text')}
                    </span>
                </motion.div>
            </div>
        </div>
    );
};

export default Services;