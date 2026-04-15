import time
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import json
from datetime import datetime
from loguru import logger


class BehavioralAnalyzer:
    def __init__(self, config):
        self.config = config
        self.model = None
        self.scaler = StandardScaler()
        self.user_profiles = {}
        self.is_trained = False
        self.load_model()

    def load_model(self):
        """Load pre-trained behavioral model"""
        try:
            model_path = self.config['ai_models']['behavioral_model_path']
            if Path(model_path).exists():
                self.model = joblib.load(model_path)
                self.is_trained = True
                logger.info("Behavioral model loaded successfully")
            else:
                self.model = IsolationForest(
                    contamination=0.1,
                    random_state=42,
                    n_estimators=100
                )
                logger.info("New behavioral model created")
        except Exception as e:
            logger.error(f"Failed to load behavioral model: {e}")
            self.model = IsolationForest(contamination=0.1, random_state=42)

    def extract_keystroke_features(self, key_events):
        """Extract features from keystroke dynamics"""
        if len(key_events) < 2:
            return None

        key_timings = []
        for i in range(1, len(key_events)):
            duration = key_events[i]['timestamp'] - key_events[i - 1]['timestamp']
            key_timings.append(duration)

        features = {
            'keystroke_mean': np.mean(key_timings) if key_timings else 0,
            'keystroke_std': np.std(key_timings) if key_timings else 0,
            'keystroke_min': min(key_timings) if key_timings else 0,
            'keystroke_max': max(key_timings) if key_timings else 0,
            'keystroke_entropy': self.calculate_entropy(key_timings),
            'total_keystrokes': len(key_events)
        }
        return features

    def extract_mouse_features(self, mouse_events):
        """Extract features from mouse behavior"""
        if len(mouse_events) < 2:
            return None

        movements = []
        click_intervals = []
        last_click_time = None

        for i in range(1, len(mouse_events)):
            # Calculate movement speed
            if mouse_events[i]['type'] == 'move':
                dx = mouse_events[i]['x'] - mouse_events[i - 1]['x']
                dy = mouse_events[i]['y'] - mouse_events[i - 1]['y']
                distance = np.sqrt(dx ** 2 + dy ** 2)
                time_diff = mouse_events[i]['timestamp'] - mouse_events[i - 1]['timestamp']
                if time_diff > 0:
                    speed = distance / time_diff
                    movements.append(speed)

            # Calculate click intervals
            if mouse_events[i]['type'] == 'click':
                if last_click_time:
                    interval = mouse_events[i]['timestamp'] - last_click_time
                    click_intervals.append(interval)
                last_click_time = mouse_events[i]['timestamp']

        features = {
            'mouse_speed_mean': np.mean(movements) if movements else 0,
            'mouse_speed_std': np.std(movements) if movements else 0,
            'mouse_acceleration': self.calculate_acceleration(movements),
            'click_frequency': len(click_intervals) / (
                        time.time() - mouse_events[0]['timestamp']) if mouse_events else 0,
            'movement_curvature': self.calculate_curvature(mouse_events)
        }
        return features

    def extract_temporal_features(self, session_data):
        """Extract temporal patterns"""
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()

        features = {
            'hour_of_day': current_hour,
            'day_of_week': current_day,
            'session_duration': session_data.get('duration', 0),
            'time_since_last_login': session_data.get('time_since_last_login', 0)
        }
        return features

    def create_feature_vector(self, keystroke_events, mouse_events, session_data):
        """Create comprehensive feature vector"""
        features = {}

        # Keystroke features
        keystroke_features = self.extract_keystroke_features(keystroke_events)
        if keystroke_features:
            features.update(keystroke_features)

        # Mouse features
        mouse_features = self.extract_mouse_features(mouse_events)
        if mouse_features:
            features.update(mouse_features)

        # Temporal features
        temporal_features = self.extract_temporal_features(session_data)
        features.update(temporal_features)

        return features

    def calculate_entropy(self, data):
        """Calculate entropy of timing data"""
        if not data:
            return 0
        hist, _ = np.histogram(data, bins=10, density=True)
        hist = hist[hist > 0]
        return -np.sum(hist * np.log2(hist))

    def calculate_acceleration(self, speeds):
        """Calculate mouse acceleration pattern"""
        if len(speeds) < 2:
            return 0
        accelerations = np.diff(speeds)
        return np.mean(np.abs(accelerations))

    def calculate_curvature(self, mouse_events):
        """Calculate curvature of mouse path"""
        if len(mouse_events) < 3:
            return 0

        curvatures = []
        for i in range(1, len(mouse_events) - 1):
            # Calculate angle between consecutive movements
            dx1 = mouse_events[i]['x'] - mouse_events[i - 1]['x']
            dy1 = mouse_events[i]['y'] - mouse_events[i - 1]['y']
            dx2 = mouse_events[i + 1]['x'] - mouse_events[i]['x']
            dy2 = mouse_events[i + 1]['y'] - mouse_events[i]['y']

            dot_product = dx1 * dx2 + dy1 * dy2
            mag1 = np.sqrt(dx1 ** 2 + dy1 ** 2)
            mag2 = np.sqrt(dx2 ** 2 + dy2 ** 2)

            if mag1 * mag2 > 0:
                cosine = dot_product / (mag1 * mag2)
                cosine = np.clip(cosine, -1, 1)
                angle = np.arccos(cosine)
                curvatures.append(angle)

        return np.mean(curvatures) if curvatures else 0

    def analyze_behavior(self, keystroke_events, mouse_events, session_data, user_id):
        """Analyze user behavior and return anomaly score"""
        try:
            # Create feature vector
            features = self.create_feature_vector(keystroke_events, mouse_events, session_data)

            if not features:
                return 0.5  # Neutral score if no features

            # Convert to numpy array
            feature_vector = np.array(list(features.values())).reshape(1, -1)

            if self.is_trained:
                # Scale features
                feature_vector_scaled = self.scaler.transform(feature_vector)

                # Get anomaly score
                anomaly_score = self.model.decision_function(feature_vector_scaled)[0]

                # Convert to 0-1 scale (higher = more anomalous)
                normalized_score = 1 / (1 + np.exp(-anomaly_score))

                logger.debug(f"Behavioral anomaly score: {normalized_score:.3f}")
                return normalized_score
            else:
                return 0.5  # Neutral during training

        except Exception as e:
            logger.error(f"Behavioral analysis failed: {e}")
            return 0.5

    def update_user_profile(self, user_id, features, is_legitimate=True):
        """Update user behavioral profile"""
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                'samples': [],
                'last_updated': datetime.now(),
                'legitimate_samples': 0,
                'total_samples': 0
            }

        self.user_profiles[user_id]['samples'].append(features)
        self.user_profiles[user_id]['total_samples'] += 1

        if is_legitimate:
            self.user_profiles[user_id]['legitimate_samples'] += 1

        # Keep only recent samples
        if len(self.user_profiles[user_id]['samples']) > 1000:
            self.user_profiles[user_id]['samples'] = self.user_profiles[user_id]['samples'][-1000:]

    def train_model(self, user_id):
        """Train behavioral model for specific user"""
        try:
            if user_id not in self.user_profiles:
                logger.warning(f"No behavioral data for user {user_id}")
                return False

            user_data = self.user_profiles[user_id]['samples']
            if len(user_data) < 50:  # Minimum samples required
                logger.warning(f"Insufficient behavioral data for user {user_id}")
                return False

            # Convert to feature matrix
            X = np.array([list(sample.values()) for sample in user_data])

            # Scale features
            X_scaled = self.scaler.fit_transform(X)

            # Train model
            self.model.fit(X_scaled)
            self.is_trained = True

            # Save model
            joblib.dump(self.model, self.config['ai_models']['behavioral_model_path'])

            logger.info(f"Behavioral model trained for user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Behavioral model training failed: {e}")
            return False