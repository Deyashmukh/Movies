#!/usr/bin/env python3
"""
Notification module for flight alerts
Supports Email, SMS, and Desktop notifications
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import os


class NotificationService:
    """Handle various notification methods"""

    def __init__(self, config: dict):
        self.config = config

    def send_email(self, subject: str, body: str, to_email: str = None) -> bool:
        """
        Send email notification using Gmail SMTP

        Setup:
        1. Enable 2FA on your Google account
        2. Generate an App Password: https://myaccount.google.com/apppasswords
        3. Set environment variables:
           export GMAIL_USER="your-email@gmail.com"
           export GMAIL_APP_PASSWORD="your-app-password"
        """
        if not to_email:
            to_email = self.config.get('email')

        if not to_email:
            return False

        # Get credentials from environment
        gmail_user = os.environ.get('GMAIL_USER')
        gmail_password = os.environ.get('GMAIL_APP_PASSWORD')

        if not gmail_user or not gmail_password:
            print("⚠️  Email credentials not configured")
            print("Set GMAIL_USER and GMAIL_APP_PASSWORD environment variables")
            return False

        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = gmail_user
            msg['To'] = to_email
            msg['Subject'] = f"✈️ Flight Alert: {subject}"

            # Add body
            msg.attach(MIMEText(body, 'plain'))

            # Send via Gmail SMTP
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(gmail_user, gmail_password)
            server.send_message(msg)
            server.quit()

            print(f"✅ Email sent to {to_email}")
            return True

        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def send_sms_twilio(self, message: str, to_phone: str = None) -> bool:
        """
        Send SMS via Twilio

        Setup:
        1. Sign up for Twilio: https://www.twilio.com/try-twilio
        2. Get your Account SID and Auth Token
        3. Get a Twilio phone number
        4. Set environment variables:
           export TWILIO_ACCOUNT_SID="your-account-sid"
           export TWILIO_AUTH_TOKEN="your-auth-token"
           export TWILIO_PHONE_NUMBER="+1234567890"
        """
        if not to_phone:
            to_phone = self.config.get('phone')

        if not to_phone:
            return False

        try:
            from twilio.rest import Client

            account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
            auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
            from_phone = os.environ.get('TWILIO_PHONE_NUMBER')

            if not all([account_sid, auth_token, from_phone]):
                print("⚠️  Twilio credentials not configured")
                return False

            client = Client(account_sid, auth_token)

            message = client.messages.create(
                body=f"✈️ Flight Alert: {message}",
                from_=from_phone,
                to=to_phone
            )

            print(f"✅ SMS sent to {to_phone}")
            return True

        except ImportError:
            print("⚠️  Twilio library not installed. Run: pip install twilio")
            return False
        except Exception as e:
            print(f"❌ Failed to send SMS: {e}")
            return False

    def send_desktop_notification(self, title: str, message: str) -> bool:
        """
        Send desktop notification (works on macOS, Linux, Windows)
        """
        try:
            # Try different notification methods based on OS
            import platform
            system = platform.system()

            if system == 'Darwin':  # macOS
                os.system(f"""
                    osascript -e 'display notification "{message}" with title "{title}"'
                """)
                return True

            elif system == 'Linux':
                # Try notify-send
                os.system(f'notify-send "{title}" "{message}"')
                return True

            elif system == 'Windows':
                # Try Windows toast notifications
                try:
                    from win10toast import ToastNotifier
                    toaster = ToastNotifier()
                    toaster.show_toast(title, message, duration=10)
                    return True
                except ImportError:
                    print("⚠️  win10toast not installed. Run: pip install win10toast")
                    return False

        except Exception as e:
            print(f"❌ Failed to send desktop notification: {e}")
            return False

    def send_telegram(self, message: str) -> bool:
        """
        Send message via Telegram Bot

        Setup:
        1. Create a bot with @BotFather on Telegram
        2. Get your bot token
        3. Get your chat ID by messaging your bot and visiting:
           https://api.telegram.org/bot<YourBOTToken>/getUpdates
        4. Set environment variables:
           export TELEGRAM_BOT_TOKEN="your-bot-token"
           export TELEGRAM_CHAT_ID="your-chat-id"
        """
        try:
            import requests

            bot_token = os.environ.get('TELEGRAM_BOT_TOKEN')
            chat_id = os.environ.get('TELEGRAM_CHAT_ID')

            if not bot_token or not chat_id:
                print("⚠️  Telegram credentials not configured")
                return False

            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            data = {
                "chat_id": chat_id,
                "text": f"✈️ {message}",
                "parse_mode": "HTML"
            }

            response = requests.post(url, data=data)
            response.raise_for_status()

            print(f"✅ Telegram message sent")
            return True

        except Exception as e:
            print(f"❌ Failed to send Telegram message: {e}")
            return False

    def notify(self, subject: str, message: str, methods: list = None):
        """
        Send notification via all configured methods

        Args:
            subject: Notification subject/title
            message: Notification body
            methods: List of methods to use ['email', 'sms', 'desktop', 'telegram']
                    If None, use all available methods
        """
        if methods is None:
            methods = ['email', 'sms', 'desktop', 'telegram']

        results = {}

        if 'email' in methods:
            results['email'] = self.send_email(subject, message)

        if 'sms' in methods:
            results['sms'] = self.send_sms_twilio(message)

        if 'desktop' in methods:
            results['desktop'] = self.send_desktop_notification(subject, message)

        if 'telegram' in methods:
            results['telegram'] = self.send_telegram(f"<b>{subject}</b>\n\n{message}")

        return results


# Example usage
if __name__ == "__main__":
    # Test notifications
    config = {
        'email': 'your-email@example.com',
        'phone': '+1234567890'
    }

    notifier = NotificationService(config)

    # Test desktop notification (works without credentials)
    notifier.send_desktop_notification(
        "Flight Alert Test",
        "This is a test notification from Flight Tracker"
    )

    # Test other methods (requires credentials)
    # notifier.send_email("Test", "This is a test email")
    # notifier.send_sms_twilio("This is a test SMS")
    # notifier.send_telegram("This is a test Telegram message")
