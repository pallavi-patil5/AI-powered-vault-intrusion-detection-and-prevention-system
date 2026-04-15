import cv2
import time
import threading
import numpy as np
from datetime import datetime
from loguru import logger


class FacialMonitor:
    def __init__(self, config, facial_recognition_system, alert_manager):
        self.config = config
        self.facial_system = facial_recognition_system
        self.alert_manager = alert_manager
        self.is_monitoring = False
        self.monitor_thread = None
        self.capture_device = None
        self.last_verification_time = 0
        self.verification_interval = 30  # Verify every 30 seconds
        self.consecutive_failures = 0
        self.max_consecutive_failures = 3

    def start_monitoring(self):
        """Start continuous facial monitoring"""
        try:
            if not self.config['security']['facial_auth_required']:
                logger.info("Facial monitoring disabled in configuration")
                return False

            self.is_monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitoring_loop)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()

            logger.info("Facial monitoring started")
            return True

        except Exception as e:
            logger.error(f"Failed to start facial monitoring: {e}")
            return False

    def stop_monitoring(self):
        """Stop facial monitoring"""
        self.is_monitoring = False
        if self.capture_device:
            self.capture_device.release()
            self.capture_device = None

        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)

        logger.info("Facial monitoring stopped")

    def _monitoring_loop(self):
        """Main facial monitoring loop"""
        try:
            self.capture_device = cv2.VideoCapture(0)

            if not self.capture_device.isOpened():
                logger.error("Could not open camera for facial monitoring")
                return

            logger.info("Camera initialized for facial monitoring")

            while self.is_monitoring:
                current_time = time.time()

                # Check if it's time for verification
                if current_time - self.last_verification_time >= self.verification_interval:
                    verification_result = self.perform_verification()

                    if not verification_result:
                        self.consecutive_failures += 1
                        logger.warning(f"Facial verification failed ({self.consecutive_failures} consecutive)")

                        if self.consecutive_failures >= self.max_consecutive_failures:
                            self.handle_continuous_failure()
                    else:
                        self.consecutive_failures = 0

                    self.last_verification_time = current_time

                time.sleep(1)  # Reduce CPU usage

        except Exception as e:
            logger.error(f"Facial monitoring loop error: {e}")
        finally:
            if self.capture_device:
                self.capture_device.release()

    def perform_verification(self):
        """Perform a single facial verification"""
        try:
            if not self.capture_device or not self.capture_device.isOpened():
                logger.error("Camera not available for verification")
                return False

            # Capture frame
            ret, frame = self.capture_device.read()
            if not ret:
                logger.warning("Failed to capture frame for facial verification")
                return False

            # Save frame temporarily for processing
            temp_image_path = "temp_verification_frame.jpg"
            cv2.imwrite(temp_image_path, frame)

            # Perform facial verification
            # Note: This uses the mock implementation from facial_recognition.py
            # In production, you would use actual face detection and recognition
            expected_user = "current_user"  # This would be the logged-in user

            is_match, confidence = self.facial_system.verify_face(
                temp_image_path,
                expected_user
            )

            # Clean up temporary file
            try:
                import os
                os.remove(temp_image_path)
            except:
                pass

            logger.debug(f"Facial verification - Match: {is_match}, Confidence: {confidence:.2f}")

            if not is_match and confidence > 0:  # If confidence is 0, probably no face detected
                self.alert_manager.send_alert(
                    'MEDIUM',
                    f"Facial verification failed. Confidence: {confidence:.2f}",
                    {
                        'type': 'facial_verification_failure',
                        'confidence': confidence,
                        'timestamp': datetime.now().isoformat()
                    }
                )

            return is_match

        except Exception as e:
            logger.error(f"Facial verification failed: {e}")
            return False

    def handle_continuous_failure(self):
        """Handle continuous facial verification failures"""
        logger.critical("Continuous facial verification failures detected!")

        self.alert_manager.send_alert(
            'HIGH',
            "Continuous facial verification failures - Possible unauthorized access",
            {
                'type': 'continuous_facial_failure',
                'failures': self.consecutive_failures,
                'timestamp': datetime.now().isoformat(),
                'action': 'require_reauthentication'
            }
        )

        # Reset failure count after alert
        self.consecutive_failures = 0

    def capture_intruder_photo(self):
        """Capture photo for intruder evidence"""
        try:
            if not self.capture_device or not self.capture_device.isOpened():
                logger.error("Camera not available for intruder capture")
                return None

            ret, frame = self.capture_device.read()
            if not ret:
                return None

            # Save with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"intruder_capture_{timestamp}.jpg"

            cv2.imwrite(filename, frame)
            logger.info(f"Intruder photo captured: {filename}")

            return filename

        except Exception as e:
            logger.error(f"Failed to capture intruder photo: {e}")
            return None

    def get_monitoring_status(self):
        """Get current monitoring status"""
        return {
            'is_monitoring': self.is_monitoring,
            'last_verification': self.last_verification_time,
            'consecutive_failures': self.consecutive_failures,
            'camera_available': self.capture_device is not None and self.capture_device.isOpened()
        }

    def force_verification(self):
        """Force immediate facial verification"""
        logger.info("Forcing immediate facial verification")
        self.last_verification_time = 0  # Reset timer to force immediate verification
        return self.perform_verification()