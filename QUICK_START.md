# 🚀 Quick Start Guide - Flight Tracking

## For Tomorrow Morning (December 30, 2025)

### ⏰ Recommended Check Schedule

#### **4:45 AM** (2 hours before departure)
```bash
cd /home/user/Movies
source venv/bin/activate
python3 live_flight_checker.py TK4751
```

#### **5:45 AM** (1 hour before departure)
```bash
python3 live_flight_checker.py TK4751
```

#### **At the Airport (~6:00 AM)**
```bash
python3 live_flight_checker.py TK4751
```

#### **Check Connection Flight (after boarding TK4751)**
```bash
python3 live_flight_checker.py TK1
```

---

## 🎯 Simple Commands

### Check Your Flights Right Now

```bash
# Quick check TK4751 (Mumbai → Istanbul)
python3 live_flight_checker.py TK4751

# Quick check TK1 (Istanbul → JFK)
python3 live_flight_checker.py TK1

# Check both flights
python3 flight_tracker.py
```

### Start Automated Monitoring

```bash
# Option 1: Interactive setup
./setup_monitor.sh

# Option 2: Monitor continuously (check every 15 min)
python3 flight_tracker.py --monitor --interval 15

# Option 3: Monitor every 30 minutes
python3 flight_tracker.py --monitor --interval 30
```

---

## 📱 Setup Notifications (Optional)

### Email Alerts

```bash
export GMAIL_USER="your-email@gmail.com"
export GMAIL_APP_PASSWORD="xxxx-xxxx-xxxx-xxxx"
```

### SMS Alerts

```bash
export TWILIO_ACCOUNT_SID="your-sid"
export TWILIO_AUTH_TOKEN="your-token"
export TWILIO_PHONE_NUMBER="+1234567890"
```

---

## ⚠️ Important Flight Info

### TK 4751 - Mumbai to Istanbul (Dec 30, 6:45 AM)
- **Delay Risk**: 🔴 **HIGH** (100% historical delay rate)
- **Expected Delay**: 44-167 minutes (typically 1 hour)
- **Terminal**: 2
- **Action**: Arrive 3 hours early, check in online

### TK 1 - Istanbul to JFK (Dec 30, 3:15 PM)
- **Delay Risk**: 🟡 **MEDIUM** (60% delay rate)
- **Expected Delay**: 14-30 minutes
- **Layover**: 3 hrs 55 min (should be OK even with delay)
- **Action**: Alert crew if TK4751 is delayed

---

## 🆘 Emergency Contacts

- **Turkish Airlines**: (888) 521-0463
- **Mumbai Airport**: +91 22 6685 1010
- **Istanbul Airport**: +90 444 1 442

---

## 📊 View Recent Status Reports

```bash
# View latest report
cat flight_status_*.json | tail -1 | python3 -m json.tool

# List all reports
ls -lht flight_status_*.json
```

---

## 🛑 Stop Monitoring

Press `Ctrl+C` if running in monitor mode

Remove cron job:
```bash
crontab -e
# Delete the line with flight_tracker.py
```

---

## 💡 Tips

1. **Battery**: Keep your phone charged for notifications
2. **Internet**: Works with any internet connection
3. **Offline**: Download PDF of this guide for airport
4. **Backup**: Take screenshots of flight status
5. **Connection**: If TK4751 delayed >1.5 hours, inform crew immediately

---

**Have a safe flight! ✈️**
