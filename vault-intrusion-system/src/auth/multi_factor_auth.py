import time
import base64
import hashlib
import hmac
import qrcode
from io import BytesIO
from PIL import Image
from loguru import logger


class MultiFactorAuth:
    def __init__(self, config):
        self.config = config

    def generate_totp_secret(self):
        """Generate a base32 secret for TOTP"""
        import secrets
        return base64.b32encode(secrets.token_bytes(10)).decode('utf-8')

    def generate_totp(self, secret, time_interval=30):
        """Generate TOTP code for the current time interval"""
        try:
            # Ensure secret is properly padded
            secret = secret + '=' * ((8 - len(secret) % 8) % 8)
            key = base64.b32decode(secret, casefold=True)

            current_time = int(time.time() // time_interval)
            msg = current_time.to_bytes(8, byteorder='big')

            hmac_digest = hmac.new(key, msg, hashlib.sha1).digest()

            offset = hmac_digest[-1] & 0x0f
            code = ((hmac_digest[offset] & 0x7f) << 24 |
                    (hmac_digest[offset + 1] & 0xff) << 16 |
                    (hmac_digest[offset + 2] & 0xff) << 8 |
                    (hmac_digest[offset + 3] & 0xff))
            code = code % 1000000

            return str(code).zfill(6)
        except Exception as e:
            logger.error(f"TOTP generation failed: {e}")
            return None

    def verify_totp(self, secret, code, time_interval=30, window=1):
        """Verify TOTP code with a window for time drift"""
        try:
            for i in range(-window, window + 1):
                expected_code = self.generate_totp(secret, time_interval + i)
                if expected_code and hmac.compare_digest(expected_code, code):
                    return True
            return False
        except Exception as e:
            logger.error(f"TOTP verification failed: {e}")
            return False

    def generate_qr_code(self, secret, username, issuer="Sentinel Vault"):
        """Generate QR code for authenticator app setup"""
        try:
            # Create otpauth URL
            otpauth_url = f"otpauth://totp/{issuer}:{username}?secret={secret}&issuer={issuer}"

            # Generate QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(otpauth_url)
            qr.make(fit=True)

            img = qr.make_image(fill_color="black", back_color="white")

            # Convert to bytes for display
            img_bytes = BytesIO()
            img.save(img_bytes, format='PNG')
            img_bytes.seek(0)

            return img_bytes
        except Exception as e:
            logger.error(f"QR code generation failed: {e}")
            return None

    def generate_backup_codes(self, count=10):
        """Generate backup codes for MFA recovery"""
        import secrets
        backup_codes = []

        for _ in range(count):
            # Generate 8-character alphanumeric codes
            code = ''.join(secrets.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ234567') for _ in range(8))
            backup_codes.append(code)

        return backup_codes