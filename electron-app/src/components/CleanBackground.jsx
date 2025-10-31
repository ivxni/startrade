import React from 'react';
import styles from './CleanBackground.module.scss';

/**
 * Clean Background Component
 * Dark gradient background with subtle dot pattern
 */
const CleanBackground = () => {
  return (
    <div className={styles.CleanBackground}>
      <div className={styles.CleanBackground__dots}></div>
    </div>
  );
};

export default CleanBackground;

