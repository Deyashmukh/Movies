#!/usr/bin/env python3
"""
Live Flight Status Checker
Uses publicly available APIs and web sources to get real-time flight data
"""

import requests
import json
from datetime import datetime
from typing import Optional, Dict
import sys


class LiveFlightChecker:
    """Check live flight status from multiple sources"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def check_flightradar24(self, flight_number: str) -> Optional[Dict]:
        """
        Check flight status from FlightRadar24 public API
        Note: This uses their public endpoints
        """
        try:
            # FlightRadar24 search API
            search_url = "https://www.flightradar24.com/v1/search/web/find"
            params = {
                'query': flight_number,
                'limit': 10
            }

            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Look for live flight
            for result in data.get('results', []):
                if result.get('type') == 'live' and result.get('id'):
                    flight_id = result['id']
                    return self.get_flightradar24_details(flight_id)

            return None

        except Exception as e:
            print(f"FlightRadar24 error: {e}")
            return None

    def get_flightradar24_details(self, flight_id: str) -> Optional[Dict]:
        """Get detailed flight info from FlightRadar24"""
        try:
            url = f"https://data-live.flightradar24.com/clickhandler/?flight={flight_id}"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            if not data:
                return None

            # Parse the flight data
            flight_data = {
                'flight_number': data.get('identification', {}).get('number', {}).get('default'),
                'callsign': data.get('identification', {}).get('callsign'),
                'status': self.parse_status(data.get('status', {})),
                'aircraft': {
                    'model': data.get('aircraft', {}).get('model', {}).get('text'),
                    'registration': data.get('aircraft', {}).get('registration')
                },
                'airline': {
                    'name': data.get('airline', {}).get('name')
                },
                'airport': {
                    'origin': {
                        'code': data.get('airport', {}).get('origin', {}).get('code', {}).get('iata'),
                        'name': data.get('airport', {}).get('origin', {}).get('name'),
                        'timezone': data.get('airport', {}).get('origin', {}).get('timezone', {}).get('name')
                    },
                    'destination': {
                        'code': data.get('airport', {}).get('destination', {}).get('code', {}).get('iata'),
                        'name': data.get('airport', {}).get('destination', {}).get('name'),
                        'timezone': data.get('airport', {}).get('destination', {}).get('timezone', {}).get('name')
                    }
                },
                'time': {
                    'scheduled': {
                        'departure': data.get('time', {}).get('scheduled', {}).get('departure'),
                        'arrival': data.get('time', {}).get('scheduled', {}).get('arrival')
                    },
                    'real': {
                        'departure': data.get('time', {}).get('real', {}).get('departure'),
                        'arrival': data.get('time', {}).get('real', {}).get('arrival')
                    },
                    'estimated': {
                        'departure': data.get('time', {}).get('estimated', {}).get('departure'),
                        'arrival': data.get('time', {}).get('estimated', {}).get('arrival')
                    }
                },
                'trail': data.get('trail', []),
                'raw_data': data
            }

            return flight_data

        except Exception as e:
            print(f"Error getting FlightRadar24 details: {e}")
            return None

    def parse_status(self, status_data: Dict) -> str:
        """Parse flight status"""
        if not status_data:
            return "Unknown"

        text = status_data.get('text', '').lower()
        live = status_data.get('live', False)

        if live:
            return "In Flight"
        elif 'landed' in text:
            return "Landed"
        elif 'scheduled' in text:
            return "Scheduled"
        elif 'delayed' in text:
            return "Delayed"
        elif 'cancelled' in text:
            return "Cancelled"

        return text.title() or "Unknown"

    def check_aviationstack_free(self, flight_iata: str, api_key: str = None) -> Optional[Dict]:
        """
        Check using AviationStack free tier
        100 requests/month free
        """
        if not api_key:
            return None

        try:
            url = "http://api.aviationstack.com/v1/flights"
            params = {
                'access_key': api_key,
                'flight_iata': flight_iata
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('data'):
                return data['data'][0]

            return None

        except Exception as e:
            print(f"AviationStack error: {e}")
            return None

    def calculate_delay(self, scheduled_ts: int, actual_ts: int) -> int:
        """Calculate delay in minutes from Unix timestamps"""
        if not actual_ts or not scheduled_ts:
            return 0

        return int((actual_ts - scheduled_ts) / 60)

    def format_timestamp(self, timestamp: int) -> str:
        """Format Unix timestamp to readable date"""
        if not timestamp:
            return "N/A"

        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    def display_flight_info(self, flight_data: Dict):
        """Display formatted flight information"""
        if not flight_data:
            print("❌ No flight data available")
            return

        print("\n" + "="*80)
        print(f"✈️  Flight {flight_data.get('flight_number', 'Unknown')}")
        print("="*80)

        # Status
        status = flight_data.get('status', 'Unknown')
        status_emoji = {
            'Scheduled': '🕐',
            'In Flight': '✈️',
            'Landed': '🛬',
            'Delayed': '⚠️',
            'Cancelled': '🚫'
        }.get(status, '📊')

        print(f"\n{status_emoji}  Status: {status}")

        # Route
        origin = flight_data.get('airport', {}).get('origin', {})
        dest = flight_data.get('airport', {}).get('destination', {})

        print(f"\n📍 Route:")
        print(f"   {origin.get('name', 'Unknown')} ({origin.get('code', '???')})")
        print(f"   ↓")
        print(f"   {dest.get('name', 'Unknown')} ({dest.get('code', '???')})")

        # Times
        times = flight_data.get('time', {})
        scheduled = times.get('scheduled', {})
        real = times.get('real', {})
        estimated = times.get('estimated', {})

        print(f"\n🕐 Departure:")
        print(f"   Scheduled: {self.format_timestamp(scheduled.get('departure'))}")
        if real.get('departure'):
            print(f"   Actual:    {self.format_timestamp(real.get('departure'))}")
            delay = self.calculate_delay(scheduled.get('departure'), real.get('departure'))
            if delay > 0:
                print(f"   ⚠️  Delay: {delay} minutes")
        elif estimated.get('departure'):
            print(f"   Estimated: {self.format_timestamp(estimated.get('departure'))}")
            delay = self.calculate_delay(scheduled.get('departure'), estimated.get('departure'))
            if delay > 0:
                print(f"   ⚠️  Expected Delay: {delay} minutes")

        print(f"\n🕐 Arrival:")
        print(f"   Scheduled: {self.format_timestamp(scheduled.get('arrival'))}")
        if real.get('arrival'):
            print(f"   Actual:    {self.format_timestamp(real.get('arrival'))}")
            delay = self.calculate_delay(scheduled.get('arrival'), real.get('arrival'))
            if delay > 0:
                print(f"   ⚠️  Delay: {delay} minutes")
        elif estimated.get('arrival'):
            print(f"   Estimated: {self.format_timestamp(estimated.get('arrival'))}")
            delay = self.calculate_delay(scheduled.get('arrival'), estimated.get('arrival'))
            if delay > 0:
                print(f"   ⚠️  Expected Delay: {delay} minutes")

        # Aircraft info
        aircraft = flight_data.get('aircraft', {})
        if aircraft.get('model'):
            print(f"\n✈️  Aircraft: {aircraft.get('model')} ({aircraft.get('registration', 'N/A')})")

        # Airline
        airline = flight_data.get('airline', {})
        if airline.get('name'):
            print(f"🏢 Airline: {airline.get('name')}")

        print("\n" + "="*80)

    def check_flight(self, flight_number: str, api_key: str = None) -> Optional[Dict]:
        """
        Check flight status from available sources

        Args:
            flight_number: Flight number (e.g., "TK4751")
            api_key: Optional AviationStack API key

        Returns:
            Flight data dictionary or None
        """
        print(f"🔍 Searching for flight {flight_number}...")

        # Try FlightRadar24 first (free, no API key needed)
        flight_data = self.check_flightradar24(flight_number)

        # Try AviationStack if we have an API key
        if not flight_data and api_key:
            print("   Trying AviationStack...")
            flight_data = self.check_aviationstack_free(flight_number, api_key)

        return flight_data


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Check live flight status',
        epilog='Example: python3 live_flight_checker.py TK4751'
    )
    parser.add_argument('flight_number', help='Flight number (e.g., TK4751)')
    parser.add_argument('--api-key', help='AviationStack API key (optional)')
    parser.add_argument('--json', action='store_true', help='Output as JSON')

    args = parser.parse_args()

    checker = LiveFlightChecker()
    flight_data = checker.check_flight(args.flight_number, args.api_key)

    if flight_data:
        if args.json:
            print(json.dumps(flight_data, indent=2))
        else:
            checker.display_flight_info(flight_data)
    else:
        print(f"❌ Could not find flight {args.flight_number}")
        print("\nTips:")
        print("  - Make sure the flight number is correct (e.g., TK4751, not TK 4751)")
        print("  - The flight might not be in the system yet (check closer to departure)")
        print("  - Try adding an AviationStack API key with --api-key")
        sys.exit(1)


if __name__ == "__main__":
    main()
