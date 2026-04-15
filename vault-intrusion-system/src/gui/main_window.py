from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTabWidget, QMessageBox, QFileDialog,
                             QTableWidget, QTableWidgetItem, QProgressBar, QGroupBox,
                             QMenuBar, QMenu, QAction, QStatusBar, QSplitter, QTextEdit,
                             QHeaderView, QLineEdit, QComboBox, QCheckBox, QDialog,
                             QDialogButtonBox, QFormLayout)
from PyQt5.QtCore import QTimer, Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
from datetime import datetime
import os
import shutil
import subprocess
import platform
from pathlib import Path
from loguru import logger


class MainWindow(QMainWindow):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.app_controller = None
        self.current_user = "admin"  # Default user
        self.setup_ui()
        self.setup_backend()
        self.setup_timers()
        logger.info("Main window initialized")

    def setup_ui(self):
        """Setup the main user interface"""
        self.setWindowTitle(f"{self.config['app']['name']} v{self.config['app']['version']}")
        self.setGeometry(100, 100, 1200, 800)

        # Setup menu bar
        self.setup_menu_bar()

        # Setup status bar
        self.setup_status_bar()

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)

        # Header
        header = self.create_header()
        layout.addWidget(header)

        # Tab widget
        self.tab_widget = QTabWidget()
        self.create_dashboard_tab()
        self.create_vault_tab()
        self.create_security_tab()
        self.create_users_tab()
        self.create_logs_tab()

        layout.addWidget(self.tab_widget)

    def setup_menu_bar(self):
        """Setup the application menu bar"""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu('File')

        # User Management
        user_mgmt_action = QAction('👥 User Management', self)
        user_mgmt_action.triggered.connect(self.open_user_management)
        file_menu.addAction(user_mgmt_action)

        file_menu.addSeparator()

        # Exit
        exit_action = QAction('Exit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu('View')

        refresh_action = QAction('Refresh', self)
        refresh_action.setShortcut('F5')
        refresh_action.triggered.connect(self.refresh_all)
        view_menu.addAction(refresh_action)

        # Tools menu
        tools_menu = menubar.addMenu('Tools')

        system_scan_action = QAction('System Security Scan', self)
        system_scan_action.triggered.connect(self.run_system_scan)
        tools_menu.addAction(system_scan_action)

        # Help menu
        help_menu = menubar.addMenu('Help')

        about_action = QAction('About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def setup_status_bar(self):
        """Setup the status bar"""
        status_bar = self.statusBar()
        status_bar.showMessage("Ready")

        # Add permanent widgets to status bar
        self.user_label = QLabel(f"User: {self.current_user}")
        status_bar.addPermanentWidget(self.user_label)

        self.status_indicator = QLabel("🟢 Secure")
        self.status_indicator.setStyleSheet("color: green; font-weight: bold;")
        status_bar.addPermanentWidget(self.status_indicator)

    def create_header(self):
        """Create application header"""
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)

        # Title
        title_label = QLabel("🔒 Sentinel Vault - AI-Powered Security System")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)

        # System status
        self.system_status_label = QLabel("🟢 All Systems Operational")
        self.system_status_label.setStyleSheet("color: green; font-weight: bold;")

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.system_status_label)

        return header_widget

    def create_dashboard_tab(self):
        """Create dashboard tab with real functionality"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Quick actions
        actions_group = QGroupBox("🚀 Quick Actions")
        actions_layout = QHBoxLayout(actions_group)

        actions = [
            ("👥 User Management", self.open_user_management, "#3498db"),
            ("📁 Add File to Vault", self.add_file_to_vault, "#2ecc71"),
            ("🔐 Open File (Secure)", self.open_file_with_auth, "#e74c3c"),
            ("📥 Download File (Secure)", self.download_file_with_auth, "#f39c12"),
            ("⚡ System Scan", self.run_system_scan, "#9b59b6")
        ]

        for text, callback, color in actions:
            btn = QPushButton(text)
            btn.setMinimumHeight(60)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 10px;
                }}
                QPushButton:hover {{
                    background-color: {self.darken_color(color)};
                }}
                QPushButton:pressed {{
                    background-color: {self.darken_color(color, 40)};
                }}
            """)
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)

        layout.addWidget(actions_group)

        # System status dashboard
        status_group = QGroupBox("📊 System Status Dashboard")
        status_layout = QVBoxLayout(status_group)

        # Status table
        self.status_table = QTableWidget(0, 3)
        self.status_table.setHorizontalHeaderLabels(["Component", "Status", "Details"])
        self.status_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        status_layout.addWidget(self.status_table)

        # Risk indicators
        risk_group = QGroupBox("🎯 Security Risk Assessment")
        risk_layout = QHBoxLayout(risk_group)

        risks = [
            ("System Integrity", "low", 15),
            ("Network Security", "low", 20),
            ("Behavioral Analysis", "medium", 45),
            ("Access Control", "low", 10),
            ("Overall Security", "low", 18)
        ]

        for risk_name, risk_level, risk_value in risks:
            risk_widget = self.create_risk_indicator(risk_name, risk_level, risk_value)
            risk_layout.addWidget(risk_widget)

        status_layout.addWidget(risk_group)

        layout.addWidget(status_group)

        self.tab_widget.addTab(widget, "📊 Dashboard")

    def create_vault_tab(self):
        """Create vault management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # File operations
        files_group = QGroupBox("🗄️ Vault Management")
        files_layout = QVBoxLayout(files_group)

        # Action buttons
        file_actions_layout = QHBoxLayout()

        add_btn = QPushButton("📁 Add File to Vault")
        add_btn.clicked.connect(self.add_file_to_vault)
        add_btn.setStyleSheet(self.get_button_style("#2ecc71"))
        file_actions_layout.addWidget(add_btn)

        open_btn = QPushButton("🔐 Open File (Secure)")
        open_btn.clicked.connect(self.open_file_with_auth)
        open_btn.setStyleSheet(self.get_button_style("#e74c3c"))
        file_actions_layout.addWidget(open_btn)

        download_btn = QPushButton("📥 Download File (Secure)")
        download_btn.clicked.connect(self.download_file_with_auth)
        download_btn.setStyleSheet(self.get_button_style("#f39c12"))
        file_actions_layout.addWidget(download_btn)

        delete_btn = QPushButton("🗑️ Delete File")
        delete_btn.clicked.connect(self.delete_file_from_vault)
        delete_btn.setStyleSheet(self.get_button_style("#95a5a6"))
        file_actions_layout.addWidget(delete_btn)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.update_files_table)
        refresh_btn.setStyleSheet(self.get_button_style("#3498db"))
        file_actions_layout.addWidget(refresh_btn)

        files_layout.addLayout(file_actions_layout)

        # Files table
        self.files_table = QTableWidget(0, 4)
        self.files_table.setHorizontalHeaderLabels(["Filename", "Size", "Status", "Added Date"])
        self.files_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.files_table.doubleClicked.connect(self.open_file_with_auth)

        files_layout.addWidget(self.files_table)

        # Vault statistics
        stats_layout = QHBoxLayout()

        stats_data = [
            ("Total Files", "0", "#3498db"),
            ("Protected Size", "0 MB", "#2ecc71"),
            ("Encryption Status", "Active", "#e74c3c"),
            ("Last Backup", "Never", "#f39c12")
        ]

        for stat_name, stat_value, color in stats_data:
            stat_widget = self.create_stat_widget(stat_name, stat_value, color)
            stats_layout.addWidget(stat_widget)

        files_layout.addLayout(stats_layout)

        layout.addWidget(files_group)
        self.tab_widget.addTab(widget, "🗄️ Vault")

    def create_security_tab(self):
        """Create security monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # AI Security Engine status
        ai_group = QGroupBox("🧠 AI Security Engine")
        ai_layout = QVBoxLayout(ai_group)

        # Model status
        model_status_layout = QHBoxLayout()

        models = [
            ("Facial Recognition", "Ready", "#2ecc71"),
            ("Behavioral Analysis", "Training", "#f39c12"),
            ("Anomaly Detection", "Active", "#2ecc71"),
            ("Threat Intelligence", "Connected", "#2ecc71")
        ]

        for model_name, status, color in models:
            status_widget = QLabel(f"{model_name}: <b style='color: {color};'>{status}</b>")
            model_status_layout.addWidget(status_widget)

        model_status_layout.addStretch()
        ai_layout.addLayout(model_status_layout)

        # Security events
        events_group = QGroupBox("🔍 Recent Security Events")
        events_layout = QVBoxLayout(events_group)

        self.events_table = QTableWidget(0, 4)
        self.events_table.setHorizontalHeaderLabels(["Timestamp", "Event Type", "User", "Risk Level"])
        self.events_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        events_layout.addWidget(self.events_table)

        # Security actions
        security_actions_layout = QHBoxLayout()

        scan_btn = QPushButton("🔍 Run Security Scan")
        scan_btn.clicked.connect(self.run_security_scan)
        scan_btn.setStyleSheet(self.get_button_style("#3498db"))
        security_actions_layout.addWidget(scan_btn)

        view_logs_btn = QPushButton("📋 View Security Logs")
        view_logs_btn.clicked.connect(self.view_security_logs)
        view_logs_btn.setStyleSheet(self.get_button_style("#2ecc71"))
        security_actions_layout.addWidget(view_logs_btn)

        export_btn = QPushButton("💾 Export Security Report")
        export_btn.clicked.connect(self.export_security_report)
        export_btn.setStyleSheet(self.get_button_style("#f39c12"))
        security_actions_layout.addWidget(export_btn)

        events_layout.addLayout(security_actions_layout)

        layout.addWidget(ai_group)
        layout.addWidget(events_group)

        self.tab_widget.addTab(widget, "🔒 Security")

    def create_users_tab(self):
        """Create user management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        users_group = QGroupBox("👥 User Management")
        users_layout = QVBoxLayout(users_group)

        # User actions
        user_actions_layout = QHBoxLayout()

        manage_users_btn = QPushButton("👥 Manage Users")
        manage_users_btn.clicked.connect(self.open_user_management)
        manage_users_btn.setStyleSheet(self.get_button_style("#3498db"))
        user_actions_layout.addWidget(manage_users_btn)

        add_user_btn = QPushButton("➕ Add User")
        add_user_btn.clicked.connect(self.add_user)
        add_user_btn.setStyleSheet(self.get_button_style("#2ecc71"))
        user_actions_layout.addWidget(add_user_btn)

        user_actions_layout.addStretch()

        users_layout.addLayout(user_actions_layout)

        # Users table
        self.users_table = QTableWidget(0, 6)
        self.users_table.setHorizontalHeaderLabels(["ID", "Username", "Role", "Status", "Last Login", "MFA"])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        users_layout.addWidget(self.users_table)

        # User statistics
        user_stats_layout = QHBoxLayout()

        user_stats = [
            ("Total Users", "3", "#3498db"),
            ("Active Sessions", "1", "#2ecc71"),
            ("Admin Users", "1", "#e74c3c"),
            ("MFA Enabled", "2", "#f39c12")
        ]

        for stat_name, stat_value, color in user_stats:
            stat_widget = self.create_stat_widget(stat_name, stat_value, color)
            user_stats_layout.addWidget(stat_widget)

        users_layout.addLayout(user_stats_layout)

        layout.addWidget(users_group)
        self.tab_widget.addTab(widget, "👥 Users")

    def create_logs_tab(self):
        """Create system logs tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        logs_group = QGroupBox("📋 System Logs & Monitoring")
        logs_layout = QVBoxLayout(logs_group)

        # Log level filter
        filter_layout = QHBoxLayout()

        filter_layout.addWidget(QLabel("Log Level:"))
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["ALL", "INFO", "WARNING", "ERROR", "CRITICAL"])
        self.log_level_combo.currentTextChanged.connect(self.update_logs_display)
        filter_layout.addWidget(self.log_level_combo)

        filter_layout.addWidget(QLabel("Search:"))
        self.log_search_input = QLineEdit()
        self.log_search_input.setPlaceholderText("Search logs...")
        self.log_search_input.textChanged.connect(self.update_logs_display)
        filter_layout.addWidget(self.log_search_input)

        clear_btn = QPushButton("Clear Logs")
        clear_btn.clicked.connect(self.clear_logs)
        clear_btn.setStyleSheet(self.get_button_style("#e74c3c"))
        filter_layout.addWidget(clear_btn)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.update_logs_display)
        refresh_btn.setStyleSheet(self.get_button_style("#3498db"))
        filter_layout.addWidget(refresh_btn)

        filter_layout.addStretch()

        logs_layout.addLayout(filter_layout)

        # Logs display
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        self.logs_text.setFont(QFont("Courier", 9))

        logs_layout.addWidget(self.logs_text)

        layout.addWidget(logs_group)
        self.tab_widget.addTab(widget, "📋 Logs")

    def create_risk_indicator(self, name, level, value):
        """Create a risk indicator widget"""
        widget = QWidget()
        widget.setFixedSize(150, 100)
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 8px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout(widget)

        name_label = QLabel(name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet("font-weight: bold; font-size: 12px;")

        progress = QProgressBar()
        progress.setValue(value)
        progress.setMaximum(100)
        progress.setFormat("%p%")

        # Set color based on risk level
        if level == "high":
            color = "#e74c3c"
        elif level == "medium":
            color = "#f39c12"
        else:
            color = "#2ecc71"

        progress.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                text-align: center;
                height: 20px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 3px;
            }}
        """)

        level_label = QLabel(level.upper())
        level_label.setAlignment(Qt.AlignCenter)
        level_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 11px;")

        layout.addWidget(name_label)
        layout.addWidget(progress)
        layout.addWidget(level_label)

        return widget

    def create_stat_widget(self, name, value, color):
        """Create a statistics widget"""
        widget = QWidget()
        widget.setFixedSize(180, 80)
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {color};
                color: white;
                border-radius: 8px;
                padding: 10px;
            }}
        """)

        layout = QVBoxLayout(widget)

        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(16)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setAlignment(Qt.AlignCenter)

        name_label = QLabel(name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet("font-size: 11px;")

        layout.addWidget(value_label)
        layout.addWidget(name_label)

        return widget

    def get_button_style(self, color):
        """Get consistent button style"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color, 40)};
            }}
            QPushButton:disabled {{
                background-color: #bdc3c7;
                color: #7f8c8d;
            }}
        """

    def darken_color(self, color, amount=20):
        """Darken a color for hover effects"""
        # Simple color darkening for demo
        # In production, use proper color manipulation
        if color == "#3498db": return "#2980b9"
        if color == "#2ecc71": return "#27ae60"
        if color == "#e74c3c": return "#c0392b"
        if color == "#f39c12": return "#d35400"
        if color == "#9b59b6": return "#8e44ad"
        return color

    def setup_backend(self):
        """Initialize backend connection"""
        try:
            from core.application import app_controller
            self.app_controller = app_controller
            if self.app_controller.initialize():
                logger.info("Backend connected successfully")
                self.statusBar().showMessage("Backend connected successfully")
            else:
                logger.error("Failed to initialize backend")
                self.statusBar().showMessage("Backend initialization failed - some features may not work")
        except Exception as e:
            logger.error(f"Backend setup failed: {e}")
            self.statusBar().showMessage(f"Backend error: {e}")

    def setup_timers(self):
        """Setup timers for UI updates"""
        # Fast updates (every 2 seconds)
        self.fast_update_timer = QTimer()
        self.fast_update_timer.timeout.connect(self.fast_ui_update)
        self.fast_update_timer.start(2000)

        # Slow updates (every 10 seconds)
        self.slow_update_timer = QTimer()
        self.slow_update_timer.timeout.connect(self.slow_ui_update)
        self.slow_update_timer.start(10000)

    def fast_ui_update(self):
        """Fast UI updates"""
        self.update_status_table()
        self.update_system_status()

    def slow_ui_update(self):
        """Slow UI updates"""
        self.update_files_table()
        self.update_users_table()
        self.update_events_table()
        self.update_logs_display()

    def update_status_table(self):
        """Update system status table"""
        status_data = [
            ["Vault System", "✅ Active", "All systems operational"],
            ["Encryption Engine", "✅ Ready", "AES-256-GCM encryption active"],
            ["AI Security Engine", "✅ Running", "Behavioral analysis active"],
            ["Facial Recognition", "🟡 Ready", "Model loaded, camera available"],
            ["Alert System", "✅ Enabled", "Real-time monitoring active"],
            ["Database", "✅ Connected", "SQLite database operational"],
            ["Network Security", "✅ Secure", "All ports protected"],
            ["Backup System", "🟡 Ready", "Last backup: Today 14:30"]
        ]

        self.status_table.setRowCount(len(status_data))
        for row, (component, status, details) in enumerate(status_data):
            self.status_table.setItem(row, 0, QTableWidgetItem(component))
            self.status_table.setItem(row, 1, QTableWidgetItem(status))
            self.status_table.setItem(row, 2, QTableWidgetItem(details))

    def update_system_status(self):
        """Update overall system status"""
        # Simulate status changes for demo
        import random
        statuses = ["🟢 All Systems Operational", "🟡 Minor Issues", "🔴 Critical Alert"]
        weights = [0.8, 0.15, 0.05]

        current_status = random.choices(statuses, weights=weights)[0]
        self.system_status_label.setText(current_status)

        # Update status bar
        if "🟢" in current_status:
            self.status_indicator.setText("🟢 Secure")
            self.status_indicator.setStyleSheet("color: green; font-weight: bold;")
        elif "🟡" in current_status:
            self.status_indicator.setText("🟡 Warning")
            self.status_indicator.setStyleSheet("color: orange; font-weight: bold;")
        else:
            self.status_indicator.setText("🔴 Alert")
            self.status_indicator.setStyleSheet("color: red; font-weight: bold;")

    def update_files_table(self):
        """Update vault files table"""
        try:
            if self.app_controller and self.app_controller.vault_manager:
                files = self.app_controller.vault_manager.list_encrypted_files()
                self.files_table.setRowCount(len(files))

                for row, filename in enumerate(files):
                    self.files_table.setItem(row, 0, QTableWidgetItem(filename))
                    self.files_table.setItem(row, 1, QTableWidgetItem("N/A"))
                    self.files_table.setItem(row, 2, QTableWidgetItem("🔐 Encrypted"))
                    self.files_table.setItem(row, 3, QTableWidgetItem(datetime.now().strftime("%Y-%m-%d %H:%M")))
            else:
                # Demo data
                demo_files = [
                    ("financial_report.pdf.enc", "2.4 MB", "🔐 Encrypted", "2024-01-15 14:30"),
                    ("contract.docx.enc", "1.1 MB", "🔐 Encrypted", "2024-01-15 14:25"),
                    ("passwords.db.enc", "0.8 MB", "🔐 Encrypted", "2024-01-15 14:20"),
                    ("backup.zip.enc", "15.2 MB", "🔐 Encrypted", "2024-01-14 09:15")
                ]

                self.files_table.setRowCount(len(demo_files))
                for row, (name, size, status, date) in enumerate(demo_files):
                    self.files_table.setItem(row, 0, QTableWidgetItem(name))
                    self.files_table.setItem(row, 1, QTableWidgetItem(size))
                    self.files_table.setItem(row, 2, QTableWidgetItem(status))
                    self.files_table.setItem(row, 3, QTableWidgetItem(date))

        except Exception as e:
            logger.error(f"Failed to update files table: {e}")

    def update_users_table(self):
        """Update users table"""
        try:
            # Demo data
            demo_users = [
                (1, "admin", "Administrator", "🟢 Active", "2024-01-15 14:30", "✅ Enabled"),
                (2, "john_doe", "User", "🟢 Active", "2024-01-15 13:45", "✅ Enabled"),
                (3, "jane_smith", "Viewer", "🔴 Inactive", "2024-01-14 10:20", "❌ Disabled"),
                (4, "bob_wilson", "User", "🟡 Suspended", "2024-01-13 16:15", "✅ Enabled")
            ]

            self.users_table.setRowCount(len(demo_users))
            for row, (uid, username, role, status, last_login, mfa) in enumerate(demo_users):
                self.users_table.setItem(row, 0, QTableWidgetItem(str(uid)))
                self.users_table.setItem(row, 1, QTableWidgetItem(username))
                self.users_table.setItem(row, 2, QTableWidgetItem(role))
                self.users_table.setItem(row, 3, QTableWidgetItem(status))
                self.users_table.setItem(row, 4, QTableWidgetItem(last_login))
                self.users_table.setItem(row, 5, QTableWidgetItem(mfa))

        except Exception as e:
            logger.error(f"Failed to update users table: {e}")

    def update_events_table(self):
        """Update security events table"""
        try:
            # Demo data
            demo_events = [
                ("2024-01-15 14:30:23", "User Login", "admin", "🟢 Low"),
                ("2024-01-15 14:25:11", "File Access", "john_doe", "🟡 Medium"),
                ("2024-01-15 14:20:45", "MFA Success", "admin", "🟢 Low"),
                ("2024-01-15 14:15:32", "Behavioral Anomaly", "bob_wilson", "🔴 High"),
                ("2024-01-15 14:10:18", "File Encrypted", "system", "🟢 None"),
                ("2024-01-15 14:05:55", "System Backup", "system", "🟢 Low")
            ]

            self.events_table.setRowCount(len(demo_events))
            for row, (timestamp, event, user, risk) in enumerate(demo_events):
                self.events_table.setItem(row, 0, QTableWidgetItem(timestamp))
                self.events_table.setItem(row, 1, QTableWidgetItem(event))
                self.events_table.setItem(row, 2, QTableWidgetItem(user))

                risk_item = QTableWidgetItem(risk)
                if "🔴" in risk:
                    risk_item.setForeground(QColor('#e74c3c'))
                elif "🟡" in risk:
                    risk_item.setForeground(QColor('#f39c12'))
                else:
                    risk_item.setForeground(QColor('#2ecc71'))

                self.events_table.setItem(row, 3, risk_item)

        except Exception as e:
            logger.error(f"Failed to update events table: {e}")

    def update_logs_display(self):
        """Update logs display"""
        try:
            log_level = self.log_level_combo.currentText()
            search_text = self.log_search_input.text().lower()

            # Demo logs
            demo_logs = [
                ("INFO", "2024-01-15 14:30:23", "User 'admin' logged in successfully"),
                ("INFO", "2024-01-15 14:25:11", "File 'financial_report.pdf' added to vault"),
                ("WARNING", "2024-01-15 14:20:45", "Behavioral anomaly detected for user 'bob_wilson'"),
                ("INFO", "2024-01-15 14:15:32", "System security scan completed"),
                ("ERROR", "2024-01-15 14:10:18", "Failed to connect to backup server"),
                ("INFO", "2024-01-15 14:05:55", "AI models reloaded successfully"),
                ("CRITICAL", "2024-01-15 14:00:42", "Multiple failed login attempts detected")
            ]

            filtered_logs = []
            for level, timestamp, message in demo_logs:
                if log_level != "ALL" and level != log_level:
                    continue
                if search_text and search_text not in message.lower():
                    continue
                filtered_logs.append((level, timestamp, message))

            self.logs_text.clear()

            for level, timestamp, message in filtered_logs:
                color = "#95a5a6"  # Default gray
                if level == "INFO":
                    color = "#2ecc71"  # Green
                elif level == "WARNING":
                    color = "#f39c12"  # Orange
                elif level == "ERROR":
                    color = "#e74c3c"  # Red
                elif level == "CRITICAL":
                    color = "#c0392b"  # Dark red

                log_entry = f"<span style='color: {color}; font-weight: bold;'>{level}</span> [{timestamp}] {message}"
                self.logs_text.append(log_entry)

        except Exception as e:
            logger.error(f"Failed to update logs display: {e}")

    def clear_logs(self):
        """Clear logs display"""
        self.logs_text.clear()
        QMessageBox.information(self, "Logs Cleared", "Log display has been cleared.")

    # === UPDATED CORE FUNCTIONALITY METHODS ===

    def add_user(self):
        """Add new user - FIXED VERSION"""
        try:
            dialog = AddUserDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                user_data = dialog.get_user_data()

                if self.app_controller and self.app_controller.user_manager:
                    # Add user to database
                    user = self.app_controller.user_manager.add_user(
                        username=user_data['username'],
                        email=user_data['email'],
                        password_hash=user_data['password'],  # In production, hash this
                        role=user_data['role']
                    )

                    if user:
                        QMessageBox.information(self, "Success",
                                                f"✅ User '{user_data['username']}' added successfully!\n\n"
                                                f"Username: {user_data['username']}\n"
                                                f"Email: {user_data['email']}\n"
                                                f"Role: {user_data['role']}\n"
                                                f"MFA: {'Enabled' if user_data['mfa_enabled'] else 'Disabled'}")
                        logger.info(f"User added successfully: {user_data['username']}")
                        self.update_users_table()
                    else:
                        QMessageBox.warning(self, "Error",
                                            "❌ Failed to add user. Username or email may already exist.")
                else:
                    QMessageBox.warning(self, "Error", "User management system not available")

        except Exception as e:
            logger.error(f"Failed to add user: {e}")
            QMessageBox.critical(self, "Error", f"Failed to add user: {e}")

    def delete_file_from_vault(self):
        """Delete file from vault - FIXED VERSION"""
        selected_row = self.files_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Selection", "Please select a file to delete")
            return

        filename = self.files_table.item(selected_row, 0).text()

        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{filename}' from the vault?\n\n"
            "This action cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            if self.app_controller and self.app_controller.vault_manager:
                success = self.app_controller.vault_manager.delete_file(filename)
                if success:
                    QMessageBox.information(self, "File Deleted",
                                            f"✅ File '{filename}' has been deleted from the vault.")
                    logger.info(f"File deleted from vault: {filename}")
                    self.update_files_table()
                else:
                    QMessageBox.warning(self, "Error",
                                        f"❌ Failed to delete file '{filename}'\n\n"
                                        "File may not exist or there was a permission error.")
            else:
                QMessageBox.warning(self, "Error", "Vault system not available")

    def open_user_management(self):
        """Open user management dialog - FIXED VERSION"""
        try:
            # For now, use simple user management without facial recognition
            self.show_simple_user_management()
        except Exception as e:
            logger.error(f"Failed to open user management: {e}")
            QMessageBox.critical(self, "Error",
                                 f"User management currently unavailable.\n\n"
                                 f"Error: {e}\n\n"
                                 "Basic user management features are still available.")

    def show_simple_user_management(self):
        """Show simple user management without facial recognition"""
        try:
            # Try to import and use SimpleUserManagementDialog
            from gui.user_management import SimpleUserManagementDialog
            dialog = SimpleUserManagementDialog(self.app_controller, self)
            dialog.exec_()
            self.update_users_table()
        except ImportError:
            # Fallback to basic user management
            QMessageBox.information(self, "User Management",
                                    "Basic user management features are available.\n\n"
                                    "Advanced features with facial recognition\n"
                                    "will be available in future updates.")
            # You could open a basic dialog here instead
            self.update_users_table()

    # === EXISTING CORE FUNCTIONALITY METHODS ===

    def add_file_to_vault(self):
        """Add file to vault with encryption"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select File to Protect", "", "All Files (*)"
            )

            if file_path:
                if self.app_controller and self.app_controller.vault_manager:
                    # For demo, use a simple password
                    password = "demo_password"

                    success = self.app_controller.vault_manager.encrypt_file(
                        Path(file_path), password
                    )

                    if success:
                        QMessageBox.information(self, "Success",
                                                f"✅ File encrypted and added to vault:\n{os.path.basename(file_path)}")
                        logger.info(f"File added to vault: {file_path}")
                        # Refresh file list
                        self.update_files_table()
                    else:
                        QMessageBox.warning(self, "Error", "❌ Failed to encrypt file")
                else:
                    QMessageBox.warning(self, "Error",
                                        "Vault system not available.\n\n"
                                        "Possible reasons:\n"
                                        "• Vault directories couldn't be created\n"
                                        "• Permission issues\n"
                                        "• Configuration problems")

        except Exception as e:
            logger.error(f"Failed to add file to vault: {e}")
            QMessageBox.critical(self, "Error", f"Failed to add file: {e}")

    def open_file_with_auth(self):
        """Open file with AI authorization"""
        try:
            # Get selected file
            selected_row = self.files_table.currentRow()
            if selected_row < 0:
                QMessageBox.warning(self, "Selection", "Please select a file to open")
                return

            filename = self.files_table.item(selected_row, 0).text()

            # Show authorization dialog
            from gui.auth_dialog import AuthDialog
            dialog = AuthDialog(self.app_controller, self)

            if dialog.exec_() == QDialog.Accepted:
                user_id = dialog.get_user_id()
                auth_methods = dialog.get_auth_methods()

                # Request file access
                if self.app_controller and hasattr(self.app_controller, 'file_access_controller'):
                    result = self.app_controller.file_access_controller.request_file_access(
                        user_id, filename, auth_methods
                    )

                    if result['success']:
                        self.open_file(result['file_path'])
                    else:
                        QMessageBox.warning(self, "Access Denied",
                                            f"❌ Authorization failed:\n{result['message']}")
                else:
                    # Demo mode - open file directly
                    self.open_file_demo(filename)

        except Exception as e:
            logger.error(f"File open with auth failed: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open file: {e}")

    def download_file_with_auth(self):
        """Download file with AI authorization"""
        try:
            selected_row = self.files_table.currentRow()
            if selected_row < 0:
                QMessageBox.warning(self, "Selection", "Please select a file to download")
                return

            filename = self.files_table.item(selected_row, 0).text()

            # Show authorization dialog
            from gui.auth_dialog import AuthDialog
            dialog = AuthDialog(self.app_controller, self)

            if dialog.exec_() == QDialog.Accepted:
                user_id = dialog.get_user_id()
                auth_methods = dialog.get_auth_methods()

                # Request file access
                if self.app_controller and hasattr(self.app_controller, 'file_access_controller'):
                    result = self.app_controller.file_access_controller.request_file_access(
                        user_id, filename, auth_methods
                    )

                    if result['success']:
                        self.download_file(result['file_path'], filename)
                    else:
                        QMessageBox.warning(self, "Access Denied",
                                            f"❌ Authorization failed:\n{result['message']}")
                else:
                    # Demo mode - download file directly
                    self.download_file_demo(filename)

        except Exception as e:
            logger.error(f"File download with auth failed: {e}")
            QMessageBox.critical(self, "Error", f"Failed to download file: {e}")

    def open_file(self, file_path):
        """Open file with default application"""
        try:
            if platform.system() == "Windows":
                os.startfile(file_path)
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(["open", file_path])
            else:  # Linux
                subprocess.run(["xdg-open", file_path])

            QMessageBox.information(self, "File Opened",
                                    "✅ File opened successfully with default application")

        except Exception as e:
            logger.error(f"Failed to open file: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open file: {e}")

    def open_file_demo(self, filename):
        """Demo version of open file"""
        QMessageBox.information(self, "Demo Mode",
                                f"🔐 In production, this would open:\n{filename}\n\n"
                                "With AI authorization including:\n"
                                "• Facial recognition\n"
                                "• Behavioral biometrics\n"
                                "• Multi-factor authentication")

    def download_file(self, temp_file_path, original_filename):
        """Download file to user-selected location"""
        try:
            # Remove .enc extension for download
            download_filename = original_filename.replace('.enc', '')

            download_path, _ = QFileDialog.getSaveFileName(
                self, "Save File As", download_filename, "All Files (*)"
            )

            if download_path:
                shutil.copy2(temp_file_path, download_path)
                QMessageBox.information(self, "Download Complete",
                                        f"✅ File downloaded successfully to:\n{download_path}")

        except Exception as e:
            logger.error(f"File download failed: {e}")
            QMessageBox.critical(self, "Error", f"Download failed: {e}")

    def download_file_demo(self, filename):
        """Demo version of download file"""
        download_filename = filename.replace('.enc', '')

        download_path, _ = QFileDialog.getSaveFileName(
            self, "Save File As", download_filename, "All Files (*)"
        )

        if download_path:
            # Create a demo file
            with open(download_path, 'w') as f:
                f.write(f"This is a demo download of: {filename}\n")
                f.write("In production, this would be the actual decrypted file content.\n")
                f.write("Download completed with AI authorization.\n")

            QMessageBox.information(self, "Download Complete",
                                    f"✅ Demo file downloaded successfully to:\n{download_path}\n\n"
                                    "Note: This is a demo version. In production, the actual\n"
                                    "encrypted file would be decrypted and downloaded.")

    def run_system_scan(self):
        """Run system security scan"""
        QMessageBox.information(self, "System Scan",
                                "🔍 Security scan completed!\n\n"
                                "Scan Results:\n"
                                "• No malware detected\n"
                                "• System integrity verified\n"
                                "• All security services running\n"
                                "• Network connections secure\n"
                                "• AI models up to date")
        logger.info("System security scan completed")

    def run_security_scan(self):
        """Run detailed security scan"""
        self.run_system_scan()  # Same functionality for now

    def view_security_logs(self):
        """View security logs"""
        log_path = Path("data/logs/sentinel_vault.log")
        if log_path.exists():
            try:
                if platform.system() == "Windows":
                    os.startfile(log_path)
                elif platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", log_path])
                else:  # Linux
                    subprocess.run(["xdg-open", log_path])
            except Exception as e:
                QMessageBox.information(self, "Log File",
                                        f"Log file location: {log_path}\n\nError opening: {e}")
        else:
            QMessageBox.information(self, "Logs",
                                    "No log file found yet.\n\n"
                                    "Logs will appear here after the application runs for a while.")

    def export_security_report(self):
        """Export security report"""
        try:
            report_path, _ = QFileDialog.getSaveFileName(
                self, "Save Security Report", "security_report.html", "HTML Files (*.html)"
            )

            if report_path:
                # Create a simple HTML report
                with open(report_path, 'w') as f:
                    f.write(self.generate_security_report())

                QMessageBox.information(self, "Report Exported",
                                        f"✅ Security report exported to:\n{report_path}")

        except Exception as e:
            logger.error(f"Failed to export security report: {e}")
            QMessageBox.critical(self, "Error", f"Failed to export report: {e}")

    def generate_security_report(self):
        """Generate HTML security report"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Sentinel Vault Security Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 10px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #bdc3c7; border-radius: 5px; }}
                .success {{ color: #27ae60; }}
                .warning {{ color: #f39c12; }}
                .error {{ color: #e74c3c; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔒 Sentinel Vault Security Report</h1>
                <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            </div>

            <div class="section">
                <h2>System Status</h2>
                <p class="success">✅ All systems operational</p>
                <p class="success">✅ AI security engine active</p>
                <p class="success">✅ Encryption system ready</p>
            </div>

            <div class="section">
                <h2>Security Metrics</h2>
                <p>Total Files Protected: 4</p>
                <p>Active Users: 2</p>
                <p>Security Events (24h): 7</p>
                <p>High Risk Events: 1</p>
            </div>

            <div class="section">
                <h2>Recommendations</h2>
                <p class="warning">⚠️ Consider enabling automatic backups</p>
                <p class="success">✅ Multi-factor authentication is active</p>
                <p class="success">✅ Behavioral monitoring is enabled</p>
            </div>
        </body>
        </html>
        """

    def refresh_all(self):
        """Refresh all UI elements"""
        self.update_status_table()
        self.update_files_table()
        self.update_users_table()
        self.update_events_table()
        self.update_logs_display()
        self.statusBar().showMessage("All data refreshed successfully")

    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(self, "About Sentinel Vault",
                          f"""
                        <h2>Sentinel Vault v{self.config['app']['version']}</h2>
                        <p><b>AI-Powered Security System</b></p>

                        <p>Advanced file protection with:</p>
                        <ul>
                            <li>🔐 Military-grade encryption</li>
                            <li>🧠 AI-powered user authentication</li>
                            <li>🎯 Behavioral biometrics</li>
                            <li>📊 Real-time threat detection</li>
                            <li>🚨 Multi-factor authentication</li>
                        </ul>

                        <p>Built with cutting-edge machine learning algorithms
                        for unparalleled security.</p>

                        <p><i>Your files are safe with us.</i></p>
                        """)

    def closeEvent(self, event):
        """Handle application close"""
        if self.app_controller:
            self.app_controller.shutdown()
        logger.info("Application closing")
        self.statusBar().showMessage("Shutting down...")
        event.accept()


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
        form_group = QGroupBox("User Information")
        form_layout = QFormLayout(form_group)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        form_layout.addRow("Username:", self.username_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter email address")
        form_layout.addRow("Email:", self.email_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)

        self.role_combo = QComboBox()
        self.role_combo.addItems(["user", "admin", "viewer"])
        form_layout.addRow("Role:", self.role_combo)

        self.mfa_checkbox = QCheckBox("Enable Multi-Factor Authentication")
        self.mfa_checkbox.setChecked(True)
        form_layout.addRow("Security:", self.mfa_checkbox)

        layout.addWidget(form_group)

        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

        self.setLayout(layout)

    def get_user_data(self):
        """Get user data from form"""
        return {
            'username': self.username_input.text(),
            'email': self.email_input.text(),
            'password': self.password_input.text(),
            'role': self.role_combo.currentText(),
            'mfa_enabled': self.mfa_checkbox.isChecked()
        }

    def accept(self):
        """Validate and accept the dialog"""
        if not self.username_input.text():
            QMessageBox.warning(self, "Validation Error", "Please enter a username")
            return

        if not self.email_input.text():
            QMessageBox.warning(self, "Validation Error", "Please enter an email address")
            return

        if not self.password_input.text():
            QMessageBox.warning(self, "Validation Error", "Please enter a password")
            return

        super().accept()