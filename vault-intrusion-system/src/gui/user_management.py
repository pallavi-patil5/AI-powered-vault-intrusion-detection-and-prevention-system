from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QDialog, QLineEdit, QComboBox, QCheckBox,
                             QGroupBox, QMessageBox, QFileDialog, QProgressBar,
                             QTabWidget, QTextEdit, QDateEdit)
from PyQt5.QtCore import QTimer, Qt, QDate
from PyQt5.QtGui import QFont, QPixmap, QImage
import cv2
from datetime import datetime
from loguru import logger


class UserManagementDialog(QDialog):
    def __init__(self, app_controller, parent=None):
        super().__init__(parent)
        self.app_controller = app_controller
        self.user_authenticator = None
        self.current_user_id = None
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        """Setup user management interface"""
        self.setWindowTitle("User Management - Sentinel Vault")
        self.setGeometry(100, 100, 900, 700)

        layout = QVBoxLayout()

        # Header
        header_label = QLabel("👥 User Management System")
        header_font = QFont()
        header_font.setPointSize(16)
        header_font.setBold(True)
        header_label.setFont(header_font)
        header_label.setAlignment(Qt.AlignCenter)

        # Tab widget
        self.tab_widget = QTabWidget()

        # Users tab
        self.create_users_tab()
        # Enrollment tab
        self.create_enrollment_tab()
        # Permissions tab
        self.create_permissions_tab()

        layout.addWidget(header_label)
        layout.addWidget(self.tab_widget)

        self.setLayout(layout)

    def create_users_tab(self):
        """Create users management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Action buttons
        actions_layout = QHBoxLayout()

        add_btn = QPushButton("➕ Add User")
        add_btn.clicked.connect(self.add_user)
        actions_layout.addWidget(add_btn)

        edit_btn = QPushButton("✏️ Edit User")
        edit_btn.clicked.connect(self.edit_user)
        actions_layout.addWidget(edit_btn)

        delete_btn = QPushButton("🗑️ Delete User")
        delete_btn.clicked.connect(self.delete_user)
        actions_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_users)
        actions_layout.addWidget(refresh_btn)

        layout.addLayout(actions_layout)

        # Users table
        self.users_table = QTableWidget(0, 6)
        self.users_table.setHorizontalHeaderLabels([
            "ID", "Username", "Role", "Status", "Last Login", "MFA"
        ])
        self.users_table.doubleClicked.connect(self.edit_user)

        layout.addWidget(self.users_table)

        self.tab_widget.addTab(widget, "Users")

    def create_enrollment_tab(self):
        """Create user enrollment tab with AI features"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # User selection
        user_group = QGroupBox("User Selection")
        user_layout = QHBoxLayout(user_group)

        user_layout.addWidget(QLabel("Select User:"))
        self.user_combo = QComboBox()
        self.user_combo.currentTextChanged.connect(self.on_user_selected)
        user_layout.addWidget(self.user_combo)

        user_layout.addStretch()

        layout.addWidget(user_group)

        # Facial enrollment
        face_group = QGroupBox("🧠 AI Facial Enrollment")
        face_layout = QVBoxLayout(face_group)

        # Face capture
        face_capture_layout = QHBoxLayout()

        self.capture_face_btn = QPushButton("📷 Capture Face Samples")
        self.capture_face_btn.clicked.connect(self.capture_face_samples)
        face_capture_layout.addWidget(self.capture_face_btn)

        self.upload_face_btn = QPushButton("📁 Upload Face Images")
        self.upload_face_btn.clicked.connect(self.upload_face_images)
        face_capture_layout.addWidget(self.upload_face_btn)

        face_layout.addLayout(face_capture_layout)

        # Face preview
        face_preview_layout = QHBoxLayout()

        self.face_preview_labels = []
        for i in range(3):
            label = QLabel()
            label.setFixedSize(150, 150)
            label.setStyleSheet("border: 1px solid #ccc; background-color: #f0f0f0;")
            label.setAlignment(Qt.AlignCenter)
            label.setText(f"Face {i + 1}\n(Not captured)")
            face_preview_layout.addWidget(label)
            self.face_preview_labels.append(label)

        face_layout.addLayout(face_preview_layout)

        # Enrollment status
        self.face_enrollment_progress = QProgressBar()
        self.face_enrollment_progress.setVisible(False)
        face_layout.addWidget(self.face_enrollment_progress)

        layout.addWidget(face_group)

        # Behavioral enrollment
        behav_group = QGroupBox("🎯 Behavioral Biometrics Enrollment")
        behav_layout = QVBoxLayout(behav_group)

        behav_info = QLabel(
            "Behavioral biometrics will be automatically collected during user sessions.\n"
            "The system learns typing patterns, mouse movements, and usage habits."
        )
        behav_info.setWordWrap(True)
        behav_layout.addWidget(behav_info)

        self.start_behav_enrollment_btn = QPushButton("🎬 Start Behavioral Learning")
        self.start_behav_enrollment_btn.clicked.connect(self.start_behavioral_enrollment)
        behav_layout.addWidget(self.start_behav_enrollment_btn)

        self.behav_progress = QProgressBar()
        self.behav_progress.setValue(0)
        behav_layout.addWidget(self.behav_progress)

        layout.addWidget(behav_group)

        self.tab_widget.addTab(widget, "AI Enrollment")

    def create_permissions_tab(self):
        """Create permissions management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # User selection
        perm_user_layout = QHBoxLayout()
        perm_user_layout.addWidget(QLabel("User:"))
        self.perm_user_combo = QComboBox()
        self.perm_user_combo.currentTextChanged.connect(self.load_user_permissions)
        perm_user_layout.addWidget(self.perm_user_combo)
        perm_user_layout.addStretch()

        layout.addLayout(perm_user_layout)

        # Permissions
        perm_group = QGroupBox("Access Permissions")
        perm_layout = QVBoxLayout(perm_group)

        # Role
        role_layout = QHBoxLayout()
        role_layout.addWidget(QLabel("Role:"))
        self.role_combo = QComboBox()
        self.role_combo.addItems(["admin", "user", "viewer"])
        self.role_combo.currentTextChanged.connect(self.on_role_changed)
        role_layout.addWidget(self.role_combo)
        role_layout.addStretch()

        perm_layout.addLayout(role_layout)

        # Vault access
        vault_layout = QHBoxLayout()
        vault_layout.addWidget(QLabel("Vault Access:"))
        self.vault_access_combo = QComboBox()
        self.vault_access_combo.addItems(["full", "restricted", "none"])
        vault_layout.addWidget(self.vault_access_combo)
        vault_layout.addStretch()

        perm_layout.addLayout(vault_layout)

        # Specific permissions
        specific_perms_group = QGroupBox("Specific Permissions")
        specific_layout = QVBoxLayout(specific_perms_group)

        self.perm_checkboxes = {}
        permissions = [
            ("can_upload", "Upload files to vault"),
            ("can_download", "Download files from vault"),
            ("can_delete", "Delete files from vault"),
            ("can_manage_users", "Manage other users"),
            ("can_view_logs", "View system logs"),
            ("can_export", "Export files from vault")
        ]

        for perm_key, perm_text in permissions:
            checkbox = QCheckBox(perm_text)
            self.perm_checkboxes[perm_key] = checkbox
            specific_layout.addWidget(checkbox)

        perm_layout.addWidget(specific_perms_group)

        # Save button
        self.save_perms_btn = QPushButton("💾 Save Permissions")
        self.save_perms_btn.clicked.connect(self.save_permissions)
        perm_layout.addWidget(self.save_perms_btn)

        layout.addWidget(perm_group)

        self.tab_widget.addTab(widget, "Permissions")

    def load_users(self):
        """Load users from database"""
        try:
            if self.app_controller and self.app_controller.user_manager:
                # This would load from database in real implementation
                # For demo, create sample users
                sample_users = [
                    (1, "admin", "admin", "Active", "2024-01-15", "Enabled"),
                    (2, "john_doe", "user", "Active", "2024-01-14", "Enabled"),
                    (3, "jane_smith", "viewer", "Inactive", "2024-01-10", "Disabled")
                ]

                self.users_table.setRowCount(len(sample_users))

                for row, user_data in enumerate(sample_users):
                    for col, value in enumerate(user_data):
                        item = QTableWidgetItem(str(value))
                        self.users_table.setItem(row, col, item)

                # Update comboboxes
                self.user_combo.clear()
                self.perm_user_combo.clear()

                for user_data in sample_users:
                    username = user_data[1]
                    self.user_combo.addItem(username)
                    self.perm_user_combo.addItem(username)

        except Exception as e:
            logger.error(f"Failed to load users: {e}")
            QMessageBox.warning(self, "Error", f"Failed to load users: {e}")

    def on_user_selected(self, username):
        """Handle user selection"""
        self.current_user_id = self.get_user_id(username)

    def get_user_id(self, username):
        """Get user ID from username"""
        # In real implementation, query database
        user_map = {"admin": 1, "john_doe": 2, "jane_smith": 3}
        return user_map.get(username, 1)

    def add_user(self):
        """Add new user"""
        try:
            dialog = AddUserDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                user_data = dialog.get_user_data()
                # Save user to database
                QMessageBox.information(self, "Success", f"User {user_data['username']} added successfully")
                self.load_users()

        except Exception as e:
            logger.error(f"Failed to add user: {e}")
            QMessageBox.critical(self, "Error", f"Failed to add user: {e}")

    def edit_user(self):
        """Edit selected user"""
        selected = self.users_table.currentRow()
        if selected >= 0:
            username = self.users_table.item(selected, 1).text()
            QMessageBox.information(self, "Edit User", f"Would edit user: {username}")
        else:
            QMessageBox.warning(self, "Selection", "Please select a user to edit")

    def delete_user(self):
        """Delete selected user"""
        selected = self.users_table.currentRow()
        if selected >= 0:
            username = self.users_table.item(selected, 1).text()
            reply = QMessageBox.question(
                self, "Confirm Delete",
                f"Are you sure you want to delete user '{username}'?",
                QMessageBox.Yes | QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                # Delete user from database
                QMessageBox.information(self, "Success", f"User {username} deleted")
                self.load_users()
        else:
            QMessageBox.warning(self, "Selection", "Please select a user to delete")

    def capture_face_samples(self):
        """Capture face samples using webcam"""
        if not self.current_user_id:
            QMessageBox.warning(self, "Error", "Please select a user first")
            return

        try:
            # Initialize webcam
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                QMessageBox.warning(self, "Error", "Could not access webcam")
                return

            face_captures = []
            capture_count = 0

            while capture_count < 3:
                ret, frame = cap.read()
                if not ret:
                    break

                # Convert to RGB for face_recognition
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Detect faces
                face_locations = face_recognition.face_locations(rgb_frame)

                if face_locations:
                    # Draw rectangle around face
                    top, right, bottom, left = face_locations[0]
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

                    # Save when space is pressed
                    cv2.putText(frame, f"Press SPACE to capture ({capture_count + 1}/3)",
                                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                # Display frame
                cv2.imshow("Face Capture - Press SPACE to capture, ESC to exit", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord(' ') and face_locations:
                    # Save face
                    face_image = frame[top:bottom, left:right]
                    face_captures.append(face_image)
                    capture_count += 1

                    # Update preview
                    self.update_face_preview(capture_count - 1, face_image)

                    logger.info(f"Face sample {capture_count} captured")

                elif key == 27:  # ESC
                    break

            cap.release()
            cv2.destroyAllWindows()

            if face_captures:
                # Save face images
                self.save_face_samples(face_captures)
                QMessageBox.information(self, "Success", f"Captured {len(face_captures)} face samples")
            else:
                QMessageBox.warning(self, "Warning", "No face samples captured")

        except Exception as e:
            logger.error(f"Face capture failed: {e}")
            QMessageBox.critical(self, "Error", f"Face capture failed: {e}")

    def update_face_preview(self, index, face_image):
        """Update face preview label"""
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)

            # Resize
            height, width, channel = rgb_image.shape
            bytes_per_line = 3 * width
            q_img = QImage(rgb_image.data, width, height, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_img)

            # Scale to fit label
            scaled_pixmap = pixmap.scaled(150, 150, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.face_preview_labels[index].setPixmap(scaled_pixmap)

        except Exception as e:
            logger.error(f"Failed to update face preview: {e}")

    def save_face_samples(self, face_captures):
        """Save captured face samples"""
        try:
            user_dir = Path(f"data/user_profiles/user_{self.current_user_id}")
            user_dir.mkdir(parents=True, exist_ok=True)

            image_paths = []
            for i, face_image in enumerate(face_captures):
                image_path = user_dir / f"face_sample_{i + 1}.jpg"
                cv2.imwrite(str(image_path), face_image)
                image_paths.append(str(image_path))

            # Enroll user in facial recognition system
            if self.get_user_authenticator():
                success = self.user_authenticator.enroll_user_face(self.current_user_id, image_paths)
                if success:
                    logger.info(f"User {self.current_user_id} enrolled in facial recognition")
                else:
                    logger.error(f"Failed to enroll user {self.current_user_id} in facial recognition")

        except Exception as e:
            logger.error(f"Failed to save face samples: {e}")
            raise

    def upload_face_images(self):
        """Upload face images from files"""
        if not self.current_user_id:
            QMessageBox.warning(self, "Error", "Please select a user first")
            return

        try:
            files, _ = QFileDialog.getOpenFileNames(
                self, "Select Face Images", "",
                "Image Files (*.jpg *.jpeg *.png *.bmp)"
            )

            if files:
                if self.get_user_authenticator():
                    success = self.user_authenticator.enroll_user_face(self.current_user_id, files)
                    if success:
                        QMessageBox.information(self, "Success", "Face images uploaded and processed successfully")

                        # Update previews
                        for i, file_path in enumerate(files[:3]):  # Show first 3
                            image = cv2.imread(file_path)
                            if image is not None:
                                self.update_face_preview(i, image)
                    else:
                        QMessageBox.warning(self, "Error", "Failed to process face images")

        except Exception as e:
            logger.error(f"Face image upload failed: {e}")
            QMessageBox.critical(self, "Error", f"Upload failed: {e}")

    def start_behavioral_enrollment(self):
        """Start behavioral biometrics enrollment"""
        if not self.current_user_id:
            QMessageBox.warning(self, "Error", "Please select a user first")
            return

        QMessageBox.information(self, "Behavioral Enrollment",
                                "Behavioral enrollment started.\n\n"
                                "The system will now learn the user's behavior patterns "
                                "during their normal usage sessions.")

        # Simulate enrollment progress
        self.simulate_progress(self.behav_progress, 10, "Behavioral enrollment completed")

    def load_user_permissions(self, username):
        """Load permissions for selected user"""
        try:
            user_id = self.get_user_id(username)

            # Load from database (simulated)
            permissions = {
                "admin": {"role": "admin", "vault_access": "full", "perms": ["all"]},
                "john_doe": {"role": "user", "vault_access": "restricted", "perms": ["can_upload", "can_download"]},
                "jane_smith": {"role": "viewer", "vault_access": "restricted", "perms": ["can_download"]}
            }

            user_perms = permissions.get(username, permissions["john_doe"])

            # Update UI
            self.role_combo.setCurrentText(user_perms["role"])
            self.vault_access_combo.setCurrentText(user_perms["vault_access"])

            # Update checkboxes
            for perm_key, checkbox in self.perm_checkboxes.items():
                checkbox.setChecked(perm_key in user_perms["perms"] or "all" in user_perms["perms"])

        except Exception as e:
            logger.error(f"Failed to load permissions: {e}")

    def on_role_changed(self, role):
        """Handle role change"""
        # Auto-set permissions based on role
        if role == "admin":
            self.vault_access_combo.setCurrentText("full")
            for checkbox in self.perm_checkboxes.values():
                checkbox.setChecked(True)
        elif role == "user":
            self.vault_access_combo.setCurrentText("restricted")
            # Set basic permissions
            for perm_key, checkbox in self.perm_checkboxes.items():
                checkbox.setChecked(perm_key in ["can_upload", "can_download"])
        else:  # viewer
            self.vault_access_combo.setCurrentText("restricted")
            for perm_key, checkbox in self.perm_checkboxes.items():
                checkbox.setChecked(perm_key == "can_download")

    def save_permissions(self):
        """Save user permissions"""
        try:
            username = self.perm_user_combo.currentText()
            if not username:
                QMessageBox.warning(self, "Error", "Please select a user")
                return

            # Collect permissions
            permissions = []
            for perm_key, checkbox in self.perm_checkboxes.items():
                if checkbox.isChecked():
                    permissions.append(perm_key)

            # Save to database (simulated)
            logger.info(f"Saved permissions for {username}: {permissions}")

            QMessageBox.information(self, "Success", f"Permissions saved for {username}")

        except Exception as e:
            logger.error(f"Failed to save permissions: {e}")
            QMessageBox.critical(self, "Error", f"Failed to save permissions: {e}")

    def get_user_authenticator(self):
        """Get user authenticator instance"""
        if not self.user_authenticator and self.app_controller:
            try:
                from auth.user_authenticator import UserAuthenticator
                self.user_authenticator = UserAuthenticator(self.app_controller.config)
            except Exception as e:
                logger.error(f"Failed to create user authenticator: {e}")

        return self.user_authenticator

    def simulate_progress(self, progress_bar, duration_seconds, completion_message):
        """Simulate progress bar"""
        progress_bar.setValue(0)
        progress_bar.setVisible(True)

        def update_progress():
            current_value = progress_bar.value()
            if current_value < 100:
                increment = 100 / (duration_seconds * 2)
                progress_bar.setValue(min(100, current_value + increment))
                QTimer.singleShot(500, update_progress)
            else:
                progress_bar.setVisible(False)
                logger.info(completion_message)
                QMessageBox.information(self, "Complete", completion_message)

        QTimer.singleShot(500, update_progress)


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        """Setup add user dialog"""
        self.setWindowTitle("Add New User")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout()

        # Form fields
        form_layout = QVBoxLayout()

        # Username
        username_layout = QHBoxLayout()
        username_layout.addWidget(QLabel("Username:"))
        self.username_input = QLineEdit()
        username_layout.addWidget(self.username_input)
        form_layout.addLayout(username_layout)

        # Email
        email_layout = QHBoxLayout()
        email_layout.addWidget(QLabel("Email:"))
        self.email_input = QLineEdit()
        email_layout.addWidget(self.email_input)
        form_layout.addLayout(email_layout)

        # Password
        password_layout = QHBoxLayout()
        password_layout.addWidget(QLabel("Password:"))
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)

        # Role
        role_layout = QHBoxLayout()
        role_layout.addWidget(QLabel("Role:"))
        self.role_combo = QComboBox()
        self.role_combo.addItems(["user", "admin", "viewer"])
        role_layout.addWidget(self.role_combo)
        form_layout.addLayout(role_layout)

        layout.addLayout(form_layout)

        # Buttons
        button_layout = QHBoxLayout()

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept)
        button_layout.addWidget(ok_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

        self.setLayout(layout)

    def get_user_data(self):
        """Get user data from form"""
        return {
            'username': self.username_input.text(),
            'email': self.email_input.text(),
            'password': self.password_input.text(),
            'role': self.role_combo.currentText()
        }