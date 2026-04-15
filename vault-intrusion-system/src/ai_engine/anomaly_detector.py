import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import OneClassSVM
import joblib
from loguru import logger


class AnomalyDetector:
    def __init__(self, config):
        self.config = config
        self.models = {}
        self.feature_weights = {
            'behavioral': 0.4,
            'facial': 0.3,
            'contextual': 0.2,
            'system': 0.1
        }
        self.load_models()

    def load_models(self):
        """Load pre-trained anomaly detection models"""
        try:
            # Load ensemble model if exists
            ensemble_path = self.config['ai_models']['ensemble_model_path']
            if Path(ensemble_path).exists():
                self.ensemble_model = joblib.load(ensemble_path)
                logger.info("Ensemble anomaly model loaded")
            else:
                self.ensemble_model = RandomForestClassifier(
                    n_estimators=100,
                    random_state=42
                )

        except Exception as e:
            logger.error(f"Failed to load anomaly models: {e}")

    def calculate_composite_risk_score(self, behavioral_score, facial_confidence,
                                       context_risk, system_anomalies):
        """Calculate comprehensive risk score using weighted approach"""
        try:
            # Normalize scores
            behavioral_risk = behavioral_score  # Already 0-1
            facial_risk = 1 - facial_confidence  # Invert confidence to risk
            context_risk_norm = min(context_risk / 100, 1.0)  # Normalize to 0-1
            system_risk = min(system_anomalies / 10, 1.0)  # Normalize to 0-1

            # Weighted combination
            composite_score = (
                    behavioral_risk * self.feature_weights['behavioral'] +
                    facial_risk * self.feature_weights['facial'] +
                    context_risk_norm * self.feature_weights['contextual'] +
                    system_risk * self.feature_weights['system']
            )

            logger.debug(f"Composite risk breakdown - Behavioral: {behavioral_risk:.3f}, "
                         f"Facial: {facial_risk:.3f}, Context: {context_risk_norm:.3f}, "
                         f"System: {system_risk:.3f}, Final: {composite_score:.3f}")

            return composite_score

        except Exception as e:
            logger.error(f"Risk score calculation failed: {e}")
            return 0.5  # Neutral score on error

    def analyze_contextual_risk(self, session_data):
        """Analyze contextual risk factors"""
        risk_score = 0

        # Time-based risk
        current_hour = session_data.get('current_hour', 12)
        if current_hour < 6 or current_hour > 22:  # Unusual hours
            risk_score += 25

        # Location-based risk (would integrate with network monitoring)
        if session_data.get('untrusted_network', False):
            risk_score += 30

        # Frequency risk
        if session_data.get('unusual_frequency', False):
            risk_score += 20

        # Device risk
        if session_data.get('new_device', False):
            risk_score += 25

        return min(risk_score, 100)

    def detect_system_anomalies(self, system_data):
        """Detect system-level anomalies"""
        anomaly_count = 0

        # Check for suspicious processes
        if system_data.get('suspicious_processes', 0) > 0:
            anomaly_count += 3

        # Check for multiple failed attempts
        if system_data.get('failed_attempts', 0) > 2:
            anomaly_count += 2

        # Check for rapid successive access
        if system_data.get('rapid_access', False):
            anomaly_count += 2

        # Check for debugging tools
        if system_data.get('debugging_tools', False):
            anomaly_count += 3

        return anomaly_count

    def is_intrusion_detected(self, composite_score, threshold_type='medium'):
        """Determine if intrusion is detected based on risk score"""
        thresholds = self.config['security']['risk_thresholds']
        threshold = thresholds.get(threshold_type, 60)

        return composite_score >= (threshold / 100)

    def update_risk_weights(self, new_weights):
        """Update feature weights based on model performance"""
        try:
            total = sum(new_weights.values())
            if total > 0:
                normalized_weights = {k: v / total for k, v in new_weights.items()}
                self.feature_weights.update(normalized_weights)
                logger.info(f"Risk weights updated: {self.feature_weights}")

        except Exception as e:
            logger.error(f"Failed to update risk weights: {e}")

    def save_model(self):
        """Save trained model"""
        try:
            joblib.dump(self.ensemble_model, self.config['ai_models']['ensemble_model_path'])
            logger.info("Anomaly detection model saved")
        except Exception as e:
            logger.error(f"Failed to save anomaly model: {e}")