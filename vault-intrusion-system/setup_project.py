import os
import shutil
from pathlib import Path


def create_project_structure():
    """Create the complete project structure"""
    base_dir = Path("sentinel-vault")

    # Create directories
    directories = [
        base_dir / "src" / "core",
        base_dir / "src" / "auth",
        base_dir / "src" / "ai_engine",
        base_dir / "src" / "monitoring",
        base_dir / "src" / "alerts",
        base_dir / "src" / "database",
        base_dir / "src" / "utils",
        base_dir / "src" / "gui",
        base_dir / "data" / "models",
        base_dir / "data" / "user_profiles",
        base_dir / "data" / "logs",
        base_dir / "data" / "vault" / "encrypted_files",
        base_dir / "data" / "vault" / "honeypot_files",
        base_dir / "tests"
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"Created: {directory}")

    # Create __init__.py files
    init_files = [
        base_dir / "src" / "__init__.py",
        base_dir / "src" / "core" / "__init__.py",
        base_dir / "src" / "auth" / "__init__.py",
        base_dir / "src" / "ai_engine" / "__init__.py",
        base_dir / "src" / "monitoring" / "__init__.py",
        base_dir / "src" / "alerts" / "__init__.py",
        base_dir / "src" / "database" / "__init__.py",
        base_dir / "src" / "utils" / "__init__.py",
        base_dir / "src" / "gui" / "__init__.py",
        base_dir / "tests" / "__init__.py"
    ]

    for init_file in init_files:
        init_file.touch()

    # Create basic files
    (base_dir / "README.md").write_text("# Sentinel Vault - AI-Powered Security System")

    print("Project structure created! Now add all the code files to their respective folders.")


if __name__ == "__main__":
    create_project_structure()