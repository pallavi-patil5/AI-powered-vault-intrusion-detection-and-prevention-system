from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QProgressBar, QGroupBox, QSplitter, QTextEdit,
                             QTabWidget, QHeaderView, QFrame)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont, QColor
from datetime import datetime
import random
from loguru import logger


class Dashboard(QWidget):
    def __init__(self, config, user_manager, alert_manager):
        super().__init__()
        self.config = config
        self.user_manager = user_manager
        self.alert_manager = alert_manager
        self.setup_ui()
        self.setup_timers()

    def setup_ui(self):
        """Setup the dashboard interface"""
        self.setWindowTitle(f"{self.config['app']['name']} - Dashboard")

        main_layout = QHBoxLayout()

        # Left sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)

        # Main content area
        content_area = self.create_content_area()
        main_layout.addWidget(content_area, 1)  # Stretch factor 1

        self.setLayout(main_layout)

    def create_sidebar(self):
        """Create the sidebar with quick actions"""
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                color: white;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 20, 15, 20)

        # User info
        user_group = QGroupBox("User Session")
        user_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-weight: bold;
            }
        """)
        user_layout = QVBoxLayout(user_group)

        user_label = QLabel("Admin User")
        user_label.setStyleSheet("color: #3498db; font-size: 14px;")
        user_layout.addWidget(user_label)

        status_label = QLabel("🟢 Session Active")
        status_label.setStyleSheet("color: #2ecc71;")
        user_layout.addWidget(status_label)

        layout.addWidget(user_group)

        # Quick actions
        actions_group = QGroupBox("Quick Actions")
        actions_group.setStyleSheet("""
            QGroupBox {
                color: white;
                font-weight: bold;
            }
        """)
        actions_layout = QVBoxLayout(actions_group)

        buttons = [
            ("🔒 Lock Vault", self.lock_vault),
            ("📊 View Logs", self.view_logs),
            ("⚙️ Settings", self.open_settings),
            ("🔄 System Scan", self.run_system_scan),
            ("📱 MFA Setup", self.setup_mfa)
        ]

        for text, callback in buttons:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #34495e;
                    color: white;
                    border: none;
                    padding: 8px;
                    text-align: left;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background-color: #3498db;
                }
            """)
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)

        layout.addWidget(actions_group)
        layout.addStretch()

        sidebar.setLayout(layout)
        return sidebar

    def create_content_area(self):
        """Create the main content area"""
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)

        # Header with system status
        header = self.create_header()
        layout.addWidget(header)

        # Tab widget for different sections
        self.tab_widget = QTabWidget()

        # Dashboard tab
        dashboard_tab = self.create_dashboard_tab()
        self.tab_widget.addTab(dashboard_tab, "📊 Dashboard")

        # Security tab
        security_tab = self.create_security_tab()
        self.tab_widget.addTab(security_tab, "🔒 Security")

        # Vault tab
        vault_tab = self.create_vault_tab()
        self.tab_widget.addTab(vault_tab, "🗄️ Vault")

        # Users tab
        users_tab = self.create_users_tab()
        self.tab_widget.addTab(users_tab, "👥 Users")

        layout.addWidget(self.tab_widget)

        return content_widget

    def create_header(self):
        """Create dashboard header"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #ecf0f1;
                padding: 15px;
                border-radius: 5px;
            }
        """)

        layout = QHBoxLayout(header)

        # System status
        status_layout = QVBoxLayout()

        title = QLabel("System Status Overview")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)

        status_text = QLabel("🟢 All Systems Operational")
        status_text.setStyleSheet("color: #27ae60; font-size: 14px;")

        status_layout.addWidget(title)
        status_layout.addWidget(status_text)

        # Risk indicators
        risk_layout = QHBoxLayout()

        risks = [
            ("Behavioral Risk", 25),
            ("Network Risk", 15),
            ("System Risk", 10),
            ("Overall Risk", 18)
        ]

        for risk_name, risk_value in risks:
            risk_widget = self.create_risk_indicator(risk_name, risk_value)
            risk_layout.addWidget(risk_widget)

        status_layout.addLayout(risk_layout)
        layout.addLayout(status_layout)
        layout.addStretch()

        return header

    def create_risk_indicator(self, name, value):
        """Create a risk indicator widget"""
        widget = QFrame()
        widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 10px;
            }
        """)

        layout = QVBoxLayout(widget)

        name_label = QLabel(name)
        name_label.setStyleSheet("font-size: 12px; color: #7f8c8d;")

        progress = QProgressBar()
        progress.setValue(value)
        progress.setMaximum(100)

        # Set color based on risk level
        if value < 30:
            color = "#2ecc71"
        elif value < 60:
            color = "#f39c12"
        else:
            color = "#e74c3c"

        progress.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #bdc3c7;
                border-radius: 3px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {color};
            }}
        """)

        value_label = QLabel(f"{value}%")
        value_label.setStyleSheet(f"color: {color}; font-weight: bold;")

        layout.addWidget(name_label)
        layout.addWidget(progress)
        layout.addWidget(value_label)

        return widget

    def create_dashboard_tab(self):
        """Create the main dashboard tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Statistics row
        stats_layout = QHBoxLayout()

        stats_data = [
            ("Security Events", "1,234", "#e74c3c"),
            ("Files Protected", "567", "#3498db"),
            ("Users Active", "3", "#2ecc71"),
            ("Uptime", "99.8%", "#f39c12")
        ]

        for stat_name, stat_value, color in stats_data:
            stat_widget = self.create_stat_card(stat_name, stat_value, color)
            stats_layout.addWidget(stat_widget)

        layout.addLayout(stats_layout)

        # Recent events table
        events_group = QGroupBox("Recent Security Events")
        events_layout = QVBoxLayout(events_group)

        self.events_table = QTableWidget(0, 5)
        self.events_table.setHorizontalHeaderLabels(["Time", "Event", "User", "Risk", "Status"])
        self.events_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        events_layout.addWidget(self.events_table)
        layout.addWidget(events_group)

        return widget

    def create_stat_card(self, name, value, color):
        """Create a statistics card"""
        widget = QFrame()
        widget.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                color: white;
                border-radius: 8px;
                padding: 15px;
            }}
        """)

        layout = QVBoxLayout(widget)

        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(24)
        value_font.setBold(True)
        value_label.setFont(value_font)

        name_label = QLabel(name)
        name_label.setStyleSheet("font-size: 14px;")

        layout.addWidget(value_label)
        layout.addWidget(name_label)

        return widget

    def create_security_tab(self):
        """Create the security monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # AI Engine status
        ai_group = QGroupBox("AI Security Engine")
        ai_layout = QVBoxLayout(ai_group)

        # Model status
        model_status_layout = QHBoxLayout()

        models = [
            ("Behavioral Model", "Trained", "#2ecc71"),
            ("Facial Recognition", "Ready", "#2ecc71"),
            ("Anomaly Detection", "Active", "#2ecc71")
        ]

        for model_name, status, color in models:
            status_widget = QLabel(f"{model_name}: {status}")
            status_widget.setStyleSheet(f"color: {color}; font-weight: bold;")
            model_status_layout.addWidget(status_widget)

        model_status_layout.addStretch()
        ai_layout.addLayout(model_status_layout)

        layout.addWidget(ai_group)

        # Threat intelligence
        threat_group = QGroupBox("Threat Intelligence")
        threat_layout = QVBoxLayout(threat_group)

        threat_info = QLabel("Last threat scan: Today 14:30\nNo active threats detected")
        threat_info.setStyleSheet("color: #27ae60;")
        threat_layout.addWidget(threat_info)

        layout.addWidget(threat_group)

        return widget

    def create_vault_tab(self):
        """Create the vault management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # File operations
        files_group = QGroupBox("Vault Files")
        files_layout = QVBoxLayout(files_group)

        self.files_table = QTableWidget(0, 4)
        self.files_table.setHorizontalHeaderLabels(["Filename", "Size", "Status", "Last Accessed"])
        files_layout.addWidget(self.files_table)

        # Action buttons
        action_layout = QHBoxLayout()
        add_btn = QPushButton("Add File to Vault")
        add_btn.clicked.connect(self.add_file_to_vault)
        action_layout.addWidget(add_btn)

        remove_btn = QPushButton("Remove File")
        remove_btn.clicked.connect(self.remove_file_from_vault)
        action_layout.addWidget(remove_btn)

        encrypt_btn = QPushButton("Encrypt All")
        encrypt_btn.clicked.connect(self.encrypt_all_files)
        action_layout.addWidget(encrypt_btn)

        files_layout.addLayout(action_layout)
        layout.addWidget(files_group)

        return widget

    def create_users_tab(self):
        """Create the user management tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        users_group = QGroupBox("Authorized Users")
        users_layout = QVBoxLayout(users_group)

        self.users_table = QTableWidget(0, 5)
        self.users_table.setHorizontalHeaderLabels(["Username", "Role", "Last Login", "Status", "MFA"])
        users_layout.addWidget(self.users_table)

        layout.addWidget(users_group)

        return widget

    def setup_timers(self):
        """Setup timers for dashboard updates"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_dashboard)
        self.update_timer.start(3000)  # Update every 3 seconds

    def update_dashboard(self):
        """Update dashboard with current data"""
        self.update_events_table()
        self.update_files_table()
        self.update_users_table()

    def update_events_table(self):
        """Update security events table"""
        # Mock data for demonstration
        mock_events = [
            ("14:30:23", "User Login", "admin", "Low", "Resolved"),
            ("14:25:11", "File Access", "user1", "Medium", "Investigating"),
            ("14:20:45", "MFA Success", "admin", "None", "Resolved"),
            ("14:15:32", "Behavioral Anomaly", "user2", "High", "Alert Sent")
        ]

        self.events_table.setRowCount(len(mock_events))

        for row, event in enumerate(mock_events):
            for col, value in enumerate(event):
                item = QTableWidgetItem(str(value))

                # Color code based on risk level
                if col == 3:  # Risk column
                    if value == "High":
                        item.setForeground(QColor('#e74c3c'))
                    elif value == "Medium":
                        item.setForeground(QColor('#f39c12'))
                    elif value == "Low":
                        item.setForeground(QColor('#2ecc71'))

                self.events_table.setItem(row, col, item)

    def update_files_table(self):
        """Update vault files table"""
        mock_files = [
            ("financial_report.pdf", "2.4 MB", "Encrypted", "14:30"),
            ("contract.docx", "1.1 MB", "Encrypted", "14:25"),
            ("passwords.db", "0.8 MB", "Encrypted", "14:20")
        ]

        self.files_table.setRowCount(len(mock_files))

        for row, file_info in enumerate(mock_files):
            for col, value in enumerate(file_info):
                self.files_table.setItem(row, col, QTableWidgetItem(str(value)))

    def update_users_table(self):
        """Update users table"""
        mock_users = [
            ("admin", "Administrator", "14:30", "Active", "Enabled"),
            ("user1", "Standard", "13:45", "Active", "Enabled"),
            ("user2", "Standard", "12:20", "Inactive", "Enabled")
        ]

        self.users_table.setRowCount(len(mock_users))

        for row, user_info in enumerate(mock_users):
            for col, value in enumerate(user_info):
                item = QTableWidgetItem(str(value))

                # Color code status
                if col == 3:  # Status column
                    if value == "Active":
                        item.setForeground(QColor('#2ecc71'))
                    else:
                        item.setForeground(QColor('#e74c3c'))

                self.users_table.setItem(row, col, item)

    # Action methods
    def lock_vault(self):
        logger.info("Vault lock requested")
        QMessageBox.information(self, "Vault Locked", "The vault has been securely locked.")

    def view_logs(self):
        logger.info("View logs requested")

    def open_settings(self):
        logger.info("Settings opened")

    def run_system_scan(self):
        logger.info("System scan initiated")

    def setup_mfa(self):
        logger.info("MFA setup requested")

    def add_file_to_vault(self):
        logger.info("Add file to vault requested")

    def remove_file_from_vault(self):
        logger.info("Remove file from vault requested")

    def encrypt_all_files(self):
        logger.info("Encrypt all files requested")