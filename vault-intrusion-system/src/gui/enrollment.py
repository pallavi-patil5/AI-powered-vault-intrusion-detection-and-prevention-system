from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QProgressBar, QGroupBox,
                             QMessageBox, QTextEdit, QCheckBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
import time
from loguru import logger


class EnrollmentWindow(QWidget):
    def __init__(self, config, user_manager, auth_system, on_enrollment_complete):
        super().__init__()
        self.config = config
        self.user_manager = user_manager
        self.auth_system = auth_system
        self.on_enrollment_complete = on_enrollment_complete
        self.current_step = 0
        self.enrollment_data = {}
        self.setup_ui()

    def setup_ui(self):
        """Setup the user enrollment interface"""
        self.setWindowTitle("Sentinel Vault - User Enrollment")
        self.setFixedSize(600, 500)

        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Header
        header_label = QLabel("New User Enrollment")
        header_font = QFont()
        header_font.setPointSize(20)
        header_font.setBold(True)
        header_label.setFont(header_font)
        header_label.setAlignment(Qt.AlignCenter)
        header_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # Steps container
        self.steps_container = QWidget()
        self.steps_layout = QVBoxLayout(self.steps_container)

        # Navigation buttons
        nav_layout = QHBoxLayout()
        self.prev_button = QPushButton("Previous")
        self.prev_button.clicked.connect(self.previous_step)
        self.prev_button.setEnabled(False)

        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(self.next_step)

        nav_layout.addWidget(self.prev_button)
        nav_layout.addStretch()
        nav_layout.addWidget(self.next_button)

        # Add all to main layout
        layout.addWidget(header_label)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.steps_container, 1)
        layout.addLayout(nav_layout)

        self.setLayout(layout)

        # Initialize steps
        self.steps = [
            self.create_basic_info_step,
            self.create_authentication_step,
            self.create_behavioral_enrollment_step,
            self.create_facial_enrollment_step,
            self.create_review_step
        ]

        self.show_step(0)

    def create_basic_info_step(self):
        """Create basic information step"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox("Basic Information")
        group_layout = QVBoxLayout(group)

        # Username
        username_layout = QVBoxLayout()
        username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Choose a username")
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)

        # Email
        email_layout = QVBoxLayout()
        email_label = QLabel("Email:")
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.email_input)

        group_layout.addLayout(username_layout)
        group_layout.addLayout(email_layout)
        layout.addWidget(group)

        return widget

    def create_authentication_step(self):
        """Create authentication setup step"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Password
        password_group = QGroupBox("Password")
        password_layout = QVBoxLayout(password_group)

        password_input_layout = QVBoxLayout()
        password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create a strong password")
        self.password_input.setEchoMode(QLineEdit.Password)
        password_input_layout.addWidget(password_label)
        password_input_layout.addWidget(self.password_input)

        confirm_layout = QVBoxLayout()
        confirm_label = QLabel("Confirm Password:")
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Re-enter your password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        confirm_layout.addWidget(confirm_label)
        confirm_layout.addWidget(self.confirm_password_input)

        password_layout.addLayout(password_input_layout)
        password_layout.addLayout(confirm_layout)

        # MFA
        mfa_group = QGroupBox("Multi-Factor Authentication")
        mfa_layout = QVBoxLayout(mfa_group)

        self.mfa_checkbox = QCheckBox("Enable MFA (Recommended)")
        self.mfa_checkbox.setChecked(True)

        mfa_info = QLabel("MFA adds an extra layer of security by requiring a code from your authenticator app.")
        mfa_info.setWordWrap(True)
        mfa_info.setStyleSheet("color: #7f8c8d; font-size: 12px;")

        mfa_layout.addWidget(self.mfa_checkbox)
        mfa_layout.addWidget(mfa_info)

        layout.addWidget(password_group)
        layout.addWidget(mfa_group)

        return widget

    def create_behavioral_enrollment_step(self):
        """Create behavioral biometrics enrollment step"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox("Behavioral Biometrics Enrollment")
        group_layout = QVBoxLayout(group)

        info_label = QLabel(
            "The system will learn your unique behavioral patterns including:\n"
            "• Keystroke dynamics\n"
            "• Mouse movement patterns\n"
            "• Typical usage times\n\n"
            "This helps detect unauthorized access even with correct credentials."
        )
        info_label.setWordWrap(True)

        self.behavioral_progress = QProgressBar()
        self.behavioral_progress.setRange(0, 100)
        self.behavioral_progress.setValue(0)

        self.start_behavioral_btn = QPushButton("Start Behavioral Enrollment")
        self.start_behavioral_btn.clicked.connect(self.start_behavioral_enrollment)

        group_layout.addWidget(info_label)
        group_layout.addWidget(self.behavioral_progress)
        group_layout.addWidget(self.start_behavioral_btn)

        layout.addWidget(group)

        return widget

    def create_facial_enrollment_step(self):
        """Create facial recognition enrollment step"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox("Facial Recognition Enrollment")
        group_layout = QVBoxLayout(group)

        info_label = QLabel(
            "Facial recognition provides continuous authentication during your session.\n\n"
            "You'll need to provide multiple facial samples from different angles."
        )
        info_label.setWordWrap(True)

        self.facial_progress = QProgressBar()
        self.facial_progress.setRange(0, 100)
        self.facial_progress.setValue(0)

        self.start_facial_btn = QPushButton("Start Facial Enrollment")
        self.start_facial_btn.clicked.connect(self.start_facial_enrollment)

        group_layout.addWidget(info_label)
        group_layout.addWidget(self.facial_progress)
        group_layout.addWidget(self.start_facial_btn)

        layout.addWidget(group)

        return widget

    def create_review_step(self):
        """Create review and completion step"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        group = QGroupBox("Review and Complete")
        group_layout = QVBoxLayout(group)

        self.review_text = QTextEdit()
        self.review_text.setReadOnly(True)

        group_layout.addWidget(self.review_text)

        layout.addWidget(group)

        return widget

    def show_step(self, step_index):
        """Show the specified step"""
        self.current_step = step_index

        # Clear previous step
        for i in reversed(range(self.steps_layout.count())):
            self.steps_layout.itemAt(i).widget().setParent(None)

        # Create and show new step
        step_widget = self.steps[step_index]()
        self.steps_layout.addWidget(step_widget)

        # Update progress
        progress = (step_index / (len(self.steps) - 1)) * 100
        self.progress_bar.setValue(progress)

        # Update navigation buttons
        self.prev_button.setEnabled(step_index > 0)

        if step_index == len(self.steps) - 1:
            self.next_button.setText("Complete")
        else:
            self.next_button.setText("Next")

        # Update review if we're on the last step
        if step_index == len(self.steps) - 1:
            self.update_review()

    def previous_step(self):
        """Go to previous step"""
        if self.current_step > 0:
            self.show_step(self.current_step - 1)

    def next_step(self):
        """Go to next step or complete enrollment"""
        if self.current_step < len(self.steps) - 1:
            # Validate current step before proceeding
            if self.validate_current_step():
                self.show_step(self.current_step + 1)
        else:
            self.complete_enrollment()

    def validate_current_step(self):
        """Validate current step data"""
        if self.current_step == 0:  # Basic info
            username = self.username_input.text().strip()
            email = self.email_input.text().strip()

            if not username or not email:
                QMessageBox.warning(self, "Validation Error", "Please fill in all fields")
                return False

            # Check if username already exists
            existing_user = self.user_manager.get_user(username)
            if existing_user:
                QMessageBox.warning(self, "Validation Error", "Username already exists")
                return False

            self.enrollment_data['username'] = username
            self.enrollment_data['email'] = email

        elif self.current_step == 1:  # Authentication
            password = self.password_input.text()
            confirm_password = self.confirm_password_input.text()

            if not password or not confirm_password:
                QMessageBox.warning(self, "Validation Error", "Please fill in both password fields")
                return False

            if password != confirm_password:
                QMessageBox.warning(self, "Validation Error", "Passwords do not match")
                return False

            if len(password) < 8:
                QMessageBox.warning(self, "Validation Error", "Password must be at least 8 characters")
                return False

            self.enrollment_data['password'] = password
            self.enrollment_data['enable_mfa'] = self.mfa_checkbox.isChecked()

        return True

    def start_behavioral_enrollment(self):
        """Start behavioral biometrics enrollment"""
        self.start_behavioral_btn.setEnabled(False)
        self.start_behavioral_btn.setText("Enrolling...")

        # Simulate behavioral enrollment
        self.simulate_progress(self.behavioral_progress, 5, "Behavioral enrollment completed")

    def start_facial_enrollment(self):
        """Start facial recognition enrollment"""
        self.start_facial_btn.setEnabled(False)
        self.start_facial_btn.setText("Capturing...")

        # Simulate facial enrollment
        self.simulate_progress(self.facial_progress, 8, "Facial enrollment completed")

    def simulate_progress(self, progress_bar, duration_seconds, completion_message):
        """Simulate a progress bar filling up"""
        progress_bar.setValue(0)

        def update_progress():
            current_value = progress_bar.value()
            if current_value < 100:
                increment = 100 / (duration_seconds * 2)  # Update every 0.5 seconds
                progress_bar.setValue(min(100, current_value + increment))
                QTimer.singleShot(500, update_progress)
            else:
                logger.info(completion_message)

        QTimer.singleShot(500, update_progress)

    def update_review(self):
        """Update the review step with enrollment summary"""
        review_text = f"""
        Enrollment Summary:

        Username: {self.enrollment_data.get('username', 'Not set')}
        Email: {self.enrollment_data.get('email', 'Not set')}
        MFA Enabled: {'Yes' if self.enrollment_data.get('enable_mfa') else 'No'}
        Behavioral Biometrics: {'Enrolled' if self.behavioral_progress.value() == 100 else 'Pending'}
        Facial Recognition: {'Enrolled' if self.facial_progress.value() == 100 else 'Pending'}

        Please review the information above. Click 'Complete' to finish enrollment.
        """

        self.review_text.setPlainText(review_text)

    def complete_enrollment(self):
        """Complete the enrollment process"""
        try:
            # Create user in database
            mfa_secret = None
            if self.enrollment_data.get('enable_mfa'):
                mfa_secret = self.auth_system.generate_totp_secret()

            user = self.user_manager.add_user(
                username=self.enrollment_data['username'],
                email=self.enrollment_data['email'],
                mfa_secret=mfa_secret
            )

            if user:
                logger.info(f"User enrollment completed: {self.enrollment_data['username']}")
                QMessageBox.information(self, "Enrollment Complete",
                                        "User has been successfully enrolled in the system.")
                self.on_enrollment_complete(self.enrollment_data['username'])
            else:
                QMessageBox.critical(self, "Enrollment Failed",
                                     "Failed to create user. Please try again.")

        except Exception as e:
            logger.error(f"Enrollment completion failed: {e}")
            QMessageBox.critical(self, "Error", "An error occurred during enrollment.")