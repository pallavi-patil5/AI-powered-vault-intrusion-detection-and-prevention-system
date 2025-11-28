import os


class Config:
    # Path configurations
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    MODELS_DIR = os.path.join(BASE_DIR, 'models')
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    AUTHORIZED_USERS_DIR = os.path.join(DATA_DIR, 'authorized_users')
    LOGS_DIR = os.path.join(DATA_DIR, 'logs')

    # Webcam settings
    CAMERA_INDEX = 0
    FRAME_RATE = 2  # FPS for processing
    FACE_DETECTION_CONFIDENCE = 0.8

    # Alert settings
    ALERT_COOLDOWN = 30  # seconds
    MAX_ALERTS_PER_HOUR = 10

    # File monitoring
    PROTECTED_EXTENSIONS = ['.doc', '.docx', '.pdf', '.txt', '.xlsx', '.pptx', '.jpg', '.png']
    VAULT_DIRECTORY = os.path.join(BASE_DIR, 'protected_vault')

    # Behavioral analysis
    SUSPICIOUS_PROCESSES = ['taskmgr', 'cmd', 'powershell', 'regedit']
    MAX_LOGIN_ATTEMPTS = 3

    def __init__(self):
        self._create_directories()

    def _create_directories(self):
        os.makedirs(self.AUTHORIZED_USERS_DIR, exist_ok=True)
        os.makedirs(self.LOGS_DIR, exist_ok=True)
        os.makedirs(self.VAULT_DIRECTORY, exist_ok=True)