import React from "react";
import { Link, useParams, useNavigate, useLocation } from "react-router-dom";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { 
  faTwitter, 
  faLinkedin, 
  faYoutube, 
  faTelegram 
} from "@fortawesome/free-brands-svg-icons";
import { 
  faEnvelope, 
  faPhone,
  faLocationDot,
  faChevronRight
} from "@fortawesome/free-solid-svg-icons";
import styles from "./FooterNew.module.scss";
import logoText from "../../assets/img/logotext.png";

const FooterNew = () => {
  const { lang } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const currentLang = lang || 'en';

  // Check if we're on the home page
  const isHomePage = location.pathname === `/${currentLang}` || location.pathname === `/${currentLang}/`;

  // Handle navigation to sections
  const handleSectionClick = (e, sectionId) => {
    e.preventDefault();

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

  const footerLinks = {
    product: [
      { label: "Features", href: "#features", isSection: true },
      { label: "How It Works", href: "#process", isSection: true },
      { label: "Pricing", href: "/pricing" },
      { label: "Dashboard", href: "/dashboard" },
    ],
    resources: [
      { label: "Documentation", href: "#" },
      { label: "API Reference", href: "#" },
      { label: "Trading Guide", href: "#" },
      { label: "FAQ", href: "#faq", isSection: true },
    ],
    company: [
      { label: "About Us", href: "#" },
      { label: "Contact", href: "#contact", isSection: true },
      { label: "Partners", href: "#" },
      { label: "Careers", href: "#" },
    ],
    legal: [
      { label: "Terms of Service", href: "/terms-of-service" },
      { label: "Privacy Policy", href: "/privacy-policy" },
      { label: "Refund Policy", href: "/refund-policy" },
      { label: "Imprint", href: "/imprint" },
    ],
  };

  const socialLinks = [
    { icon: faTwitter, href: "#", label: "Twitter" },
    { icon: faLinkedin, href: "#", label: "LinkedIn" },
    { icon: faYoutube, href: "#", label: "YouTube" },
    { icon: faTelegram, href: "#", label: "Telegram" },
  ];

  return (
    <footer className={styles.footer}>
      <div className={styles.container}>
        {/* Main Footer Content */}
        <div className={styles.footerContent}>
          {/* Brand Section */}
          <div className={styles.brandSection}>
            <img src={logoText} alt="StarTrade" className={styles.logo} />
            <p className={styles.tagline}>
              AI-powered trading bot for MetaTrader 5. Trade smarter with machine learning algorithms.
            </p>
            <div className={styles.social}>
              {socialLinks.map((link, index) => (
                <a 
                  key={index} 
                  href={link.href} 
                  aria-label={link.label}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  <FontAwesomeIcon icon={link.icon} />
                </a>
              ))}
            </div>
          </div>

          {/* Links Sections */}
          <div className={styles.linksGrid}>
            {Object.entries(footerLinks).map(([category, links]) => (
              <div key={category} className={styles.linkSection}>
                <h3>{category.charAt(0).toUpperCase() + category.slice(1)}</h3>
                <ul>
                  {links.map((link, index) => (
                    <li key={index}>
                      {link.isSection ? (
                        <a 
                          href={link.href} 
                          onClick={(e) => handleSectionClick(e, link.href.substring(1))}
                        >
                          <FontAwesomeIcon icon={faChevronRight} />
                          {link.label}
                        </a>
                      ) : (
                        <Link to={`/${currentLang}${link.href}`}>
                          <FontAwesomeIcon icon={faChevronRight} />
                          {link.label}
                        </Link>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        {/* Newsletter Section */}
        <div className={styles.newsletter}>
          <div className={styles.newsletterContent}>
            <div>
              <h3>Stay Updated</h3>
              <p>Get the latest updates on AI trading and market insights</p>
            </div>
            <form className={styles.newsletterForm}>
              <input 
                type="email" 
                placeholder="Enter your email" 
                required 
              />
              <button type="submit">Subscribe</button>
            </form>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className={styles.bottomBar}>
          <div className={styles.bottomContent}>
            <div className={styles.copyright}>
              <p>&copy; 2024 StarTrade. All rights reserved.</p>
              <p className={styles.disclaimer}>
                Trading involves risk. Past performance is not indicative of future results.
              </p>
            </div>
            <div className={styles.contact}>
              <a href="mailto:support@startrade.ai">
                <FontAwesomeIcon icon={faEnvelope} />
                support@startrade.ai
              </a>
              <span className={styles.divider}>|</span>
              <a href="tel:+4912345678">
                <FontAwesomeIcon icon={faPhone} />
                +49 123 456 78
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Background decoration */}
      <div className={styles.footerBg}>
        <div className={styles.gradientOrb} />
      </div>
    </footer>
  );
};

export default FooterNew;
