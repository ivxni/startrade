"""
Trading Sessions Configuration
Defines optimal trading hours for each currency pair
"""

from datetime import datetime, time
from typing import Dict, List, Tuple

# Trading sessions (GMT time)
SESSIONS = {
    'ASIAN': {'start': time(0, 0), 'end': time(9, 0)},    # 00:00-09:00 GMT
    'EUROPEAN': {'start': time(8, 0), 'end': time(17, 0)},  # 08:00-17:00 GMT
    # NOTE: Forex markets remain open and tradable well past 22:00 UTC.
    # We extend to 23:59 UTC to avoid a false "NO_ACTIVE_SESSION" gap (22:00-00:00 UTC),
    # which was blocking all trades for users trading late evening local time.
    'US': {'start': time(13, 0), 'end': time(23, 59)},      # 13:00-23:59 GMT
}

# Overlap sessions (highest volatility)
OVERLAPS = {
    'ASIA_EUROPE': {'start': time(8, 0), 'end': time(9, 0)},    # 08:00-09:00 GMT
    'EUROPE_US': {'start': time(13, 0), 'end': time(17, 0)},    # 13:00-17:00 GMT
}

# Best trading sessions for each symbol
SYMBOL_SESSIONS = {
    # EUR pairs - Best in European + US sessions
    'EURUSD': ['EUROPEAN', 'US', 'EUROPE_US'],  # Most liquid pair, trades well in EU/US
    'EURGBP': ['EUROPEAN', 'EUROPE_US'],
    'EURJPY': ['EUROPEAN', 'ASIA_EUROPE'],
    'EURCHF': ['EUROPEAN'],
    'EURAUD': ['EUROPEAN', 'ASIAN'],
    'EURCAD': ['EUROPEAN', 'US', 'EUROPE_US'],
    'EURNZD': ['EUROPEAN', 'ASIAN'],
    
    # GBP pairs - Best in European + US sessions
    'GBPUSD': ['EUROPEAN', 'US', 'EUROPE_US'],  # Very volatile in EU/US
    'GBPJPY': ['EUROPEAN', 'ASIA_EUROPE'],
    'GBPAUD': ['EUROPEAN', 'ASIAN'],
    'GBPCAD': ['EUROPEAN', 'US', 'EUROPE_US'],
    'GBPCHF': ['EUROPEAN'],
    'GBPNZD': ['EUROPEAN', 'ASIAN'],
    
    # USD pairs - Best in US session
    'USDCAD': ['US', 'EUROPE_US'],              # Canadian news in US session
    'USDCHF': ['EUROPEAN', 'US', 'EUROPE_US'],
    
    # JPY pairs - Extended sessions for more trading opportunities
    'USDJPY': ['ASIAN', 'ASIA_EUROPE', 'EUROPEAN', 'US', 'EUROPE_US'],  # Trade in ALL major sessions
    'EURJPY': ['ASIAN', 'ASIA_EUROPE', 'EUROPEAN', 'EUROPE_US'],
    'GBPJPY': ['ASIAN', 'ASIA_EUROPE', 'EUROPEAN', 'EUROPE_US'],
    'AUDJPY': ['ASIAN', 'EUROPEAN', 'US', 'EUROPE_US'],
    'NZDJPY': ['ASIAN', 'EUROPEAN', 'US', 'EUROPE_US'],
    'CADJPY': ['ASIAN', 'US', 'EUROPE_US'],
    'CHFJPY': ['ASIAN', 'EUROPEAN', 'US'],
    
    # AUD pairs - Extended sessions for more trading opportunities
    'AUDUSD': ['ASIAN', 'ASIA_EUROPE', 'EUROPEAN', 'US', 'EUROPE_US'],  # Also good in EU overlap
    'AUDNZD': ['ASIAN', 'EUROPEAN'],
    'AUDCAD': ['ASIAN', 'US', 'EUROPE_US'],
    'AUDCHF': ['ASIAN', 'EUROPEAN'],
    
    # NZD pairs - Extended sessions for more trading opportunities
    'NZDUSD': ['ASIAN', 'ASIA_EUROPE', 'EUROPEAN', 'US', 'EUROPE_US'],  # Also good in EU overlap
    'NZDCAD': ['ASIAN', 'US', 'EUROPE_US'],
    'NZDCHF': ['ASIAN', 'EUROPEAN'],
    
    # CAD pairs - Best in US session
    'USDCAD': ['US', 'EUROPE_US', 'EUROPEAN'],
    'CADCHF': ['EUROPEAN', 'US'],
    'CADJPY': ['ASIAN', 'US'],
    
    # CHF pairs - Best in European session
    'USDCHF': ['EUROPEAN', 'EUROPE_US', 'US'],
    'EURCHF': ['EUROPEAN', 'US'],
    'GBPCHF': ['EUROPEAN', 'US'],
    
    # Gold - Trades 24/7 but best volatility in EU/US
    'XAUUSD': ['EUROPEAN', 'US', 'EUROPE_US'],
}


def get_current_session() -> List[str]:
    """
    Get currently active trading session(s)
    Returns list of active sessions (can be multiple during overlaps)
    """
    now = datetime.utcnow().time()
    active_sessions = []
    
    # Check main sessions
    for session_name, times in SESSIONS.items():
        if is_time_in_range(now, times['start'], times['end']):
            active_sessions.append(session_name)
    
    # Check overlap sessions
    for overlap_name, times in OVERLAPS.items():
        if is_time_in_range(now, times['start'], times['end']):
            active_sessions.append(overlap_name)
    
    return active_sessions


def is_time_in_range(check_time: time, start: time, end: time) -> bool:
    """Check if time is within range (handles midnight crossover)"""
    if start <= end:
        return start <= check_time <= end
    else:  # Crosses midnight
        return check_time >= start or check_time <= end


def is_optimal_time_for_symbol(symbol: str) -> Tuple[bool, str]:
    """
    Check if current time is optimal for trading this symbol
    
    Returns:
        (is_optimal, reason)
    """
    # Normalize symbol (remove any suffixes)
    # This handles EURUSDp, EURUSD.r, EURUSDm, etc.
    symbol_clean = symbol.upper()
    for suffix in ['P', '.R', 'M', '.PRO', '.ECN', '.RAW']:
        if symbol_clean.endswith(suffix):
            symbol_clean = symbol_clean[:-len(suffix)]
            break
    
    # Also strip generic dots or dashes if still present
    symbol_clean = symbol_clean.replace('.', '').replace('-', '')
    
    # Get symbol's optimal sessions
    optimal_sessions = SYMBOL_SESSIONS.get(symbol_clean, None)
    
    # If symbol not found, allow trading (neutral)
    if optimal_sessions is None:
        return True, "UNKNOWN_SYMBOL"
    
    # Get current active sessions
    current_sessions = get_current_session()
    
    if not current_sessions:
        return False, "NO_ACTIVE_SESSION"
    
    # Check if any current session is optimal for this symbol
    for session in current_sessions:
        if session in optimal_sessions:
            return True, f"{session}_SESSION"
    
    # Not optimal time
    return False, f"INACTIVE_SESSION (optimal: {', '.join(optimal_sessions)})"


def get_symbol_priority(symbol: str) -> int:
    """
    Get trading priority for symbol based on current time
    Higher number = higher priority
    
    Returns:
        0-10 (0 = don't trade, 10 = highest priority)
    """
    is_optimal, reason = is_optimal_time_for_symbol(symbol)
    
    if not is_optimal:
        return 0  # Don't trade
    
    # Overlap sessions get highest priority (most volatile)
    # (Do NOT use '_' in reason; all reasons contain underscores)
    if reason.startswith('ASIA_EUROPE_SESSION') or reason.startswith('EUROPE_US_SESSION'):
        return 10
    
    # Regular sessions
    if 'ASIAN' in reason:
        return 7
    elif 'EUROPEAN' in reason:
        return 8
    elif 'US' in reason:
        return 8
    
    return 5  # Default


def get_active_symbols(all_symbols: List[str]) -> List[str]:
    """
    Filter symbols to only those optimal for current trading session
    
    Args:
        all_symbols: List of all available symbols
        
    Returns:
        List of symbols that should be traded now
    """
    active = []
    
    for symbol in all_symbols:
        is_optimal, reason = is_optimal_time_for_symbol(symbol)
        if is_optimal:
            active.append(symbol)
    
    return active


if __name__ == "__main__":
    # Test current session
    print("="*80)
    print("TRADING SESSIONS TEST")
    print("="*80)
    print(f"\nCurrent UTC Time: {datetime.utcnow().strftime('%H:%M:%S')}")
    print(f"Active Sessions: {', '.join(get_current_session())}")
    
    print("\n" + "="*80)
    print("SYMBOL ANALYSIS")
    print("="*80)
    
    test_symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'NZDUSD', 'USDCAD', 'XAUUSD']
    
    for symbol in test_symbols:
        is_optimal, reason = is_optimal_time_for_symbol(symbol)
        priority = get_symbol_priority(symbol)
        status = "[OK] TRADE NOW" if is_optimal else "[PAUSE]  WAIT"
        
        print(f"{symbol:10s} {status:15s} Priority: {priority}/10 | {reason}")
    
    print("\n" + "="*80)
    active_symbols = get_active_symbols(test_symbols)
    print(f"Active Symbols Now: {', '.join(active_symbols) if active_symbols else 'NONE'}")
    print("="*80)

