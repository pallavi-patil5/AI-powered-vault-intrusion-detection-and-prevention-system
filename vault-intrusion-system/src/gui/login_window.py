from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QCheckBox, QMessageBox,
                             QProgressBar, QGroupBox, QFrame)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont, QPixmap, QIcon
import qrcode
from io import BytesIO
from PIL.ImageQt import ImageQt
from loguru import logger


class LoginWindow(QWidget):
    def __init__(self, config, auth_system, on_login_success):
        super().__init__()
        self.config = config
        self.auth_system = auth_system
        self.on_login_success = on_login_success
        self.setup_ui()
        self.setup_timers()

    def setup_ui(self):
        """Setup the login interface"""
        self.setWindowTitle("Sentinel Vault - Login")
        self.setFixedSize(500, 600)

        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Header
        header_label = QLabel("SENTINEL VAULT")
        header_font = QFont()
        header_font.setPointSize(24)
        header_font.setBold(True)
        header_label.setFont(header_font)
        header_label.setAlignment(Qt.AlignCenter)
        header_label.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")

        # Security badge
        security_badge = QLabel("🔒 AI-Powered Security System")
        security_badge.setAlignment(Qt.AlignCenter)
        security_badge.setStyleSheet("color: #7f8c8d; font-size: 14px;")

        # Login form
        form_group = QGroupBox("Secure Login")
        form_layout = QVBoxLayout(form_group)

        # Username
        username_layout = QVBoxLayout()
        username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)

        # Password
        password_layout = QVBoxLayout()
        password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)

        # MFA Code
        mfa_layout = QVBoxLayout()
        mfa_label = QLabel("MFA Code:")
        self.mfa_input = QLineEdit()
        self.mfa_input.setPlaceholderText("Enter 6-digit code from authenticator")
        mfa_layout.addWidget(mfa_label)
        mfa_layout.addWidget(self.mfa_input)

        # Behavioral monitoring info
        behav_info = QLabel("Behavioral monitoring is active")
        behav_info.setStyleSheet("color: #27ae60; font-size: 12px;")
        behav_info.setAlignment(Qt.AlignCenter)

        form_layout.addLayout(username_layout)
        form_layout.addLayout(password_layout)
        form_layout.addLayout(mfa_layout)
        form_layout.addWidget(behav_info)

        # Login button
        self.login_button = QPushButton("Authenticate & Login")
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.login_button.clicked.connect(self.attempt_login)

        # Risk indicator
        risk_layout = QHBoxLayout()
        risk_label = QLabel("Session Risk:")
        self.risk_indicator = QProgressBar()
        self.risk_indicator.setRange(0, 100)
        self.risk_indicator.setValue(10)
        self.risk_indicator.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #2ecc71;
            }
        """)
        risk_layout.addWidget(risk_label)
        risk_layout.addWidget(self.risk_indicator)

        # Add all to main layout
        layout.addWidget(header_label)
        layout.addWidget(security_badge)
        layout.addWidget(form_group)
        layout.addWidget(self.login_button)
        layout.addLayout(risk_layout)

        self.setLayout(layout)

    def setup_timers(self):
        """Setup timers for dynamic updates"""
        self.risk_update_timer = QTimer()
        self.risk_update_timer.timeout.connect(self.update_risk_indicator)
        self.risk_update_timer.start(1000)  # Update every second

    def update_risk_indicator(self):
        """Update the risk indicator based on current session"""
        # This would integrate with behavioral monitoring
        # For now, we'll simulate some variation
        import random
        current_risk = self.risk_indicator.value()
        variation = random.randint(-2, 2)
        new_risk = max(5, min(95, current_risk + variation))
        self.risk_indicator.setValue(new_risk)

        # Update color based on risk level
        if new_risk < 30:
            color = "#2ecc71"  # Green
        elif new_risk < 60:
            color = "#f39c12"  # Orange
        else:
            color = "#e74c3c"  # Red

        self.risk_indicator.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {color};
            }}
        """)

    def attempt_login(self):
        """Attempt user login with authentication"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        mfa_code = self.mfa_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Input Error", "Please enter both username and password")
            return

        if self.config['security']['mfa_required'] and not mfa_code:
            QMessageBox.warning(self, "MFA Required", "Multi-factor authentication code is required")
            return

        # Disable login button during authentication
        self.login_button.setEnabled(False)
        self.login_button.setText("Authenticating...")

        # Simulate authentication process
        QTimer.singleShot(1500, lambda: self.complete_authentication(username, password, mfa_code))

    def complete_authentication(self, username, password, mfa_code):
        """Complete the authentication process"""
        try:
            # In production, this would integrate with the actual auth system
            # For demo purposes, we'll simulate authentication

            # Basic validation
            if username == "admin" and password == "password":
                if self.config['security']['mfa_required']:
                    # Verify MFA code (mock verification)
                    if len(mfa_code) == 6 and mfa_code.isdigit():
                        auth_success = True
                    else:
                        auth_success = False
                else:
                    auth_success = True
            else:
                auth_success = False

            if auth_success:
                logger.info(f"User logged in successfully: {username}")
                self.on_login_success(username)
            else:
                QMessageBox.warning(self, "Authentication Failed",
                                    "Invalid credentials or MFA code")
                self.reset_login_form()

        except Exception as e:
            logger.error(f"Login error: {e}")
            QMessageBox.critical(self, "Error", "An error occurred during authentication")
            self.reset_login_form()

    def reset_login_form(self):
        """Reset the login form"""
        self.login_button.setEnabled(True)
        self.login_button.setText("Authenticate & Login")
        self.password_input.clear()
        self.mfa_input.clear()

    def closeEvent(self, event):
        """Handle window close event"""
        logger.info("Login window closed")
        event.accept()