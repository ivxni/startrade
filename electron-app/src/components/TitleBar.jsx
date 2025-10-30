import React from 'react';
import styles from './TitleBar.module.scss';

/**
 * Custom Title Bar Component
 * Replaces default Electron window header
 */
const TitleBar = () => {
  const handleMinimize = () => {
    if (window.require) {
      const { remote } = window.require('electron');
      remote.getCurrentWindow().minimize();
    }
  };

  const handleMaximize = () => {
    if (window.require) {
      const { remote } = window.require('electron');
      const win = remote.getCurrentWindow();
      if (win.isMaximized()) {
        win.unmaximize();
      } else {
        win.maximize();
      }
    }
  };

  const handleClose = () => {
    if (window.require) {
      const { remote } = window.require('electron');
      remote.getCurrentWindow().close();
    }
  };

  return (
    <div className={styles.titleBar}>
      <div className={styles.titleBarDrag}>
        <span className={styles.titleBarTitle}>StarTrade</span>
      </div>
      <div className={styles.titleBarControls}>
        <button className={styles.titleBarButton} onClick={handleMinimize}>
          <svg width="12" height="12" viewBox="0 0 12 12">
            <rect x="0" y="5" width="12" height="2" fill="currentColor" />
          </svg>
        </button>
        <button className={styles.titleBarButton} onClick={handleMaximize}>
          <svg width="12" height="12" viewBox="0 0 12 12">
            <rect x="0" y="0" width="12" height="12" fill="none" stroke="currentColor" strokeWidth="2" />
          </svg>
        </button>
        <button className={`${styles.titleBarButton} ${styles.closeButton}`} onClick={handleClose}>
          <svg width="12" height="12" viewBox="0 0 12 12">
            <path d="M0,0 L12,12 M12,0 L0,12" stroke="currentColor" strokeWidth="2" />
          </svg>
        </button>
      </div>
    </div>
  );
};

export default TitleBar;

