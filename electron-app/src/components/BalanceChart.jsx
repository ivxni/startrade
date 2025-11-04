import React, { useEffect, useRef } from 'react';
import styles from './BalanceChart.module.scss';

/**
 * BalanceChart Component
 * Displays account balance history as a line chart
 * Calculates balance over time from trade history
 */
const BalanceChart = ({ trades, currentBalance }) => {
  const canvasRef = useRef(null);

  /**
   * Calculate balance history from trades
   * Works backwards from current balance
   */
  const calculateBalanceHistory = () => {
    if (!trades || trades.length === 0 || !currentBalance) {
      return [];
    }

    // Sort trades by timestamp (oldest first)
    const sortedTrades = [...trades].sort((a, b) => 
      new Date(a.timestamp) - new Date(b.timestamp)
    );

    // Calculate starting balance (work backwards from current)
    let totalPL = 0;
    sortedTrades.forEach(trade => {
      // Only count EXIT trades (they have the actual P&L)
      if (trade.entry_type === 'EXIT') {
        totalPL += trade.profit || 0;
      }
    });

    const startingBalance = currentBalance - totalPL;

    // Build balance history
    const history = [{ timestamp: sortedTrades[0].timestamp, balance: startingBalance }];
    let runningBalance = startingBalance;

    sortedTrades.forEach(trade => {
      if (trade.entry_type === 'EXIT') {
        runningBalance += trade.profit || 0;
        history.push({
          timestamp: trade.timestamp,
          balance: runningBalance
        });
      }
    });

    // Add current balance as final point
    history.push({
      timestamp: new Date().toISOString(),
      balance: currentBalance
    });

    return history;
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    const container = containerRef.current;
    if (!canvas || !container) return;

    const drawCanvasChart = () => {
      const ctx = canvas.getContext('2d');
      const history = calculateBalanceHistory();

      // Get device pixel ratio for crisp rendering
      const dpr = window.devicePixelRatio || 1;
      
      // Use container size instead of canvas size
      const rect = container.getBoundingClientRect();

      // Set actual size in memory (scaled to account for extra pixel density)
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;

      // Scale context to match DPI
      ctx.scale(dpr, dpr);

      // Use logical size for drawing
      const width = rect.width;
      const height = rect.height;

      if (history.length < 2) {
        // Not enough data - show placeholder
        drawPlaceholder(ctx, width, height);
        return;
      }

      // Clear canvas
      ctx.clearRect(0, 0, width, height);

      drawChart(ctx, width, height, history);
    };

    // Initial draw
    drawCanvasChart();

    // Observe the CONTAINER (not the canvas)
    const resizeObserver = new ResizeObserver(() => {
      drawCanvasChart();
    });

    resizeObserver.observe(container);

    // Cleanup
    return () => {
      resizeObserver.disconnect();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [trades, currentBalance]);

  const drawPlaceholder = (ctx, width, height) => {
    ctx.clearRect(0, 0, width, height);
    
    // Draw simple line
    ctx.strokeStyle = 'rgba(102, 126, 234, 0.3)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(50, height / 2);
    ctx.lineTo(width - 50, height / 2);
    ctx.stroke();

    // Draw text
    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.font = '14px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Start trading to see your balance history', width / 2, height / 2 + 30);
  };

  const drawChart = (ctx, width, height, history) => {
    // Responsive padding based on width (percentage-based)
    const padding = {
      top: 50,
      right: Math.max(width * 0.01, 20), // 4% of width, min 20px (reduced from 8%)
      bottom: 40,
      left: Math.max(width * 0.01, 50) // 5% of width, min 50px (reduced from 8%)
    };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;

    // Find min/max balance for scaling
    const balances = history.map(h => h.balance);
    const minBalance = Math.min(...balances);
    const maxBalance = Math.max(...balances);
    const balanceRange = maxBalance - minBalance || 100; // Fallback if range is 0

    // Add 20% padding to y-axis for better visibility of small changes
    const yPadding = Math.max(balanceRange * 0.2, 10); // At least $10 padding
    const yMin = minBalance - yPadding;
    const yMax = maxBalance + yPadding;
    const yRange = yMax - yMin;

    // Scale functions
    const xScale = (index) => padding.left + (index / (history.length - 1)) * chartWidth;
    const yScale = (balance) => padding.top + chartHeight - ((balance - yMin) / yRange) * chartHeight;

    // Draw grid lines (horizontal)
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
    ctx.lineWidth = 1;
    const gridLines = 5;
    for (let i = 0; i <= gridLines; i++) {
      const y = padding.top + (i / gridLines) * chartHeight;
      ctx.beginPath();
      ctx.moveTo(padding.left, y);
      ctx.lineTo(width - padding.right, y);
      ctx.stroke();

      // Draw y-axis labels
      const value = yMax - (i / gridLines) * yRange;
      ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
      ctx.font = '11px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(`$${value.toFixed(0)}`, padding.left - 10, y + 4);
    }

    // Draw area under line (gradient fill)
    const gradient = ctx.createLinearGradient(0, padding.top, 0, height - padding.bottom);
    const isProfit = history[history.length - 1].balance >= history[0].balance;
    
    if (isProfit) {
      gradient.addColorStop(0, 'rgba(102, 126, 234, 0.3)'); // Primary color
      gradient.addColorStop(1, 'rgba(102, 126, 234, 0.0)');
    } else {
      gradient.addColorStop(0, 'rgba(216, 59, 1, 0.3)'); // Danger color
      gradient.addColorStop(1, 'rgba(216, 59, 1, 0.0)');
    }

    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.moveTo(xScale(0), height - padding.bottom);
    history.forEach((point, index) => {
      ctx.lineTo(xScale(index), yScale(point.balance));
    });
    ctx.lineTo(xScale(history.length - 1), height - padding.bottom);
    ctx.closePath();
    ctx.fill();

    // Draw line
    ctx.strokeStyle = isProfit ? 'rgba(102, 126, 234, 1)' : 'rgba(216, 59, 1, 1)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    history.forEach((point, index) => {
      const x = xScale(index);
      const y = yScale(point.balance);
      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.stroke();

    // Draw points
    history.forEach((point, index) => {
      const x = xScale(index);
      const y = yScale(point.balance);
      
      // Make the last point larger for emphasis
      const isLastPoint = index === history.length - 1;
      const outerRadius = isLastPoint ? 9 : 6;
      const innerRadius = isLastPoint ? 5 : 3;
      
      // Outer circle (glow)
      ctx.fillStyle = isProfit ? 'rgba(102, 126, 234, 0.3)' : 'rgba(216, 59, 1, 0.3)';
      ctx.beginPath();
      ctx.arc(x, y, outerRadius, 0, Math.PI * 2);
      ctx.fill();

      // Inner circle
      ctx.fillStyle = isProfit ? 'rgba(102, 126, 234, 1)' : 'rgba(216, 59, 1, 1)';
      ctx.beginPath();
      ctx.arc(x, y, innerRadius, 0, Math.PI * 2);
      ctx.fill();
    });

    // Draw x-axis labels (dates)
    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.font = '11px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = 'center';
    
    // Show first, middle, and last date
    const showIndices = [0, Math.floor(history.length / 2), history.length - 1];
    showIndices.forEach(index => {
      if (index < history.length) {
        const date = new Date(history[index].timestamp);
        const label = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        ctx.fillText(label, xScale(index), height - padding.bottom + 20);
      }
    });

  };

  // Calculate balance info for overlay
  const history = calculateBalanceHistory();
  const currentBal = history.length > 0 ? history[history.length - 1].balance : currentBalance;
  const startBal = history.length > 0 ? history[0].balance : currentBalance;
  const change = currentBal - startBal;
  const changePercent = startBal !== 0 ? ((change / startBal) * 100).toFixed(2) : '0.00';
  const isProfit = change >= 0;

  const containerRef = useRef(null);

  // Format currency with German locale
  const formatCurrency = (value, decimals = 2) => {
    if (value === null || value === undefined) return '0,00';
    
    // Use German locale (assuming EUR)
    return value.toLocaleString('de-DE', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals
    });
  };

  return (
    <div ref={containerRef} className={styles.balanceChart}>
      <div className={styles.balanceOverlay}>
        <div className={styles.balanceValue}>€{formatCurrency(currentBal)}</div>
        <div className={`${styles.balanceChange} ${isProfit ? styles.profit : styles.loss}`}>
          {change >= 0 ? '+' : ''}{changePercent}%
        </div>
      </div>
      <canvas
        ref={canvasRef}
        className={styles.canvas}
      />
    </div>
  );
};

export default BalanceChart;

