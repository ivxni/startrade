import { useTranslation } from "react-i18next";
import styles from "./Footer.module.scss";
import Logo from "../../assets/img/Logo.png";
import { useParams, useNavigate, useLocation, Link } from "react-router-dom";
import Button from "../button/Button";
import PayPal from "../../assets/img/Paypal.png";
import Mastercard from "../../assets/img/Mastercard.svg";
import Visa from "../../assets/img/Visa.png";
import Crypto from "../../assets/img/Bitcoin.svg";
import Stripe from "../../assets/img/Stripe.svg";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faBuildingColumns } from "@fortawesome/free-solid-svg-icons";
import Klarna from "../../assets/img/Klarna.png";

const Footer = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const navigate = useNavigate();
    const location = useLocation();
    const currentLang = lang || i18n.language || 'en';

    const switchLanguage = (newLang) => {
        i18n.changeLanguage(newLang);
        navigate(`/${newLang}`);
    };

    // Check if we're on the home page
    const isHomePage = location.pathname === `/${currentLang}` || location.pathname === `/${currentLang}/`;

    // Handle navigation to sections
    const handleSectionClick = (e, path) => {
        // Sections that exist on the home page (scroll targets)
        const homeSections = ['process', 'pricing', 'faq', 'contact'];

        // Pages that are standalone routes
        const standalonePages = ['quote', 'imprint', 'terms-of-service', 'privacy-policy', 'refund-policy'];

        if (homeSections.includes(path)) {
            e.preventDefault();

            if (isHomePage) {
                // Smooth scroll on home page
                const element = document.getElementById(path);
                if (element) {
                    element.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            } else {
                // Navigate to home page with hash
                navigate(`/${currentLang}#${path}`);
            }
        } else if (standalonePages.includes(path)) {
            e.preventDefault();
            // Navigate to standalone page
            navigate(`/${currentLang}/${path}`);
        }
        // For other links, let default behavior handle it
    };

    return (
        <footer className={styles.Footer}>
            <div className={styles.Footer__container}>
                <ul>
                    <div className={styles.Footer__container__logo}>
                        <div className={styles.Footer__container__logo__img}>
                            <img src={Logo} alt="WebLabs" />
                        </div>

                        <span className={styles.Footer__container__logo__text}>{t('footer.logo')}</span>
                    </div>
                    <li>{t('footer.tagline')}</li>
                    <div className={styles.Footer__container__languageSwitcher}>
                        <span>{t('footer.language')}</span>
                        <div className={styles.Footer__container__languageSwitcher__buttons}>
                            <Button variant="secondary" label="EN" className={currentLang === 'en' ? styles.active : ''}
                                onClick={() => switchLanguage('en')}
                            />
                            <Button variant="secondary" label="DE" className={currentLang === 'de' ? styles.active : ''}
                                onClick={() => switchLanguage('de')}
                            />
                        </div>
                    </div>
                </ul>
                <div className={styles.Footer__container__content}>
                    <ul className={styles.Footer__container__content__about}>
                        <span>{t('footer.about.title')}</span>
                        {t('footer.about.items', { returnObjects: true }).map((item, index) => (
                            <a
                                href={`#${item.path}`}
                                key={index}
                                onClick={(e) => handleSectionClick(e, item.path)}
                            >
                                <li>{item.label}</li>
                            </a>
                        ))}
                    </ul>
                    <ul>
                        <span>{t('footer.legal.title')}</span>
                        {t('footer.legal.items', { returnObjects: true }).map((item, index) => (
                            <Link to={`/${currentLang}/${item.path}`} key={index}>
                                <li>{item.label}</li>
                            </Link>
                        ))}
                    </ul>
                    <ul>
                        <span>{t('footer.contact.title')}</span>
                        {t('footer.contact.items', { returnObjects: true }).map((item, index) => (
                            item.path ? (
                                <a
                                    href={`#${item.path}`}
                                    key={index}
                                    onClick={(e) => handleSectionClick(e, item.path)}
                                >
                                    <li>{item.label}</li>
                                </a>
                            ) : (
                                <li key={index}>{item.label}</li>
                            )
                        ))}
                    </ul>
                </div>
            </div>
            <span className={styles.Footer__separator}></span>
            <div className={styles.Footer__paymentMethods}>
                <Link to="https://stripe.com/" target="_blank">
                    <img src={Stripe} alt="Stripe" className={styles.Footer__paymentMethods__icon__stripe} />
                </Link>
                <img src={PayPal} alt="PayPal" className={styles.Footer__paymentMethods__icon__paypal} />
                <img src={Mastercard} alt="Mastercard" className={styles.Footer__paymentMethods__icon__mastercard} />
                <img src={Visa} alt="Visa" className={styles.Footer__paymentMethods__icon__visa} />
                <FontAwesomeIcon icon={faBuildingColumns} className={styles.Footer__paymentMethods__icon__building} />
                <img src={Klarna} alt="Klarna" className={styles.Footer__paymentMethods__icon__klarna} />
                <img src={Crypto} alt="Crypto" className={styles.Footer__paymentMethods__icon__crypto} />
            </div>
            <span className={styles.Footer__separator}></span>
            <div className={styles.Footer__bottom}>
                <span>{t('footer.copyright')}</span>
                <span>{t('footer.designed')}</span>
            </div>
        </footer>
    );
};

export default Footer;