import os
import hashlib
import json
from datetime import datetime
from pathlib import Path
from loguru import logger


class Helpers:
    @staticmethod
    def ensure_directory(path):
        """Ensure directory exists, create if not"""
        try:
            Path(path).mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            logger.error(f"Failed to create directory {path}: {e}")
            return False

    @staticmethod
    def calculate_file_hash(file_path):
        """Calculate SHA256 hash of a file"""
        try:
            hasher = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            logger.error(f"Failed to calculate file hash: {e}")
            return None

    @staticmethod
    def get_timestamp():
        """Get current timestamp in ISO format"""
        return datetime.now().isoformat()

    @staticmethod
    def safe_json_loads(data, default=None):
        """Safely parse JSON data"""
        if default is None:
            default = {}
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return default

    @staticmethod
    def format_bytes(size):
        """Format bytes to human readable string"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    @staticmethod
    def is_safe_path(base_path, requested_path):
        """Check if requested path is within base path (security)"""
        try:
            base_path = Path(base_path).resolve()
            requested_path = Path(requested_path).resolve()
            return base_path in requested_path.parents or base_path == requested_path
        except Exception:
            return False