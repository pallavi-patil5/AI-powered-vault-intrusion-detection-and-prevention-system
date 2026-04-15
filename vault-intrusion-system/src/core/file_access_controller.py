import os
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
from loguru import logger
import cv2


class FileAccessController:
    def __init__(self, config, vault_manager, user_authenticator):
        self.config = config
        self.vault_manager = vault_manager
        self.user_authenticator = user_authenticator
        self.access_log = []

    def request_file_access(self, user_id, filename, auth_methods=None):
        """Request access to a file with AI authorization"""
        try:
            if auth_methods is None:
                auth_methods = ['facial', 'behavioral']

            logger.info(f"File access requested - User: {user_id}, File: {filename}, Methods: {auth_methods}")

            # Check if file exists
            encrypted_files = self.vault_manager.list_encrypted_files()
            if filename not in encrypted_files:
                raise FileNotFoundError(f"File not found in vault: {filename}")

            # Perform authorization
            auth_result = self.perform_authorization(user_id, auth_methods)

            if auth_result['success']:
                # Grant access
                file_path = self.grant_file_access(user_id, filename)

                # Log access
                self.log_access(user_id, filename, True, auth_result)

                return {
                    'success': True,
                    'file_path': file_path,
                    'message': 'Access granted',
                    'auth_details': auth_result
                }
            else:
                # Deny access
                self.log_access(user_id, filename, False, auth_result)

                return {
                    'success': False,
                    'file_path': None,
                    'message': 'Access denied - Authorization failed',
                    'auth_details': auth_result
                }

        except Exception as e:
            logger.error(f"File access request failed: {e}")
            return {
                'success': False,
                'file_path': None,
                'message': f'Access failed: {e}',
                'auth_details': None
            }

    def perform_authorization(self, user_id, auth_methods):
        """Perform AI-based authorization"""
        try:
            auth_results = {}

            for method in auth_methods:
                if method == 'facial':
                    auth_results['facial'] = self.perform_facial_authorization(user_id)
                elif method == 'behavioral':
                    auth_results['behavioral'] = self.perform_behavioral_authorization(user_id)
                elif method == 'password':
                    auth_results['password'] = self.perform_password_authorization(user_id)

            # Determine overall success
            successful_methods = [k for k, v in auth_results.items() if v.get('success', False)]
            success = len(successful_methods) >= 2  # At least 2 methods must succeed

            return {
                'success': success,
                'methods': auth_results,
                'successful_methods': successful_methods,
                'timestamp': datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"Authorization failed: {e}")
            return {
                'success': False,
                'methods': {},
                'successful_methods': [],
                'error': str(e)
            }

    def perform_facial_authorization(self, user_id):
        """Perform facial recognition authorization"""
        try:
            # Capture face image (in real app, this would use webcam)
            temp_image = self.capture_face_image()

            if temp_image and os.path.exists(temp_image):
                is_match, confidence = self.user_authenticator.verify_user_face(temp_image, user_id)

                # Cleanup
                try:
                    os.remove(temp_image)
                except:
                    pass

                return {
                    'success': is_match,
                    'confidence': confidence,
                    'method': 'facial'
                }
            else:
                return {
                    'success': False,
                    'error': 'Could not capture face image',
                    'method': 'facial'
                }

        except Exception as e:
            logger.error(f"Facial authorization failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'facial'
            }

    def perform_behavioral_authorization(self, user_id):
        """Perform behavioral biometrics authorization"""
        try:
            # Get current session behavior data
            current_behavior = self.get_current_behavior_data()

            anomaly_score = self.user_authenticator.verify_behavioral_pattern(user_id, current_behavior)

            # Consider successful if behavior is not too anomalous
            success = anomaly_score < 0.7

            return {
                'success': success,
                'anomaly_score': anomaly_score,
                'method': 'behavioral'
            }

        except Exception as e:
            logger.error(f"Behavioral authorization failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'behavioral'
            }

    def perform_password_authorization(self, user_id):
        """Perform password-based authorization"""
        try:
            # In real implementation, this would verify against stored hash
            # For demo, always return True
            return {
                'success': True,
                'method': 'password'
            }
        except Exception as e:
            logger.error(f"Password authorization failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'method': 'password'
            }

    def capture_face_image(self):
        """Capture face image using webcam"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return None

            # Capture frame
            ret, frame = cap.read()
            cap.release()

            if ret:
                # Save to temporary file
                temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
                cv2.imwrite(temp_file.name, frame)
                return temp_file.name
            else:
                return None

        except Exception as e:
            logger.error(f"Face capture failed: {e}")
            return None

    def get_current_behavior_data(self):
        """Get current session behavior data"""
        # In real implementation, this would collect from behavior monitor
        # For demo, return mock data
        return {
            'keystroke_features': {
                'average_speed': 0.15,
                'typing_rhythm': 0.8,
                'error_rate': 0.02
            },
            'mouse_features': {
                'movement_speed': 2.5,
                'click_frequency': 0.3,
                'scroll_behavior': 0.1
            },
            'temporal_features': {
                'session_duration': 300,
                'time_of_day': datetime.now().hour,
                'day_of_week': datetime.now().weekday()
            }
        }

    def grant_file_access(self, user_id, filename):
        """Grant temporary access to file"""
        try:
            # Create temporary decrypted file
            temp_dir = Path(tempfile.gettempdir()) / "sentinel_vault"
            temp_dir.mkdir(exist_ok=True)

            temp_file = temp_dir / f"{user_id}_{filename}"

            # For demo, just copy the encrypted file
            # In real implementation, decrypt the file
            encrypted_file = Path(self.config['vault']['location']) / filename
            if encrypted_file.exists():
                shutil.copy2(encrypted_file, temp_file)

                logger.info(f"File access granted - User: {user_id}, File: {filename}")
                return str(temp_file)
            else:
                raise FileNotFoundError(f"Encrypted file not found: {filename}")

        except Exception as e:
            logger.error(f"Failed to grant file access: {e}")
            raise

    def log_access(self, user_id, filename, granted, auth_details):
        """Log file access attempt"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'filename': filename,
            'granted': granted,
            'auth_details': auth_details,
            'ip_address': '127.0.0.1'  # In real app, get actual IP
        }

        self.access_log.append(log_entry)

        # Keep only recent entries
        if len(self.access_log) > 1000:
            self.access_log = self.access_log[-1000:]

        logger.info(f"File access {'GRANTED' if granted else 'DENIED'} - User: {user_id}, File: {filename}")

    def get_access_log(self, user_id=None):
        """Get access log entries"""
        if user_id:
            return [entry for entry in self.access_log if entry['user_id'] == user_id]
        else:
            return self.access_log

    def cleanup_temp_files(self, user_id=None):
        """Cleanup temporary files"""
        try:
            temp_dir = Path(tempfile.gettempdir()) / "sentinel_vault"

            if user_id:
                # Cleanup specific user's files
                pattern = f"{user_id}_*"
                for file in temp_dir.glob(pattern):
                    try:
                        file.unlink()
                    except:
                        pass
            else:
                # Cleanup all temp files
                for file in temp_dir.glob("*"):
                    try:
                        file.unlink()
                    except:
                        pass

            logger.info("Temporary files cleaned up")

        except Exception as e:
            logger.error(f"Temp file cleanup failed: {e}")