import React from 'react';
import { FontAwesomeIcon } from '@fortawesome/react-fontawesome';
import styles from './GlowButton.module.scss';

const GlowButton = ({ label, icon, onClick, fullWidth = false, disabled = false, size = 'medium' }) => {
    return (
        <button 
            className={`${styles.glowButton} ${styles[size]} ${fullWidth ? styles.fullWidth : ''} ${disabled ? styles.disabled : ''}`}
            onClick={onClick}
            disabled={disabled}
        >
            <span className={styles.content}>
                {label}
                {icon && <FontAwesomeIcon icon={icon} className={styles.icon} />}
            </span>
        </button>
    );
};

export default GlowButton;