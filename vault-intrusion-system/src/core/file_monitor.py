import os
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from ..utils.config import Config
from .behavioral_analysis import BehavioralAnalyzer


class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, alert_callback):
        self.alert_callback = alert_callback
        self.config = Config()
        self.behavior_analyzer = BehavioralAnalyzer()
        self.last_alert_time = {}

    def should_alert(self, path, cooldown=30):
        """Prevent too many alerts for the same path"""
        current_time = time.time()
        last_time = self.last_alert_time.get(path, 0)

        if current_time - last_time > cooldown:
            self.last_alert_time[path] = current_time
            return True
        return False

    def on_created(self, event):
        if not event.is_directory:
            self._process_event("CREATED", event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._process_event("MODIFIED", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self._process_event("DELETED", event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._process_event("MOVED", f"{event.src_path} -> {event.dest_path}")

    def _process_event(self, event_type, file_path):
        """Process file system events"""
        if any(file_path.endswith(ext) for ext in self.config.PROTECTED_EXTENSIONS):
            # Analyze behavioral pattern
            suspicious, reason = self.behavior_analyzer.analyze_file_access_rate(file_path)

            if suspicious and self.should_alert(file_path):
                message = f"File {event_type}: {file_path}. {reason}"
                self.alert_callback("FILE_ACCESS", message, "HIGH")