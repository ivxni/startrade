import styles from "./Quote.module.scss";
import { motion, useInView } from "motion/react";
import { useRef, useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { faCheckCircle, faEnvelope, faComments } from "@fortawesome/free-solid-svg-icons";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import Button from "../../components/button/Button";
import Input from "../../components/input/Input";
import Textarea from "../../components/input/Textarea";
import Dropdown from "../../components/dropdown/Dropdown";
import CleanBackground from "../../components/background-gradient/CleanBackground";
import { useLocation } from "react-router-dom";
import SEO from "../../components/seo/SEO";

const Quote = () => {
    const { t } = useTranslation();
    const location = useLocation();
    const [name, setName] = useState("");
    const [email, setEmail] = useState("");
    const [company, setCompany] = useState("");
    const [projectType, setProjectType] = useState("");
    const [budgetRange, setBudgetRange] = useState("");
    const [timeline, setTimeline] = useState("");
    const [description, setDescription] = useState("");

    // Read URL parameters and set initial values
    useEffect(() => {
        const params = new URLSearchParams(location.search);
        const urlProjectType = params.get('projectType');
        const urlBudgetRange = params.get('budgetRange');
        
        if (urlProjectType) {
            setProjectType(urlProjectType);
        }
        if (urlBudgetRange) {
            setBudgetRange(urlBudgetRange);
        }
    }, [location.search]);

    const ref = useRef(null);
    const isInView = useInView(ref, {
        once: true,
        threshold: 0.1,
        margin: "-100px 0px -100px 0px"
    });

    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        
        if (!projectType) {
            alert(t('quote.form.projectTypeRequired'));
            return;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch('/.netlify/functions/quote', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    name,
                    email,
                    company,
                    projectType,
                    budgetRange,
                    timeline,
                    description
                })
            });

            const data = await response.json();

            if (response.ok) {
                alert(data.message || t('quote.form.successMessage'));
                // Reset form
                setName('');
                setEmail('');
                setCompany('');
                setProjectType('');
                setBudgetRange('');
                setTimeline('');
                setDescription('');
            } else {
                alert(data.error || 'Failed to submit quote request. Please try again.');
            }
        } catch (error) {
            console.error('Quote submission error:', error);
            alert('Failed to submit quote request. Please try again later.');
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className={styles.QuotePage}>
            <SEO 
                title={t('quote.title')}
                description={t('quote.description')}
                keywords="get a quote, web development quote, website pricing, project estimate, custom website quote, web development cost"
            />
            <CleanBackground />
            <div id="quote" ref={ref} className={styles.Quote}>
            <div className={styles.Quote__container}>
                    {/* Info Section */}
                    <div className={styles.Quote__info}>
                        <motion.span
                            className={styles.Quote__subtitle}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{ duration: 0.4, ease: "easeOut", delay: 0.1 }}
                        >
                            {t('quote.subtitle')}
                        </motion.span>
                        
                        <motion.h1 
                            className={styles.Quote__title}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{ duration: 0.4, ease: "easeOut", delay: 0.2 }}
                        >
                            {t('quote.title')}
                        </motion.h1>
                        
                        <motion.p 
                            className={styles.Quote__description}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{ duration: 0.4, ease: "easeOut", delay: 0.3 }}
                        >
                            {t('quote.description')}
                        </motion.p>

                        {/* Process Box */}
                        <motion.div 
                            className={styles.Quote__processBox}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{ duration: 0.4, ease: "easeOut", delay: 0.4 }}
                        >
                            <h3>{t('quote.process.title')}</h3>
                            <ul>
                                {t('quote.process.steps', { returnObjects: true }).map((step, index) => (
                                    <li key={index}>
                                        <FontAwesomeIcon icon={faCheckCircle} />
                                        <span>{step}</span>
                                    </li>
                                ))}
                            </ul>
                        </motion.div>

                        {/* Email/Chat Box */}
                        <motion.div 
                            className={styles.Quote__contactBox}
                            initial={{ opacity: 0, y: 20 }}
                            animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                            transition={{ duration: 0.4, ease: "easeOut", delay: 0.5 }}
                        >
                            <div className={styles.Quote__contactBox__icon}>
                                <FontAwesomeIcon icon={faEnvelope} />
                                <FontAwesomeIcon icon={faComments} />
                            </div>
                            <h3>{t('quote.contact.title')}</h3>
                            <p>{t('quote.contact.description')}</p>
                        </motion.div>
                    </div>

                    {/* Form Section */}
                    <motion.div 
                        className={styles.Quote__form}
                        initial={{ opacity: 0, y: 20 }}
                        animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 20 }}
                        transition={{ duration: 0.4, ease: "easeOut", delay: 0.6 }}
                    >
                        <form onSubmit={handleSubmit}>
                            {/* Row 1: Name & Email */}
                            <div className={styles.Quote__form__row}>
                                <Input
                                    label={t('quote.form.name')}
                                    type="text"
                                    placeholder={t('quote.form.namePlaceholder')}
                                    value={name}
                                    onChange={(e) => setName(e.target.value)}
                                    required
                                />
                                <Input
                                    label={t('quote.form.email')}
                                    type="email"
                                    placeholder={t('quote.form.emailPlaceholder')}
                                    value={email}
                                    onChange={(e) => setEmail(e.target.value)}
                                    required
                                />
                            </div>

                            {/* Row 2: Company & Project Type */}
                            <div className={styles.Quote__form__row}>
                                <Input
                                    label={t('quote.form.company')}
                                    type="text"
                                    placeholder={t('quote.form.companyPlaceholder')}
                                    value={company}
                                    onChange={(e) => setCompany(e.target.value)}
                                />
                                <Dropdown
                                    label={t('quote.form.projectType')}
                                    value={projectType}
                                    onChange={(e) => setProjectType(e.target.value)}
                                    options={t('quote.form.projectTypes', { returnObjects: true })}
                                    placeholder={t('quote.form.projectTypePlaceholder')}
                                    required
                                />
                            </div>

                            {/* Row 3: Budget Range & Timeline */}
                            <div className={styles.Quote__form__row}>
                                <Dropdown
                                    label={t('quote.form.budgetRange')}
                                    value={budgetRange}
                                    onChange={(e) => setBudgetRange(e.target.value)}
                                    options={t('quote.form.budgetRanges', { returnObjects: true })}
                                    placeholder={t('quote.form.budgetRangePlaceholder')}
                                />
                                <Dropdown
                                    label={t('quote.form.timeline')}
                                    value={timeline}
                                    onChange={(e) => setTimeline(e.target.value)}
                                    options={t('quote.form.timelines', { returnObjects: true })}
                                    placeholder={t('quote.form.timelinePlaceholder')}
                                />
                            </div>

                            {/* Project Description */}
                            <Textarea
                                label={t('quote.form.description')}
                                placeholder={t('quote.form.descriptionPlaceholder')}
                                value={description}
                                onChange={(e) => setDescription(e.target.value)}
                                rows={6}
                                maxLength={1200}
                            />

                            {/* Submit Button */}
                            <div className={styles.Quote__form__submit}>
                                <Button
                                    variant="primary"
                                    label={isSubmitting ? 'Sending...' : t('quote.form.submit')}
                                    type="submit"
                                    disabled={isSubmitting}
                                />
                            </div>

                            {/* Info Box */}
                            <div className={styles.Quote__form__infoBox}>
                                <p>{t('quote.form.infoMessage')}</p>
                            </div>
                        </form>
                    </motion.div>
                </div>
            </div>
        </div>
    );
};

export default Quote;
