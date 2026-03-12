import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faChartLine,
  faGear,
  faLifeRing,
  faRightFromBracket,
  faDollar,
  faHome,
  faBook,
  faBars,
  faTimes
} from "@fortawesome/free-solid-svg-icons";
import styles from "./DashboardSidebar.module.scss";

const DashboardSidebar = ({ user }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user');
    navigate('/login');
  };

  const getInitials = (name) => {
    if (!name) return 'U';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
  };

  // Get tier badge text
  const getTierBadge = () => {
    // Don't show anything if license_tier is not loaded yet
    if (!user || user.license_tier === undefined) {
      return '...'; // Loading state
    }
    
    const tier = user.license_tier || 'none';
    const tierMap = {
      'starter': 'Starter',
      'monthly': 'Pro',
      'yearly': 'Enterprise',
      'none': 'Free'
    };
    return tierMap[tier] || 'Free';
  };

  const isActive = (path) => location.pathname === path;

  const closeMobileMenu = () => {
    setIsMobileMenuOpen(false);
  };

  const handleNavigation = (path) => {
    navigate(path);
    closeMobileMenu();
  };

  return (
    <>
      {/* Mobile Menu Toggle */}
      <button 
        className={styles.mobileMenuToggle}
        onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
        aria-label="Toggle menu"
      >
        <FontAwesomeIcon icon={isMobileMenuOpen ? faTimes : faBars} />
      </button>

      {/* Mobile Overlay */}
      {isMobileMenuOpen && (
        <div 
          className={styles.mobileOverlay}
          onClick={closeMobileMenu}
        />
      )}

      <aside className={`${styles.sidebar} ${isMobileMenuOpen ? styles.mobileOpen : ''}`}>
        <div className={styles.sidebarUser}>
        <div className={styles.userAvatar}>
          {getInitials(user?.name || user?.username)}
        </div>
        <div className={styles.userInfo}>
          <h3>{user?.name || user?.username || 'User'}</h3>
          <span className={styles.userBadge}>{getTierBadge()}</span>
        </div>
      </div>

      <nav className={styles.sidebarNav}>
        <h4>Main Menu</h4>
        <button 
          onClick={() => handleNavigation('/dashboard')}
          className={`${styles.navItem} ${isActive('/dashboard') ? styles.active : ''}`}
        >
          <FontAwesomeIcon icon={faChartLine} />
          <span>Dashboard</span>
        </button>
        <button 
          onClick={() => handleNavigation('/dashboard/pricing')}
          className={`${styles.navItem} ${isActive('/dashboard/pricing') ? styles.active : ''}`}
        >
          <FontAwesomeIcon icon={faDollar} />
          <span>Pricing</span>
        </button>
        <button 
          onClick={() => handleNavigation('/docs')}
          className={`${styles.navItem} ${isActive('/docs') ? styles.active : ''}`}
        >
          <FontAwesomeIcon icon={faBook} />
          <span>Docs</span>
        </button>
        <button 
          onClick={() => handleNavigation('/')}
          className={styles.navItem}
        >
          <FontAwesomeIcon icon={faHome} />
          <span>Homepage</span>
        </button>
      </nav>

      <div className={styles.sidebarFooter}>
        <h4>Settings & Help</h4>
        <button 
          onClick={() => handleNavigation('/dashboard/settings')}
          className={`${styles.navItem} ${isActive('/dashboard/settings') ? styles.active : ''}`}
        >
          <FontAwesomeIcon icon={faGear} />
          <span>Settings</span>
        </button>
        <a 
          href="mailto:support@startrade.app"
          className={styles.navItem}
          onClick={closeMobileMenu}
        >
          <FontAwesomeIcon icon={faLifeRing} />
          <span>Support</span>
        </a>
        <button 
          className={styles.navItem} 
          onClick={() => {
            handleLogout();
            closeMobileMenu();
          }}
        >
          <FontAwesomeIcon icon={faRightFromBracket} />
          <span>Logout</span>
        </button>
      </div>
    </aside>
    </>
  );
};

export default DashboardSidebar;

