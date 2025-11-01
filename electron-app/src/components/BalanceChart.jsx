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
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const history = calculateBalanceHistory();

    if (history.length < 2) {
      // Not enough data - show placeholder
      drawPlaceholder(ctx, canvas);
      return;
    }

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    drawChart(ctx, canvas, history);
  }, [trades, currentBalance]);

  const drawPlaceholder = (ctx, canvas) => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw simple line
    ctx.strokeStyle = 'rgba(102, 126, 234, 0.3)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(50, canvas.height / 2);
    ctx.lineTo(canvas.width - 50, canvas.height / 2);
    ctx.stroke();

    // Draw text
    ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
    ctx.font = '14px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Start trading to see your balance history', canvas.width / 2, canvas.height / 2 + 30);
  };

  const drawChart = (ctx, canvas, history) => {
    const width = canvas.width;
    const height = canvas.height;
    const padding = { top: 40, right: 60, bottom: 40, left: 60 };
    const chartWidth = width - padding.left - padding.right;
    const chartHeight = height - padding.top - padding.bottom;

    // Find min/max balance for scaling
    const balances = history.map(h => h.balance);
    const minBalance = Math.min(...balances);
    const maxBalance = Math.max(...balances);
    const balanceRange = maxBalance - minBalance || 100; // Fallback if range is 0

    // Add 10% padding to y-axis
    const yPadding = balanceRange * 0.1;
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
      
      // Outer circle (glow)
      ctx.fillStyle = isProfit ? 'rgba(102, 126, 234, 0.3)' : 'rgba(216, 59, 1, 0.3)';
      ctx.beginPath();
      ctx.arc(x, y, 6, 0, Math.PI * 2);
      ctx.fill();

      // Inner circle
      ctx.fillStyle = isProfit ? 'rgba(102, 126, 234, 1)' : 'rgba(216, 59, 1, 1)';
      ctx.beginPath();
      ctx.arc(x, y, 3, 0, Math.PI * 2);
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

    // Draw current balance indicator (top right)
    const currentBal = history[history.length - 1].balance;
    const startBal = history[0].balance;
    const change = currentBal - startBal;
    const changePercent = ((change / startBal) * 100).toFixed(2);

    ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
    ctx.font = 'bold 18px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.textAlign = 'right';
    ctx.fillText(`$${currentBal.toFixed(2)}`, width - padding.right, padding.top - 10);

    ctx.fillStyle = change >= 0 ? 'rgba(102, 126, 234, 1)' : 'rgba(216, 59, 1, 1)';
    ctx.font = '12px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    ctx.fillText(`${change >= 0 ? '+' : ''}${changePercent}%`, width - padding.right, padding.top + 5);
  };

  return (
    <div className={styles.balanceChart}>
      <canvas
        ref={canvasRef}
        width={1200}
        height={300}
        className={styles.canvas}
      />
    </div>
  );
};

export default BalanceChart;

