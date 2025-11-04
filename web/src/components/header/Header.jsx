import React, { useState, useEffect } from "react";
import { Link, useParams, useLocation, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faBars, faTimes } from "@fortawesome/free-solid-svg-icons";
import Button from "../button/Button";
import styles from "./Header.module.scss";
import Logo from "../../assets/img/Logo.png";

const Header = () => {
    const { t, i18n } = useTranslation();
    const { lang } = useParams();
    const location = useLocation();
    const navigate = useNavigate();
    const currentLang = lang || i18n.language || 'en';
    const [isMenuOpen, setIsMenuOpen] = useState(false);
    const [scrollProgress, setScrollProgress] = useState(0);

    const toggleMenu = () => {
        setIsMenuOpen(!isMenuOpen);
    };

    const closeMenu = () => {
        setIsMenuOpen(false);
    };

    // Check if we're on the home page
    const isHomePage = location.pathname === `/${currentLang}` || location.pathname === `/${currentLang}/`;

    // Handle navigation to sections
    const handleSectionClick = (e, sectionId) => {
        e.preventDefault();
        closeMenu();

        if (isHomePage) {
            // Smooth scroll on home page
            const element = document.getElementById(sectionId);
            if (element) {
                element.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        } else {
            // Navigate to home page with hash
            navigate(`/${currentLang}#${sectionId}`);
        }
    };

    // Handle logo click
    const handleLogoClick = (e) => {
        if (isHomePage) {
            e.preventDefault();
            // Smooth scroll to top if already on home page
            window.scrollTo({ top: 0, behavior: 'smooth' });
            // Remove hash from URL
            if (window.location.hash) {
                navigate(`/${currentLang}`, { replace: true });
            }
        }
        // Otherwise, let the Link navigate normally to home page
    };

    useEffect(() => {
        const handleScroll = () => {
            // Versuche verschiedene Scroll-Container
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;
            const scrollHeight = Math.max(
                document.body.scrollHeight,
                document.documentElement.scrollHeight,
                document.body.offsetHeight,
                document.documentElement.offsetHeight,
                document.body.clientHeight,
                document.documentElement.clientHeight
            );
            const clientHeight = window.innerHeight || document.documentElement.clientHeight || document.body.clientHeight;
            
            // Berechne den Scroll-Progress (0 bis 1)
            const scrollableHeight = scrollHeight - clientHeight;
            const progress = scrollableHeight > 0 ? Math.min(scrollTop / scrollableHeight, 1) : 0;
            
            setScrollProgress(progress);
        };

        // Event Listener auf window und document hinzufügen
        window.addEventListener('scroll', handleScroll, { passive: true });
        document.addEventListener('scroll', handleScroll, { passive: true });
        
        // Initial berechnen
        handleScroll();

        // Cleanup
        return () => {
            window.removeEventListener('scroll', handleScroll);
            document.removeEventListener('scroll', handleScroll);
        };
    }, []);

    return (
        <div className={styles.Header}>
            <div 
                className={styles.Header__Scroll}
                style={{ transform: `scaleX(${scrollProgress})` }}
            ></div>
            <Link className={styles.HeaderLeftLink} to={`/${currentLang}`} onClick={handleLogoClick}>
                <img src={Logo} alt="WebLabs" />
                <span>{t('header.logo')}</span>
            </Link>

            {/* Desktop Navigation */}
            <nav className={styles.HeaderNav}>
                <a href={`#services`} onClick={(e) => handleSectionClick(e, 'services')}>{t('header.nav.services')}</a>
                <a href={`#process`} onClick={(e) => handleSectionClick(e, 'process')}>{t('header.nav.process')}</a>
                {/* <a href={`#techStack`} onClick={(e) => handleSectionClick(e, 'techStack')}>{t('header.nav.techStack')}</a> */}
                <a href={`#pricing`} onClick={(e) => handleSectionClick(e, 'pricing')}>{t('header.nav.pricing')}</a>
                <a href={`#contact`} onClick={(e) => handleSectionClick(e, 'contact')}>{t('header.nav.contact')}</a>
            </nav>

            {/* Desktop CTA Button */}
            <div className={styles.HeaderRight}>
                <Link to={`/${currentLang}/quote`}>
                    <Button variant="secondary" label={t('header.cta')} />
                </Link>
            </div>

            {/* Mobile Burger Button */}
            <button 
                className={styles.HeaderBurger}
                onClick={toggleMenu}
                aria-label="Toggle menu"
            >
                <FontAwesomeIcon icon={isMenuOpen ? faTimes : faBars} />
            </button>

            {/* Mobile Menu Overlay */}
            <div className={`${styles.HeaderMobileMenu} ${isMenuOpen ? styles.HeaderMobileMenuOpen : ''}`}>
                <nav className={styles.HeaderMobileNav}>
                    <a href={`#services`} onClick={(e) => handleSectionClick(e, 'services')}>{t('header.nav.services')}</a>
                    <a href={`#process`} onClick={(e) => handleSectionClick(e, 'process')}>{t('header.nav.process')}</a>
                    {/* <a href={`#techStack`} onClick={(e) => handleSectionClick(e, 'techStack')}>{t('header.nav.techStack')}</a> */}
                    <a href={`#pricing`} onClick={(e) => handleSectionClick(e, 'pricing')}>{t('header.nav.pricing')}</a>
                    <a href={`#contact`} onClick={(e) => handleSectionClick(e, 'contact')}>{t('header.nav.contact')}</a>
                    <div className={styles.HeaderMobileCTA}>
                        <Link to={`/${currentLang}/quote`} onClick={closeMenu}>
                            <Button variant="primary" label={t('header.cta')} />
                        </Link>
                    </div>
                </nav>
            </div>
        </div>
    );
};

export default Header;