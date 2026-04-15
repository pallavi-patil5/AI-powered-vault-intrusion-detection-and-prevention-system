import cv2
import numpy as np
import pickle
import base64
import os
from datetime import datetime, timedelta
from pathlib import Path
from loguru import logger
import face_recognition
from sklearn.ensemble import IsolationForest
import joblib


class UserAuthenticator:
    def __init__(self, config):
        self.config = config
        self.face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.known_faces = {}
        self.behavioral_models = {}
        self.load_models()

    def load_models(self):
        """Load pre-trained AI models"""
        try:
            # Load facial recognition model
            model_path = Path(self.config['ai_models']['facial_model_path'])
            if model_path.exists():
                with open(model_path, 'rb') as f:
                    self.known_faces = pickle.load(f)
                logger.info("Facial recognition model loaded")

            # Load behavioral models
            behavioral_path = Path(self.config['ai_models']['behavioral_model_path'])
            if behavioral_path.exists():
                self.behavioral_models = joblib.load(behavioral_path)
                logger.info("Behavioral models loaded")

        except Exception as e:
            logger.error(f"Failed to load AI models: {e}")

    def enroll_user_face(self, user_id, image_paths):
        """Enroll user with multiple face images for better accuracy"""
        try:
            face_encodings = []

            for image_path in image_paths:
                # Load image
                image = face_recognition.load_image_file(image_path)

                # Detect faces
                face_locations = face_recognition.face_locations(image)
                face_encodings_batch = face_recognition.face_encodings(image, face_locations)

                if face_encodings_batch:
                    face_encodings.extend(face_encodings_batch)
                    logger.info(f"Found {len(face_encodings_batch)} faces in {image_path}")
                else:
                    logger.warning(f"No faces found in {image_path}")

            if not face_encodings:
                raise Exception("No faces found in any of the provided images")

            # Store encodings
            self.known_faces[user_id] = face_encodings

            # Save model
            self.save_facial_model()

            logger.info(f"User {user_id} enrolled with {len(face_encodings)} face encodings")
            return True

        except Exception as e:
            logger.error(f"Face enrollment failed for user {user_id}: {e}")
            return False

    def verify_user_face(self, image_path, user_id):
        """Verify user using facial recognition"""
        try:
            if user_id not in self.known_faces:
                logger.warning(f"No facial data for user {user_id}")
                return False, 0.0

            # Load test image
            test_image = face_recognition.load_image_file(image_path)
            test_encodings = face_recognition.face_encodings(test_image)

            if not test_encodings:
                logger.warning("No face found in test image")
                return False, 0.0

            test_encoding = test_encodings[0]
            known_encodings = self.known_faces[user_id]

            # Compare with known faces
            face_distances = face_recognition.face_distance(known_encodings, test_encoding)
            best_match_distance = min(face_distances)

            # Convert distance to confidence (0-1)
            confidence = 1 - best_match_distance
            threshold = self.config['ai_models']['confidence_threshold']

            is_match = confidence >= threshold

            logger.info(f"Face verification - User: {user_id}, Match: {is_match}, Confidence: {confidence:.3f}")
            return is_match, confidence

        except Exception as e:
            logger.error(f"Face verification failed: {e}")
            return False, 0.0

    def train_behavioral_model(self, user_id, behavioral_data):
        """Train behavioral model for user"""
        try:
            if not behavioral_data:
                logger.warning(f"No behavioral data for user {user_id}")
                return False

            # Convert to feature matrix
            features = []
            labels = []

            for session in behavioral_data:
                if session.get('is_legitimate', False):
                    feature_vector = self.extract_behavioral_features(session)
                    if feature_vector:
                        features.append(feature_vector)
                        labels.append(1)  # Legitimate
                else:
                    feature_vector = self.extract_behavioral_features(session)
                    if feature_vector:
                        features.append(feature_vector)
                        labels.append(-1)  # Anomalous

            if len(features) < 10:  # Minimum samples
                logger.warning(f"Insufficient behavioral data for user {user_id}")
                return False

            # Train isolation forest for anomaly detection
            model = IsolationForest(
                contamination=0.1,
                random_state=42,
                n_estimators=100
            )

            X = np.array(features)
            model.fit(X)

            self.behavioral_models[user_id] = {
                'model': model,
                'feature_scaler': None,  # Could add StandardScaler here
                'trained_at': datetime.now()
            }

            # Save model
            self.save_behavioral_model()

            logger.info(f"Behavioral model trained for user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Behavioral model training failed: {e}")
            return False

    def verify_behavioral_pattern(self, user_id, current_session_data):
        """Verify user behavior pattern"""
        try:
            if user_id not in self.behavioral_models:
                logger.warning(f"No behavioral model for user {user_id}")
                return 0.5  # Neutral score

            model_data = self.behavioral_models[user_id]
            feature_vector = self.extract_behavioral_features(current_session_data)

            if feature_vector is None:
                return 0.5

            # Predict anomaly score
            X = np.array([feature_vector])
            anomaly_score = model_data['model'].decision_function(X)[0]

            # Convert to 0-1 scale (higher = more anomalous)
            normalized_score = 1 / (1 + np.exp(-anomaly_score))

            logger.debug(f"Behavioral verification - User: {user_id}, Anomaly Score: {normalized_score:.3f}")
            return normalized_score

        except Exception as e:
            logger.error(f"Behavioral verification failed: {e}")
            return 0.5

    def extract_behavioral_features(self, session_data):
        """Extract behavioral features from session data"""
        try:
            features = []

            # Keystroke dynamics
            keystroke_features = session_data.get('keystroke_features', {})
            features.extend([
                keystroke_features.get('average_speed', 0),
                keystroke_features.get('typing_rhythm', 0),
                keystroke_features.get('error_rate', 0)
            ])

            # Mouse behavior
            mouse_features = session_data.get('mouse_features', {})
            features.extend([
                mouse_features.get('movement_speed', 0),
                mouse_features.get('click_frequency', 0),
                mouse_features.get('scroll_behavior', 0)
            ])

            # Temporal patterns
            temporal_features = session_data.get('temporal_features', {})
            features.extend([
                temporal_features.get('session_duration', 0),
                temporal_features.get('time_of_day', 12),
                temporal_features.get('day_of_week', 0)
            ])

            return features

        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return None

    def multi_factor_authentication(self, user_id, password, image_path=None, behavioral_data=None):
        """Perform multi-factor authentication"""
        try:
            auth_factors = {
                'password': False,
                'facial': False,
                'behavioral': False
            }

            # Factor 1: Password (basic check)
            # In production, use proper password hashing
            auth_factors['password'] = bool(password and len(password) >= 8)

            # Factor 2: Facial recognition
            if image_path and os.path.exists(image_path):
                facial_match, confidence = self.verify_user_face(image_path, user_id)
                auth_factors['facial'] = facial_match
            else:
                logger.warning("Facial authentication skipped - no image provided")

            # Factor 3: Behavioral analysis
            if behavioral_data:
                behavioral_score = self.verify_behavioral_pattern(user_id, behavioral_data)
                # Consider behavioral if score is not too anomalous
                auth_factors['behavioral'] = behavioral_score < 0.7
            else:
                logger.warning("Behavioral authentication skipped - no data provided")

            # Calculate overall score
            total_factors = sum(auth_factors.values())
            required_factors = 2  # At least 2 factors required

            is_authenticated = total_factors >= required_factors

            logger.info(f"MFA Results - User: {user_id}, Factors: {auth_factors}, Authenticated: {is_authenticated}")

            return is_authenticated, auth_factors

        except Exception as e:
            logger.error(f"Multi-factor authentication failed: {e}")
            return False, {}

    def save_facial_model(self):
        """Save facial recognition model"""
        try:
            model_path = Path(self.config['ai_models']['facial_model_path'])
            model_path.parent.mkdir(parents=True, exist_ok=True)

            with open(model_path, 'wb') as f:
                pickle.dump(self.known_faces, f)

            logger.info("Facial recognition model saved")
        except Exception as e:
            logger.error(f"Failed to save facial model: {e}")

    def save_behavioral_model(self):
        """Save behavioral models"""
        try:
            model_path = Path(self.config['ai_models']['behavioral_model_path'])
            model_path.parent.mkdir(parents=True, exist_ok=True)

            joblib.dump(self.behavioral_models, model_path)
            logger.info("Behavioral models saved")
        except Exception as e:
            logger.error(f"Failed to save behavioral models: {e}")