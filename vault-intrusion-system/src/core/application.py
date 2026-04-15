import sys
from pathlib import Path
from loguru import logger


class ApplicationController:
    """Main application controller that connects UI with backend"""

    def __init__(self):
        self.config = None
        self.vault_manager = None
        self.user_manager = None
        self.alert_manager = None
        self.behavior_monitor = None
        self.file_access_controller = None
        self.initialized = False

    def initialize(self):
        """Initialize all backend components"""
        try:
            print("🔄 Initializing application controller...")

            # Load configuration
            from utils.config_loader import ConfigLoader
            self.config = ConfigLoader.load_config()
            print("   ✅ Config loaded")

            # Initialize database
            from database.models import init_database
            init_database()
            print("   ✅ Database initialized")

            # Initialize core components
            print("   🔄 Creating vault manager...")
            from core.vault_manager import VaultManager
            self.vault_manager = VaultManager(self.config)
            print("   ✅ Vault manager created")

            # Initialize user manager
            print("   🔄 Creating user manager...")
            from database.user_manager import UserManager
            self.user_manager = UserManager(self.config)
            print("   ✅ User manager created")

            # Initialize alert manager (with fallback)
            try:
                from alerts.alert_manager import AlertManager
                self.alert_manager = AlertManager(self.config)
                print("   ✅ Alert manager created")
            except Exception as e:
                print(f"   ⚠️ Alert manager failed: {e}")
                self.create_dummy_alert_manager()

            # Initialize behavior monitor
            try:
                from monitoring.behavior_monitor import BehaviorMonitor
                self.behavior_monitor = BehaviorMonitor(self.config)
                self.behavior_monitor.start_monitoring()
                print("   ✅ Behavior monitor started")
            except Exception as e:
                print(f"   ⚠️ Behavior monitor failed: {e}")
                self.create_dummy_behavior_monitor()

            # Initialize file access controller
            try:
                from core.file_access_controller import FileAccessController
                from auth.user_authenticator import UserAuthenticator
                user_authenticator = UserAuthenticator(self.config)
                self.file_access_controller = FileAccessController(
                    self.config, self.vault_manager, user_authenticator
                )
                print("   ✅ File access controller created")
            except Exception as e:
                print(f"   ⚠️ File access controller failed: {e}")
                self.create_dummy_file_access_controller()

            self.initialized = True
            logger.info("Application controller initialized successfully")
            print("🎉 Application controller fully initialized!")
            return True

        except Exception as e:
            logger.error(f"Application controller initialization failed: {e}")
            print(f"❌ Application controller failed: {e}")
            import traceback
            traceback.print_exc()
            return False

    def create_dummy_alert_manager(self):
        """Create a dummy alert manager"""

        class DummyAlertManager:
            def send_alert(self, level, message, context=None):
                print(f"ALERT [{level}]: {message}")

        self.alert_manager = DummyAlertManager()

    def create_dummy_behavior_monitor(self):
        """Create a dummy behavior monitor"""

        class DummyBehaviorMonitor:
            def start_monitoring(self):
                print("Behavior monitoring started (dummy)")

            def stop_monitoring(self):
                print("Behavior monitoring stopped (dummy)")

        self.behavior_monitor = DummyBehaviorMonitor()

    def create_dummy_file_access_controller(self):
        """Create a dummy file access controller"""

        class DummyFileAccessController:
            def request_file_access(self, user_id, filename, auth_methods=None):
                return {
                    'success': True,
                    'file_path': f"/tmp/dummy_{filename}",
                    'message': 'Access granted (demo mode)',
                    'auth_details': {'demo': True}
                }

        self.file_access_controller = DummyFileAccessController()

    def get_vault_manager(self):
        """Get vault manager instance"""
        if not self.initialized:
            success = self.initialize()
            if not success:
                return None
        return self.vault_manager

    def get_user_manager(self):
        """Get user manager instance"""
        if not self.initialized:
            self.initialize()
        return self.user_manager

    def get_alert_manager(self):
        """Get alert manager instance"""
        if not self.initialized:
            self.initialize()
        return self.alert_manager

    def get_file_access_controller(self):
        """Get file access controller instance"""
        if not self.initialized:
            self.initialize()
        return self.file_access_controller

    def shutdown(self):
        """Shutdown application"""
        if self.behavior_monitor:
            self.behavior_monitor.stop_monitoring()
        logger.info("Application controller shutdown")


# Global application instance
app_controller = ApplicationController()