"""
Economic Calendar — high-impact events that the bot should avoid.

For backtest: events are hardcoded for 2024 (the only year we have OHLCV
data for). For live trading later this should be replaced with a live
fetcher (Finnhub, ForexFactory, Investing.com).

Why hardcoded: it makes backtests reproducible and removes API dependencies.
Live mode is a separate concern (Phase 4 live extension).

The events here are the headline US + EUR macro releases — historically
responsible for >80% of intraday EUR/USD volatility spikes.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

import pandas as pd


@dataclass(frozen=True)
class EconomicEvent:
    timestamp: pd.Timestamp  # UTC
    currency: str            # "USD" / "EUR"
    name: str
    impact: str              # "high" / "medium"


# ---------- 2024 high-impact event calendar (UTC) ----------
#
# USD: NFP (1st Fri 13:30), FOMC (rate decisions 19:00), CPI (mid-month 13:30)
# EUR: ECB rate decisions + press conference (12:15 / 12:45)
#
# Times are when the release HITS the wire. Volatility window is +/- N hours.

_USD_NFP_2024 = [
    "2024-01-05 13:30", "2024-02-02 13:30", "2024-03-08 13:30", "2024-04-05 13:30",
    "2024-05-03 13:30", "2024-06-07 13:30", "2024-07-05 13:30", "2024-08-02 13:30",
    "2024-09-06 13:30", "2024-10-04 13:30", "2024-11-01 13:30", "2024-12-06 13:30",
]

_USD_FOMC_2024 = [
    "2024-01-31 19:00", "2024-03-20 18:00", "2024-05-01 18:00", "2024-06-12 18:00",
    "2024-07-31 18:00", "2024-09-18 18:00", "2024-11-07 19:00", "2024-12-18 19:00",
]

_USD_CPI_2024 = [
    "2024-01-11 13:30", "2024-02-13 13:30", "2024-03-12 12:30", "2024-04-10 12:30",
    "2024-05-15 12:30", "2024-06-12 12:30", "2024-07-11 12:30", "2024-08-14 12:30",
    "2024-09-11 12:30", "2024-10-10 12:30", "2024-11-13 13:30", "2024-12-11 13:30",
]

_EUR_ECB_2024 = [
    "2024-01-25 13:15", "2024-03-07 13:15", "2024-04-11 12:15", "2024-06-06 12:15",
    "2024-07-18 12:15", "2024-09-12 12:15", "2024-10-17 12:15", "2024-12-12 13:15",
]


def _build_events() -> list[EconomicEvent]:
    events: list[EconomicEvent] = []
    for ts in _USD_NFP_2024:
        events.append(EconomicEvent(pd.Timestamp(ts, tz="UTC"), "USD", "NFP", "high"))
    for ts in _USD_FOMC_2024:
        events.append(EconomicEvent(pd.Timestamp(ts, tz="UTC"), "USD", "FOMC", "high"))
    for ts in _USD_CPI_2024:
        events.append(EconomicEvent(pd.Timestamp(ts, tz="UTC"), "USD", "CPI", "high"))
    for ts in _EUR_ECB_2024:
        events.append(EconomicEvent(pd.Timestamp(ts, tz="UTC"), "EUR", "ECB", "high"))
    return sorted(events, key=lambda e: e.timestamp)


_EVENTS_2024: list[EconomicEvent] = _build_events()


class KnownEventsCalendar:
    """
    Calendar of known high-impact macro events (hardcoded for 2024).

    `relevant_currencies` defaults to the currencies in the pair symbol:
    for "EURUSD" we care about both EUR and USD events.
    """

    def __init__(self, events: Iterable[EconomicEvent] = _EVENTS_2024):
        self._events: list[EconomicEvent] = sorted(events, key=lambda e: e.timestamp)

    def to_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(
            [(e.timestamp, e.currency, e.name, e.impact) for e in self._events],
            columns=["timestamp", "currency", "name", "impact"],
        )

    @staticmethod
    def currencies_for_symbol(symbol: str) -> set[str]:
        s = symbol.upper().replace("/", "")
        if len(s) >= 6:
            return {s[:3], s[3:6]}
        return set()

    def is_event_imminent(
        self,
        ts: pd.Timestamp,
        symbol: str,
        hours_before: float = 2.0,
        hours_after: float = 2.0,
        min_impact: str = "high",
    ) -> bool:
        """True if any relevant event is within the window around `ts`."""
        if ts.tzinfo is None:
            ts = ts.tz_localize("UTC")
        currencies = self.currencies_for_symbol(symbol)
        impacts_allowed = {"high"} if min_impact == "high" else {"high", "medium"}
        for e in self._events:
            if e.currency not in currencies or e.impact not in impacts_allowed:
                continue
            window_start = e.timestamp - timedelta(hours=hours_before)
            window_end = e.timestamp + timedelta(hours=hours_after)
            if window_start <= ts <= window_end:
                return True
        return False

    def imminent_mask(
        self,
        index: pd.DatetimeIndex,
        symbol: str,
        hours_before: float = 2.0,
        hours_after: float = 2.0,
        min_impact: str = "high",
    ) -> pd.Series:
        """Vectorized: bool series, True for timestamps near any high-impact event."""
        if index.tz is None:
            index_utc = index.tz_localize("UTC")
        else:
            index_utc = index.tz_convert("UTC")

        currencies = self.currencies_for_symbol(symbol)
        impacts_allowed = {"high"} if min_impact == "high" else {"high", "medium"}

        mask = pd.Series(False, index=index)
        for e in self._events:
            if e.currency not in currencies or e.impact not in impacts_allowed:
                continue
            window_start = e.timestamp - timedelta(hours=hours_before)
            window_end = e.timestamp + timedelta(hours=hours_after)
            in_window = (index_utc >= window_start) & (index_utc <= window_end)
            mask = mask | pd.Series(in_window, index=index)
        return mask
