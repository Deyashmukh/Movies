#!/bin/bash
# Setup script for flight monitoring

echo "✈️  Flight Delay Tracker - Setup Monitor"
echo "========================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Check if config exists
if [ ! -f "flight_config.json" ]; then
    echo "⚠️  flight_config.json not found!"
    echo "Please configure your flights in flight_config.json"
    exit 1
fi

echo "Configuration Options:"
echo "======================"
echo ""
echo "1. Run once (check current status)"
echo "2. Monitor continuously (check every N minutes)"
echo "3. Setup cron job (automated background monitoring)"
echo "4. Test notifications"
echo "5. Exit"
echo ""

read -p "Select an option (1-5): " choice

case $choice in
    1)
        echo ""
        echo "📊 Running single status check..."
        python3 flight_tracker.py
        ;;
    2)
        echo ""
        read -p "Check interval in minutes (default: 15): " interval
        interval=${interval:-15}
        echo "🔄 Starting continuous monitoring (every $interval minutes)..."
        echo "Press Ctrl+C to stop"
        echo ""
        python3 flight_tracker.py --monitor --interval "$interval"
        ;;
    3)
        echo ""
        echo "⏰ Setting up cron job..."
        read -p "Check interval in minutes (default: 15): " interval
        interval=${interval:-15}

        # Create cron entry
        CRON_CMD="*/$interval * * * * cd $SCRIPT_DIR && $SCRIPT_DIR/venv/bin/python3 $SCRIPT_DIR/flight_tracker.py >> $SCRIPT_DIR/flight_monitor.log 2>&1"

        # Add to crontab
        (crontab -l 2>/dev/null | grep -v "flight_tracker.py"; echo "$CRON_CMD") | crontab -

        echo "✅ Cron job added! Flights will be checked every $interval minutes."
        echo "📝 Logs will be saved to: $SCRIPT_DIR/flight_monitor.log"
        echo ""
        echo "To view cron jobs: crontab -l"
        echo "To remove cron job: crontab -e"
        ;;
    4)
        echo ""
        echo "🔔 Testing notifications..."
        python3 -c "
from notifications import NotificationService
config = {'email': '', 'phone': ''}
notifier = NotificationService(config)
notifier.send_desktop_notification('Flight Tracker Test', 'Notification system is working!')
print('✅ Desktop notification sent')
print('To test email/SMS, configure credentials in flight_config.json')
        "
        ;;
    5)
        echo "Goodbye! ✈️"
        exit 0
        ;;
    *)
        echo "Invalid option"
        exit 1
        ;;
esac

deactivate
