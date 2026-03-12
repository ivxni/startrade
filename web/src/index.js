import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import './i18n/config';

// ============================================
// SUPPRESS RESIZEOBSERVER ERRORS (AGGRESSIVE)
// These are harmless browser timing issues with Framer Motion
// ============================================

// Method 1: Catch errors before webpack-dev-server
const originalConsoleError = console.error;
console.error = (...args) => {
  const firstArg = args[0];
  if (
    typeof firstArg === 'string' &&
    (firstArg.includes('ResizeObserver') || 
     firstArg.includes('ResizeObserver loop completed with undelivered notifications'))
  ) {
    return; // Suppress this specific error
  }
  originalConsoleError.apply(console, args);
};

// Method 2: Window error handler
window.addEventListener('error', (e) => {
  if (
    e.message === 'ResizeObserver loop completed with undelivered notifications.' ||
    e.message === 'ResizeObserver loop limit exceeded' ||
    e.message.includes('ResizeObserver')
  ) {
    e.stopImmediatePropagation();
    e.preventDefault();
    return false;
  }
}, true); // Use capture phase

// Method 3: Unhandled promise rejections
window.addEventListener('unhandledrejection', (e) => {
  if (e.reason?.message?.includes('ResizeObserver')) {
    e.preventDefault();
    e.stopImmediatePropagation();
    return false;
  }
});

// Method 4: Override ResizeObserver to suppress errors
const OriginalResizeObserver = window.ResizeObserver;
window.ResizeObserver = class extends OriginalResizeObserver {
  constructor(callback) {
    super((entries, observer) => {
      try {
        callback(entries, observer);
      } catch (e) {
        if (!e.message.includes('ResizeObserver')) {
          throw e;
        }
        // Suppress ResizeObserver errors
      }
    });
  }
};

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
    <BrowserRouter>
        <App />
    </BrowserRouter>
);
