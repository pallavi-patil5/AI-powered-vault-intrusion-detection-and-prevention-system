import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
from pathlib import Path
from loguru import logger


class EncryptionEngine:
    def __init__(self, config):
        self.config = config

    def derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive encryption key from password using PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=self.config['vault']['key_derivation_iterations'],
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))

    def encrypt_data(self, data: bytes, password: str) -> tuple[bytes, bytes]:
        """Encrypt data with password"""
        try:
            salt = os.urandom(16)
            key = self.derive_key(password, salt)
            fernet = Fernet(key)

            encrypted_data = fernet.encrypt(data)
            return salt, encrypted_data

        except Exception as e:
            logger.error(f"Data encryption failed: {e}")
            raise

    def decrypt_data(self, encrypted_data: bytes, salt: bytes, password: str) -> bytes:
        """Decrypt data with password and salt"""
        try:
            key = self.derive_key(password, salt)
            fernet = Fernet(key)

            decrypted_data = fernet.decrypt(encrypted_data)
            return decrypted_data

        except Exception as e:
            logger.error(f"Data decryption failed: {e}")
            raise

    def encrypt_file(self, input_path: Path, output_path: Path, password: str) -> bool:
        """Encrypt a file"""
        try:
            with open(input_path, 'rb') as file:
                file_data = file.read()

            salt, encrypted_data = self.encrypt_data(file_data, password)

            with open(output_path, 'wb') as file:
                file.write(salt + encrypted_data)

            logger.info(f"File encrypted: {input_path.name}")
            return True

        except Exception as e:
            logger.error(f"File encryption failed: {e}")
            return False

    def decrypt_file(self, input_path: Path, output_path: Path, password: str) -> bool:
        """Decrypt a file"""
        try:
            with open(input_path, 'rb') as file:
                salt = file.read(16)
                encrypted_data = file.read()

            decrypted_data = self.decrypt_data(encrypted_data, salt, password)

            with open(output_path, 'wb') as file:
                file.write(decrypted_data)

            logger.info(f"File decrypted: {input_path.name}")
            return True

        except Exception as e:
            logger.error(f"File decryption failed: {e}")
            return False