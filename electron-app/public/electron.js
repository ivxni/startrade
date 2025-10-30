const { app, BrowserWindow } = require('electron');
const path = require('path');
const isDev = require('electron-is-dev');

function createWindow() {
  const win = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1200,
    minHeight: 700,
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
    },
    frame: false, // Remove default frame (header with File, Edit, etc.)
    backgroundColor: '#000000',
    icon: path.join(__dirname, 'icon.png'),
    titleBarStyle: 'hidden',
    transparent: false,
  });

  win.loadURL(
    isDev
      ? 'http://localhost:3000'
      : `file://${path.join(__dirname, '../build/index.html')}`
  );

  // Open DevTools in development
  if (isDev) {
    // win.webContents.openDevTools(); // Disabled for clean UI
  }
  
  // Remove menu bar completely
  win.setMenuBarVisibility(false);

  // Window events
  win.on('closed', () => {
    // Dereference the window object
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

