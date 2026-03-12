const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const url = require('url');
const { spawn } = require('child_process');

// Manually check if in dev mode (electron-is-dev sometimes fails in packaged apps)
const isDev = !app.isPackaged;
const fs = require('fs');

let mainWindow;
let botProcess = null;
let botLogs = [];

/**
 * Get the path to bot executables
 * In dev: python-bot/venv/Scripts/python.exe + script
 * In prod: bot/StarTradeBot.exe or bot/MT5Helper.exe (next to resources folder)
 */
function getBotPath(exeName) {
  if (isDev) {
    return null; // Dev mode uses Python scripts
  }
  
  // Production: extraFiles copies to app root (same level as resources)
  const appRoot = path.dirname(process.resourcesPath);
  
  let exePath;
  if (exeName === 'MT5Helper.exe') {
    // MT5Helper is in a subfolder (folder build for DLL compatibility)
    exePath = path.join(appRoot, 'bot', 'MT5Helper', 'MT5Helper.exe');
  } else {
    // StarTradeBot is a single exe
    exePath = path.join(appRoot, 'bot', exeName);
  }
  
  console.log(`[PATH] Looking for ${exeName} at: ${exePath}`);
  
  if (fs.existsSync(exePath)) {
    console.log(`[PATH] ✅ Found: ${exePath}`);
    return exePath;
  }
  
  console.log(`[PATH] ❌ Not found: ${exePath}`);
  return null;
}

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
      webSecurity: false, // Disable for easier debugging
    },
    frame: false, // Remove default frame (header with File, Edit, etc.)
    backgroundColor: '#000000',
    icon: iconPath,
    titleBarStyle: 'hidden',
    transparent: false,
  });

  let startUrl;
  const buildPath = path.join(__dirname, '../build/index.html');
  
  if (isDev) {
    startUrl = 'http://localhost:3000';
  } else {
    // In production without ASAR, build is in resources/app/build/
    startUrl = url.format({
      pathname: buildPath,
      protocol: 'file:',
      slashes: true
    });
  }
  
  console.log('[ELECTRON] isDev:', isDev);
  console.log('[ELECTRON] __dirname:', __dirname);
  console.log('[ELECTRON] Loading URL:', startUrl);
  
  if (!isDev) {
    const fs = require('fs');
    console.log('[ELECTRON] Build path:', buildPath);
    console.log('[ELECTRON] File exists?', fs.existsSync(buildPath));
  }
  
  mainWindow.loadURL(startUrl);
  
  // Log if file doesn't load
  mainWindow.webContents.on('did-fail-load', (event, errorCode, errorDescription) => {
    console.error('[ELECTRON] ❌ Failed to load:', errorCode, errorDescription);
    console.error('[ELECTRON] Attempted URL:', startUrl);
    console.error('[ELECTRON] __dirname:', __dirname);
    console.error('[ELECTRON] Build path:', path.join(__dirname, '../build/index.html'));
  });
  
  // Log successful load
  mainWindow.webContents.on('did-finish-load', () => {
    console.log('[ELECTRON] ✅ Page loaded successfully!');
  });
  
  // Log all console messages from renderer
  mainWindow.webContents.on('console-message', (event, level, message, line, sourceId) => {
    console.log('[RENDERER]', message);
  });
  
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
    let botExecutable, args, cwd;
    
    if (isDev) {
      // DEVELOPMENT MODE: Use Python interpreter
      const pythonBotPath = path.join(__dirname, '../python-bot');
      const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
      const botScript = path.join(pythonBotPath, 'bot_main.py');
      
      console.log('[ELECTRON] DEV MODE - Python path:', pythonPath);
      
      if (!fs.existsSync(pythonPath)) {
        throw new Error('Python virtual environment not found! Run setup first.');
      }
      
      botExecutable = pythonPath;
      cwd = pythonBotPath;
      args = [
        botScript,
        '--mode', config.botMode || 'ai',
        '--symbols', config.symbols.join(','),
        '--account', config.mt5Account,
        '--password', config.mt5Password,
        '--server', config.mt5Server,
        '--max-risk', config.maxRisk?.toString() || '0.75',
        '--max-daily-loss', config.maxDailyLoss?.toString() || '8.0',
        '--max-positions', config.maxPositions?.toString() || '5',
        '--min-confidence', config.minConfidence?.toString() || '55.0',

        // XAU Rapid Scalper params (only used when botMode === 'xau_rapid')
        '--xau-lot', (config.xauLot?.toString() || '0.02'),
        '--xau-burst', (config.xauBurst?.toString() || '5'),
        '--xau-target-usd', (config.xauTargetUsd?.toString() || '5.0'),
        '--xau-max-spread-pips', (config.xauMaxSpreadPips?.toString() || '3.5'),
        '--xau-max-hold-ms', (config.xauMaxHoldMs?.toString() || '30000'),
        '--xau-grace-hold-ms', (config.xauGraceHoldMs?.toString() || '15000'),
        '--xau-max-loss-usd', (config.xauMaxLossUsd?.toString() || '30.0'),
        '--xau-poll-ms', (config.xauPollMs?.toString() || '150'),
        '--xau-cooldown-ms', (config.xauCooldownMs?.toString() || '400')
      ];
    } else {
      // PRODUCTION MODE: Use compiled .exe
      botExecutable = getBotPath('StarTradeBot.exe');
      
      if (!botExecutable) {
        throw new Error('StarTradeBot.exe not found! Please reinstall the app.');
      }
      
      cwd = path.dirname(botExecutable);
      args = [
        '--mode', config.botMode || 'ai',
        '--symbols', config.symbols.join(','),
        '--account', config.mt5Account,
        '--password', config.mt5Password,
        '--server', config.mt5Server,
        '--max-risk', config.maxRisk?.toString() || '0.75',
        '--max-daily-loss', config.maxDailyLoss?.toString() || '8.0',
        '--max-positions', config.maxPositions?.toString() || '5',
        '--min-confidence', config.minConfidence?.toString() || '55.0',

        // XAU Rapid Scalper params (only used when botMode === 'xau_rapid')
        '--xau-lot', (config.xauLot?.toString() || '0.02'),
        '--xau-burst', (config.xauBurst?.toString() || '5'),
        '--xau-target-usd', (config.xauTargetUsd?.toString() || '5.0'),
        '--xau-max-spread-pips', (config.xauMaxSpreadPips?.toString() || '3.5'),
        '--xau-max-hold-ms', (config.xauMaxHoldMs?.toString() || '30000'),
        '--xau-grace-hold-ms', (config.xauGraceHoldMs?.toString() || '15000'),
        '--xau-max-loss-usd', (config.xauMaxLossUsd?.toString() || '30.0'),
        '--xau-poll-ms', (config.xauPollMs?.toString() || '150'),
        '--xau-cooldown-ms', (config.xauCooldownMs?.toString() || '400')
      ];
    }
    
    console.log('[ELECTRON] Starting bot process...');
    console.log('[ELECTRON] Executable:', botExecutable);
    console.log('[ELECTRON] Working dir:', cwd);
    
    // Spawn bot process
    botProcess = spawn(botExecutable, args, {
      cwd: cwd,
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
            // Not JSON, treat as plain text with smart level detection
            const message = line.trim();
            let level = 'info';
            
            // Smart level detection from message content
            if (message.includes('[SIGNAL]') || message.includes('✅')) {
              level = 'signal';
            } else if (message.includes('[TRADE]') || message.includes('Trade placed')) {
              level = 'trade';
            } else if (message.includes('[OK]') || message.includes('[SUCCESS]') || message.includes('successfully')) {
              level = 'success';
            } else if (message.includes('[ERROR]') || message.includes('Error') || message.includes('failed')) {
              level = 'error';
            } else if (message.includes('[WARNING]') || message.includes('Warning')) {
              level = 'warning';
            }
            
            const plainLog = {
              timestamp: new Date().toISOString(),
              level: level,
              message: message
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

/**
 * Clear bot logs
 */
ipcMain.handle('bot-logs-clear', async () => {
  botLogs = [];
  return { success: true };
});

// ====================================================================
// MT5 DATA FETCHING (without bot)
// ====================================================================

/**
 * Get MT5 account info
 */
ipcMain.handle('mt5-get-account-info', async (event, credentials) => {
  try {
    const { execFile } = require('child_process');
    
    let executable, args, cwd;
    
    if (isDev) {
      // DEV MODE: Use Python venv
      const pythonBotPath = path.join(__dirname, '../python-bot');
      const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
      const helperScript = path.join(pythonBotPath, 'mt5_helper.py');
      
      if (!fs.existsSync(pythonPath)) {
        return { success: false, error: 'Python virtual environment not found! Run setup first.' };
      }
      
      executable = pythonPath;
      args = [helperScript, 'account', '--login', credentials.account, '--password', credentials.password, '--server', credentials.server];
      cwd = pythonBotPath;
    } else {
      // PRODUCTION MODE: Use compiled MT5Helper.exe
      executable = getBotPath('MT5Helper.exe');
      
      if (!executable) {
        return { success: false, error: 'MT5Helper.exe not found. Please reinstall the app.' };
      }
      
      args = ['account', '--login', credentials.account, '--password', credentials.password, '--server', credentials.server];
      cwd = path.dirname(executable);
    }
    
    console.log('[MT5] Running:', executable);
    console.log('[MT5] Args:', args.map((a, i) => i === 5 ? '***' : a)); // Hide password
    
    return new Promise((resolve) => {
      execFile(executable, args, { cwd, timeout: 30000, shell: false }, (error, stdout, stderr) => {
        // Always log output for debugging
        if (stdout) console.log('[MT5] stdout:', stdout);
        if (stderr) console.log('[MT5] stderr:', stderr);
        
        if (error) {
          console.error('[MT5] Error:', error.message);
          console.error('[MT5] Exit code:', error.code);
          // Use stderr if available, otherwise try to parse stdout for error
          const errorMsg = stderr || stdout || error.message;
          resolve({ success: false, error: `MT5 connection failed: ${errorMsg}` });
          return;
        }
        
        try {
          const data = JSON.parse(stdout);
          console.log('[MT5] Account info received:', data);
          
          // Check if MT5 helper returned an error
          if (data.error) {
            resolve({ success: false, error: data.error });
            return;
          }
          
          // Return normalized data with success flag
          resolve({
            success: true,
            account_number: data.login,
            balance: data.balance,
            equity: data.equity,
            profit: data.profit,
            margin: data.margin,
            free_margin: data.margin_free,
            margin_level: data.margin_level,
            leverage: data.leverage,
            currency: data.currency,
            server: data.server,
            name: data.name,
            company: data.server
          });
        } catch (parseError) {
          console.error('[MT5] Parse error. Stdout:', stdout);
          resolve({ success: false, error: 'Failed to parse MT5 response' });
        }
      });
    });
    
  } catch (error) {
    console.error('[ELECTRON] MT5 account info error:', error);
    return { success: false, error: error.message };
  }
});

/**
 * Get MT5 trade history
 */
ipcMain.handle('mt5-get-trades', async (event, credentials, days = 30) => {
  try {
    const { execFile } = require('child_process');
    
    let executable, args, cwd;
    
    if (isDev) {
      // DEV MODE: Use Python venv
      const pythonBotPath = path.join(__dirname, '../python-bot');
      const pythonPath = path.join(pythonBotPath, 'venv', 'Scripts', 'python.exe');
      const helperScript = path.join(pythonBotPath, 'mt5_helper.py');
      
      if (!fs.existsSync(pythonPath)) {
        return { success: false, trades: [], open_positions: [], error: 'Python venv not found' };
      }
      
      executable = pythonPath;
      args = [helperScript, 'trades', '--login', credentials.account, '--password', credentials.password, '--server', credentials.server, '--days', days.toString()];
      cwd = pythonBotPath;
    } else {
      // PRODUCTION MODE: Use compiled MT5Helper.exe
      executable = getBotPath('MT5Helper.exe');
      
      if (!executable) {
        return { success: false, trades: [], open_positions: [], error: 'MT5Helper.exe not found' };
      }
      
      args = ['trades', '--login', credentials.account, '--password', credentials.password, '--server', credentials.server, '--days', days.toString()];
      cwd = path.dirname(executable);
    }
    
    console.log('[MT5] Fetching trades...');
    console.log('[MT5] Args:', args.map((a, i) => i === 5 ? '***' : a)); // Hide password
    
    return new Promise((resolve) => {
      execFile(executable, args, { cwd, timeout: 30000, shell: false }, (error, stdout, stderr) => {
        // Always log output for debugging
        if (stdout) console.log('[MT5] stdout:', stdout);
        if (stderr) console.log('[MT5] stderr:', stderr);
        
        if (error) {
          console.error('[MT5] Trades error:', error.message);
          console.error('[MT5] Exit code:', error.code);
          const errorMsg = stderr || stdout || error.message;
          resolve({ success: false, trades: [], open_positions: [], error: errorMsg });
          return;
        }
        
        try {
          const data = JSON.parse(stdout);
          console.log('[MT5] Got', data.total_trades, 'trades');
          
          // Check if MT5 helper returned an error
          if (data.error) {
            resolve({ success: false, trades: [], open_positions: [], error: data.error });
            return;
          }
          
          /**
           * NOTE (IMPORTANT):
           * MT5 returns "deals" which can be multiple rows per position (partial closes, netting, etc.).
           * The MT5 terminal often displays a single aggregated row per closed position.
           * To avoid "missing trades" / "gaps" in the dashboard, we aggregate deals by position_id/order.
           */
          const deals = (data.trades || []).map(trade => ({
            ticket: trade.ticket,
            order: trade.order ?? null,
            position_id: trade.position_id ?? null,
            symbol: trade.symbol,
            type: trade.type,
            volume: trade.volume,
            price: trade.price,
            profit: trade.profit,
            commission: trade.commission,
            swap: trade.swap,
            time: trade.time,
            time_iso_utc: trade.time_iso_utc,
            comment: trade.comment,
            entry: trade.entry || (trade.profit !== 0 ? 'OUT' : 'IN')  // Use real entry if available
          }));

          // Aggregate deals into 1 trade per position (MT5-like rows)
          const aggregateDealsToTrades = (rows) => {
            const byKey = new Map();

            for (const d of rows) {
              const key = d.position_id ?? d.order ?? d.ticket;
              if (key === null || key === undefined) continue;

              if (!byKey.has(key)) {
                byKey.set(key, {
                  ticket: d.ticket,
                  order: d.order,
                  position_id: d.position_id,
                  symbol: d.symbol,
                  // Prefer IN deal type as "position direction" (BUY/SELL)
                  _positionType: d.entry === 'IN' ? d.type : null,
                  type: d.type,
                  entry: 'OUT',
                  volume: 0,
                  price: d.price,
                  profit: 0,
                  commission: 0,
                  swap: 0,
                  time: d.time,
                  time_iso_utc: d.time_iso_utc,
                  comment: d.comment || '',
                  _exitVolPx: 0,        // for weighted avg exit price
                  _exitVolSum: 0,
                  _hasExit: d.entry !== 'IN',
                });
              }

              const agg = byKey.get(key);
              agg.symbol = agg.symbol || d.symbol;
              agg.ticket = agg.ticket || d.ticket;
              agg.order = agg.order || d.order;
              agg.position_id = agg.position_id || d.position_id;

              if (d.entry === 'IN' && !agg._positionType) agg._positionType = d.type;
              if (d.entry !== 'IN') agg._hasExit = true;

              // Sum money values (net P&L will include commission + swap)
              agg.profit += (d.profit || 0);
              agg.commission += (d.commission || 0);
              agg.swap += (d.swap || 0);

              // Track "close time" as max time
              if ((d.time || 0) > (agg.time || 0)) {
                agg.time = d.time;
                agg.time_iso_utc = d.time_iso_utc;
                agg.comment = d.comment || agg.comment;
              }

              // Use exit volume for position volume (matches MT5 closed position size)
              if (d.entry !== 'IN') {
                agg.volume += (d.volume || 0);
                agg._exitVolPx += (d.price || 0) * (d.volume || 0);
                agg._exitVolSum += (d.volume || 0);
              }
            }

            const trades = [];
            for (const agg of byKey.values()) {
              // If we somehow got only IN deals, mark as IN so "Show Entries" can still show them
              agg.entry = agg._hasExit ? 'OUT' : 'IN';

              // Direction: prefer the position direction from entry deal
              agg.type = agg._positionType || agg.type;

              // Weighted avg exit price if available
              if (agg._exitVolSum > 0) {
                agg.price = agg._exitVolPx / agg._exitVolSum;
              }

              // Net profit like MT5 "Profit" column (profit + commission + swap)
              const netProfit = (agg.profit || 0) + (agg.commission || 0) + (agg.swap || 0);
              agg.profit = netProfit;

              // Cleanup internal fields
              delete agg._positionType;
              delete agg._exitVolPx;
              delete agg._exitVolSum;
              delete agg._hasExit;

              trades.push(agg);
            }

            // Sort newest first
            trades.sort((a, b) => (b.time || 0) - (a.time || 0));
            return trades;
          };

          const trades = aggregateDealsToTrades(deals);
          
          // Use performance from Python if available, otherwise calculate it
          let performance = data.performance || {};
          
          // If no performance from Python, calculate it ourselves
          if (Object.keys(performance).length === 0) {
            const symbolStats = {};
            
            for (const trade of trades) {
              if (!trade.symbol) continue;
              
              if (!symbolStats[trade.symbol]) {
                symbolStats[trade.symbol] = { wins: 0, losses: 0, total: 0, profit: 0 };
              }
              
              if (trade.entry === 'OUT' && trade.profit !== undefined) {
                symbolStats[trade.symbol].total++;
                symbolStats[trade.symbol].profit += trade.profit;
                if (trade.profit > 0) symbolStats[trade.symbol].wins++;
                else if (trade.profit < 0) symbolStats[trade.symbol].losses++;
              }
            }
            
            for (const [symbol, stats] of Object.entries(symbolStats)) {
              performance[symbol] = {
                total_trades: stats.total,
                winning_trades: stats.wins,
                win_rate: stats.total > 0 ? (stats.wins / stats.total) * 100 : 0,
                profit_factor: stats.losses > 0 ? stats.wins / stats.losses : stats.wins
              };
            }
          }
          
          console.log(`[MT5] Processed ${trades.length} trades, performance for ${Object.keys(performance).length} symbols`);
          
          resolve({
            success: true,
            // Aggregated trades (1 row per closed position) - what dashboard should display
            trades: trades,
            // Raw MT5 deals (can contain partial closes and multiple rows per position)
            deals: deals,
            open_positions: data.open_positions || [],
            total_trades: data.total_trades || trades.length,
            performance: performance
          });
        } catch (parseError) {
          console.error('[MT5] Parse error:', stdout);
          resolve({ success: false, trades: [], open_positions: [], error: 'Parse error' });
        }
      });
    });
    
  } catch (error) {
    console.error('[ELECTRON] MT5 trades error:', error);
    return { success: false, trades: [], open_positions: [], error: error.message };
  }
});

