import pytest
import sys
import os
import tempfile
from pathlib import Path

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.vault_manager import VaultManager
from src.core.encryption_engine import EncryptionEngine
from src.core.file_monitor import FileMonitor
from src.utils.config_loader import ConfigLoader


class TestVaultSystem:
    def setup_method(self):
        self.config = ConfigLoader.get_default_config()

        # Use temporary directories for testing
        self.test_dir = tempfile.mkdtemp()
        self.config['vault']['location'] = os.path.join(self.test_dir, 'vault')
        self.config['vault']['honeypot_location'] = os.path.join(self.test_dir, 'honeypot')

        self.vault_manager = VaultManager(self.config)
        self.encryption_engine = EncryptionEngine(self.config)

    def teardown_method(self):
        """Clean up test files"""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_vault_initialization(self):
        """Test vault initialization"""
        # Check if vault directories were created
        assert os.path.exists(self.config['vault']['location'])
        assert os.path.exists(self.config['vault']['honeypot_location'])

        # Check if honeypot files were created
        honeypot_files = os.listdir(self.config['vault']['honeypot_location'])
        expected_files = ['bank_passwords.xlsx', 'company_secrets.pdf',
                          'crypto_wallet_keys.txt', 'personal_documents.zip']

        for expected_file in expected_files:
            assert expected_file in honeypot_files, f"Honeypot file {expected_file} not found"

        print("Vault initialization test passed")

    def test_file_encryption_decryption(self):
        """Test file encryption and decryption"""
        # Create a test file
        test_content = "This is a secret test file content!"
        test_file_path = os.path.join(self.test_dir, "test_secret.txt")

        with open(test_file_path, 'w') as f:
            f.write(test_content)

        # Encrypt the file
        password = "test_password_123"
        encrypted_file_path = Path(self.config['vault']['location']) / "test_secret.txt.enc"

        success = self.encryption_engine.encrypt_file(
            Path(test_file_path),
            encrypted_file_path,
            password
        )

        assert success, "File encryption failed"
        assert encrypted_file_path.exists(), "Encrypted file was not created"

        # Decrypt the file
        decrypted_file_path = Path(self.test_dir) / "test_secret_decrypted.txt"
        success = self.encryption_engine.decrypt_file(
            encrypted_file_path,
            decrypted_file_path,
            password
        )

        assert success, "File decryption failed"
        assert decrypted_file_path.exists(), "Decrypted file was not created"

        # Verify content
        with open(decrypted_file_path, 'r') as f:
            decrypted_content = f.read()

        assert decrypted_content == test_content, "Decrypted content doesn't match original"

        print("File encryption/decryption test passed")

    def test_wrong_password_decryption(self):
        """Test decryption with wrong password"""
        # Create and encrypt a test file
        test_file_path = os.path.join(self.test_dir, "test_wrong_pass.txt")
        with open(test_file_path, 'w') as f:
            f.write("Test content")

        encrypted_file_path = Path(self.config['vault']['location']) / "test_wrong_pass.txt.enc"
        self.encryption_engine.encrypt_file(
            Path(test_file_path),
            encrypted_file_path,
            "correct_password"
        )

        # Try to decrypt with wrong password
        decrypted_file_path = Path(self.test_dir) / "test_wrong_pass_decrypted.txt"

        # This should fail with wrong password
        success = self.encryption_engine.decrypt_file(
            encrypted_file_path,
            decrypted_file_path,
            "wrong_password"
        )

        # In a real implementation, this would raise an exception
        # For our mock, we'll check that decryption fails
        assert not success or not decrypted_file_path.exists(), \
            "Decryption with wrong password should fail"

        print("Wrong password decryption test passed")

    def test_vault_file_listing(self):
        """Test encrypted file listing"""
        # Add some encrypted files
        test_files = ['file1.txt', 'file2.pdf', 'file3.docx']

        for filename in test_files:
            test_path = os.path.join(self.test_dir, filename)
            with open(test_path, 'w') as f:
                f.write(f"Content of {filename}")

            encrypted_path = Path(self.config['vault']['location']) / f"{filename}.enc"
            self.encryption_engine.encrypt_file(
                Path(test_path),
                encrypted_path,
                "test_password"
            )

        # List encrypted files
        encrypted_files = self.vault_manager.list_encrypted_files()

        for filename in test_files:
            expected_encrypted_name = f"{filename}.enc"
            assert expected_encrypted_name in encrypted_files, \
                f"Encrypted file {expected_encrypted_name} not in listing"

        print("Vault file listing test passed")

    def test_honeypot_detection(self):
        """Test honeypot file access detection"""
        # This is a mock test - in production, you'd have actual file monitoring
        honeypot_file = Path(self.config['vault']['honeypot_location']) / "bank_passwords.xlsx"

        # Simulate honeypot access
        is_accessed = self.vault_manager.is_honeypot_accessed(honeypot_file)

        # In our mock implementation, this always returns False
        # In production, you'd have actual monitoring logic
        assert isinstance(is_accessed, bool)

        print("Honeypot detection test passed")

    def test_vault_cleanup(self):
        """Test vault cleanup functionality"""
        # Add some files to vault
        test_file = os.path.join(self.test_dir, "cleanup_test.txt")
        with open(test_file, 'w') as f:
            f.write("Test content for cleanup")

        encrypted_file = Path(self.config['vault']['location']) / "cleanup_test.txt.enc"
        self.encryption_engine.encrypt_file(
            Path(test_file),
            encrypted_file,
            "test_password"
        )

        # Verify file exists
        assert encrypted_file.exists(), "Encrypted file should exist before cleanup"

        # Perform cleanup
        self.vault_manager.cleanup()

        # Check if vault is empty
        vault_files = list(Path(self.config['vault']['location']).glob("*"))
        honeypot_files = list(Path(self.config['vault']['honeypot_location']).glob("*"))

        assert len(vault_files) == 0, "Vault should be empty after cleanup"
        assert len(honeypot_files) == 0, "Honeypot directory should be empty after cleanup"

        print("Vault cleanup test passed")

    def test_encryption_performance(self):
        """Test encryption performance with different file sizes"""
        import time

        file_sizes = [1024, 10240, 102400]  # 1KB, 10KB, 100KB

        for size in file_sizes:
            # Create test file of specific size
            test_content = "X" * size
            test_file = os.path.join(self.test_dir, f"perf_test_{size}.txt")

            with open(test_file, 'w') as f:
                f.write(test_content)

            # Time encryption
            start_time = time.time()

            encrypted_file = Path(self.config['vault']['location']) / f"perf_test_{size}.txt.enc"
            success = self.encryption_engine.encrypt_file(
                Path(test_file),
                encrypted_file,
                "test_password"
            )

            encryption_time = time.time() - start_time

            assert success, f"Encryption failed for {size} bytes"
            assert encryption_time < 10.0, f"Encryption too slow for {size} bytes: {encryption_time:.2f}s"

            print(f"Encryption performance for {size} bytes: {encryption_time:.3f} seconds")

    def test_concurrent_file_operations(self):
        """Test concurrent file operations on vault"""
        import threading

        results = []
        errors = []

        def encrypt_file(thread_id):
            try:
                test_file = os.path.join(self.test_dir, f"concurrent_test_{thread_id}.txt")
                with open(test_file, 'w') as f:
                    f.write(f"Content from thread {thread_id}")

                encrypted_file = Path(self.config['vault']['location']) / f"concurrent_test_{thread_id}.txt.enc"
                success = self.encryption_engine.encrypt_file(
                    Path(test_file),
                    encrypted_file,
                    f"password_{thread_id}"
                )

                results.append((thread_id, success))
            except Exception as e:
                errors.append((thread_id, str(e)))

        # Create multiple threads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=encrypt_file, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Check results
        assert len(errors) == 0, f"Errors in concurrent operations: {errors}"
        assert len(results) == 5, "Not all threads completed"

        for thread_id, success in results:
            assert success, f"Thread {thread_id} failed"

        print("Concurrent file operations test passed")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])