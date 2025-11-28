import pygame
import time
import logging
from datetime import datetime
from playsound import playsound
import os


class AlertSystem:
    def __init__(self):
        self.alert_cooldown = 30
        self.last_alert_time = 0
        self.alert_count = 0
        self.max_alerts_per_hour = 10
        pygame.mixer.init()

        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('data/logs/intrusion_logs.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger()

    def send_alert(self, alert_type, message, severity="MEDIUM"):
        """Send various types of alerts"""
        current_time = time.time()

        # Rate limiting
        if current_time - self.last_alert_time < self.alert_cooldown:
            return

        if self.alert_count >= self.max_alerts_per_hour:
            return

        self.alert_count += 1
        self.last_alert_time = current_time

        # Log alert
        log_message = f"[{severity}] {alert_type}: {message}"
        self.logger.warning(log_message)

        # Visual alert
        print(f"\n{'!' * 50}")
        print(f"SECURITY ALERT: {alert_type}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Severity: {severity}")
        print(f"Message: {message}")
        print(f"{'!' * 50}\n")

        # Sound alert
        self.play_alert_sound()

        # Desktop notification (you can integrate with system notifications)
        self.show_desktop_notification(alert_type, message)

    def play_alert_sound(self):
        """Play alert sound"""
        try:
            # Generate a simple alert sound using pygame
            frequency = 1000  # Hz
            duration = 1000  # milliseconds
            pygame.mixer.Sound.play(pygame.mixer.Sound(buffer=bytes([128] * 1024)))
        except Exception as e:
            print(f"Could not play alert sound: {e}")

    def show_desktop_notification(self, title, message):
        """Show desktop notification"""
        try:
            # For Windows
            import win10toast
            toast = win10toast.ToastNotifier()
            toast.show_toast(title, message, duration=5)
        except ImportError:
            try:
                # For Linux
                os.system(f'notify-send "{title}" "{message}"')
            except:
                # For macOS
                os.system(f"osascript -e 'display notification \"{message}\" with title \"{title}\"'")
        except:
            pass  # Notification not critical