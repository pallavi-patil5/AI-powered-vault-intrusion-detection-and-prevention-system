import time
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from loguru import logger


class VaultFileHandler(FileSystemEventHandler):
    def __init__(self, vault_manager, alert_manager):
        self.vault_manager = vault_manager
        self.alert_manager = alert_manager

    def on_created(self, event):
        if not event.is_directory:
            logger.info(f"File created: {event.src_path}")
            self.check_suspicious_activity(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            logger.info(f"File modified: {event.src_path}")
            self.check_suspicious_activity(event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            logger.warning(f"File deleted: {event.src_path}")
            self.alert_manager.send_alert(
                'HIGH',
                f"File deleted from vault: {event.src_path}",
                {'file_path': event.src_path, 'action': 'deletion'}
            )

    def on_moved(self, event):
        if not event.is_directory:
            logger.info(f"File moved: {event.src_path} -> {event.dest_path}")
            self.check_suspicious_activity(event.dest_path)

    def check_suspicious_activity(self, file_path):
        """Check for suspicious file activities"""
        file_path = Path(file_path)

        # Check if it's a honeypot file
        if self.vault_manager.is_honeypot_accessed(file_path):
            self.alert_manager.send_alert(
                'CRITICAL',
                f"Honeypot file accessed: {file_path.name}",
                {'file_path': str(file_path), 'type': 'honeypot_trigger'}
            )


class FileMonitor:
    def __init__(self, config, vault_manager, alert_manager):
        self.config = config
        self.vault_manager = vault_manager
        self.alert_manager = alert_manager
        self.observer = None
        self.is_monitoring = False

    def start_monitoring(self):
        """Start file system monitoring"""
        try:
            event_handler = VaultFileHandler(self.vault_manager, self.alert_manager)
            self.observer = Observer()

            # Monitor both vault and honeypot directories
            vault_path = Path(self.config['vault']['location'])
            honeypot_path = Path(self.config['vault']['honeypot_location'])

            self.observer.schedule(event_handler, str(vault_path), recursive=True)
            self.observer.schedule(event_handler, str(honeypot_path), recursive=True)

            self.observer.start()
            self.is_monitoring = True
            logger.info("File monitoring started")

        except Exception as e:
            logger.error(f"Failed to start file monitoring: {e}")

    def stop_monitoring(self):
        """Stop file system monitoring"""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.is_monitoring = False
            logger.info("File monitoring stopped")