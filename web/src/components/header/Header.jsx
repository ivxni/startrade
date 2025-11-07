import React, { useState, useEffect } from "react";
import { Link, useParams, useLocation, useNavigate } from "react-router-dom";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faBars, faTimes, faUser } from "@fortawesome/free-solid-svg-icons";
import Button from "../button/Button";
import styles from "./Header.module.scss";
import logoText from "../../assets/img/logotext.png";

const Header = () => {
    const { lang } = useParams();
    const location = useLocation();
    const navigate = useNavigate();
    const currentLang = lang || 'en';
    const [isMenuOpen, setIsMenuOpen] = useState(false);
    const [scrollProgress, setScrollProgress] = useState(0);
    const [isLoggedIn, setIsLoggedIn] = useState(false);

    const toggleMenu = () => {
        setIsMenuOpen(!isMenuOpen);
    };

    const closeMenu = () => {
        setIsMenuOpen(false);
    };

    // Check if user is logged in
    useEffect(() => {
        const token = localStorage.getItem('auth_token');
        setIsLoggedIn(!!token);
    }, [location]);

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
            
            const scrollableHeight = scrollHeight - clientHeight;
            const progress = scrollableHeight > 0 ? Math.min(scrollTop / scrollableHeight, 1) : 0;
            
            setScrollProgress(progress);
        };

        window.addEventListener('scroll', handleScroll, { passive: true });
        document.addEventListener('scroll', handleScroll, { passive: true });
        
        handleScroll();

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
                <img src={logoText} alt="StarTrade" className={styles.logo} />
            </Link>

            {/* Desktop Navigation */}
            <nav className={styles.HeaderNav}>
                <a href={`#features`} onClick={(e) => handleSectionClick(e, 'features')}>Features</a>
                <a href={`#process`} onClick={(e) => handleSectionClick(e, 'process')}>How It Works</a>
                <a href={`#demo`} onClick={(e) => handleSectionClick(e, 'demo')} className={styles.liveDemoLink}>
                    <span className={styles.liveIndicator}></span>
                    Live Demo
                </a>
                <a href={`#pricing`} onClick={(e) => handleSectionClick(e, 'pricing')}>Pricing</a>
                <a href={`#faq`} onClick={(e) => handleSectionClick(e, 'faq')}>FAQ</a>
                <a href={`#contact`} onClick={(e) => handleSectionClick(e, 'contact')}>Contact</a>
            </nav>

            {/* Desktop CTA Buttons */}
            <div className={styles.HeaderRight}>
                {isLoggedIn ? (
                    <Link to={`/${currentLang}/dashboard`}>
                        <Button variant="secondary" label="Dashboard" icon={faUser} />
                    </Link>
                ) : (
                    <>
                        <Link to={`/${currentLang}/login`} className={styles.loginLink}>
                            Login
                        </Link>
                        <Link to={`/${currentLang}/register`}>
                            <Button variant="primary" label="Get Started" />
                        </Link>
                    </>
                )}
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
                    <a href={`#features`} onClick={(e) => handleSectionClick(e, 'features')}>Features</a>
                    <a href={`#process`} onClick={(e) => handleSectionClick(e, 'process')}>How It Works</a>
                    <a href={`#demo`} onClick={(e) => handleSectionClick(e, 'demo')}>
                        <span className={styles.liveIndicator}></span>
                        Live Demo
                    </a>
                    <a href={`#pricing`} onClick={(e) => handleSectionClick(e, 'pricing')}>Pricing</a>
                    <a href={`#faq`} onClick={(e) => handleSectionClick(e, 'faq')}>FAQ</a>
                    <a href={`#contact`} onClick={(e) => handleSectionClick(e, 'contact')}>Contact</a>
                    <div className={styles.HeaderMobileCTA}>
                        {isLoggedIn ? (
                            <Link to={`/${currentLang}/dashboard`} onClick={closeMenu}>
                                <Button variant="primary" label="Dashboard" />
                            </Link>
                        ) : (
                            <>
                                <Link to={`/${currentLang}/login`} onClick={closeMenu}>
                                    <Button variant="secondary" label="Login" />
                                </Link>
                                <Link to={`/${currentLang}/register`} onClick={closeMenu}>
                                    <Button variant="primary" label="Get Started" />
                                </Link>
                            </>
                        )}
                    </div>
                </nav>
            </div>
        </div>
    );
};

export default Header;
