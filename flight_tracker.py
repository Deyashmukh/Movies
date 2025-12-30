#!/usr/bin/env python3
"""
Flight Delay Tracker
Monitors specified flights and alerts on delays
"""

import json
import requests
import datetime
from datetime import datetime as dt, timedelta
from typing import Dict, List, Optional
import time
import sys


class FlightTracker:
    def __init__(self, config_file: str = "flight_config.json"):
        """Initialize flight tracker with configuration"""
        with open(config_file, 'r') as f:
            self.config = json.load(f)

        self.flights = self.config['flights']
        self.notification_settings = self.config['notification_settings']
        self.api_keys = self.config['api_keys']

        # Store last known status to detect changes
        self.last_status = {}

    def get_flight_status_aviationstack(self, flight_number: str, date: str) -> Optional[Dict]:
        """
        Fetch flight status from AviationStack API
        Free tier: 100 requests/month
        """
        api_key = self.api_keys.get('aviationstack')
        if not api_key:
            return None

        url = "http://api.aviationstack.com/v1/flights"
        params = {
            'access_key': api_key,
            'flight_iata': flight_number
        }

        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('data'):
                return data['data'][0]
            return None
        except Exception as e:
            print(f"Error fetching from AviationStack: {e}")
            return None

    def get_flight_status_flightaware(self, flight_number: str) -> Optional[Dict]:
        """
        Fetch flight status from FlightAware API
        Requires API key
        """
        api_key = self.api_keys.get('flightaware')
        if not api_key:
            return None

        # FlightAware API implementation
        # This would require a paid API key
        return None

    def scrape_flight_status_flightstats(self, flight_number: str, date: str) -> Optional[Dict]:
        """
        Alternative: Web scraping approach for flight status
        Uses publicly available data
        """
        # Extract airline code and number
        airline_code = ''.join([c for c in flight_number if c.isalpha()])
        flight_num = ''.join([c for c in flight_number if c.isdigit()])

        # This is a simplified example - real implementation would need proper scraping
        print(f"Checking flight {airline_code}{flight_num}...")

        # For demonstration, return mock data structure
        return {
            'flight': {
                'iata': flight_number
            },
            'status': 'scheduled',  # scheduled, active, landed, cancelled, delayed
            'departure': {
                'scheduled': None,
                'estimated': None,
                'actual': None,
                'delay': None
            },
            'arrival': {
                'scheduled': None,
                'estimated': None,
                'actual': None,
                'delay': None
            }
        }

    def calculate_delay(self, scheduled: str, actual_or_estimated: str) -> int:
        """Calculate delay in minutes"""
        if not actual_or_estimated:
            return 0

        scheduled_time = dt.fromisoformat(scheduled.replace('Z', '+00:00'))
        actual_time = dt.fromisoformat(actual_or_estimated.replace('Z', '+00:00'))

        delay = (actual_time - scheduled_time).total_seconds() / 60
        return int(delay)

    def check_flight(self, flight_config: Dict) -> Dict:
        """Check status of a single flight"""
        flight_number = flight_config['flight_number']
        scheduled_dep = flight_config['scheduled_departure']

        # Try AviationStack first
        status_data = self.get_flight_status_aviationstack(
            flight_number,
            scheduled_dep.split('T')[0]
        )

        # If no data from API, use alternative method
        if not status_data:
            status_data = self.scrape_flight_status_flightstats(
                flight_number,
                scheduled_dep.split('T')[0]
            )

        # Parse the status
        result = {
            'flight_number': flight_number,
            'route': f"{flight_config['origin_name']} → {flight_config['destination_name']}",
            'scheduled_departure': scheduled_dep,
            'scheduled_arrival': flight_config['scheduled_arrival'],
            'status': 'Unknown',
            'departure_delay': 0,
            'arrival_delay': 0,
            'estimated_departure': None,
            'estimated_arrival': None,
            'terminal': flight_config.get('terminal'),
            'gate': None,
            'last_updated': dt.now().isoformat()
        }

        if status_data:
            # Extract relevant information
            if 'departure' in status_data:
                dep = status_data['departure']
                result['estimated_departure'] = dep.get('estimated') or dep.get('actual')
                if dep.get('delay'):
                    result['departure_delay'] = dep['delay']
                elif result['estimated_departure']:
                    result['departure_delay'] = self.calculate_delay(
                        scheduled_dep,
                        result['estimated_departure']
                    )

            if 'arrival' in status_data:
                arr = status_data['arrival']
                result['estimated_arrival'] = arr.get('estimated') or arr.get('actual')
                if arr.get('delay'):
                    result['arrival_delay'] = arr['delay']
                elif result['estimated_arrival']:
                    result['arrival_delay'] = self.calculate_delay(
                        flight_config['scheduled_arrival'],
                        result['estimated_arrival']
                    )

            result['status'] = status_data.get('status', 'Unknown')

        return result

    def check_all_flights(self) -> List[Dict]:
        """Check status of all configured flights"""
        results = []

        for flight in self.flights:
            print(f"\n🔍 Checking {flight['flight_number']}...")
            status = self.check_flight(flight)
            results.append(status)

            # Check if this is a new or changed status
            self.check_for_alerts(flight, status)

            # Store for next comparison
            self.last_status[flight['flight_number']] = status

            # Be nice to APIs
            time.sleep(1)

        return results

    def check_for_alerts(self, flight_config: Dict, current_status: Dict):
        """Check if we need to send alerts"""
        flight_number = current_status['flight_number']
        threshold = flight_config.get('alert_threshold_minutes', 30)

        # Check for significant delays
        if current_status['departure_delay'] >= threshold:
            self.send_alert(
                f"⚠️ DELAY ALERT: {flight_number}",
                f"Flight {flight_number} is delayed by {current_status['departure_delay']} minutes!\n"
                f"New estimated departure: {current_status['estimated_departure']}"
            )

        # Check for cancellations
        if current_status['status'].lower() == 'cancelled':
            self.send_alert(
                f"🚨 CANCELLATION: {flight_number}",
                f"Flight {flight_number} has been CANCELLED!"
            )

        # Check for status changes
        last_status = self.last_status.get(flight_number)
        if last_status and last_status['status'] != current_status['status']:
            self.send_alert(
                f"📊 STATUS CHANGE: {flight_number}",
                f"Status changed from {last_status['status']} to {current_status['status']}"
            )

    def send_alert(self, subject: str, message: str):
        """Send notification alert"""
        print(f"\n{'='*60}")
        print(f"🔔 ALERT: {subject}")
        print(f"{'='*60}")
        print(message)
        print(f"{'='*60}\n")

        # TODO: Add email/SMS integration
        # if self.notification_settings.get('email'):
        #     self.send_email(subject, message)
        # if self.notification_settings.get('phone'):
        #     self.send_sms(message)

    def format_status_report(self, results: List[Dict]) -> str:
        """Format flight status into readable report"""
        report = []
        report.append("\n" + "="*80)
        report.append("✈️  FLIGHT STATUS REPORT")
        report.append("="*80)
        report.append(f"Generated: {dt.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        for flight in results:
            report.append(f"\n📍 {flight['flight_number']} - {flight['route']}")
            report.append("-" * 80)

            # Departure info
            report.append(f"   Scheduled Departure: {flight['scheduled_departure']}")
            if flight['estimated_departure']:
                report.append(f"   Estimated Departure: {flight['estimated_departure']}")
            if flight['departure_delay'] > 0:
                report.append(f"   ⚠️  DELAY: {flight['departure_delay']} minutes")

            # Arrival info
            report.append(f"   Scheduled Arrival:   {flight['scheduled_arrival']}")
            if flight['estimated_arrival']:
                report.append(f"   Estimated Arrival:   {flight['estimated_arrival']}")
            if flight['arrival_delay'] > 0:
                report.append(f"   ⚠️  DELAY: {flight['arrival_delay']} minutes")

            # Additional info
            if flight['terminal']:
                report.append(f"   Terminal: {flight['terminal']}")
            if flight['gate']:
                report.append(f"   Gate: {flight['gate']}")

            report.append(f"   Status: {flight['status']}")

        report.append("\n" + "="*80)
        return "\n".join(report)

    def monitor_continuous(self, interval_minutes: int = None):
        """Continuously monitor flights at specified interval"""
        if interval_minutes is None:
            interval_minutes = self.notification_settings.get('check_interval_minutes', 15)

        print(f"🚀 Starting continuous flight monitoring...")
        print(f"📊 Checking every {interval_minutes} minutes")
        print(f"Press Ctrl+C to stop\n")

        try:
            while True:
                results = self.check_all_flights()
                report = self.format_status_report(results)
                print(report)

                print(f"\n⏰ Next check in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)

        except KeyboardInterrupt:
            print("\n\n✋ Monitoring stopped by user")

    def run_once(self):
        """Run a single status check"""
        results = self.check_all_flights()
        report = self.format_status_report(results)
        print(report)

        # Save to file
        output_file = f"flight_status_{dt.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)

        print(f"\n💾 Status saved to: {output_file}")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Track flight status and delays')
    parser.add_argument('--config', default='flight_config.json', help='Configuration file')
    parser.add_argument('--monitor', action='store_true', help='Continuous monitoring mode')
    parser.add_argument('--interval', type=int, help='Check interval in minutes (for monitor mode)')

    args = parser.parse_args()

    try:
        tracker = FlightTracker(args.config)

        if args.monitor:
            tracker.monitor_continuous(args.interval)
        else:
            tracker.run_once()

    except FileNotFoundError:
        print(f"❌ Error: Configuration file '{args.config}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
