const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const isDev = require('electron-is-dev');
const { spawn } = require('child_process');

let mainWindow;
let botProcess = null;
let botLogs = [];

function createWindow() {
  // Determine icon path based on platform
  let iconPath;
  if (process.platform === 'win32') {
    iconPath = path.join(__dirname, 'icon.ico'); // Windows uses .ico
  } else if (process.platform === 'darwin') {
    iconPath = path.join(__dirname, 'icon.icns'); // macOS uses .icns
  } else {
    iconPath = path.join(__dirname, 'icon.png'); // Linux uses .png
  }

  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1200,
    minHeight: 700,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
    frame: false, // Remove default frame (header with File, Edit, etc.)
    backgroundColor: '#000000',
    icon: iconPath,
    titleBarStyle: 'hidden',
    transparent: false,
  });

  mainWindow.loadURL(
    isDev
      ? 'http://localhost:3000'
      : `file://${path.join(__dirname, '../build/index.html')}`
  );

  // Open DevTools in development
  if (isDev) {
    // mainWindow.webContents.openDevTools(); // Disabled for clean UI
  }
  
  // Remove menu bar completely
  mainWindow.setMenuBarVisibility(false);

  // Window events
  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

// IPC Handlers for window controls
ipcMain.on('window-minimize', () => {
  if (mainWindow) mainWindow.minimize();
});

ipcMain.on('window-maximize', () => {
  if (mainWindow) {
    if (mainWindow.isMaximized()) {
      mainWindow.unmaximize();
    } else {
      mainWindow.maximize();
    }
  }
});

ipcMain.on('window-close', () => {
  if (mainWindow) mainWindow.close();
});

ipcMain.handle('window-is-maximized', () => {
  return mainWindow ? mainWindow.isMaximized() : false;
});

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  // Stop bot process when app closes
  if (botProcess) {
    console.log('[ELECTRON] Stopping bot process...');
    botProcess.kill();
    botProcess = null;
  }
  
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

// ====================================================================
// PYTHON BOT INTEGRATION
// ====================================================================

/**
 * Start the Python trading bot
 */
ipcMain.handle('bot-start', async (event, config) => {
  try {
    console.log('[ELECTRON] Starting bot with config:', config);
    
    // Stop existing bot if running
    if (botProcess) {
      console.log('[ELECTRON] Stopping existing bot...');
      botProcess.kill();
      botProcess = null;
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    // Clear previous logs
    botLogs = [];
    
    // Determine bot executable path
    const fs = require('fs');
    let botExecutable, args, pythonBotPath;
    
    if (isDev) {
      // DEVELOPMENT MODE: Use Python interpreter
      pythonBotPath = path.join(__dirname, '../python-bot');
      const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
      const botScript = path.join(pythonBotPath, 'bot_main.py');
      
      console.log('[ELECTRON] DEV MODE - Python path:', pythonPath);
      console.log('[ELECTRON] DEV MODE - Bot script:', botScript);
      
      // Check if Python venv exists
      if (!fs.existsSync(pythonPath)) {
        throw new Error('Python virtual environment not found! Run setup first.');
      }
      
      botExecutable = pythonPath;
      args = [
        botScript,
        '--symbols', config.symbols.join(','),
        '--account', config.mt5Account,
        '--password', config.mt5Password,
        '--server', config.mt5Server,
        '--max-risk', config.maxRisk?.toString() || '0.75',
        '--max-daily-loss', config.maxDailyLoss?.toString() || '8.0',
        '--max-positions', config.maxPositions?.toString() || '5',
        '--min-confidence', config.minConfidence?.toString() || '55.0'
      ];
    } else {
      // PRODUCTION MODE: Use compiled .exe (no Python needed!)
      pythonBotPath = path.join(process.resourcesPath, 'python-bot');
      botExecutable = path.join(pythonBotPath, 'dist', 'StarTradeBot.exe');
      
      console.log('[ELECTRON] PRODUCTION MODE - Bot executable:', botExecutable);
      
      // Check if bot executable exists
      if (!fs.existsSync(botExecutable)) {
        throw new Error('StarTradeBot.exe not found! Please rebuild the app.');
      }
      
      // Arguments for standalone .exe
      args = [
        '--symbols', config.symbols.join(','),
        '--account', config.mt5Account,
        '--password', config.mt5Password,
        '--server', config.mt5Server,
        '--max-risk', config.maxRisk?.toString() || '0.75',
        '--max-daily-loss', config.maxDailyLoss?.toString() || '8.0',
        '--max-positions', config.maxPositions?.toString() || '5',
        '--min-confidence', config.minConfidence?.toString() || '55.0'
      ];
    }
    
    console.log('[ELECTRON] Starting bot process...');
    
    // Spawn bot process
    botProcess = spawn(botExecutable, args, {
      cwd: pythonBotPath,
      env: { ...process.env }
    });
    
    // Handle bot stdout (JSON logs)
    botProcess.stdout.on('data', (data) => {
      const output = data.toString();
      console.log('[BOT OUTPUT]', output);
      
      // Parse JSON logs
      try {
        const lines = output.split('\n').filter(line => line.trim());
        for (const line of lines) {
          try {
            const logEntry = JSON.parse(line);
            botLogs.push(logEntry);
            
            // Keep only last 1000 logs
            if (botLogs.length > 1000) {
              botLogs.shift();
            }
            
            // Send log to frontend in real-time
            if (mainWindow) {
              mainWindow.webContents.send('bot-log', logEntry);
            }
          } catch (parseError) {
            // Not JSON, treat as plain text
            const plainLog = {
              timestamp: new Date().toISOString(),
              level: 'info',
              message: line.trim()
            };
            botLogs.push(plainLog);
            if (mainWindow) {
              mainWindow.webContents.send('bot-log', plainLog);
            }
          }
        }
      } catch (error) {
        console.error('[ELECTRON] Error parsing bot output:', error);
      }
    });
    
    // Handle bot stderr
    botProcess.stderr.on('data', (data) => {
      const errorOutput = data.toString();
      console.error('[BOT ERROR]', errorOutput);
      
      const errorLog = {
        timestamp: new Date().toISOString(),
        level: 'error',
        message: errorOutput.trim()
      };
      botLogs.push(errorLog);
      
      if (mainWindow) {
        mainWindow.webContents.send('bot-log', errorLog);
      }
    });
    
    // Handle bot exit
    botProcess.on('exit', (code, signal) => {
      console.log(`[ELECTRON] Bot process exited with code ${code}, signal ${signal}`);
      
      // Determine exit message based on code
      let message;
      let level;
      
      if (code === null || code === 0) {
        // Normal exit (user stopped or clean shutdown)
        message = 'Bot stopped successfully';
        level = 'success';
      } else {
        // Error exit
        message = `Bot stopped with error (code: ${code})`;
        level = 'error';
      }
      
      const exitLog = {
        timestamp: new Date().toISOString(),
        level: level,
        message: message
      };
      botLogs.push(exitLog);
      
      if (mainWindow) {
        mainWindow.webContents.send('bot-stopped', { code: code || 0, signal });
        mainWindow.webContents.send('bot-log', exitLog);
      }
      
      botProcess = null;
    });
    
    // Handle bot errors
    botProcess.on('error', (error) => {
      console.error('[ELECTRON] Bot process error:', error);
      
      const errorLog = {
        timestamp: new Date().toISOString(),
        level: 'error',
        message: `Failed to start bot: ${error.message}`
      };
      botLogs.push(errorLog);
      
      if (mainWindow) {
        mainWindow.webContents.send('bot-log', errorLog);
      }
      
      throw error;
    });
    
    return { success: true, message: 'Bot started successfully' };
    
  } catch (error) {
    console.error('[ELECTRON] Error starting bot:', error);
    return { success: false, error: error.message };
  }
});

/**
 * Stop the Python trading bot
 */
ipcMain.handle('bot-stop', async () => {
  try {
    console.log('[ELECTRON] Stopping bot...');
    
    if (!botProcess) {
      return { success: false, error: 'Bot is not running' };
    }
    
    // Kill bot process
    botProcess.kill('SIGTERM');
    
    // Wait for process to exit
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // Force kill if still running
    if (botProcess && !botProcess.killed) {
      console.log('[ELECTRON] Force killing bot...');
      botProcess.kill('SIGKILL');
    }
    
    botProcess = null;
    
    const stopLog = {
      timestamp: new Date().toISOString(),
      level: 'info',
      message: '🛑 Bot stopped by user'
    };
    botLogs.push(stopLog);
    
    return { success: true, message: 'Bot stopped successfully' };
    
  } catch (error) {
    console.error('[ELECTRON] Error stopping bot:', error);
    return { success: false, error: error.message };
  }
});

/**
 * Get bot status
 */
ipcMain.handle('bot-status', async () => {
  return {
    running: botProcess !== null,
    pid: botProcess?.pid || null
  };
});

/**
 * Get bot logs
 */
ipcMain.handle('bot-logs', async (event, limit = 1000) => {
  const logs = botLogs.slice(-limit);
  return logs;
});

// ====================================================================
// MT5 DATA FETCHING (without bot)
// ====================================================================

/**
 * Get MT5 account info
 */
ipcMain.handle('mt5-get-account-info', async (event, credentials) => {
  try {
    const pythonBotPath = isDev
      ? path.join(__dirname, '../python-bot')
      : path.join(process.resourcesPath, 'python-bot');
    
    const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
    const fetchScript = path.join(pythonBotPath, 'fetch_account_info.py');
    
    // Check if Python venv exists
    const fs = require('fs');
    if (!fs.existsSync(pythonPath)) {
      throw new Error('Python virtual environment not found! Run setup first.');
    }
    
    // Run Python script to fetch account info
    const args = [
      fetchScript,
      '--account', credentials.account,
      '--password', credentials.password,
      '--server', credentials.server
    ];
    
    return new Promise((resolve, reject) => {
      const { execFile } = require('child_process');
      execFile(pythonPath, args, { cwd: pythonBotPath }, (error, stdout, stderr) => {
        if (error) {
          console.error('[MT5 DATA] Error:', stderr);
          reject(new Error(`Failed to fetch account info: ${stderr || error.message}`));
          return;
        }
        
        try {
          const data = JSON.parse(stdout);
          resolve(data);
        } catch (parseError) {
          console.error('[MT5 DATA] Parse error:', stdout);
          reject(new Error('Failed to parse account info'));
        }
      });
    });
    
  } catch (error) {
    console.error('[ELECTRON] Error fetching MT5 account info:', error);
    throw error;
  }
});

/**
 * Get MT5 trade history
 */
ipcMain.handle('mt5-get-trades', async (event, credentials, days = 30) => {
  try {
    const pythonBotPath = isDev
      ? path.join(__dirname, '../python-bot')
      : path.join(process.resourcesPath, 'python-bot');
    
    const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
    const fetchScript = path.join(pythonBotPath, 'fetch_trades.py');
    
    // Check if Python venv exists
    const fs = require('fs');
    if (!fs.existsSync(pythonPath)) {
      throw new Error('Python virtual environment not found! Run setup first.');
    }
    
    // Run Python script to fetch trades
    const args = [
      fetchScript,
      '--account', credentials.account,
      '--password', credentials.password,
      '--server', credentials.server,
      '--days', days.toString()
    ];
    
    return new Promise((resolve, reject) => {
      const { execFile } = require('child_process');
      execFile(pythonPath, args, { cwd: pythonBotPath }, (error, stdout, stderr) => {
        if (error) {
          console.error('[MT5 DATA] Error:', stderr);
          reject(new Error(`Failed to fetch trades: ${stderr || error.message}`));
          return;
        }
        
        try {
          const data = JSON.parse(stdout);
          resolve(data);
        } catch (parseError) {
          console.error('[MT5 DATA] Parse error:', stdout);
          reject(new Error('Failed to parse trades'));
        }
      });
    });
    
  } catch (error) {
    console.error('[ELECTRON] Error fetching MT5 trades:', error);
    throw error;
  }
});

