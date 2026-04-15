import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from loguru import logger


class ModelTrainer:
    def __init__(self, config):
        self.config = config

    def prepare_training_data(self, behavioral_data, labels):
        """Prepare data for model training"""
        try:
            # Convert to numpy arrays
            X = np.array([list(sample.values()) for sample in behavioral_data])
            y = np.array(labels)

            # Remove samples with NaN values
            valid_indices = ~np.isnan(X).any(axis=1)
            X = X[valid_indices]
            y = y[valid_indices]

            logger.info(f"Prepared training data: {X.shape[0]} samples")
            return X, y

        except Exception as e:
            logger.error(f"Training data preparation failed: {e}")
            return None, None

    def train_behavioral_model(self, behavioral_data, labels, user_id):
        """Train behavioral model for specific user"""
        try:
            X, y = self.prepare_training_data(behavioral_data, labels)

            if X is None or len(X) < 10:
                logger.warning(f"Insufficient training data for user {user_id}")
                return False

            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )

            # Train ensemble model
            from .ensemble_model import EnsembleModel
            ensemble_model = EnsembleModel(self.config)

            success = ensemble_model.train(X_train, y_train)

            if success:
                # Evaluate model
                accuracy = self.evaluate_model(ensemble_model, X_test, y_test)
                logger.info(f"Behavioral model trained for user {user_id}, accuracy: {accuracy:.2f}")

                # Save model
                ensemble_model.save_model()
                return True
            else:
                return False

        except Exception as e:
            logger.error(f"Behavioral model training failed: {e}")
            return False

    def evaluate_model(self, model, X_test, y_test):
        """Evaluate model performance"""
        try:
            predictions = []
            for sample in X_test:
                risk_score = model.predict_risk(sample)
                prediction = 1 if risk_score > 0.5 else 0
                predictions.append(prediction)

            accuracy = np.mean(np.array(predictions) == y_test)

            # Log detailed metrics
            logger.info(f"Model Accuracy: {accuracy:.2f}")
            logger.info(f"Confusion Matrix:\n{confusion_matrix(y_test, predictions)}")
            logger.info(f"Classification Report:\n{classification_report(y_test, predictions)}")

            return accuracy

        except Exception as e:
            logger.error(f"Model evaluation failed: {e}")
            return 0.0

    def continuous_learning(self, new_data, new_labels, user_id):
        """Update model with new data (continuous learning)"""
        try:
            # This would implement online learning or model fine-tuning
            # For simplicity, we'll retrain periodically
            logger.info(f"Continuous learning triggered for user {user_id}")
            return self.train_behavioral_model(new_data, new_labels, user_id)
        except Exception as e:
            logger.error(f"Continuous learning failed: {e}")
            return False