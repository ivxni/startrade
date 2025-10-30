import styles from "./Faq.module.scss";
import { motion } from "motion/react";
import { useRef, useState } from "react";
import { useInView } from "motion/react";
import { useTranslation } from "react-i18next";
import FaqCard from "../../components/faq-card/FaqCard";

const Faq = () => {
    const { t } = useTranslation();
    const ref = useRef(null);
    const [activeIndex, setActiveIndex] = useState(-1);

    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    const handleCardToggle = (index) => {
        setActiveIndex(activeIndex === index ? -1 : index);
    };

    return (
        <div id="faq" ref={ref} className={styles.Faq}>
            <div className={styles.Faq__container}>
                <motion.span
                    className={styles.Faq__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('faq.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Faq__title} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('faq.title')}
                </motion.h1>
                <motion.span className={styles.Faq__description} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('faq.description')}
                </motion.span>
                <div className={styles.Faq__cards}>
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.4
                        }}
                    >
                        <FaqCard
                            question={t('faq.questions.who.question')}
                            answer={t('faq.questions.who.answer')}
                            isActive={activeIndex === 0}
                            onToggle={() => handleCardToggle(0)}
                        />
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
                        <FaqCard
                            question={t('faq.questions.refunds.question')}
                            answer={t('faq.questions.refunds.answer')}
                            isActive={activeIndex === 1}
                            onToggle={() => handleCardToggle(1)}
                        />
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
                        <FaqCard
                            question={t('faq.questions.start.question')}
                            answer={t('faq.questions.start.answer')}
                            isActive={activeIndex === 2}
                            onToggle={() => handleCardToggle(2)}
                        />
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
                        <FaqCard
                            question={t('faq.questions.communication.question')}
                            answer={t('faq.questions.communication.answer')}
                            isActive={activeIndex === 3}
                            onToggle={() => handleCardToggle(3)}
                        />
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
                        <FaqCard
                            question={t('faq.questions.support.question')}
                            answer={t('faq.questions.support.answer')}
                            isActive={activeIndex === 4}
                            onToggle={() => handleCardToggle(4)}
                        />
                    </motion.div>
                </div>
                <motion.span 
                    className={styles.Faq__cta}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.9
                    }}
                >
                    {t('faq.cta.text')}
                </motion.span>
                <motion.a
                    href="mailto:contact@web-labs.io?subject=Question%20about%20your%20services&body=Hi%20WebLabs%20team,%0D%0A%0D%0AI%20have%20a%20question%20about%20your%20services.%0D%0A%0D%0A"
                    className={styles.Faq__cta__button}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 1.0
                    }}
                >
                    {t('faq.cta.email')}
                </motion.a>
            </div>
        </div>
    );
};

export default Faq;