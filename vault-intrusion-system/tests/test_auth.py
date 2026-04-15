import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.auth.multi_factor_auth import MultiFactorAuth
from src.auth.behavioral_analyzer import BehavioralAnalyzer
from src.utils.config_loader import ConfigLoader


class TestAuthentication:
    def setup_method(self):
        self.config = ConfigLoader.get_default_config()
        self.mfa = MultiFactorAuth(self.config)
        self.behavioral_analyzer = BehavioralAnalyzer(self.config)

    def test_mfa_secret_generation(self):
        """Test MFA secret generation"""
        secret = self.mfa.generate_totp_secret()
        assert secret is not None
        assert len(secret) > 0

    def test_totp_generation(self):
        """Test TOTP code generation"""
        secret = self.mfa.generate_totp_secret()
        code = self.mfa.generate_totp(secret)
        assert code is not None
        assert len(code) == 6
        assert code.isdigit()

    def test_totp_verification(self):
        """Test TOTP code verification"""
        secret = self.mfa.generate_totp_secret()
        code = self.mfa.generate_totp(secret)
        assert self.mfa.verify_totp(secret, code)

    def test_behavioral_feature_extraction(self):
        """Test behavioral feature extraction"""
        # Mock keystroke events
        keystroke_events = [
            {'type': 'key_press', 'key': 'a', 'timestamp': 1000, 'action': 'press'},
            {'type': 'key_release', 'key': 'a', 'timestamp': 1100, 'action': 'release'},
            {'type': 'key_press', 'key': 'b', 'timestamp': 1200, 'action': 'press'},
            {'type': 'key_release', 'key': 'b', 'timestamp': 1250, 'action': 'release'}
        ]

        # Mock mouse events
        mouse_events = [
            {'type': 'move', 'x': 100, 'y': 100, 'timestamp': 1000, 'action': 'move'},
            {'type': 'click', 'x': 150, 'y': 150, 'button': 'left', 'pressed': True, 'timestamp': 1100,
             'action': 'click'},
            {'type': 'move', 'x': 200, 'y': 200, 'timestamp': 1200, 'action': 'move'}
        ]

        session_data = {'duration': 300, 'time_since_last_login': 3600}

        features = self.behavioral_analyzer.create_feature_vector(
            keystroke_events, mouse_events, session_data
        )

        assert features is not None
        assert 'keystroke_mean' in features
        assert 'mouse_speed_mean' in features
        assert 'hour_of_day' in features

    def test_anomaly_detection(self):
        """Test behavioral anomaly detection"""
        keystroke_events = [
            {'type': 'key_press', 'key': 'a', 'timestamp': 1000, 'action': 'press'},
            {'type': 'key_release', 'key': 'a', 'timestamp': 1100, 'action': 'release'}
        ]

        mouse_events = [
            {'type': 'move', 'x': 100, 'y': 100, 'timestamp': 1000, 'action': 'move'}
        ]

        session_data = {'duration': 300}

        score = self.behavioral_analyzer.analyze_behavior(
            keystroke_events, mouse_events, session_data, 'test_user'
        )

        assert 0 <= score <= 1


if __name__ == "__main__":
    pytest.main([__file__])