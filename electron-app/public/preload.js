/**
 * Preload Script for Electron
 * Exposes safe IPC methods to renderer process
 */

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
  // Window controls
  minimizeWindow: () => ipcRenderer.send('window-minimize'),
  maximizeWindow: () => ipcRenderer.send('window-maximize'),
  closeWindow: () => ipcRenderer.send('window-close'),
  
  // Check if maximized
  isMaximized: () => ipcRenderer.invoke('window-is-maximized'),
  
  // ====================================================================
  // TRADING BOT API
  // ====================================================================
  
  // Start the Python trading bot
  botStart: (config) => ipcRenderer.invoke('bot-start', config),
  
  // Stop the Python trading bot
  botStop: () => ipcRenderer.invoke('bot-stop'),
  
  // Get bot status
  botStatus: () => ipcRenderer.invoke('bot-status'),
  
  // Get bot logs
  botLogs: (limit) => ipcRenderer.invoke('bot-logs', limit),
  
  // Clear bot logs
  botLogsClear: () => ipcRenderer.invoke('bot-logs-clear'),
  
  // Listen for bot logs (real-time)
  onBotLog: (callback) => {
    const subscription = (event, log) => callback(log);
    ipcRenderer.on('bot-log', subscription);
    
    // Return unsubscribe function
    return () => {
      ipcRenderer.removeListener('bot-log', subscription);
    };
  },
  
  // Listen for bot stopped event
  onBotStopped: (callback) => {
    const subscription = (event, data) => callback(data);
    ipcRenderer.on('bot-stopped', subscription);
    
    // Return unsubscribe function
    return () => {
      ipcRenderer.removeListener('bot-stopped', subscription);
    };
  },
  
  // ====================================================================
  // MT5 DATA FETCHING (without bot)
  // ====================================================================
  
  // Get MT5 account info (balance, equity, etc.)
  mt5GetAccountInfo: (credentials) => ipcRenderer.invoke('mt5-get-account-info', credentials),
  
  // Get MT5 trade history
  mt5GetTrades: (credentials, days) => ipcRenderer.invoke('mt5-get-trades', credentials, days)
});

