#!/usr/bin/env python3
"""
Sentinel Vault - Main Entry Point
"""

import sys
import os
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.append(str(src_path))

from PyQt5.QtWidgets import QApplication
from loguru import logger


class SentinelVault:
    def __init__(self):
        self.setup_logging()
        self.app = None
        self.main_window = None

    def setup_logging(self):
        """Setup application logging"""
        log_path = Path("data/logs/sentinel_vault.log")
        log_path.parent.mkdir(parents=True, exist_ok=True)

        logger.add(
            log_path,
            level="INFO",
            rotation="10 MB",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
        logger.info("Sentinel Vault starting...")

    def run(self):
        """Main application entry point"""
        try:
            from utils.config_loader import ConfigLoader
            from gui.main_window import MainWindow

            # Load configuration
            config = ConfigLoader.load_config()
            logger.info("Configuration loaded")

            # Start GUI
            self.app = QApplication(sys.argv)
            self.main_window = MainWindow(config)
            self.main_window.show()

            logger.info("Application started successfully")
            return self.app.exec_()

        except Exception as e:
            logger.critical(f"Application failed to start: {e}")
            return 1


if __name__ == "__main__":
    sentinel_vault = SentinelVault()
    sys.exit(sentinel_vault.run())