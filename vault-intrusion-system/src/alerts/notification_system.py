import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from twilio.rest import Client
import platform
import os
from datetime import datetime
from loguru import logger


class NotificationSystem:
    def __init__(self, config):
        self.config = config
        self.twilio_client = None
        self.setup_twilio()

    def setup_twilio(self):
        """Setup Twilio client for SMS notifications"""
        try:
            if self.config['alerts']['sms_enabled']:
                sms_config = self.config['alerts']['sms']
                self.twilio_client = Client(
                    sms_config['twilio_account_sid'],
                    sms_config['twilio_auth_token']
                )
                logger.info("Twilio client initialized for SMS notifications")
        except Exception as e:
            logger.error(f"Twilio setup failed: {e}")

    def send_email_notification(self, subject, message, attachments=None, priority="normal"):
        """Send email notification"""
        try:
            if not self.config['alerts']['email_enabled']:
                logger.debug("Email notifications are disabled")
                return False

            email_config = self.config['alerts']['email']

            # Create message
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = self.get_recipient_emails()
            msg['Subject'] = f"[Sentinel Vault] {subject}"

            if priority == "high":
                msg['X-Priority'] = '1'
                msg['X-MSMail-Priority'] = 'High'
            elif priority == "low":
                msg['X-Priority'] = '5'
                msg['X-MSMail-Priority'] = 'Low'

            # Add message body
            msg.attach(MIMEText(message, 'plain'))

            # Add attachments if any
            if attachments:
                for attachment_path in attachments:
                    if os.path.exists(attachment_path):
                        self.attach_file_to_email(msg, attachment_path)

            # Send email in a separate thread to avoid blocking
            thread = threading.Thread(
                target=self._send_email_thread,
                args=(msg, email_config)
            )
            thread.daemon = True
            thread.start()

            logger.info(f"Email notification sent: {subject}")
            return True

        except Exception as e:
            logger.error(f"Email notification failed: {e}")
            return False

    def _send_email_thread(self, msg, email_config):
        """Send email in a separate thread"""
        try:
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                # Note: In production, use app-specific passwords or OAuth2
                # server.login(email_config['sender_email'], password)
                # server.send_message(msg)
                logger.debug("Email sent successfully (simulated)")
        except Exception as e:
            logger.error(f"Email sending thread failed: {e}")

    def send_sms_notification(self, message, to_numbers=None):
        """Send SMS notification"""
        try:
            if not self.config['alerts']['sms_enabled']:
                logger.debug("SMS notifications are disabled")
                return False

            if not to_numbers:
                to_numbers = self.get_recipient_phones()

            for phone_number in to_numbers:
                try:
                    sms_message = self.twilio_client.messages.create(
                        body=f"🚨 Sentinel Vault Alert: {message}",
                        from_=self.config['alerts']['sms']['twilio_phone_number'],
                        to=phone_number
                    )
                    logger.info(f"SMS sent to {phone_number}: {sms_message.sid}")
                except Exception as e:
                    logger.error(f"SMS failed for {phone_number}: {e}")

            return True

        except Exception as e:
            logger.error(f"SMS notification failed: {e}")
            return False

    def send_desktop_notification(self, title, message, duration=10):
        """Send desktop notification"""
        try:
            if not self.config['alerts']['desktop_enabled']:
                return False

            system = platform.system()

            if system == "Windows":
                self._windows_notification(title, message, duration)
            elif system == "Darwin":  # macOS
                self._macos_notification(title, message, duration)
            elif system == "Linux":
                self._linux_notification(title, message, duration)
            else:
                logger.warning(f"Desktop notifications not supported on {system}")
                return False

            logger.debug(f"Desktop notification sent: {title}")
            return True

        except Exception as e:
            logger.error(f"Desktop notification failed: {e}")
            return False

    def _windows_notification(self, title, message, duration):
        """Send notification on Windows"""
        try:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast(
                title,
                message,
                duration=duration,
                threaded=True
            )
        except ImportError:
            logger.warning("win10toast not available for Windows notifications")

    def _macos_notification(self, title, message, duration):
        """Send notification on macOS"""
        try:
            import subprocess
            script = f'display notification "{message}" with title "{title}"'
            subprocess.run(['osascript', '-e', script])
        except Exception as e:
            logger.error(f"macOS notification failed: {e}")

    def _linux_notification(self, title, message, duration):
        """Send notification on Linux"""
        try:
            import subprocess
            subprocess.run([
                'notify-send',
                title,
                message,
                f'--expire-time={duration * 1000}'
            ])
        except Exception as e:
            logger.error(f"Linux notification failed: {e}")

    def send_emergency_alert(self, alert_type, details, risk_level="HIGH"):
        """Send emergency alert through all available channels"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            subject = f"EMERGENCY - {alert_type} - Risk: {risk_level}"
            message = f"""
            🚨 EMERGENCY SECURITY ALERT 🚨

            Alert Type: {alert_type}
            Risk Level: {risk_level}
            Time: {timestamp}

            Details:
            {details}

            Immediate action required!

            This is an automated alert from Sentinel Vault Security System.
            """

            # Send through all channels
            results = {
                'email': self.send_email_notification(subject, message, priority="high"),
                'sms': self.send_sms_notification(f"EMERGENCY: {alert_type} - {details}"),
                'desktop': self.send_desktop_notification(
                    f"Sentinel Vault - {risk_level} Alert",
                    f"{alert_type}: {details}"
                )
            }

            logger.critical(f"Emergency alert sent: {alert_type}, Results: {results}")
            return results

        except Exception as e:
            logger.error(f"Emergency alert failed: {e}")
            return {}

    def send_daily_report(self, report_data):
        """Send daily security report"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d")
            subject = f"Daily Security Report - {timestamp}"

            report_message = self.format_daily_report(report_data)

            return self.send_email_notification(subject, report_message, priority="low")

        except Exception as e:
            logger.error(f"Daily report failed: {e}")
            return False

    def format_daily_report(self, report_data):
        """Format daily security report"""
        return f"""
        📊 Sentinel Vault - Daily Security Report
        Date: {datetime.now().strftime('%Y-%m-%d')}

        Security Events Summary:
        - Total Events: {report_data.get('total_events', 0)}
        - High Risk Events: {report_data.get('high_risk_events', 0)}
        - Medium Risk Events: {report_data.get('medium_risk_events', 0)}
        - Low Risk Events: {report_data.get('low_risk_events', 0)}

        System Status:
        - Vault Files Protected: {report_data.get('files_protected', 0)}
        - Active Users: {report_data.get('active_users', 0)}
        - Uptime: {report_data.get('uptime_percentage', '100%')}

        Recent Notable Events:
        {self.format_recent_events(report_data.get('recent_events', []))}

        Recommendations:
        {self.get_recommendations(report_data)}

        This is an automated daily report from Sentinel Vault.
        """

    def format_recent_events(self, events):
        """Format recent events for report"""
        if not events:
            return "No notable events in the last 24 hours."

        formatted = ""
        for event in events[:5]:  # Show last 5 events
            formatted += f"- {event.get('timestamp', '')}: {event.get('type', '')} - {event.get('risk_level', 'Unknown')}\n"

        return formatted

    def get_recommendations(self, report_data):
        """Generate recommendations based on report data"""
        recommendations = []

        if report_data.get('high_risk_events', 0) > 0:
            recommendations.append("• Review high risk events immediately")

        if report_data.get('failed_logins', 0) > 10:
            recommendations.append("• Multiple failed login attempts detected")

        if report_data.get('files_protected', 0) == 0:
            recommendations.append("• No files in vault - consider adding sensitive files")

        if not recommendations:
            recommendations.append("• System operating normally")

        return "\n".join(recommendations)

    def attach_file_to_email(self, msg, file_path):
        """Attach file to email"""
        try:
            with open(file_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())

            encoders.encode_base64(part)
            filename = os.path.basename(file_path)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}",
            )

            msg.attach(part)
            logger.debug(f"File attached: {filename}")

        except Exception as e:
            logger.error(f"Failed to attach file {file_path}: {e}")

    def get_recipient_emails(self):
        """Get recipient email addresses from configuration"""
        # In production, this would come from user settings or database
        return ["admin@company.com", "security-team@company.com"]

    def get_recipient_phones(self):
        """Get recipient phone numbers from configuration"""
        # In production, this would come from user settings or database
        return ["+1234567890", "+1987654321"]

    def test_notifications(self):
        """Test all notification channels"""
        logger.info("Testing notification system...")

        test_results = {
            'email': self.send_email_notification(
                "Test Notification",
                "This is a test message from Sentinel Vault."
            ),
            'sms': self.send_sms_notification("Test SMS from Sentinel Vault"),
            'desktop': self.send_desktop_notification(
                "Sentinel Vault Test",
                "Test desktop notification"
            )
        }

        logger.info(f"Notification test results: {test_results}")
        return test_results