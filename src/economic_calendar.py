"""
ECONOMIC CALENDAR INTEGRATION
Fetches and filters high-impact economic events to avoid trading during volatile periods.

Data Sources:
- Forex Factory Calendar (free)
- Investing.com Calendar (fallback)

High-Impact Events to Avoid:
- NFP (Non-Farm Payrolls)
- FOMC (Federal Reserve Meetings)
- CPI (Consumer Price Index)
- GDP Reports
- Central Bank Decisions
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import os
from utils import TradingLogger


class EconomicCalendar:
    """
    Fetches and manages economic calendar events.
    Filters trades based on high-impact events.
    """
    
    def __init__(self, cache_hours: int = 6):
        """
        Initialize Economic Calendar
        
        Args:
            cache_hours: How long to cache calendar data (default: 6 hours)
        """
        self.logger = TradingLogger("economic_calendar").get_logger()
        self.cache_hours = cache_hours
        self.cache_file = "data/economic_calendar_cache.json"
        
        # High-impact events to avoid trading around
        self.high_impact_events = [
            'NFP', 'Non-Farm', 'Payrolls',
            'FOMC', 'Federal Reserve', 'Interest Rate Decision',
            'CPI', 'Consumer Price',
            'GDP', 'Gross Domestic',
            'ECB', 'European Central Bank',
            'BOJ', 'Bank of Japan',
            'Unemployment Rate',
            'Retail Sales',
            'PMI', 'Manufacturing',
            'Trade Balance'
        ]
        
        # Time buffer around events (don't trade X minutes before/after)
        self.event_buffer_minutes = 60  # 1 hour before/after
        
    def fetch_calendar(self, days_ahead: int = 7) -> List[Dict]:
        """
        Fetch economic calendar events
        
        Args:
            days_ahead: Number of days to fetch ahead
            
        Returns:
            List of event dictionaries
        """
        # Check cache first
        cached_events = self._load_cache()
        if cached_events is not None:
            self.logger.info(f"Using cached calendar data ({len(cached_events)} events)")
            return cached_events
        
        self.logger.info("Fetching fresh economic calendar data...")
        
        try:
            # Try Forex Factory first (primary source)
            events = self._fetch_forexfactory()
            
            if not events:
                self.logger.warning("Forex Factory failed, trying fallback...")
                events = self._fetch_investing_com()
            
            if events:
                # Cache the events
                self._save_cache(events)
                self.logger.info(f"Fetched {len(events)} calendar events")
                return events
            else:
                self.logger.warning("No calendar events fetched from any source")
                return []
                
        except Exception as e:
            self.logger.error(f"Error fetching calendar: {e}")
            return []
    
    def _fetch_forexfactory(self) -> List[Dict]:
        """
        Fetch calendar from Forex Factory
        
        Returns:
            List of events
        """
        try:
            url = "https://www.forexfactory.com/calendar"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                self.logger.error(f"Forex Factory returned status {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            events = []
            current_date = datetime.now().date()
            
            # Parse calendar table
            rows = soup.find_all('tr', class_='calendar__row')
            
            for row in rows:
                try:
                    # Get impact level
                    impact_span = row.find('td', class_='calendar__impact')
                    if not impact_span:
                        continue
                    
                    impact_class = impact_span.find('span')['class']
                    impact = 'high' if 'icon--ff-impact-red' in impact_class else \
                            'medium' if 'icon--ff-impact-ora' in impact_class else 'low'
                    
                    # Only care about high impact
                    if impact != 'high':
                        continue
                    
                    # Get event name
                    event_span = row.find('td', class_='calendar__event')
                    if not event_span:
                        continue
                    event_name = event_span.get_text(strip=True)
                    
                    # Get time
                    time_span = row.find('td', class_='calendar__time')
                    if not time_span:
                        continue
                    time_str = time_span.get_text(strip=True)
                    
                    # Get currency
                    currency_span = row.find('td', class_='calendar__currency')
                    currency = currency_span.get_text(strip=True) if currency_span else 'N/A'
                    
                    # Parse datetime (simplified - assumes today)
                    try:
                        if time_str and time_str != 'All Day':
                            event_time = datetime.strptime(time_str, '%I:%M%p').time()
                            event_datetime = datetime.combine(current_date, event_time)
                        else:
                            event_datetime = datetime.combine(current_date, datetime.min.time())
                    except:
                        continue
                    
                    events.append({
                        'datetime': event_datetime,
                        'event': event_name,
                        'currency': currency,
                        'impact': impact
                    })
                    
                except Exception as e:
                    continue
            
            return events
            
        except Exception as e:
            self.logger.error(f"Error fetching from Forex Factory: {e}")
            return []
    
    def _fetch_investing_com(self) -> List[Dict]:
        """
        Fetch calendar from Investing.com (fallback)
        
        Returns:
            List of events
        """
        # Simplified implementation - would need proper API or scraping
        self.logger.warning("Investing.com fetcher not fully implemented yet")
        return []
    
    def is_safe_to_trade(self, symbol: str, check_time: Optional[datetime] = None) -> tuple[bool, str]:
        """
        Check if it's safe to trade based on economic calendar
        
        Args:
            symbol: Trading symbol (e.g., 'EURUSD')
            check_time: Time to check (default: now)
            
        Returns:
            Tuple of (is_safe, reason)
        """
        if check_time is None:
            check_time = datetime.now()
        
        # Get calendar events
        events = self.fetch_calendar()
        
        if not events:
            # If we can't fetch calendar, allow trading (fail-safe)
            return True, "No calendar data available"
        
        # Extract currency from symbol (e.g., EURUSD -> EUR, USD)
        if len(symbol) >= 6:
            currency1 = symbol[:3]
            currency2 = symbol[3:6]
        else:
            return True, "Unknown symbol format"
        
        # Check for upcoming high-impact events
        buffer = timedelta(minutes=self.event_buffer_minutes)
        
        for event in events:
            event_time = event['datetime']
            
            # Check if event is within buffer window
            if check_time - buffer <= event_time <= check_time + buffer:
                # Check if event affects our currencies
                event_currency = event.get('currency', '')
                
                if event_currency in [currency1, currency2]:
                    # Check if it's a high-impact event
                    event_name = event.get('event', '').lower()
                    
                    for high_impact in self.high_impact_events:
                        if high_impact.lower() in event_name:
                            minutes_until = int((event_time - check_time).total_seconds() / 60)
                            
                            return False, f"High-impact event in {minutes_until}min: {event['event']}"
        
        return True, "No major events upcoming"
    
    def get_upcoming_events(self, hours_ahead: int = 24) -> List[Dict]:
        """
        Get upcoming high-impact events
        
        Args:
            hours_ahead: How many hours to look ahead
            
        Returns:
            List of upcoming events
        """
        events = self.fetch_calendar()
        
        now = datetime.now()
        cutoff = now + timedelta(hours=hours_ahead)
        
        upcoming = [
            event for event in events
            if now <= event['datetime'] <= cutoff
            and event['impact'] == 'high'
        ]
        
        return sorted(upcoming, key=lambda x: x['datetime'])
    
    def _load_cache(self) -> Optional[List[Dict]]:
        """Load cached calendar data if still valid"""
        try:
            if not os.path.exists(self.cache_file):
                return None
            
            with open(self.cache_file, 'r') as f:
                cache = json.load(f)
            
            cache_time = datetime.fromisoformat(cache['timestamp'])
            
            # Check if cache is still valid
            if datetime.now() - cache_time < timedelta(hours=self.cache_hours):
                # Convert datetime strings back to datetime objects
                events = cache['events']
                for event in events:
                    event['datetime'] = datetime.fromisoformat(event['datetime'])
                
                return events
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error loading cache: {e}")
            return None
    
    def _save_cache(self, events: List[Dict]):
        """Save calendar data to cache"""
        try:
            # Convert datetime objects to strings for JSON
            events_serializable = []
            for event in events:
                event_copy = event.copy()
                event_copy['datetime'] = event['datetime'].isoformat()
                events_serializable.append(event_copy)
            
            cache = {
                'timestamp': datetime.now().isoformat(),
                'events': events_serializable
            }
            
            os.makedirs('data', exist_ok=True)
            
            with open(self.cache_file, 'w') as f:
                json.dump(cache, f, indent=2)
            
            self.logger.debug(f"Saved {len(events)} events to cache")
            
        except Exception as e:
            self.logger.error(f"Error saving cache: {e}")


if __name__ == "__main__":
    """Test economic calendar"""
    print("="*80)
    print("TESTING ECONOMIC CALENDAR")
    print("="*80)
    
    calendar = EconomicCalendar()
    
    # Fetch events
    print("\n[1/3] Fetching calendar events...")
    events = calendar.fetch_calendar()
    
    if events:
        print(f"  [OK] Fetched {len(events)} events")
        
        # Show upcoming high-impact events
        print("\n[2/3] Upcoming high-impact events (next 24h):")
        upcoming = calendar.get_upcoming_events(hours_ahead=24)
        
        if upcoming:
            for event in upcoming:
                print(f"  - {event['datetime'].strftime('%Y-%m-%d %H:%M')} | "
                      f"{event['currency']} | {event['event']}")
        else:
            print("  No high-impact events in next 24 hours")
        
        # Test trade filter
        print("\n[3/3] Testing trade filter for EURUSD...")
        safe, reason = calendar.is_safe_to_trade('EURUSD')
        
        if safe:
            print(f"  [OK] Safe to trade: {reason}")
        else:
            print(f"  [WARNING] NOT safe to trade: {reason}")
    else:
        print("  [ERROR] Failed to fetch events")
    
    print("\n" + "="*80)

