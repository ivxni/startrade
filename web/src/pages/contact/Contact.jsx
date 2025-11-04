import styles from "./Contact.module.scss";
import { motion, useInView } from "motion/react";
import { useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { faEnvelope, faClock, faUserGroup } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import Button from "../../components/button/Button";
import Input from "../../components/input/Input";
import Textarea from "../../components/input/Textarea";
import { useParams } from "react-router-dom";
import { useNavigate } from "react-router-dom";
const Contact = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const currentLang = lang || i18n.language || 'en';
    const navigate = useNavigate();
    const [name, setName] = useState("");
    const [email, setEmail] = useState("");
    const [subject, setSubject] = useState("");
    const [message, setMessage] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);

    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!name || !email || !subject || !message) {
            alert('Please fill in all fields');
            return;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch('/.netlify/functions/contact', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name,
                    email,
                    subject,
                    message
                })
            });

            const data = await response.json();

            if (response.ok) {
                alert(data.message || 'Message sent successfully! Check your email for confirmation.');
                // Reset form
                setName('');
                setEmail('');
                setSubject('');
                setMessage('');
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

    return (
        <div id="contact" ref={ref} className={styles.Contact}>
            <div className={styles.Contact__container}>
                <motion.span
                    className={styles.Contact__subtitle}
                    initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('contact.subtitle')}
                </motion.span>
                <motion.h1 className={styles.Contact__title} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('contact.title')}
                </motion.h1>
                <motion.span className={styles.Contact__description} initial={{ opacity: 0, y: 20 }}
                    animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                    transition={{
                        duration: 0.4,
                        ease: "easeOut",
                        delay: 0.1
                    }}>
                    {t('contact.description')}
                </motion.span>
                <div className={styles.Contact__info__container__wrapper}>
                    <div className={styles.Contact__info__container}>
                        <motion.div
                            className={styles.Contact__info__container__item}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.4
                            }}
                        >
                            <div className={styles.Contact__info__container__item__icon}>
                                <FontAwesomeIcon icon={faEnvelope} />
                            </div>
                            <div className={styles.Contact__info__container__item__content}>
                                <span>{t('contact.info.email.title')}</span>
                                <a href="mailto:contact@web-labs.io">{t('contact.info.email.email')}</a>
                                <span>{t('contact.info.email.subtitle')}</span>
                            </div>
                        </motion.div>
                        <motion.div
                            className={styles.Contact__info__container__item}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.5
                            }}
                        >
                            <div className={styles.Contact__info__container__item__icon}>
                                <FontAwesomeIcon icon={faClock} />
                            </div>
                            <div className={styles.Contact__info__container__item__content}>
                                <span>{t('contact.info.response.title')}</span>
                                <span className={styles.Contact__info__container__item__content__description}>{t('contact.info.response.time')}</span>
                                <span>{t('contact.info.response.subtitle')}</span>
                            </div>
                        </motion.div>
                        <motion.div
                            className={styles.Contact__info__container__item}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.6
                            }}
                        >
                            <div className={styles.Contact__info__container__item__icon}>
                                <FontAwesomeIcon icon={faUserGroup} />
                            </div>
                            <div className={styles.Contact__info__container__item__content}>
                                <span>{t('contact.info.consultation.title')}</span>
                                <span className={styles.Contact__info__container__item__content__description}>{t('contact.info.consultation.description')}</span>
                                <span>{t('contact.info.consultation.subtitle')}</span>
                            </div>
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
                            <Button variant="primary" label={t('contact.cta')} onClick={() => navigate(`/${currentLang}/quote`)} />
                        </motion.div>
                        <motion.p
                            className={styles.Contact__info__container__tip}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.8
                            }}
                        >
                            {t('contact.tip.icon')} <span className={styles.Contact__info__container__tip__span}>{t('contact.tip.title')}</span> {t('contact.tip.text')}
                        </motion.p>
                    </div>
                    <motion.div
                        className={styles.Contact__form__container}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{
                            duration: 0.4,
                            ease: "easeOut",
                            delay: 0.3
                        }}
                    >
                        <motion.div
                            className={styles.Contact__form__container__header}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{
                                duration: 0.4,
                                ease: "easeOut",
                                delay: 0.4
                            }}
                        >
                            <span>{t('contact.form.title')}</span>
                            <p>{t('contact.form.description')}</p>
                        </motion.div>
                        <form className={styles.Contact__form__container__form} onSubmit={handleSubmit}>
                            <motion.div
                                className={styles.Contact__form__container__form__name}
                                initial={{ opacity: 0, y: 20 }}
                                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                                transition={{
                                    duration: 0.4,
                                    ease: "easeOut",
                                    delay: 0.5
                                }}
                            >
                                <Input placeholder={t('contact.form.placeholders.name')} type="text" value={name} onChange={(e) => setName(e.target.value)} required label={t('contact.form.fields.name')} id="name" />
                                <Input placeholder={t('contact.form.placeholders.email')} type="email" value={email} onChange={(e) => setEmail(e.target.value)} required label={t('contact.form.fields.email')} id="email" />
                            </motion.div>
                            <motion.div
                                className={styles.Contact__form__container__form__subject}
                                initial={{ opacity: 0, y: 20 }}
                                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                                transition={{
                                    duration: 0.4,
                                    ease: "easeOut",
                                    delay: 0.6
                                }}
                            >
                                <Input placeholder={t('contact.form.placeholders.subject')} type="text" value={subject} onChange={(e) => setSubject(e.target.value)} required label={t('contact.form.fields.subject')} id="Subject" />
                            </motion.div>
                            <motion.div
                                className={styles.Contact__form__container__form__message}
                                initial={{ opacity: 0, y: 20 }}
                                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                                transition={{
                                    duration: 0.4,
                                    ease: "easeOut",
                                    delay: 0.7
                                }}
                            >
                                <Textarea placeholder={t('contact.form.placeholders.message')} value={message} onChange={(e) => setMessage(e.target.value)} required label={t('contact.form.fields.message')} id="Message" rows={5} />
                            </motion.div>
                            <motion.div
                                className={styles.Contact__form__container__form__button}
                                initial={{ opacity: 0, y: 20 }}
                                animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                                transition={{
                                    duration: 0.4,
                                    ease: "easeOut",
                                    delay: 0.8
                                }}
                            >
                                <Button variant="primary" label={isSubmitting ? 'Sending...' : t('contact.form.button')} type="submit" disabled={isSubmitting} />
                            </motion.div>
                        </form>
                    </motion.div>
                </div>
            </div>
        </div>
    );
};

export default Contact;
