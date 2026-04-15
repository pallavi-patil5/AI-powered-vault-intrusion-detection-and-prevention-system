from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QGroupBox, QMessageBox, QLineEdit, QComboBox,
                             QFormLayout, QDialogButtonBox, QCheckBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from loguru import logger


class SimpleUserManagementDialog(QDialog):
    def __init__(self, app_controller, parent=None):
        super().__init__(parent)
        self.app_controller = app_controller
        self.setup_ui()
        self.load_users()

    def setup_ui(self):
        """Setup simple user management interface"""
        self.setWindowTitle("👥 User Management - Sentinel Vault")
        self.setGeometry(100, 100, 800, 600)

        layout = QVBoxLayout()

        # Header
        header_label = QLabel("User Management System")
        header_font = QFont()
        header_font.setPointSize(16)
        header_font.setBold(True)
        header_label.setFont(header_font)
        header_label.setAlignment(Qt.AlignCenter)

        # Action buttons
        actions_layout = QHBoxLayout()

        add_btn = QPushButton("➕ Add User")
        add_btn.clicked.connect(self.add_user)
        add_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 8px;")
        actions_layout.addWidget(add_btn)

        delete_btn = QPushButton("🗑️ Delete User")
        delete_btn.clicked.connect(self.delete_user)
        delete_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px;")
        actions_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.load_users)
        refresh_btn.setStyleSheet("background-color: #3498db; color: white; padding: 8px;")
        actions_layout.addWidget(refresh_btn)

        actions_layout.addStretch()

        # Users table
        self.users_table = QTableWidget(0, 5)
        self.users_table.setHorizontalHeaderLabels(["ID", "Username", "Email", "Role", "Status"])

        layout.addWidget(header_label)
        layout.addLayout(actions_layout)
        layout.addWidget(self.users_table)

        self.setLayout(layout)

    def load_users(self):
        """Load users from database"""
        try:
            if self.app_controller and self.app_controller.user_manager:
                users = self.app_controller.user_manager.get_all_users()

                self.users_table.setRowCount(len(users))

                for row, user in enumerate(users):
                    self.users_table.setItem(row, 0, QTableWidgetItem(str(user.id)))
                    self.users_table.setItem(row, 1, QTableWidgetItem(user.username))
                    self.users_table.setItem(row, 2, QTableWidgetItem(user.email))
                    self.users_table.setItem(row, 3, QTableWidgetItem(user.role))

                    status_item = QTableWidgetItem("🟢 Active" if user.is_active else "🔴 Inactive")
                    if not user.is_active:
                        status_item.setForeground(QColor('#e74c3c'))
                    self.users_table.setItem(row, 4, status_item)

            else:
                # Demo data
                demo_users = [
                    (1, "admin", "admin@company.com", "admin", "🟢 Active"),
                    (2, "john_doe", "john@company.com", "user", "🟢 Active"),
                    (3, "jane_smith", "jane@company.com", "viewer", "🔴 Inactive")
                ]

                self.users_table.setRowCount(len(demo_users))
                for row, (uid, username, email, role, status) in enumerate(demo_users):
                    self.users_table.setItem(row, 0, QTableWidgetItem(str(uid)))
                    self.users_table.setItem(row, 1, QTableWidgetItem(username))
                    self.users_table.setItem(row, 2, QTableWidgetItem(email))
                    self.users_table.setItem(row, 3, QTableWidgetItem(role))
                    self.users_table.setItem(row, 4, QTableWidgetItem(status))

        except Exception as e:
            logger.error(f"Failed to load users: {e}")
            QMessageBox.warning(self, "Error", f"Failed to load users: {e}")

    def add_user(self):
        """Add new user"""
        try:
            dialog = AddUserDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                user_data = dialog.get_user_data()

                if self.app_controller and self.app_controller.user_manager:
                    user = self.app_controller.user_manager.add_user(
                        username=user_data['username'],
                        email=user_data['email'],
                        password_hash=user_data['password'],
                        role=user_data['role']
                    )

                    if user:
                        QMessageBox.information(self, "Success", f"User '{user_data['username']}' added successfully")
                        self.load_users()
                    else:
                        QMessageBox.warning(self, "Error", "Failed to add user")

        except Exception as e:
            logger.error(f"Failed to add user: {e}")
            QMessageBox.critical(self, "Error", f"Failed to add user: {e}")

    def delete_user(self):
        """Delete selected user"""
        selected_row = self.users_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Selection", "Please select a user to delete")
            return

        username = self.users_table.item(selected_row, 1).text()
        user_id = self.users_table.item(selected_row, 0).text()

        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete user '{username}'?\n\n"
            "This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.app_controller and self.app_controller.user_manager:
                success = self.app_controller.user_manager.delete_user(username)
                if success:
                    QMessageBox.information(self, "Success", f"User '{username}' deleted")
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Error", f"Failed to delete user '{username}'")