import requests
import hashlib
import json
from loguru import logger


class ThreatIntelligence:
    def __init__(self, config):
        self.config = config
        self.known_malicious_hashes = set()
        self.suspicious_processes = {
            'keylogger', 'wireshark', 'cain', 'abel', 'metasploit',
            'burpsuite', 'nmap', 'nessus', 'hydra', 'john'
        }

    def scan_process(self, process_name, process_path):
        """Scan process for potential threats"""
        try:
            threat_level = 0
            reasons = []

            # Check process name against known suspicious processes
            if any(suspicious in process_name.lower() for suspicious in self.suspicious_processes):
                threat_level += 30
                reasons.append(f"Suspicious process name: {process_name}")

            # Check file hash (in production, this would query VirusTotal)
            file_hash = self.calculate_file_hash(process_path)
            if file_hash and self.check_hash_reputation(file_hash):
                threat_level += 70
                reasons.append("Known malicious file hash")

            return threat_level, reasons

        except Exception as e:
            logger.error(f"Process scan failed: {e}")
            return 0, []

    def calculate_file_hash(self, file_path):
        """Calculate SHA256 hash of a file"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            logger.debug(f"Could not calculate hash for {file_path}: {e}")
            return None

    def check_hash_reputation(self, file_hash):
        """Check if file hash is known to be malicious"""
        # This is a mock implementation
        # In production, you would query VirusTotal or similar services

        # Mock: Consider hashes starting with 'malicious' as bad
        return file_hash.startswith('malicious') if file_hash else False

    def check_ip_reputation(self, ip_address):
        """Check IP address reputation"""
        try:
            # Mock implementation - in production, use services like AbuseIPDB
            # For now, we'll consider certain IP ranges as suspicious
            suspicious_ranges = [
                '192.168.1.100-192.168.1.200',
                '10.0.0.100-10.0.0.200'
            ]

            # Simple check - in real implementation, use proper IP range checking
            for ip_range in suspicious_ranges:
                if ip_address in ip_range:
                    return 80, ["IP in suspicious range"]

            return 0, []

        except Exception as e:
            logger.error(f"IP reputation check failed: {e}")
            return 0, []

    def update_threat_intelligence(self):
        """Update threat intelligence data"""
        try:
            # In production, this would fetch updates from threat intelligence feeds
            logger.info("Threat intelligence updated")
            return True
        except Exception as e:
            logger.error(f"Threat intelligence update failed: {e}")
            return False