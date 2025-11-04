import styles from "./Process.module.scss";
import { motion, useInView } from "motion/react";
import { useRef, useState, useEffect, useCallback } from "react";
import { useTranslation } from "react-i18next";
import Accordion from "../../components/accordion/Accordion";
import AccordionCard from "../../components/accordion/AccordionCard";
import { faClipboardList, faPenToSquare, faCode, faDesktop, faRocket, faDatabase } from "@fortawesome/free-solid-svg-icons";
import Button from "../../components/button/Button";
import useEmblaCarousel from 'embla-carousel-react';
import { useParams } from "react-router-dom";
import { useNavigate } from "react-router-dom";

const Process = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const currentLang = lang || i18n.language || 'en';
    const navigate = useNavigate();
    const [activeCard, setActiveCard] = useState(1);
    const [hasInitiallyAnimated, setHasInitiallyAnimated] = useState(false);

    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    // Embla carousel setup for accordions
    const [emblaRef, emblaApi] = useEmblaCarousel({
        align: 'center',
        containScroll: 'trimSnaps',
        slidesToScroll: 1,
        startIndex: 0,
        loop: false,
        dragFree: false,
        skipSnaps: false
    });

    const [selectedIndex, setSelectedIndex] = useState(0);

    const onSelect = useCallback((emblaApi) => {
        const index = emblaApi.selectedScrollSnap();
        setSelectedIndex(index);
        setActiveCard(index + 1); // Sync with accordion card
    }, []);

    useEffect(() => {
        if (!emblaApi) return;
        
        setSelectedIndex(emblaApi.selectedScrollSnap());
        emblaApi.on('select', onSelect);
        
        return () => {
            emblaApi.off('select', onSelect);
        };
    }, [emblaApi, onSelect]);

    // Trigger initial animation once when in view
    useEffect(() => {
        if (isInView && !hasInitiallyAnimated) {
            setTimeout(() => {
                setHasInitiallyAnimated(true);
            }, 1100); // After all accordions have animated
        }
    }, [isInView, hasInitiallyAnimated]);

    // Accordions array
    const accordions = [
        {
            color: "#6366F1",
            number: t('process.steps.discovery.number'),
            title: t('process.steps.discovery.title'),
            description: t('process.steps.discovery.description')
        },
        {
            color: "#F43F5E",
            number: t('process.steps.design.number'),
            title: t('process.steps.design.title'),
            description: t('process.steps.design.description')
        },
        {
            color: "#0EA5E9",
            number: "3",
            title: "Development",
            description: "Our developers transform designs into responsive, high-performance code using modern web technologies."
        },
        {
            color: "#EAB308",
            number: "4",
            title: "Testing & QA",
            description: "We rigorously test your website across browsers and devices to ensure it works flawlessly for all users."
        },
        {
            color: "#22C55E",
            number: "5",
            title: "Deployment",
            description: "We carefully launch your website with proper configuration, monitoring, and analytics tracking."
        },
        {
            color: "#A855F7",
            number: "6",
            title: "Maintenance & Support",
            description: "We provide ongoing maintenance, updates, and support to keep your website secure and performing optimally."
        }
    ];

    return (
        <div id="process" ref={ref} className={styles.Process}>
            <div className={styles.Process__container}>
                <motion.span
                    className={styles.Process__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}
                >
                    {t('process.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Process__title}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.2
                    }}>
                    {t('process.title')}
                </motion.h1>
                <motion.span className={styles.Process__description}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.3
                    }}>
                    {t('process.description')}
                </motion.span>
                <div className={styles.Process__accordion__content}>
                    {/* Desktop Accordion List */}
                    <ul className={styles.Process__accordion__content__item}>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.4
                            }}
                        >
                            <Accordion
                                color="#6366F1"
                                number={t('process.steps.discovery.number')}
                                title={t('process.steps.discovery.title')}
                                description={t('process.steps.discovery.description')}
                                isActive={activeCard === 1}
                                onClick={() => setActiveCard(1)}
                            />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.5
                            }}
                        >
                            <Accordion
                                color="#F43F5E"
                                number={t('process.steps.design.number')}
                                title={t('process.steps.design.title')}
                                description={t('process.steps.design.description')}
                                isActive={activeCard === 2}
                                onClick={() => setActiveCard(2)}
                            />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.6
                            }}
                        >
                            <Accordion
                                color="#0EA5E9"
                                number="3"
                                title="Development"
                                description="Our developers transform designs into responsive, high-performance code using modern web technologies."
                                isActive={activeCard === 3}
                                onClick={() => setActiveCard(3)}
                            />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.7
                            }}
                        >
                            <Accordion
                                color="#EAB308"
                                number="4"
                                title="Testing & QA"
                                description="We rigorously test your website across browsers and devices to ensure it works flawlessly for all users."
                                isActive={activeCard === 4}
                                onClick={() => setActiveCard(4)}
                            />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.8
                            }}
                        >
                            <Accordion
                                color="#22C55E"
                                number="5"
                                title="Deployment"
                                description="We carefully launch your website with proper configuration, monitoring, and analytics tracking."
                                isActive={activeCard === 5}
                                onClick={() => setActiveCard(5)}
                            />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: -20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.9
                            }}
                        >
                            <Accordion
                                color="#A855F7"
                                number="6"
                                title="Maintenance & Support"
                                description="We provide ongoing maintenance, updates, and support to keep your website secure and performing optimally."
                                isActive={activeCard === 6}
                                onClick={() => setActiveCard(6)}
                            />
                        </motion.div>
                    </ul>

                    {/* Mobile/Tablet Carousel */}
                    <motion.div 
                        className={styles.Process__accordion__carousel}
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
                                {accordions.map((accordion, index) => (
                                    <div className={styles.embla__slide} key={index}>
                                        <Accordion
                                            color={accordion.color}
                                            number={accordion.number}
                                            title={accordion.title}
                                            description={accordion.description}
                                            isActive={selectedIndex === index}
                                            onClick={() => {
                                                emblaApi && emblaApi.scrollTo(index);
                                                setActiveCard(index + 1);
                                            }}
                                        />
                                    </div>
                                ))}
                            </div>
                        </div>
                        <div className={styles.embla__dots}>
                            {accordions.map((_, index) => (
                                <button
                                    key={index}
                                    className={`${styles.embla__dot} ${index === selectedIndex ? styles.embla__dot__selected : ''}`}
                                    type="button"
                                    onClick={() => emblaApi && emblaApi.scrollTo(index)}
                                />
                            ))}
                        </div>
                    </motion.div>

                    <div className={styles.Process__accordion__content__cards}>
                        {activeCard === 1 && (
                            <motion.div
                                key="card-1"
                                initial={{ opacity: 0, x: 20 }}
                                animate={hasInitiallyAnimated ? { opacity: 1, x: 0 } : (isInView ? { opacity: 1, x: 0 } : { opacity: 0, x: 20 })}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{
                                    duration: 0.3,
                                    ease: "easeOut",
                                    delay: hasInitiallyAnimated ? 0 : 1.1
                                }}
                            >
                                <AccordionCard color="#6366F1" icon={faClipboardList} title={t('process.steps.discovery.title')} description={t('process.steps.discovery.description')}
                                    bullets={t('process.steps.discovery.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                        {activeCard === 2 && (
                            <motion.div
                                key="card-2"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ duration: 0.3 }}
                            >
                                <AccordionCard color="#F43F5E" icon={faPenToSquare} title={t('process.steps.design.title')} description={t('process.steps.design.description')}
                                    bullets={t('process.steps.design.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                        {activeCard === 3 && (
                            <motion.div
                                key="card-3"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ duration: 0.3 }}
                            >
                                <AccordionCard color="#0EA5E9" icon={faCode} title={t('process.steps.development.title')} description={t('process.steps.development.description')}
                                    bullets={t('process.steps.development.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                        {activeCard === 4 && (
                            <motion.div
                                key="card-4"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ duration: 0.3 }}
                            >
                                <AccordionCard color="#EAB308" icon={faDesktop} title={t('process.steps.testing.title')} description={t('process.steps.testing.description')}
                                    bullets={t('process.steps.testing.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                        {activeCard === 5 && (
                            <motion.div
                                key="card-5"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ duration: 0.3 }}
                            >
                                <AccordionCard color="#22C55E" icon={faRocket} title={t('process.steps.deployment.title')} description={t('process.steps.deployment.description')}
                                    bullets={t('process.steps.deployment.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                        {activeCard === 6 && (
                            <motion.div
                                key="card-6"
                                initial={{ opacity: 0, x: 20 }}
                                animate={{ opacity: 1, x: 0 }}
                                exit={{ opacity: 0, x: -20 }}
                                transition={{ duration: 0.3 }}
                            >
                                <AccordionCard color="#A855F7" icon={faDatabase} title={t('process.steps.maintenance.title')} description={t('process.steps.maintenance.description')}
                                    bullets={t('process.steps.maintenance.bullets', { returnObjects: true })} />
                            </motion.div>
                        )}
                    </div>
                </div>
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 1
                    }}
                >
                        <Button variant="primary" onClick={() => navigate(`/${currentLang}/quote`)} label={t('process.cta')} />
                </motion.div>
            </div>
        </div>
    );
};

export default Process;