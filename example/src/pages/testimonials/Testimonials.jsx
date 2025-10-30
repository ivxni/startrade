import { useRef, useState, useEffect, useCallback } from "react";
import { useInView } from "motion/react";
import { useTranslation } from "react-i18next";
import styles from "./Testimonials.module.scss";
import { motion } from "motion/react";
import TestimonialCard from "../../components/testimonial-card/TestimonialCard";
import { faStar } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import diconium from "../../assets/clients/diconium.svg";
import SnapOCR from "../../assets/clients/SnapOCR.png";
import Ipekten from "../../assets/clients/IpektenDL.png";
import useEmblaCarousel from 'embla-carousel-react';

const Testimonials = () => {
    const { t } = useTranslation();

    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    // Embla carousel setup
    const [testimonialsEmblaRef, testimonialsEmblaApi] = useEmblaCarousel({
        align: 'center',
        containScroll: 'trimSnaps',
        slidesToScroll: 1,
        startIndex: 0,
        loop: true,
        dragFree: false,
        skipSnaps: false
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

    // Testimonial cards array
    const testimonialCards = [
        <TestimonialCard 
            image={diconium} 
            name={t('testimonials.items.diconium.company')} 
            company={t('testimonials.items.diconium.company')} 
            role={t('testimonials.items.diconium.role')} 
            nda={false} 
            testimonial={t('testimonials.items.diconium.testimonial')} 
            ratingReason={t('testimonials.items.diconium.rating')} 
        />,
        <TestimonialCard 
            image="" 
            name={t('testimonials.items.fashion.name')} 
            company={t('testimonials.items.fashion.company')} 
            role={t('testimonials.items.fashion.role')} 
            nda={true} 
            testimonial={t('testimonials.items.fashion.testimonial')} 
            ratingReason={t('testimonials.items.fashion.rating')} 
        />,
        <TestimonialCard 
            image={SnapOCR} 
            name={t('testimonials.items.snapocr.company')} 
            company={t('testimonials.items.snapocr.company')} 
            role={t('testimonials.items.snapocr.role')} 
            nda={false} 
            testimonial={t('testimonials.items.snapocr.testimonial')} 
            ratingReason={t('testimonials.items.snapocr.rating')} 
        />,
        <TestimonialCard 
            image="" 
            name="" 
            company={t('testimonials.items.saas.company')} 
            role={t('testimonials.items.saas.role')} 
            nda={true} 
            testimonial={t('testimonials.items.saas.testimonial')} 
            ratingReason={t('testimonials.items.saas.rating')} 
        />,
        <TestimonialCard 
            image={Ipekten} 
            name={t('testimonials.items.ipekten.name')} 
            company={t('testimonials.items.ipekten.company')} 
            role={t('testimonials.items.ipekten.role')} 
            nda={false} 
            testimonial={t('testimonials.items.ipekten.testimonial')} 
            ratingReason={t('testimonials.items.ipekten.rating')} 
        />,
        <TestimonialCard 
            image="" 
            name="" 
            company={t('testimonials.items.retail.company')} 
            role={t('testimonials.items.retail.role')} 
            nda={true} 
            testimonial={t('testimonials.items.retail.testimonial')} 
            ratingReason={t('testimonials.items.retail.rating')} 
        />
    ];

    return (
        <div ref={ref} className={styles.Testimonials}>
            <div className={styles.Testimonials__container}>
                <motion.span
                    className={styles.Testimonials__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('testimonials.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Testimonials__title} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('testimonials.title')}
                </motion.h1>
                <motion.span className={styles.Testimonials__description} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('testimonials.description')}
                </motion.span>
                <div className={styles.Testimonials__content}>
                    {/* Desktop Grid */}
                    <div className={styles.Testimonials__content__cards}>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.4
                            }}
                        >
                            <TestimonialCard image={diconium} name={t('testimonials.items.diconium.company')} company={t('testimonials.items.diconium.company')} role={t('testimonials.items.diconium.role')} nda={false} testimonial={t('testimonials.items.diconium.testimonial')} ratingReason={t('testimonials.items.diconium.rating')} />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.5
                            }}
                        >
                            <TestimonialCard image="" name={t('testimonials.items.fashion.name')} company={t('testimonials.items.fashion.company')} role={t('testimonials.items.fashion.role')} nda={true} testimonial={t('testimonials.items.fashion.testimonial')} ratingReason={t('testimonials.items.fashion.rating')} />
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
                            <TestimonialCard image={SnapOCR} name={t('testimonials.items.snapocr.company')} company={t('testimonials.items.snapocr.company')} role={t('testimonials.items.snapocr.role')} nda={false} testimonial={t('testimonials.items.snapocr.testimonial')} ratingReason={t('testimonials.items.snapocr.rating')} />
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
                            <TestimonialCard image="" name="" company={t('testimonials.items.saas.company')} role={t('testimonials.items.saas.role')} nda={true} testimonial={t('testimonials.items.saas.testimonial')} ratingReason={t('testimonials.items.saas.rating')} />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.8
                            }}
                        >
                            <TestimonialCard image={Ipekten} name={t('testimonials.items.ipekten.name')} company={t('testimonials.items.ipekten.company')} role={t('testimonials.items.ipekten.role')} nda={false} testimonial={t('testimonials.items.ipekten.testimonial')} ratingReason={t('testimonials.items.ipekten.rating')} />
                        </motion.div>
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.9
                            }}
                        >
                            <TestimonialCard image="" name="" company={t('testimonials.items.retail.company')} role={t('testimonials.items.retail.role')} nda={true} testimonial={t('testimonials.items.retail.testimonial')} ratingReason={t('testimonials.items.retail.rating')} />
                        </motion.div>
                    </div>

                    {/* Mobile/Tablet Carousel */}
                    <motion.div 
                        className={styles.Testimonials__content__carousel}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.4
                        }}
                    >
                        <div className={styles.embla} ref={testimonialsEmblaRef}>
                            <div className={styles.embla__container}>
                                {testimonialCards.map((card, index) => (
                                    <div className={styles.embla__slide} key={index}>
                                        {card}
                                    </div>
                                ))}
                            </div>
                        </div>
                        <div className={styles.embla__dots}>
                            {testimonialCards.map((_, index) => (
                                <button
                                    key={index}
                                    className={`${styles.embla__dot} ${index === testimonialsSelectedIndex ? styles.embla__dot__selected : ''}`}
                                    type="button"
                                    onClick={() => testimonialsEmblaApi && testimonialsEmblaApi.scrollTo(index)}
                                />
                            ))}
                        </div>
                    </motion.div>
                </div>
                <motion.div 
                    className={styles.Testimonials__rating}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 1.0
                    }}
                >
                    <span className={styles.Testimonials__rating__stars}>
                        <FontAwesomeIcon icon={faStar} className={styles.Testimonials__rating__stars__icon} />
                        <FontAwesomeIcon icon={faStar} className={styles.Testimonials__rating__stars__icon} />
                        <FontAwesomeIcon icon={faStar} className={styles.Testimonials__rating__stars__icon} />
                        <FontAwesomeIcon icon={faStar} className={styles.Testimonials__rating__stars__icon} />
                        <FontAwesomeIcon icon={faStar} className={styles.Testimonials__rating__stars__icon} />
                    </span>
                    <span>{t('testimonials.rating.score')}</span>
                    <span className={styles.Testimonials__rating__separator}>•</span>
                    <span>{t('testimonials.rating.text')}</span>
                </motion.div>
            </div>
        </div>
    );
};

export default Testimonials;