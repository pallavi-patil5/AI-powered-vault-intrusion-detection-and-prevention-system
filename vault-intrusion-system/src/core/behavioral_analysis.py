import psutil
import time
from datetime import datetime, timedelta
from collections import defaultdict, deque


class BehavioralAnalyzer:
    def __init__(self):
        self.suspicious_processes = ['taskmgr', 'cmd', 'powershell', 'regedit', 'wireshark']
        self.login_attempts = deque(maxlen=10)
        self.file_access_pattern = deque(maxlen=20)
        self.alert_threshold = 3

    def monitor_suspicious_processes(self):
        """Monitor for suspicious processes"""
        suspicious_found = []
        for process in psutil.process_iter(['name']):
            try:
                if any(suspicious in process.info['name'].lower()
                       for suspicious in self.suspicious_processes):
                    suspicious_found.append(process.info['name'])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return suspicious_found

    def analyze_login_pattern(self, success, username):
        """Analyze login patterns for brute force detection"""
        current_time = time.time()
        self.login_attempts.append((current_time, success, username))

        # Check for multiple failed attempts in short time
        recent_failures = [attempt for attempt in self.login_attempts
                           if current_time - attempt[0] < 300 and not attempt[1]]

        if len(recent_failures) >= self.alert_threshold:
            return True, f"Multiple failed login attempts detected: {len(recent_failures)}"

        return False, None

    def analyze_file_access_rate(self, file_path):
        """Analyze file access patterns"""
        current_time = time.time()
        self.file_access_pattern.append(current_time)

        # Check if too many files accessed in short time
        time_window = 60  # 1 minute
        recent_accesses = [t for t in self.file_access_pattern
                           if current_time - t < time_window]

        if len(recent_accesses) > 15:  # More than 15 files in 1 minute
            return True, f"High file access rate detected: {len(recent_accesses)} files"

        return False, None

    def monitor_system_activity(self):
        """Monitor overall system activity"""
        alerts = []

        # CPU usage monitoring
        cpu_percent = psutil.cpu_percent(interval=1)
        if cpu_percent > 90:
            alerts.append(f"High CPU usage: {cpu_percent}%")

        # Memory usage monitoring
        memory = psutil.virtual_memory()
        if memory.percent > 90:
            alerts.append(f"High memory usage: {memory.percent}%")

        return alerts