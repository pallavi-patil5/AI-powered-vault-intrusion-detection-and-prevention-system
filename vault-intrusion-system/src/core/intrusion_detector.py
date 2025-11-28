import cv2
import time
import threading
from datetime import datetime
from .face_recognition import FaceRecognitionSystem
from .behavioral_analysis import BehavioralAnalyzer
from .file_monitor import FileChangeHandler
from watchdog.observers import Observer
from ..alerts.alert_system import AlertSystem
from ..utils.config import Config


class IntrusionDetectionSystem:
    def __init__(self):
        self.config = Config()
        self.face_system = FaceRecognitionSystem()
        self.behavior_analyzer = BehavioralAnalyzer()
        self.alert_system = AlertSystem()
        self.is_running = False
        self.camera = None

        # File monitoring
        self.file_observer = Observer()
        event_handler = FileChangeHandler(self.handle_alert)
        self.file_observer.schedule(event_handler, self.config.VAULT_DIRECTORY, recursive=True)

    def handle_alert(self, alert_type, message, severity):
        """Handle incoming alerts"""
        self.alert_system.send_alert(alert_type, message, severity)

    def start_physical_monitoring(self):
        """Start physical intrusion monitoring via webcam"""
        self.camera = cv2.VideoCapture(self.config.CAMERA_INDEX)
        if not self.camera.isOpened():
            self.handle_alert("SYSTEM_ERROR", "Could not access webcam", "HIGH")
            return

        print("Physical monitoring started...")
        unknown_face_detected_time = 0

        while self.is_running:
            ret, frame = self.camera.read()
            if not ret:
                continue

            # Process frame for face recognition
            face_locations, face_names = self.face_system.recognize_face(frame)

            # Check for unknown faces
            current_time = time.time()
            if "Unknown" in face_names:
                if current_time - unknown_face_detected_time > 30:  # Cooldown
                    self.handle_alert(
                        "PHYSICAL_INTRUSION",
                        "Unknown person detected via webcam",
                        "HIGH"
                    )
                    unknown_face_detected_time = current_time

            # Draw bounding boxes and names
            for (top, right, bottom, left), name in zip(face_locations, face_names):
                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, name, (left, top - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # Display frame (optional)
            cv2.imshow('Vault Security Monitor', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            time.sleep(1 / self.config.FRAME_RATE)

        self.camera.release()
        cv2.destroyAllWindows()

    def start_behavioral_monitoring(self):
        """Start behavioral monitoring"""
        while self.is_running:
            # Monitor suspicious processes
            suspicious = self.behavior_analyzer.monitor_suspicious_processes()
            if suspicious:
                self.handle_alert(
                    "SUSPICIOUS_ACTIVITY",
                    f"Suspicious processes detected: {', '.join(suspicious)}",
                    "MEDIUM"
                )

            # Monitor system activity
            system_alerts = self.behavior_analyzer.monitor_system_activity()
            for alert in system_alerts:
                self.handle_alert("SYSTEM_ANOMALY", alert, "LOW")

            time.sleep(10)  # Check every 10 seconds

    def start(self):
        """Start the complete intrusion detection system"""
        self.is_running = True
        print("Starting AI Vault Intrusion Detection System...")

        # Start file monitoring
        self.file_observer.start()

        # Start physical monitoring in separate thread
        physical_thread = threading.Thread(target=self.start_physical_monitoring)
        physical_thread.daemon = True
        physical_thread.start()

        # Start behavioral monitoring in separate thread
        behavioral_thread = threading.Thread(target=self.start_behavioral_monitoring)
        behavioral_thread.daemon = True
        behavioral_thread.start()

        try:
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop the intrusion detection system"""
        self.is_running = False
        if self.file_observer:
            self.file_observer.stop()
            self.file_observer.join()
        print("System stopped.")


# Quick test
if __name__ == "__main__":
    ids = IntrusionDetectionSystem()

    # Add a sample authorized user (you'll need to add your own image)
    # ids.face_system.add_authorized_user("path_to_your_image.jpg", "Your Name")

    try:
        ids.start()
    except KeyboardInterrupt:
        ids.stop()