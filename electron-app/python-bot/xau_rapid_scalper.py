"""
XAU Rapid Scalper (Experimental)
===============================
This bot is designed as a VERY fast scalper for XAUUSD only.

Important reality check:
- True "milliseconds holding time" is not reliably possible on retail MT5 via Python.
- This implementation aims for sub-second reaction times (polling) with strict spread filters.

Safety features:
- Max spread filter (skip bad conditions)
- Max hold time (force exit)
- Cooldown between cycles
- Optional burst "scale-in" (may be merged on netting accounts)

All logs are JSON via the provided logger callback so Electron can render them.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Optional, Dict, Any


@dataclass
class XauRapidConfig:
    symbol: str = "XAUUSD"
    direction: str = "MOMENTUM"  # BUY | SELL | MOMENTUM

    lot: float = 0.10
    burst_count: int = 5               # "xauusd 5 mal gekauft 0.1"
    burst_window_ms: int = 600         # time window to place burst entries

    target_profit_usd: float = 2.0     # close when floating profit >= this (approx, broker-dependent)
    max_spread_pips: float = 3.0       # using pip_size=0.1 for XAU => 3 pips = $0.30
    max_hold_ms: int = 15_000          # force close after 15 seconds
    grace_hold_ms: int = 15_000        # if still slightly negative, allow extra time to recover
    max_loss_usd: float = 10.0         # hard stop-loss per cycle (net across burst positions)

    # Momentum entry (short-term directional edge)
    # The bot will only enter if price moved at least momentum_min_move_pips
    # over the last momentum_window_ms.
    momentum_window_ms: int = 2000
    momentum_min_move_pips: float = 1.0

    poll_ms: int = 150                # how often we check tick/position
    cooldown_ms: int = 400            # pause between cycles (prevents spam)

    # Additional safety gates (to fight negative expectancy)
    # Only trade when spread is very low (otherwise you just pay the broker)
    entry_max_spread_pips: float = 2.0
    # Trend filter (simple EMA alignment on M1)
    trend_filter_enabled: bool = True
    trend_timeframe: str = "M1"       # "M1" only for now
    trend_bars: int = 60
    ema_fast: int = 9
    ema_slow: int = 21
    # Cooldown after a losing cycle
    cooldown_after_loss_ms: int = 60_000


class XauRapidScalper:
    def __init__(
        self,
        mt5,
        logger: Callable[[str, str, Optional[Dict[str, Any]]], None],
        config: Optional[XauRapidConfig] = None,
    ):
        self.mt5 = mt5
        self.log = logger
        self.cfg = config or XauRapidConfig()

        # XAU pip_size used elsewhere in this repo
        self.pip_size = 0.1
        self._prev_mid: Optional[float] = None
        self._last_momentum_delta_pips: float = 0.0
        self._cooldown_until: Optional[datetime] = None

    def _resolve_symbol(self) -> Optional[str]:
        """
        Resolve broker-specific XAU symbol names.
        Examples: XAUUSD, XAUUSDm, XAUUSD.r, GOLD, GOLDm, etc.
        """
        preferred = self.cfg.symbol
        info = self.mt5.symbol_info(preferred)
        if info is not None:
            return preferred

        # Try common aliases
        candidates = []
        try:
            all_syms = self.mt5.symbols_get()
            if all_syms:
                for s in all_syms:
                    name = getattr(s, "name", "") or ""
                    upper = name.upper()
                    if ("XAU" in upper and "USD" in upper) or upper in ("GOLD", "GOLDM", "GOLDUSD"):
                        candidates.append(name)
        except Exception:
            candidates = []

        # Prefer "XAUUSD" prefix matches first
        for name in candidates:
            if name.upper().startswith("XAUUSD"):
                return name

        return candidates[0] if candidates else None

    def _ensure_symbol_ready(self) -> bool:
        """
        Ensure symbol exists, is selected in Market Watch, and trading is enabled.
        """
        resolved = self._resolve_symbol()
        if not resolved:
            self.log("error", f"[XAU] Symbol not found on this broker: {self.cfg.symbol}")
            return False

        if resolved != self.cfg.symbol:
            self.log("info", f"[XAU] Using broker symbol: {resolved} (instead of {self.cfg.symbol})")
            self.cfg.symbol = resolved

        try:
            selected = self.mt5.symbol_select(self.cfg.symbol, True)
            self.log("info", f"[XAU] symbol_select({self.cfg.symbol}) = {selected}")
        except Exception as e:
            self.log("warning", "[XAU] symbol_select failed", {"error": str(e)})

        info = self.mt5.symbol_info(self.cfg.symbol)
        if info is None:
            self.log("error", f"[XAU] symbol_info still None for {self.cfg.symbol}")
            return False

        # Best-effort: ensure ticks are subscribed
        try:
            self.mt5.market_book_add(self.cfg.symbol)
        except Exception:
            pass

        return True

    def _trend_allows(self, direction: str) -> bool:
        """
        Simple M1 EMA trend filter:
        - BUY only if EMA(fast) > EMA(slow)
        - SELL only if EMA(fast) < EMA(slow)
        """
        if not self.cfg.trend_filter_enabled:
            return True
        if direction not in ("BUY", "SELL"):
            return False
        try:
            # Avoid global import cost; pandas is already in the main bot env.
            import pandas as pd

            tf = self.mt5.TIMEFRAME_M1  # only supported timeframe for now
            rates = self.mt5.copy_rates_from_pos(self.cfg.symbol, tf, 0, int(self.cfg.trend_bars))
            if rates is None or len(rates) < max(self.cfg.ema_fast, self.cfg.ema_slow) + 5:
                return True  # don't block if we lack data

            df = pd.DataFrame(rates)
            close = df["close"].astype(float)
            ema_fast = close.ewm(span=int(self.cfg.ema_fast), adjust=False).mean().iloc[-1]
            ema_slow = close.ewm(span=int(self.cfg.ema_slow), adjust=False).mean().iloc[-1]

            if direction == "BUY":
                return ema_fast > ema_slow
            return ema_fast < ema_slow
        except Exception:
            return True

    def _cycle_net_pnl(self, lookback_seconds: int = 30) -> Optional[float]:
        """
        Best-effort: compute net PnL of recent closed deals for this scalper.
        """
        try:
            now = datetime.now()
            start = now - timedelta(seconds=lookback_seconds)
            deals = self.mt5.history_deals_get(start, now, group="*")
            if not deals:
                return None
            pnl = 0.0
            for d in deals:
                try:
                    if getattr(d, "magic", None) != 223344:
                        continue
                    if d.type not in [0, 1]:
                        continue
                    if d.entry == self.mt5.DEAL_ENTRY_IN:
                        continue
                    pnl += float(d.profit or 0) + float(d.commission or 0) + float(d.swap or 0)
                except Exception:
                    continue
            return float(pnl)
        except Exception:
            return None

    def _spread_pips(self, tick) -> float:
        spread_price = abs(float(tick.ask) - float(tick.bid))
        return spread_price / self.pip_size if self.pip_size else 0.0

    def _normalize_volume(self, symbol_info, volume: float) -> float:
        """Round volume to broker's step and clamp to min/max."""
        try:
            vmin = float(getattr(symbol_info, "volume_min", 0.0) or 0.0)
            vmax = float(getattr(symbol_info, "volume_max", 0.0) or 0.0)
            step = float(getattr(symbol_info, "volume_step", 0.01) or 0.01)
            if step <= 0:
                step = 0.01

            v = float(volume)
            v = round(v / step) * step
            if vmin > 0:
                v = max(vmin, v)
            if vmax > 0:
                v = min(vmax, v)
            # avoid 0 volume
            if v <= 0 and vmin > 0:
                v = vmin
            return float(v)
        except Exception:
            return float(volume)

    def _min_stop_distance_price(self, symbol_info) -> float:
        """
        MT5 uses stop levels in 'points'. Convert to price.
        Some brokers enforce freeze levels as well.
        """
        try:
            point = float(getattr(symbol_info, "point", 0.0) or 0.0)
            if point <= 0:
                return 0.0
            stops_level = float(getattr(symbol_info, "trade_stops_level", 0.0) or 0.0)
            freeze_level = float(getattr(symbol_info, "trade_freeze_level", 0.0) or 0.0)
            lvl = max(stops_level, freeze_level)
            return float(lvl * point)
        except Exception:
            return 0.0

    def _get_positions(self):
        """
        Return all open positions for our symbol.
        On hedging accounts there may be many (burst entries).
        On netting accounts it will typically be one aggregated position.
        """
        positions = self.mt5.positions_get(symbol=self.cfg.symbol)
        if not positions:
            return []
        return list(positions)

    def _get_our_positions(self):
        """Filter to positions created by this scalper via magic number."""
        positions = self._get_positions()
        ours = []
        for p in positions:
            try:
                if getattr(p, "magic", None) == 223344:
                    ours.append(p)
            except Exception:
                continue
        return ours

    def _decide_direction(self) -> str:
        if self.cfg.direction in ("BUY", "SELL"):
            return self.cfg.direction

        # MOMENTUM: short-term directional edge over the last N milliseconds.
        # We try to use MT5 tick history; if not available, fallback to last observed mid.
        tick = self.mt5.symbol_info_tick(self.cfg.symbol)
        if not tick:
            return "BUY"

        mid_now = (float(tick.ask) + float(tick.bid)) / 2.0

        # Best-effort tick history pull (can fail on some brokers/terminals)
        try:
            window_ms = int(self.cfg.momentum_window_ms)
            start_dt = datetime.now() - timedelta(milliseconds=window_ms)
            # COPY_TICKS_ALL should be available on MetaTrader5 module
            ticks = self.mt5.copy_ticks_from(self.cfg.symbol, start_dt, 512, self.mt5.COPY_TICKS_ALL)
            if ticks is not None and len(ticks) >= 2:
                # MetaTrader5 returns a numpy structured array in most builds.
                first_mid = None
                last_mid = None

                if hasattr(ticks, "dtype") and getattr(ticks.dtype, "names", None):
                    names = set(ticks.dtype.names or [])
                    def _mid_from_idx(i: int) -> float:
                        ask = float(ticks["ask"][i]) if "ask" in names else 0.0
                        bid = float(ticks["bid"][i]) if "bid" in names else 0.0
                        if ask and bid:
                            return (ask + bid) / 2.0
                        last = float(ticks["last"][i]) if "last" in names else 0.0
                        return last or mid_now

                    first_mid = _mid_from_idx(0)
                    last_mid = _mid_from_idx(-1)
                else:
                    # Fallback for object-like ticks
                    first = ticks[0]
                    last = ticks[-1]
                    first_ask = float(getattr(first, "ask", 0.0) or 0.0)
                    first_bid = float(getattr(first, "bid", 0.0) or 0.0)
                    last_ask = float(getattr(last, "ask", 0.0) or 0.0)
                    last_bid = float(getattr(last, "bid", 0.0) or 0.0)
                    first_mid = (first_ask + first_bid) / 2.0 if (first_ask and first_bid) else float(getattr(first, "last", 0.0) or mid_now)
                    last_mid = (last_ask + last_bid) / 2.0 if (last_ask and last_bid) else float(getattr(last, "last", 0.0) or mid_now)

                delta_pips = (last_mid - first_mid) / self.pip_size if self.pip_size else 0.0
                self._last_momentum_delta_pips = float(delta_pips)
                if abs(delta_pips) < float(self.cfg.momentum_min_move_pips):
                    return "HOLD"
                return "BUY" if delta_pips > 0 else "SELL"
        except Exception:
            pass

        # Fallback: compare current mid to previous observed mid
        if self._prev_mid is not None:
            delta_pips = (mid_now - self._prev_mid) / self.pip_size if self.pip_size else 0.0
            self._last_momentum_delta_pips = float(delta_pips)
            if abs(delta_pips) < float(self.cfg.momentum_min_move_pips):
                self._prev_mid = mid_now
                return "HOLD"
            self._prev_mid = mid_now
            return "BUY" if delta_pips > 0 else "SELL"

        self._prev_mid = mid_now
        self._last_momentum_delta_pips = 0.0
        return "HOLD"

    def _send_market(self, direction: str, volume: float, sl_pips: float = 0.0, tp_pips: float = 0.0) -> bool:
        symbol = self.cfg.symbol
        tick = self.mt5.symbol_info_tick(symbol)
        if tick is None:
            return False

        info = self.mt5.symbol_info(symbol)
        if info is None:
            self.log("error", f"[XAU] symbol_info is None for {symbol}")
            return False

        # Ensure symbol is tradable
        try:
            trade_mode = int(getattr(info, "trade_mode", 0) or 0)
            # SYMBOL_TRADE_MODE_DISABLED == 0 in MT5
            if trade_mode == 0:
                self.log("warning", f"[XAU] Trade disabled for {symbol} (trade_mode=0)")
                return False
        except Exception:
            pass

        order_type = self.mt5.ORDER_TYPE_BUY if direction == "BUY" else self.mt5.ORDER_TYPE_SELL
        price = float(tick.ask) if direction == "BUY" else float(tick.bid)

        # Normalize volume to broker constraints
        vol = self._normalize_volume(info, volume)

        sl = 0.0
        tp = 0.0
        if sl_pips > 0 and self.pip_size > 0:
            dist = sl_pips * self.pip_size
            sl = price - dist if direction == "BUY" else price + dist
        if tp_pips > 0 and self.pip_size > 0:
            dist = tp_pips * self.pip_size
            tp = price + dist if direction == "BUY" else price - dist

        # Broker min stop distance (in price) - avoid TRADE_RETCODE_INVALID_STOPS
        min_dist = self._min_stop_distance_price(info)
        if min_dist > 0:
            if direction == "BUY":
                # TP must be above price by at least min_dist; SL below by at least min_dist
                if tp and (tp - price) < min_dist:
                    tp = price + min_dist
                if sl and (price - sl) < min_dist:
                    sl = price - min_dist
            else:
                # SELL: TP below by min_dist; SL above by min_dist
                if tp and (price - tp) < min_dist:
                    tp = price - min_dist
                if sl and (sl - price) < min_dist:
                    sl = price + min_dist

        request = {
            "action": self.mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(vol),
            "type": order_type,
            "price": price,
            "sl": float(sl),
            "tp": float(tp),
            "deviation": 30,  # slightly higher for XAU spikes
            "magic": 223344,
            "comment": "StarTrade XAU Rapid Scalper",
            "type_time": self.mt5.ORDER_TIME_GTC,
            "type_filling": self.mt5.ORDER_FILLING_IOC,
        }

        result = self.mt5.order_send(request)
        if result is None:
            self.log("error", f"[XAU] order_send returned None ({direction})")
            return False
        if result.retcode != self.mt5.TRADE_RETCODE_DONE:
            # Put retcode + comment into message so the UI shows it even if it hides log.data
            self.log(
                "warning",
                f"[XAU] Order rejected ({direction}) retcode={result.retcode} comment={getattr(result, 'comment', '')}",
                {"retcode": result.retcode, "comment": getattr(result, "comment", ""), "symbol": symbol, "volume": float(vol), "sl": sl, "tp": tp}
            )
            return False
        return True

    def _close_position(self, position) -> bool:
        symbol = self.cfg.symbol
        tick = self.mt5.symbol_info_tick(symbol)
        if tick is None:
            return False

        is_buy = position.type == self.mt5.POSITION_TYPE_BUY
        close_type = self.mt5.ORDER_TYPE_SELL if is_buy else self.mt5.ORDER_TYPE_BUY
        price = float(tick.bid) if is_buy else float(tick.ask)

        request = {
            "action": self.mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(position.volume),
            "type": close_type,
            "position": int(position.ticket),
            "price": price,
            "deviation": 30,
            "magic": 223344,
            "comment": "StarTrade XAU Rapid Exit",
            "type_time": self.mt5.ORDER_TIME_GTC,
            "type_filling": self.mt5.ORDER_FILLING_IOC,
        }

        result = self.mt5.order_send(request)
        if result is None:
            self.log("error", "[XAU] close order_send returned None")
            return False
        if result.retcode != self.mt5.TRADE_RETCODE_DONE:
            self.log("warning", "[XAU] Close rejected", {"retcode": result.retcode, "comment": getattr(result, "comment", "")})
            return False
        return True

    def _close_all(self, positions) -> int:
        """Close all provided positions. Returns number of positions closed successfully."""
        closed = 0
        for p in positions:
            try:
                if self._close_position(p):
                    closed += 1
            except Exception:
                continue
        return closed

    async def run(self):
        if not self._ensure_symbol_ready():
            self.log("error", "[XAU] Cannot start - symbol not ready")
            return

        self.log("info", "[XAU] Rapid Scalper started", {
            "symbol": self.cfg.symbol,
            "lot": self.cfg.lot,
            "burst_count": self.cfg.burst_count,
            "target_profit_usd": self.cfg.target_profit_usd,
            "max_spread_pips": self.cfg.max_spread_pips,
            "max_hold_ms": self.cfg.max_hold_ms,
            "grace_hold_ms": self.cfg.grace_hold_ms,
            "max_loss_usd": self.cfg.max_loss_usd,
            "momentum_window_ms": self.cfg.momentum_window_ms,
            "momentum_min_move_pips": self.cfg.momentum_min_move_pips,
            "entry_max_spread_pips": self.cfg.entry_max_spread_pips,
            "trend_filter_enabled": self.cfg.trend_filter_enabled,
            "poll_ms": self.cfg.poll_ms,
        })

        while True:
            # Cooldown after loss (circuit breaker)
            if self._cooldown_until and datetime.now() < self._cooldown_until:
                ms_left = int((self._cooldown_until - datetime.now()).total_seconds() * 1000)
                if ms_left > 0:
                    self.log("warning", "[XAU] Cooldown after loss active", {"ms_left": ms_left})
                    await asyncio.sleep(min(1.0, self.cfg.cooldown_after_loss_ms / 1000.0))
                    continue

            # 1) Spread gate
            tick = self.mt5.symbol_info_tick(self.cfg.symbol)
            if tick is None:
                # MarketWatch not subscribed OR market closed OR symbol wrong.
                # Try to re-select symbol periodically.
                self.log("warning", "[XAU] No tick data yet, waiting...")
                try:
                    self.mt5.symbol_select(self.cfg.symbol, True)
                except Exception:
                    pass
                await asyncio.sleep(0.75)
                continue

            spread_pips = self._spread_pips(tick)
            if spread_pips > self.cfg.max_spread_pips:
                self.log("info", f"[XAU] Spread too high ({spread_pips:.1f} pips), waiting...")
                await asyncio.sleep(0.5)
                continue

            # 2) Ensure no existing XAU position (or manage it)
            our_positions = self._get_our_positions()
            if not our_positions:
                # Stronger entry gate: only enter when spread is VERY low
                if spread_pips > float(self.cfg.entry_max_spread_pips):
                    self.log("info", "[XAU] Skip entry (spread gate)", {"spread_pips": round(spread_pips, 2), "max": float(self.cfg.entry_max_spread_pips)})
                    await asyncio.sleep(self.cfg.poll_ms / 1000.0)
                    continue

                direction = self._decide_direction()
                if direction == "HOLD":
                    # No edge right now; wait for a micro-move to develop
                    # Log a heartbeat occasionally so it doesn't look stuck.
                    try:
                        tick_hb = self.mt5.symbol_info_tick(self.cfg.symbol)
                        if tick_hb is not None:
                            sp = self._spread_pips(tick_hb)
                        else:
                            sp = None
                    except Exception:
                        sp = None

                    self.log("info", "[XAU] HOLD (no momentum)", {
                        "spread_pips": (round(sp, 2) if isinstance(sp, (int, float)) else None),
                        "delta_pips": round(self._last_momentum_delta_pips, 2),
                        "need_pips": float(self.cfg.momentum_min_move_pips),
                        "window_ms": int(self.cfg.momentum_window_ms),
                    })
                    await asyncio.sleep(self.cfg.poll_ms / 1000.0)
                    continue

                # Trend filter: reduces trading against drift
                if not self._trend_allows(direction):
                    self.log("info", "[XAU] Skip entry (trend filter)", {"direction": direction})
                    await asyncio.sleep(self.cfg.poll_ms / 1000.0)
                    continue
                
                # Burst Execution with Server-Side TP/SL
                # We send N individual orders rapidly, each with its own TP/SL.
                # This ensures individual closes (better for partial fills) but keeps execution fast.
                
                burst_entries = self.cfg.burst_count
                single_lot = self.cfg.lot
                
                # Calculate TP/SL in Pips per trade
                # target_profit_usd is TOTAL target for the whole burst.
                # So per trade target = target_profit_usd / burst_count
                # Then convert to pips.
                
                pip_val = 10.0 # Standard lot approx value
                
                target_usd_per_trade = self.cfg.target_profit_usd / burst_entries
                loss_usd_per_trade = self.cfg.max_loss_usd / burst_entries
                
                target_pips = (target_usd_per_trade / (single_lot * pip_val)) if single_lot > 0 else 2.0
                loss_pips = (loss_usd_per_trade / (single_lot * pip_val)) if single_lot > 0 else 10.0
                
                # Safety clamps (slightly higher TP to clear spread)
                target_pips = max(4.0, target_pips) # Min 4.0 pips TP (Ensure REAL profit after spread)
                loss_pips = max(10.0, loss_pips)    # Min 10.0 pips SL (Give it room)

                # Send burst
                sent_count = 0
                rejects = 0
                for _ in range(burst_entries):
                    ok = self._send_market(direction, single_lot, sl_pips=loss_pips, tp_pips=target_pips)
                    if ok:
                        sent_count += 1
                    else:
                        rejects += 1
                    # Tiny sleep between burst orders to prevent broker rejection
                    await asyncio.sleep(0.06)
                
                if sent_count > 0:
                    self.log("success", f"[XAU] Burst {direction} {sent_count}x {single_lot} (TP: {target_pips:.1f}p, SL: {loss_pips:.1f}p)", {"spread_pips": round(spread_pips, 2)})
                else:
                    # Failed all
                    self.log("error", "[XAU] Burst failed (all orders rejected)", {"attempted": burst_entries, "rejected": rejects})
                    # Backoff to avoid spamming the broker/terminal
                    await asyncio.sleep(2.0)
                    await asyncio.sleep(self.cfg.cooldown_ms / 1000.0)
                    continue
                
                await asyncio.sleep(self.cfg.poll_ms / 1000.0)
                
                start = datetime.now()

                # 3) Manage open position: ONLY Emergency Exit (Max Hold)
                # Normal exit is handled by Server-Side TP/SL on each individual trade
                while True:
                    our_positions = self._get_our_positions()
                    if not our_positions:
                        # Determine cycle outcome (best-effort)
                        cycle_pnl = self._cycle_net_pnl(lookback_seconds=45)
                        self.log("success", "[XAU] All positions closed (TP/SL hit)", {
                            "hold_ms": int((datetime.now() - start).total_seconds() * 1000),
                            "cycle_pnl": cycle_pnl
                        })
                        if cycle_pnl is not None and cycle_pnl < 0:
                            self._cooldown_until = datetime.now() + timedelta(milliseconds=int(self.cfg.cooldown_after_loss_ms))
                        break  # already closed externally

                    elapsed_ms = (datetime.now() - start).total_seconds() * 1000.0

                    # Exit conditions (Global Net PnL monitor)
                    total_profit = sum(float(getattr(p, "profit", 0.0) or 0.0) for p in our_positions)
                    total_vol = sum(float(getattr(p, "volume", 0.0) or 0.0) for p in our_positions)

                    # Periodic status log
                    if int(elapsed_ms) % 2000 < self.cfg.poll_ms:
                        self.log("info", "[XAU] Live", {"profit": round(total_profit, 2), "open": len(our_positions), "hold_ms": int(elapsed_ms)})

                    # Max hold logic (Emergency Exit)
                    if elapsed_ms >= self.cfg.max_hold_ms:
                        if total_profit >= 0:
                            closed = self._close_all(our_positions)
                            self.log("warning", "[XAU] Max hold reached (>=0) -> closed all", {"profit": round(total_profit, 2)})
                            break

                        if elapsed_ms >= (self.cfg.max_hold_ms + self.cfg.grace_hold_ms):
                            closed = self._close_all(our_positions)
                            self.log("warning", "[XAU] Max hold + grace reached -> closed all", {"profit": round(total_profit, 2)})
                            self._cooldown_until = datetime.now() + timedelta(milliseconds=int(self.cfg.cooldown_after_loss_ms))
                            break

                    await asyncio.sleep(self.cfg.poll_ms / 1000.0)

            # Cooldown between cycles
            await asyncio.sleep(self.cfg.cooldown_ms / 1000.0)


