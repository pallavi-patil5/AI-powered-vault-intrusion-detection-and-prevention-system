import os
import shutil
from pathlib import Path
from loguru import logger


class VaultManager:
    def __init__(self, config):
        self.config = config
        self.setup_vault()

    def setup_vault(self):
        """Initialize vault directory structure"""
        try:
            # Get absolute paths
            vault_location = Path(self.config['vault']['location'])
            honeypot_location = Path(self.config['vault']['honeypot_location'])

            # Convert to absolute paths
            self.vault_path = vault_location.resolve()
            self.honeypot_path = honeypot_location.resolve()

            print(f"🔄 Setting up vault at: {self.vault_path}")
            print(f"🔄 Setting up honeypot at: {self.honeypot_path}")

            # Create directories
            self.vault_path.mkdir(parents=True, exist_ok=True)
            self.honeypot_path.mkdir(parents=True, exist_ok=True)

            # Create honeypot files
            self.create_honeypot_files()

            logger.info("Vault initialized successfully")
            print("✅ Vault setup completed")

        except Exception as e:
            logger.error(f"Vault setup failed: {e}")
            print(f"❌ Vault setup failed: {e}")
            raise

    def create_honeypot_files(self):
        """Create decoy files"""
        honeypot_files = {
            "bank_passwords.xlsx": "Fake financial data - DO NOT USE",
            "company_secrets.pdf": "Confidential business information - FAKE",
            "personal_documents.zip": "Sensitive personal files - DECOY",
            "crypto_wallet_keys.txt": "Bitcoin private keys - NOT REAL"
        }

        for filename, content in honeypot_files.items():
            file_path = self.honeypot_path / filename
            if not file_path.exists():
                with open(file_path, 'w') as f:
                    f.write(content + "\n" + "X" * 1000)  # Add padding
                print(f"   Created honeypot: {filename}")

    def encrypt_file(self, file_path, password):
        """Encrypt a file (simplified version for demo)"""
        try:
            print(f"🔄 Encrypting file: {file_path}")

            # Convert to Path object if it's a string
            if isinstance(file_path, str):
                file_path = Path(file_path)

            # Check if file exists
            if not file_path.exists():
                print(f"❌ File not found: {file_path}")
                return False

            # For demo purposes, just copy the file to vault
            # In real implementation, use proper encryption
            target_path = self.vault_path / f"{file_path.name}.enc"
            shutil.copy2(file_path, target_path)

            print(f"✅ File encrypted (demo): {file_path.name} -> {target_path.name}")
            logger.info(f"File encrypted (demo): {file_path.name}")
            return True

        except Exception as e:
            print(f"❌ File encryption failed: {e}")
            logger.error(f"File encryption failed: {e}")
            return False

    def delete_file(self, filename):
        """Delete a file from vault"""
        try:
            print(f"🗑️ Attempting to delete file: {filename}")

            file_path = self.vault_path / filename

            if file_path.exists():
                file_path.unlink()  # Delete the file
                print(f"✅ File deleted successfully: {filename}")
                logger.info(f"File deleted from vault: {filename}")
                return True
            else:
                print(f"❌ File not found in vault: {filename}")
                logger.warning(f"File not found for deletion: {filename}")
                return False

        except Exception as e:
            print(f"❌ File deletion failed: {e}")
            logger.error(f"File deletion failed for {filename}: {e}")
            return False

    def list_encrypted_files(self):
        """List files in vault"""
        try:
            files = [f.name for f in self.vault_path.glob("*") if f.is_file()]
            print(f"📁 Found {len(files)} files in vault")
            return files
        except Exception as e:
            print(f"❌ Failed to list vault files: {e}")
            return []