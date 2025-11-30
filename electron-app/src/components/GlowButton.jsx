import React from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import { faChevronRight } from '@fortawesome/free-solid-svg-icons';
import styles from './GlowButton.module.scss';

/**
 * GlowButton Component
 * Button with animated gradient glow effect (Homepage style)
 * 
 * @param {string} label - Button text
 * @param {function} onClick - Click handler
 * @param {boolean} disabled - Disabled state
 * @param {string} variant - Color variant: 'primary' (default) or 'success' (green)
 */
const GlowButton = ({ label, onClick, disabled, variant = 'primary' }) => {
  return (
    <div className={`${styles.wrapper} ${variant === 'success' ? styles.wrapperSuccess : ''}`}>
      <div className={styles.gradient}></div>
      <div className={`${styles.gradientBlur} ${variant === 'success' ? styles.gradientBlurSuccess : ''}`}></div>
      <div className={styles.content}>
        <button 
          className={`${styles.GlowButton} ${variant === 'success' ? styles.GlowButtonSuccess : ''}`}
          onClick={onClick} 
          disabled={disabled}
        >
          {label}
          <FontAwesomeIcon className={styles.GlowButton__icon} icon={faChevronRight} />
        </button>
      </div>
    </div>
  );
};

export default GlowButton;

