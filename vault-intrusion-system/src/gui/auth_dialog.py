from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QCheckBox, QComboBox, QGroupBox,
                             QProgressBar, QMessageBox, QLineEdit)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
from loguru import logger


class AuthDialog(QDialog):
    def __init__(self, app_controller, parent=None):
        super().__init__(parent)
        self.app_controller = app_controller
        self.user_id = 1  # Default user
        self.auth_methods = ['password']  # Default to password only
        self.setup_ui()

    def setup_ui(self):
        """Setup authorization dialog without facial recognition"""
        self.setWindowTitle("🔐 Authorization Required")
        self.setFixedSize(500, 400)

        layout = QVBoxLayout()

        # Header
        header_label = QLabel("Multi-Factor Authentication")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header_label.setFont(header_font)
        header_label.setAlignment(Qt.AlignCenter)

        # User selection
        user_group = QGroupBox("User Identity")
        user_layout = QHBoxLayout(user_group)

        user_layout.addWidget(QLabel("Verify as:"))
        self.user_combo = QComboBox()
        self.user_combo.addItems(["admin", "john_doe", "jane_smith"])
        user_layout.addWidget(self.user_combo)
        user_layout.addStretch()

        # Authentication methods
        auth_group = QGroupBox("Authentication Methods")
        auth_layout = QVBoxLayout(auth_group)

        # Password authentication
        password_layout = QVBoxLayout()
        password_layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter your password")
        password_layout.addWidget(self.password_input)
        auth_layout.addLayout(password_layout)

        # Other methods (disabled for now)
        self.behavioral_check = QCheckBox("🎯 Behavioral Biometrics (Coming Soon)")
        self.behavioral_check.setChecked(False)
        self.behavioral_check.setEnabled(False)
        auth_layout.addWidget(self.behavioral_check)

        self.facial_check = QCheckBox("🧠 Facial Recognition (Disabled)")
        self.facial_check.setChecked(False)
        self.facial_check.setEnabled(False)
        auth_layout.addWidget(self.facial_check)

        # Progress
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Action buttons
        button_layout = QHBoxLayout()

        self.auth_btn = QPushButton("🔐 Authenticate")
        self.auth_btn.clicked.connect(self.start_authentication)
        button_layout.addWidget(self.auth_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addWidget(header_label)
        layout.addWidget(user_group)
        layout.addWidget(auth_group)
        layout.addWidget(self.progress_bar)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def start_authentication(self):
        """Start the authentication process"""
        try:
            self.user_id = self.get_user_id(self.user_combo.currentText())
            password = self.password_input.text()

            if not password:
                QMessageBox.warning(self, "Error", "Please enter your password")
                return

            self.auth_btn.setEnabled(False)
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)

            # Simulate authentication process
            self.simulate_authentication(password)

        except Exception as e:
            logger.error(f"Authentication start failed: {e}")
            QMessageBox.critical(self, "Error", f"Authentication failed: {e}")
            self.auth_btn.setEnabled(True)
            self.progress_bar.setVisible(False)

    def simulate_authentication(self, password):
        """Simulate the authentication process"""
        steps = [
            ("Verifying credentials...", 30),
            ("Checking permissions...", 60),
            ("Finalizing authorization...", 100)
        ]

        def update_progress():
            if steps:
                message, value = steps.pop(0)
                self.progress_bar.setValue(value)
                self.setWindowTitle(f"🔐 {message}")

                if steps:
                    QTimer.singleShot(1000, update_progress)
                else:
                    # Check password (demo: any password works)
                    if password:  # In real app, verify against stored hash
                        self.authentication_success()
                    else:
                        self.authentication_failed()

        update_progress()

    def authentication_success(self):
        """Handle successful authentication"""
        QMessageBox.information(self, "Success",
                                "✅ Authentication successful!\n\n"
                                "You now have access to the requested file.")
        self.accept()

    def authentication_failed(self):
        """Handle failed authentication"""
        QMessageBox.warning(self, "Failed",
                            "❌ Authentication failed!\n\n"
                            "Please check your credentials and try again.")
        self.auth_btn.setEnabled(True)
        self.progress_bar.setVisible(False)

    def get_user_id(self, username):
        """Get user ID from username"""
        user_map = {"admin": 1, "john_doe": 2, "jane_smith": 3}
        return user_map.get(username, 1)

    def get_user_id(self):
        """Get current user ID"""
        return self.user_id

    def get_auth_methods(self):
        """Get selected auth methods"""
        return ['password']  # Only password for now