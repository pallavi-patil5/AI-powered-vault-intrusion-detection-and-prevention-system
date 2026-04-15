import secrets
import string
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from loguru import logger


class SecurityUtils:
    @staticmethod
    def generate_secure_password(length=16):
        """Generate a secure random password"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    @staticmethod
    def generate_mfa_secret():
        """Generate a base32 secret for MFA"""
        return base64.b32encode(secrets.token_bytes(10)).decode('utf-8')

    @staticmethod
    def hash_password(password, salt=None):
        """Hash password with salt using SHA256"""
        if salt is None:
            salt = secrets.token_bytes(16)

        hasher = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return salt + hasher

    @staticmethod
    def verify_password(password, hashed):
        """Verify password against hash"""
        salt = hashed[:16]
        stored_hash = hashed[16:]
        new_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return secrets.compare_digest(stored_hash, new_hash)

    @staticmethod
    def generate_encryption_key():
        """Generate a Fernet encryption key"""
        return Fernet.generate_key()

    @staticmethod
    def derive_key_from_password(password, salt):
        """Derive encryption key from password"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))