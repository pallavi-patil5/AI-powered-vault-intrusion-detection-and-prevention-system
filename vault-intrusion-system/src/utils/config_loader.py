import yaml
import os
from pathlib import Path
from loguru import logger


class ConfigLoader:
    @staticmethod
    def load_config(config_path="config.yaml"):
        """Load configuration from YAML file"""
        try:
            config_file = Path(config_path)
            if not config_file.exists():
                logger.warning(f"Config file not found at {config_path}, using defaults")
                return ConfigLoader.get_default_config()

            with open(config_file, 'r') as file:
                config = yaml.safe_load(file)

            logger.info("Configuration loaded successfully")
            return config

        except Exception as e:
            logger.error(f"Failed to load config: {e}, using defaults")
            return ConfigLoader.get_default_config()

    @staticmethod
    def get_default_config():
        """Return default configuration"""
        return {
            'app': {
                'name': 'Sentinel Vault',
                'version': '1.0.0',
                'debug': True
            },
            'vault': {
                'location': './data/vault/encrypted_files',
                'honeypot_location': './data/vault/honeypot_files',
                'encryption_algorithm': 'AES-256-GCM',
                'key_derivation_iterations': 100000
            },
            'security': {
                'mfa_required': True,
                'facial_auth_required': False,
                'behavioral_monitoring': True,
                'risk_thresholds': {
                    'low': 30,
                    'medium': 60,
                    'high': 80,
                    'critical': 90
                }
            },
            'logging': {
                'level': 'INFO',
                'file_path': './data/logs/sentinel_vault.log',
                'max_file_size': '10MB'
            }
        }

    @staticmethod
    def save_config(config, config_path="config.yaml"):
        """Save configuration to YAML file"""
        try:
            config_file = Path(config_path)
            config_file.parent.mkdir(parents=True, exist_ok=True)

            with open(config_file, 'w') as file:
                yaml.dump(config, file, default_flow_style=False)

            logger.info("Configuration saved successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False