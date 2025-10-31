import React from 'react';
import styles from './GlowButton.module.scss';

/**
 * GlowButton Component
 * Button with animated gradient glow effect (Homepage style)
 * 
 * @param {string} label - Button text
 * @param {function} onClick - Click handler
 * @param {boolean} disabled - Disabled state
 * @param {string} icon - Optional icon (emoji or text)
 */
const GlowButton = ({ label, onClick, disabled, icon }) => {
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
          {icon && <span className={styles.GlowButton__icon}>{icon}</span>}
        </button>
      </div>
    </div>
  );
};

export default GlowButton;

