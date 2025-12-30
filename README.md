# ✈️ Flight Delay Tracker

Automated flight monitoring system that tracks your flights and sends real-time alerts for delays, cancellations, and status changes.

## 🎯 Features

- **Real-time Flight Tracking**: Monitor multiple flights simultaneously
- **Delay Alerts**: Get notified when flights are delayed beyond your threshold
- **Multiple Notification Channels**:
  - Desktop notifications (macOS, Linux, Windows)
  - Email alerts (via Gmail)
  - SMS alerts (via Twilio)
  - Telegram messages
- **Automated Monitoring**: Set up cron jobs for background monitoring
- **Detailed Status Reports**: View comprehensive flight information including delays, gates, terminals

## 🚀 Quick Start

### Option 1: Interactive Setup (Recommended)

```bash
./setup_monitor.sh
```

This will guide you through:
1. Installing dependencies
2. Running a status check
3. Setting up continuous monitoring
4. Configuring automated alerts

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure your flights (edit flight_config.json)

# Run single check
python3 flight_tracker.py

# Run continuous monitoring (check every 15 minutes)
python3 flight_tracker.py --monitor --interval 15
```

## ⚙️ Configuration

### 1. Edit `flight_config.json`

Your flights are already configured:

```json
{
  "flights": [
    {
      "flight_number": "TK4751",
      "origin": "BOM",
      "destination": "IST",
      "scheduled_departure": "2025-12-30T06:45:00",
      "alert_threshold_minutes": 30
    },
    {
      "flight_number": "TK1",
      "origin": "IST",
      "destination": "JFK",
      "scheduled_departure": "2025-12-30T15:15:00",
      "alert_threshold_minutes": 30
    }
  ]
}
```

### 2. Configure Notifications (Optional)

#### Email Notifications (Gmail)

```bash
# Enable 2FA and create App Password:
# https://myaccount.google.com/apppasswords

export GMAIL_USER="your-email@gmail.com"
export GMAIL_APP_PASSWORD="your-app-password"
```

Add your email to `flight_config.json`:
```json
"notification_settings": {
  "email": "your-email@gmail.com"
}
```

#### SMS Notifications (Twilio)

```bash
# Sign up: https://www.twilio.com/try-twilio

export TWILIO_ACCOUNT_SID="your-account-sid"
export TWILIO_AUTH_TOKEN="your-auth-token"
export TWILIO_PHONE_NUMBER="+1234567890"
```

Add your phone to `flight_config.json`:
```json
"notification_settings": {
  "phone": "+1234567890"
}
```

#### Telegram Notifications

```bash
# Create bot with @BotFather on Telegram
# Get chat ID from: https://api.telegram.org/bot<TOKEN>/getUpdates

export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
```

#### Flight API Keys (Optional)

For real-time data, sign up for a free API key:

**AviationStack** (100 free requests/month):
1. Sign up: https://aviationstack.com/product
2. Get your API key
3. Add to `flight_config.json`:

```json
"api_keys": {
  "aviationstack": "your-api-key-here"
}
```

## 📱 Usage Examples

### Check Flight Status Now

```bash
python3 flight_tracker.py
```

Output:
```
================================================================================
✈️  FLIGHT STATUS REPORT
================================================================================
Generated: 2025-12-29 20:30:00

📍 TK4751 - Mumbai → Istanbul
--------------------------------------------------------------------------------
   Scheduled Departure: 2025-12-30T06:45:00
   Estimated Departure: 2025-12-30T07:45:00
   ⚠️  DELAY: 60 minutes
   Terminal: 2
   Status: Delayed
```

### Continuous Monitoring

```bash
# Check every 15 minutes
python3 flight_tracker.py --monitor --interval 15

# Check every 30 minutes
python3 flight_tracker.py --monitor --interval 30
```

### Automated Background Monitoring

Set up a cron job to check automatically:

```bash
./setup_monitor.sh
# Select option 3: "Setup cron job"
```

Or manually add to crontab:
```bash
# Check every 15 minutes
*/15 * * * * cd /home/user/Movies && /home/user/Movies/venv/bin/python3 /home/user/Movies/flight_tracker.py >> /home/user/Movies/flight_monitor.log 2>&1
```

View logs:
```bash
tail -f flight_monitor.log
```

### Tomorrow Morning Checklist

Before heading to the airport:

1. **2 hours before departure** (4:45 AM):
   ```bash
   python3 flight_tracker.py
   ```

2. **1 hour before departure** (5:45 AM):
   ```bash
   python3 flight_tracker.py
   ```

3. **Check at airport** (6:00 AM):
   ```bash
   python3 flight_tracker.py
   ```

## 🔔 Alert Types

The system will alert you when:

1. **Delays** ≥ 30 minutes (configurable)
2. **Flight cancellations**
3. **Status changes** (scheduled → boarding, etc.)
4. **Gate changes** (if available)

## 📊 Status Reports

Reports are automatically saved as JSON files:
- `flight_status_YYYYMMDD_HHMMSS.json`

View recent reports:
```bash
ls -lt flight_status_*.json | head -5
```

## 🛠️ Troubleshooting

### No API Key

The tracker works without API keys but with limited real-time data. For best results:
- Get a free AviationStack API key (100 requests/month)
- Check manually closer to departure time

### Notifications Not Working

**Desktop notifications:**
- macOS: Should work out of the box
- Linux: Install `notify-send` if needed
- Windows: Install with `pip install win10toast`

**Email not sending:**
```bash
# Verify environment variables
echo $GMAIL_USER
echo $GMAIL_APP_PASSWORD

# Test email
python3 -c "from notifications import NotificationService; NotificationService({'email': 'test@example.com'}).send_email('Test', 'Testing')"
```

**SMS not sending:**
```bash
# Install Twilio
pip install twilio

# Verify credentials
echo $TWILIO_ACCOUNT_SID
```

### Cron Job Not Running

```bash
# Check cron service is running
sudo service cron status

# View cron logs
tail -f flight_monitor.log

# Test cron job manually
cd /home/user/Movies && /home/user/Movies/venv/bin/python3 /home/user/Movies/flight_tracker.py
```

## 📝 Important Notes for Your Flights

### TK 4751 (Mumbai → Istanbul) - Tomorrow 6:45 AM

⚠️ **HIGH DELAY PROBABILITY**
- Historical delay rate: 100%
- Average delay: 44-167 minutes
- Recommendation: Arrive 3 hours early, monitor closely

### TK 1 (Istanbul → JFK) - Tomorrow 3:15 PM

- Layover: 3 hours 55 minutes
- If TK 4751 delayed by 1 hour, you'll still have 2.5 hours
- Turkish Airlines has good connection coordination
- Alert crew on TK 4751 if running late

## 🆘 Emergency Contacts

- **Turkish Airlines**: (888) 521-0463
- **Mumbai Airport**: +91 22 6685 1010
- **Istanbul Airport**: +90 444 1 442

## 📂 Project Structure

```
.
├── flight_tracker.py      # Main tracking script
├── notifications.py       # Notification handlers
├── flight_config.json     # Your flight configuration
├── setup_monitor.sh       # Interactive setup script
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── flight_monitor.log    # Auto-generated log file
```

## 🤝 Contributing

Found a bug or want to add features? This is your personal flight tracker - customize it as needed!

## 📄 License

Personal use project - use freely!

---

**Safe travels! ✈️**

*Last updated: 2025-12-29*
