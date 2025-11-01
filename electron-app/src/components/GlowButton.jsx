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
 */
const GlowButton = ({ label, onClick, disabled }) => {
  return (
    <div className={styles.wrapper}>
      <div className={styles.gradient}></div>
      <div className={styles.gradientBlur}></div>
      <div className={styles.content}>
        <button 
          className={styles.GlowButton} 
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

