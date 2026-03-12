"""
News/Event Filter
=================
Prevents trading during high-impact news events
Data sources:
- Forex Factory Economic Calendar
- Investing.com Calendar
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import json
from bs4 import BeautifulSoup


class NewsFilter:
    """
    Filters trading signals based on upcoming high-impact news events
    """
    
    def __init__(self):
        """Initialize news filter"""
        self.news_cache = {}  # {date: [events]}
        self.cache_expires = None
        self.high_impact_keywords = [
            'NFP', 'Non-Farm', 'Interest Rate', 'FOMC', 'ECB', 'Fed', 
            'GDP', 'CPI', 'Employment', 'Retail Sales', 'Central Bank',
            'Policy Meeting', 'Rate Decision', 'Unemployment', 'Inflation'
        ]
        
        # Symbol to currency mapping
        self.symbol_currencies = {
            'EURUSD': ['EUR', 'USD'],
            'GBPUSD': ['GBP', 'USD'],
            'USDJPY': ['USD', 'JPY'],
            'AUDUSD': ['AUD', 'USD'],
            'USDCAD': ['USD', 'CAD'],
            'NZDUSD': ['NZD', 'USD'],
            'USDCHF': ['USD', 'CHF'],
        }
        
        print("[NEWS FILTER] Initialized")
        print(f"   Monitoring {len(self.high_impact_keywords)} high-impact event types")
    
    def can_trade(self, symbol: str, minutes_before: int = 30, minutes_after: int = 30) -> Tuple[bool, Optional[str]]:
        """
        Synchronous wrapper for is_safe_to_trade
        Check if it's safe to trade this symbol based on upcoming news
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            minutes_before: Don't trade X minutes before news
            minutes_after: Don't trade X minutes after news
            
        Returns:
            (can_trade, reason) - True if safe to trade, reason if not
        """
        try:
            # Get relevant currencies for this symbol
            currencies = self.symbol_currencies.get(symbol, [])
            if not currencies:
                return True, None  # Unknown symbol, allow trading
            
            # For simplicity, check cached events synchronously
            today_key = datetime.utcnow().strftime('%Y-%m-%d')
            
            if today_key not in self.news_cache:
                # No cached events, allow trading
                return True, None
            
            events = self.news_cache[today_key]
            now = datetime.utcnow()
            
            for event in events:
                # Check if event affects any of our currencies
                if event['currency'] not in currencies:
                    continue
                    
                event_time = event['time']
                time_until_event = (event_time - now).total_seconds() / 60  # Minutes
                
                # Check if we're too close to the event
                if -minutes_after <= time_until_event <= minutes_before:
                    reason = f"{event['currency']} {event['title']} in {int(time_until_event)} min"
                    return False, reason
            
            return True, None
            
        except Exception as e:
            print(f"[NEWS FILTER] can_trade error: {e}")
            # On error, allow trading (fail-safe)
            return True, None
    
    def get_upcoming_events(self, hours: int = 2, currencies: List[str] = None) -> List[Dict]:
        """
        Synchronous method to get upcoming events
        
        Args:
            hours: How many hours ahead to look
            currencies: List of currency codes (optional)
            
        Returns:
            List of cached events (empty if none cached)
        """
        try:
            today_key = datetime.utcnow().strftime('%Y-%m-%d')
            
            if today_key not in self.news_cache:
                return []
            
            events = self.news_cache[today_key]
            now = datetime.utcnow()
            cutoff_time = now + timedelta(hours=hours)
            
            relevant_events = []
            for event in events:
                event_time = event['time']
                if now <= event_time <= cutoff_time:
                    if currencies is None or event['currency'] in currencies:
                        relevant_events.append(event)
            
            return relevant_events
            
        except Exception as e:
            print(f"[NEWS FILTER] get_upcoming_events error: {e}")
            return []
    
    def print_json_log(self, level: str, message: str, data: dict = None):
        """Print JSON-formatted log"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message,
        }
        if data:
            log_entry["data"] = data
        print(json.dumps(log_entry), flush=True)
    
    async def is_safe_to_trade(self, symbol: str, minutes_before: int = 30, minutes_after: int = 30) -> Tuple[bool, Optional[str]]:
        """
        Check if it's safe to trade this symbol based on upcoming news
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            minutes_before: Don't trade X minutes before news
            minutes_after: Don't trade X minutes after news
            
        Returns:
            (is_safe, reason)
        """
        try:
            # Get relevant currencies for this symbol
            currencies = self.symbol_currencies.get(symbol, [])
            if not currencies:
                return True, None  # Unknown symbol, allow trading
            
            # Get upcoming news events
            events = await self.get_upcoming_events_async(currencies)
            
            if not events:
                return True, None  # No high-impact events, safe to trade
            
            now = datetime.utcnow()
            
            for event in events:
                event_time = event['time']
                time_until_event = (event_time - now).total_seconds() / 60  # Minutes
                
                # Check if we're too close to the event
                if -minutes_after <= time_until_event <= minutes_before:
                    reason = f"{event['currency']} {event['title']} in {int(time_until_event)} min"
                    return False, reason
            
            return True, None
            
        except Exception as e:
            print(f"[NEWS FILTER] Error: {e}")
            # On error, allow trading (fail-safe)
            return True, None
    
    async def get_upcoming_events_async(self, currencies: List[str], hours_ahead: int = 2) -> List[Dict]:
        """
        ASYNC version - Get upcoming high-impact news events for specific currencies
        
        Args:
            currencies: List of currency codes (e.g., ['EUR', 'USD'])
            hours_ahead: How many hours ahead to look
            
        Returns:
            List of event dicts with 'time', 'currency', 'title', 'impact'
        """
        try:
            # Check cache first
            today_key = datetime.utcnow().strftime('%Y-%m-%d')
            
            if today_key in self.news_cache and self.cache_expires and datetime.utcnow() < self.cache_expires:
                cached_events = self.news_cache[today_key]
            else:
                # Fetch from Forex Factory
                cached_events = await self._fetch_forex_factory_events()
                self.news_cache[today_key] = cached_events
                self.cache_expires = datetime.utcnow() + timedelta(hours=1)  # Cache for 1 hour
            
            # Filter by currencies and time window
            now = datetime.utcnow()
            cutoff_time = now + timedelta(hours=hours_ahead)
            
            relevant_events = []
            for event in cached_events:
                # Check if event affects any of our currencies
                if event['currency'] in currencies:
                    # Check if event is in our time window
                    event_time = event['time']
                    if now <= event_time <= cutoff_time:
                        relevant_events.append(event)
            
            return relevant_events
            
        except Exception as e:
            print(f"[NEWS FILTER] Error fetching events: {e}")
            return []
    
    async def _fetch_forex_factory_events(self) -> List[Dict]:
        """
        Fetch today's high-impact events from Forex Factory calendar
        
        Returns:
            List of event dicts
        """
        try:
            # Forex Factory Calendar URL (today)
            url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
            
            # Make request
            response = requests.get(url, timeout=10)
            
            if response.status_code != 200:
                print(f"[NEWS FILTER] Forex Factory returned {response.status_code}")
                return []
            
            data = response.json()
            
            events = []
            today = datetime.utcnow().date()
            
            for item in data:
                try:
                    # Only high-impact events
                    if item.get('impact', '').lower() != 'high':
                        continue
                    
                    # Parse date/time
                    date_str = item.get('date', '')
                    time_str = item.get('time', '')
                    
                    if not date_str or not time_str:
                        continue
                    
                    # Parse datetime (Forex Factory uses format: "2025-11-30 08:30am")
                    datetime_str = f"{date_str} {time_str}"
                    event_time = datetime.strptime(datetime_str, "%Y-%m-%d %I:%M%p")
                    
                    # Only include today's and tomorrow's events
                    if event_time.date() < today or event_time.date() > today + timedelta(days=1):
                        continue
                    
                    # Check if title contains high-impact keywords
                    title = item.get('title', '')
                    is_high_impact = any(keyword.lower() in title.lower() for keyword in self.high_impact_keywords)
                    
                    if is_high_impact:
                        events.append({
                            'time': event_time,
                            'currency': item.get('country', ''),
                            'title': title,
                            'impact': 'high'
                        })
                    
                except Exception as e:
                    continue  # Skip malformed events
            
            self.print_json_log("info", f"[NEWS] Loaded {len(events)} high-impact news events", {
                "count": len(events),
                "next_24h": len([e for e in events if e['time'] <= datetime.utcnow() + timedelta(days=1)])
            })
            
            return events
            
        except Exception as e:
            print(f"[NEWS FILTER] Error fetching Forex Factory: {e}")
            # Fallback: Return manual list of common events for today
            return self._get_fallback_events()
    
    def _get_fallback_events(self) -> List[Dict]:
        """
        Fallback: Return a list of common scheduled events
        This is used when we can't fetch from Forex Factory
        """
        today = datetime.utcnow()
        
        # Common scheduled events (adjust dates as needed)
        common_events = []
        
        # NFP (First Friday of month at 13:30 UTC)
        if today.weekday() == 4:  # Friday
            if 1 <= today.day <= 7:  # First week
                nfp_time = today.replace(hour=13, minute=30, second=0, microsecond=0)
                if today < nfp_time:
                    common_events.append({
                        'time': nfp_time,
                        'currency': 'USD',
                        'title': 'Non-Farm Payrolls',
                        'impact': 'high'
                    })
        
        # FOMC (typically 18:00 UTC on Wednesday, 8 times per year)
        # ECB Rate Decision (typically 11:45 UTC on Thursday, 8 times per year)
        # GDP releases (typically end of quarter)
        # CPI releases (typically mid-month)
        
        return common_events
    
    async def get_news_summary(self) -> str:
        """Get a summary of upcoming high-impact news"""
        try:
            # Get all major currencies
            all_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'NZD', 'CHF']
            events = await self.get_upcoming_events_async(all_currencies, hours_ahead=24)
            
            if not events:
                return "No high-impact news in next 24 hours"
            
            # Sort by time
            events.sort(key=lambda x: x['time'])
            
            summary = f"Upcoming high-impact news ({len(events)} events):\n"
            for event in events[:5]:  # Show first 5
                time_str = event['time'].strftime("%H:%M UTC")
                summary += f"  {time_str} - {event['currency']}: {event['title']}\n"
            
            return summary
            
        except Exception as e:
            return f"Error fetching news: {e}"


# Simple test function
async def test_news_filter():
    """Test the news filter"""
    print("\n" + "="*80)
    print("TESTING NEWS FILTER")
    print("="*80 + "\n")
    
    filter = NewsFilter()
    
    # Test summary
    summary = await filter.get_news_summary()
    print(summary)
    
    # Test safety check for different symbols
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    print("\n" + "="*80)
    print("SAFETY CHECKS")
    print("="*80 + "\n")
    
    for symbol in symbols:
        is_safe, reason = await filter.is_safe_to_trade(symbol)
        status = "[OK] SAFE" if is_safe else f"[WARNING] BLOCKED: {reason}"
        print(f"{symbol}: {status}")
    
    print("\n" + "="*80)


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_news_filter())

