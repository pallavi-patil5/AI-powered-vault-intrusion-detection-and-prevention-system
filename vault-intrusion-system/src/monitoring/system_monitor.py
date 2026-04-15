import psutil
import time
import threading
from loguru import logger


class SystemMonitor:
    def __init__(self, config):
        self.config = config
        self.is_monitoring = False
        self.monitor_thread = None
        self.suspicious_processes = []

    def start(self):
        """Start system monitoring"""
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        logger.info("System monitoring started")

    def stop(self):
        """Stop system monitoring"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("System monitoring stopped")

    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                self.check_suspicious_processes()
                self.check_system_resources()
                self.check_network_connections()
                time.sleep(10)  # Check every 10 seconds
            except Exception as e:
                logger.error(f"System monitoring error: {e}")
                time.sleep(30)  # Wait longer on error

    def check_suspicious_processes(self):
        """Check for suspicious processes"""
        suspicious_keywords = [
            'keylogger', 'wireshark', 'cain', 'abel', 'metasploit',
            'burpsuite', 'nmap', 'nessus', 'hydra', 'john'
        ]

        current_suspicious = []

        for proc in psutil.process_iter(['name', 'exe', 'cmdline']):
            try:
                proc_name = proc.info['name'].lower() if proc.info['name'] else ''
                proc_cmdline = ' '.join(proc.info['cmdline']).lower() if proc.info['cmdline'] else ''

                for keyword in suspicious_keywords:
                    if keyword in proc_name or keyword in proc_cmdline:
                        if proc not in current_suspicious:
                            current_suspicious.append(proc)
                            if proc not in self.suspicious_processes:
                                logger.warning(f"Suspicious process detected: {proc_name} (PID: {proc.pid})")
                                self.suspicious_processes.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        # Remove processes that are no longer running
        self.suspicious_processes = [p for p in self.suspicious_processes if p.is_running()]

    def check_system_resources(self):
        """Monitor system resources"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')

            # Log warnings if resources are critically low
            if cpu_percent > 90:
                logger.warning(f"High CPU usage: {cpu_percent}%")

            if memory.percent > 90:
                logger.warning(f"High memory usage: {memory.percent}%")

            if disk.percent > 90:
                logger.warning(f"Low disk space: {disk.percent}%")

        except Exception as e:
            logger.error(f"System resource check failed: {e}")

    def check_network_connections(self):
        """Monitor network connections for suspicious activity"""
        try:
            connections = psutil.net_connections()

            suspicious_ports = [22, 23, 1433, 3306, 3389]  # Common attack vectors

            for conn in connections:
                if conn.status == 'ESTABLISHED' and conn.raddr:
                    if conn.raddr.port in suspicious_ports:
                        logger.warning(f"Suspicious connection to port {conn.raddr.port}")

        except Exception as e:
            logger.error(f"Network connection check failed: {e}")

    def get_system_stats(self):
        """Get current system statistics"""
        try:
            stats = {
                'cpu_percent': psutil.cpu_percent(),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('/').percent,
                'suspicious_process_count': len(self.suspicious_processes),
                'active_connections': len(psutil.net_connections())
            }
            return stats
        except Exception as e:
            logger.error(f"Failed to get system stats: {e}")
            return {}