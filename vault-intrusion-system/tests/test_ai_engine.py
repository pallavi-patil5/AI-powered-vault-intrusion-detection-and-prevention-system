import pytest
import sys
import os
import numpy as np

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.ai_engine.anomaly_detector import AnomalyDetector
from src.ai_engine.ensemble_model import EnsembleModel
from src.ai_engine.threat_intelligence import ThreatIntelligence
from src.utils.config_loader import ConfigLoader


class TestAIEngine:
    def setup_method(self):
        self.config = ConfigLoader.get_default_config()
        self.anomaly_detector = AnomalyDetector(self.config)
        self.ensemble_model = EnsembleModel(self.config)
        self.threat_intel = ThreatIntelligence(self.config)

    def test_composite_risk_score(self):
        """Test composite risk score calculation"""
        # Test with various risk combinations
        test_cases = [
            (0.1, 0.9, 10, 2),  # Low behavioral, high facial, low context, low system
            (0.8, 0.2, 80, 8),  # High behavioral, low facial, high context, high system
            (0.5, 0.5, 50, 5),  # Medium everything
        ]

        for behavioral, facial, context, system in test_cases:
            score = self.anomaly_detector.calculate_composite_risk_score(
                behavioral, facial, context, system
            )

            assert 0 <= score <= 1, f"Risk score {score} out of bounds"
            print(
                f"Behavioral: {behavioral}, Facial: {facial}, Context: {context}, System: {system} -> Risk: {score:.3f}")

    def test_contextual_risk_analysis(self):
        """Test contextual risk analysis"""
        # Test normal session
        normal_session = {
            'current_hour': 14,  # 2 PM
            'untrusted_network': False,
            'unusual_frequency': False,
            'new_device': False
        }

        normal_risk = self.anomaly_detector.analyze_contextual_risk(normal_session)
        assert 0 <= normal_risk <= 100

        # Test suspicious session
        suspicious_session = {
            'current_hour': 3,  # 3 AM
            'untrusted_network': True,
            'unusual_frequency': True,
            'new_device': True
        }

        suspicious_risk = self.anomaly_detector.analyze_contextual_risk(suspicious_session)
        assert suspicious_risk > normal_risk
        print(f"Normal risk: {normal_risk}, Suspicious risk: {suspicious_risk}")

    def test_system_anomaly_detection(self):
        """Test system anomaly detection"""
        # Test normal system state
        normal_system = {
            'suspicious_processes': 0,
            'failed_attempts': 1,
            'rapid_access': False,
            'debugging_tools': False
        }

        normal_anomalies = self.anomaly_detector.detect_system_anomalies(normal_system)

        # Test suspicious system state
        suspicious_system = {
            'suspicious_processes': 3,
            'failed_attempts': 5,
            'rapid_access': True,
            'debugging_tools': True
        }

        suspicious_anomalies = self.anomaly_detector.detect_system_anomalies(suspicious_system)

        assert suspicious_anomalies > normal_anomalies
        print(f"Normal anomalies: {normal_anomalies}, Suspicious anomalies: {suspicious_anomalies}")

    def test_ensemble_model_prediction(self):
        """Test ensemble model risk prediction"""
        # Create mock features
        mock_features = {
            'keystroke_mean': 0.15,
            'keystroke_std': 0.05,
            'mouse_speed_mean': 2.5,
            'mouse_speed_std': 0.8,
            'hour_of_day': 14,
            'session_duration': 300
        }

        risk_score = self.ensemble_model.predict_risk(mock_features)

        assert 0 <= risk_score <= 1, f"Risk score {risk_score} out of bounds"
        print(f"Ensemble model risk prediction: {risk_score:.3f}")

    def test_threat_intelligence_scan(self):
        """Test threat intelligence scanning"""
        # Test with normal process
        normal_risk, normal_reasons = self.threat_intel.scan_process(
            "notepad.exe",
            "C:\\Windows\\System32\\notepad.exe"
        )

        assert normal_risk >= 0
        print(f"Normal process risk: {normal_risk}, Reasons: {normal_reasons}")

        # Test with suspicious process name
        suspicious_risk, suspicious_reasons = self.threat_intel.scan_process(
            "keylogger.exe",
            "C:\\temp\\keylogger.exe"
        )

        assert suspicious_risk > normal_risk
        print(f"Suspicious process risk: {suspicious_risk}, Reasons: {suspicious_reasons}")

    def test_intrusion_detection_logic(self):
        """Test intrusion detection logic with different thresholds"""
        test_cases = [
            (0.25, 'low', False),  # Low risk, should not trigger
            (0.45, 'medium', False),  # Below medium threshold
            (0.65, 'medium', True),  # Above medium threshold
            (0.75, 'high', True),  # Above high threshold
            (0.95, 'critical', True),  # Above critical threshold
        ]

        for risk_score, threshold_type, expected_detection in test_cases:
            is_detected = self.anomaly_detector.is_intrusion_detected(risk_score, threshold_type)
            assert is_detected == expected_detection, \
                f"Failed for risk {risk_score} with threshold {threshold_type}"

        print("All intrusion detection logic tests passed")

    def test_risk_weight_adjustment(self):
        """Test risk weight adjustment functionality"""
        original_weights = self.anomaly_detector.feature_weights.copy()

        new_weights = {
            'behavioral': 0.5,
            'facial': 0.3,
            'contextual': 0.1,
            'system': 0.1
        }

        self.anomaly_detector.update_risk_weights(new_weights)

        # Check if weights were updated and normalized
        total = sum(self.anomaly_detector.feature_weights.values())
        assert abs(total - 1.0) < 0.001, "Weights should sum to 1"

        print(f"Original weights: {original_weights}")
        print(f"Updated weights: {self.anomaly_detector.feature_weights}")

    def test_threat_intelligence_update(self):
        """Test threat intelligence update mechanism"""
        success = self.threat_intel.update_threat_intelligence()
        assert success, "Threat intelligence update should succeed"
        print("Threat intelligence update test passed")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])