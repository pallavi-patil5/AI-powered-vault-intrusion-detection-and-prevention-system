import numpy as np
import joblib
from sklearn.ensemble import VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from loguru import logger


class EnsembleModel:
    def __init__(self, config):
        self.config = config
        self.model = None
        self.load_model()

    def load_model(self):
        """Load ensemble model"""
        try:
            model_path = self.config['ai_models']['ensemble_model_path']
            if Path(model_path).exists():
                self.model = joblib.load(model_path)
                logger.info("Ensemble model loaded successfully")
            else:
                self.create_new_model()
        except Exception as e:
            logger.error(f"Failed to load ensemble model: {e}")
            self.create_new_model()

    def create_new_model(self):
        """Create a new ensemble model"""
        try:
            # Create individual models
            lr = LogisticRegression(random_state=42, max_iter=1000)
            svc = SVC(probability=True, random_state=42)
            dt = DecisionTreeClassifier(random_state=42)

            # Create ensemble
            self.model = VotingClassifier(
                estimators=[
                    ('lr', lr),
                    ('svc', svc),
                    ('dt', dt)
                ],
                voting='soft'
            )
            logger.info("New ensemble model created")
        except Exception as e:
            logger.error(f"Failed to create ensemble model: {e}")

    def predict_risk(self, features):
        """Predict risk level based on features"""
        try:
            if self.model is None:
                return 0.5  # Neutral risk

            # Ensure features are in correct format
            if isinstance(features, dict):
                features = np.array(list(features.values())).reshape(1, -1)
            elif isinstance(features, list):
                features = np.array(features).reshape(1, -1)

            # Get probability of anomalous class (assuming class 1 is anomalous)
            probabilities = self.model.predict_proba(features)
            risk_score = probabilities[0][1]  # Probability of class 1

            return risk_score

        except Exception as e:
            logger.error(f"Risk prediction failed: {e}")
            return 0.5

    def train(self, X, y):
        """Train the ensemble model"""
        try:
            if self.model is None:
                self.create_new_model()

            self.model.fit(X, y)
            logger.info("Ensemble model trained successfully")
            return True
        except Exception as e:
            logger.error(f"Ensemble model training failed: {e}")
            return False

    def save_model(self):
        """Save the trained model"""
        try:
            joblib.dump(self.model, self.config['ai_models']['ensemble_model_path'])
            logger.info("Ensemble model saved")
        except Exception as e:
            logger.error(f"Failed to save ensemble model: {e}")