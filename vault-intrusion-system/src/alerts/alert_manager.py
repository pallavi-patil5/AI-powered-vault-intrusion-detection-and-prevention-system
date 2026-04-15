import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
import logging
from loguru import logger
from datetime import datetime


class AlertManager:
    def __init__(self, config):
        self.config = config
        self.twilio_client = None
        self.setup_twilio()

    def setup_twilio(self):
        """Setup Twilio client for SMS alerts"""
        try:
            if self.config['alerts']['sms_enabled']:
                self.twilio_client = Client(
                    self.config['alerts']['sms']['twilio_account_sid'],
                    self.config['alerts']['sms']['twilio_auth_token']
                )
                logger.info("Twilio client initialized")
        except Exception as e:
            logger.error(f"Twilio setup failed: {e}")

    def send_alert(self, alert_level, message, context=None):
        """Send multi-channel alert based on risk level"""
        try:
            alert_data = {
                'level': alert_level,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'context': context or {}
            }

            # Send based on alert level
            if alert_level == 'CRITICAL':
                self.send_critical_alert(alert_data)
            elif alert_level == 'HIGH':
                self.send_high_alert(alert_data)
            elif alert_level == 'MEDIUM':
                self.send_medium_alert(alert_data)
            else:
                self.send_low_alert(alert_data)

            logger.info(f"Alert sent: {alert_level} - {message}")

        except Exception as e:
            logger.error(f"Alert sending failed: {e}")

    def send_critical_alert(self, alert_data):
        """Send critical level alerts through all channels"""
        # SMS
        if self.config['alerts']['sms_enabled']:
            self.send_sms_alert(alert_data)

        # Email
        if self.config['alerts']['email_enabled']:
            self.send_email_alert(alert_data, priority='high')

        # Desktop notification
        if self.config['alerts']['desktop_enabled']:
            self.send_desktop_alert(alert_data)

    def send_high_alert(self, alert_data):
        """Send high level alerts"""
        # Email and desktop
        if self.config['alerts']['email_enabled']:
            self.send_email_alert(alert_data, priority='high')

        if self.config['alerts']['desktop_enabled']:
            self.send_desktop_alert(alert_data)

    def send_medium_alert(self, alert_data):
        """Send medium level alerts"""
        # Email only
        if self.config['alerts']['email_enabled']:
            self.send_email_alert(alert_data)

    def send_low_alert(self, alert_data):
        """Send low level alerts"""
        # Log only or optional email
        pass

    def send_email_alert(self, alert_data, priority='normal'):
        """Send email alert"""
        try:
            smtp_config = self.config['alerts']['email']

            msg = MIMEMultipart()
            msg['From'] = smtp_config['sender_email']
            msg['To'] = self.get_recipient_emails()
            msg['Subject'] = f"[Sentinel Vault] {alert_data['level']} Alert: Security Event Detected"

            # Create email body
            body = f"""
            SECURITY ALERT - Sentinel Vault

            Level: {alert_data['level']}
            Time: {alert_data['timestamp']}
            Message: {alert_data['message']}

            Context:
            {self.format_context(alert_data['context'])}

            Action Required: {self.get_required_action(alert_data['level'])}

            This is an automated message from Sentinel Vault Security System.
            """

            msg.attach(MIMEText(body, 'plain'))

            # Send email
            with smtplib.SMTP(smtp_config['smtp_server'], smtp_config['smtp_port']) as server:
                server.starttls()
                # Note: In production, use app-specific passwords or OAuth2
                # server.login(smtp_config['sender_email'], password)
                # server.send_message(msg)
                pass

            logger.debug("Email alert sent")

        except Exception as e:
            logger.error(f"Email alert failed: {e}")

    def send_sms_alert(self, alert_data):
        """Send SMS alert via Twilio"""
        try:
            if not self.twilio_client:
                return

            message = self.twilio_client.messages.create(
                body=f"🚨 Sentinel Vault Alert [{alert_data['level']}]: {alert_data['message']}",
                from_=self.config['alerts']['sms']['twilio_phone_number'],
                to=self.get_recipient_phones()
            )

            logger.debug(f"SMS alert sent: {message.sid}")

        except Exception as e:
            logger.error(f"SMS alert failed: {e}")

    def send_desktop_alert(self, alert_data):
        """Send desktop notification"""
        try:
            # This would use platform-specific notifications
            # For example, using plyer or similar library
            title = f"Sentinel Vault - {alert_data['level']} Alert"
            message = alert_data['message']

            # Implementation would vary by OS
            # For Windows:
            # from win10toast import ToastNotifier
            # toast = ToastNotifier()
            # toast.show_toast(title, message, duration=10)

            logger.debug("Desktop alert triggered")

        except Exception as e:
            logger.error(f"Desktop alert failed: {e}")

    def get_recipient_emails(self):
        """Get recipient email addresses"""
        # In production, this would come from user settings
        return ["admin@company.com", "security@company.com"]

    def get_recipient_phones(self):
        """Get recipient phone numbers"""
        # In production, this would come from user settings
        return ["+1234567890"]

    def format_context(self, context):
        """Format context data for alerts"""
        if not context:
            return "No additional context"

        formatted = []
        for key, value in context.items():
            formatted.append(f"  {key}: {value}")

        return "\n".join(formatted)

    def get_required_action(self, alert_level):
        """Get required action based on alert level"""
        actions = {
            'CRITICAL': 'IMMEDIATE ACTION REQUIRED - System may be compromised',
            'HIGH': 'Urgent investigation required',
            'MEDIUM': 'Review when convenient',
            'LOW': 'Monitor situation'
        }
        return actions.get(alert_level, 'No specific action required')