# Sentinel Vault - Advanced Intrusion Detection System

## Overview

**Sentinel Vault** is a state-of-the-art, AI-powered vault intrusion detection and prevention system designed to protect sensitive data with multi-layered security. Combining machine learning anomaly detection, biometric authentication, behavioral analysis, honeypot traps, and real-time monitoring, it provides comprehensive protection for digital vaults containing encrypted files and critical assets.

This system simulates a high-security vault environment with decoy honeypot files to trap intruders, blockchain-based immutable logging for audits, and a user-friendly GUI dashboard for management.

## Key Features

- **AI-Powered Anomaly Detection**: Ensemble ML models for detecting unusual access patterns and threats.
- **Multi-Factor Biometric Authentication**: Facial recognition + behavioral analysis for user verification.
- **Real-Time Monitoring**: System, facial, and behavior monitoring with instant alerts.
- **Honeypot Deception**: Decoy files (e.g., fake passwords, secrets) to lure and identify attackers.
- **End-to-End Encryption**: Secure file storage and access control.
- **Blockchain Logging**: Tamper-proof audit trails.
- **GUI Dashboard**: Intuitive interface for enrollment, login, user management, and monitoring.
- **Automated Threat Response**: Alert manager and response engine for incident handling.
- **Comprehensive Testing**: Unit tests for core components.

## Project Structure

```
EDAI-5/
├── data/
│   ├── sentinel_vault.db          # SQLite database
│   ├── logs/                      # Application logs
│   └── vault/
│       ├── encrypted_files/       # Legitimate encrypted documents
│       └── honeypot_files/        # Decoy bait files
└── vault-intrusion-system/
    ├── config.yaml                # Configuration
    ├── setup_project.py           # Project setup script
    ├── src/
    │   ├── ai_engine/             # ML models and threat intel
    │   ├── alerts/                # Notification and response
    │   ├── auth/                  # Authentication modules
    │   ├── core/                  # Vault core logic
    │   ├── database/              # DB and blockchain logging
    │   ├── gui/                   # Tkinter GUI components
    │   ├── monitoring/            # Real-time monitors
    │   └── utils/                 # Helpers and security utils
    ├── tests/                     # Unit tests
    └── data/                      # Local data dirs
```

## Prerequisites

- Python 3.8+
- OpenCV (for facial recognition)
- scikit-learn, TensorFlow/PyTorch (for AI models)
- SQLite
- Other deps in `requirements.txt` (if present)

## Quick Setup & Run

1. **Clone/Navigate**:
   ```
   cd c:/Users/Pallavi/Downloads/EDAI-5
   cd vault-intrusion-system
   ```

2. **Install Dependencies**:
   ```
   pip install -r requirements.txt
   ```
   (Or manually: `pip install opencv-python scikit-learn numpy pandas tkinter sqlite3 etc.`)

3. **Setup Project**:
   ```
   python setup_project.py
   ```
   This initializes DB, models, data dirs, and honeypots.

4. **Run the System**:
   ```
   python main.py  # or src/core/application.py
   ```
   Launches the GUI login window.

5. **User Enrollment**:
   - First run: Enroll as admin via facial scan and behavior baseline.
   - Access dashboard for file management, monitoring, and alerts.

## Usage

- **Login**: Facial recognition + MFA.
- **Dashboard**: View real-time threats, access vault files, manage users.
- **Monitoring**: Alerts on intrusions (honeypot access, anomalies).
- Logs in `data/logs/sentinel_vault.log`.

## Security Notes

- Honeypots contain fake sensitive data to detect intruders.
- All access logged immutably via blockchain.
- Models trained on behavioral data for zero-day threat detection.

## Tests

```
cd vault-intrusion-system
pytest tests/
```

## Future Enhancements

- Cloud integration
- Mobile app
- Advanced AI (LLM-based threat analysis)
- Hardware integration (cameras, sensors)

## License

MIT License - See `LICENSE` file (create if needed).

---

**Built for EDAI-5 Project** - Advanced security through AI and deception engineering.

