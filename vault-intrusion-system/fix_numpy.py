import subprocess
import sys


def fix_numpy_issues():
    """Fix NumPy compatibility issues"""
    print("🔧 Fixing NumPy compatibility issues...")

    # Uninstall problematic packages
    packages_to_reinstall = [
        "opencv-python",
        "opencv-contrib-python",
        "dlib",
        "face-recognition"
    ]

    for package in packages_to_reinstall:
        try:
            subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", package], check=True)
            print(f"✅ Uninstalled: {package}")
        except:
            print(f"⚠️ Could not uninstall: {package}")

    # Install compatible versions
    compatible_packages = [
        "numpy<2",  # Force NumPy 1.x
        "opencv-python==4.5.5.64",
        "Pillow==9.5.0"
    ]

    for package in compatible_packages:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", package], check=True)
            print(f"✅ Installed: {package}")
        except Exception as e:
            print(f"❌ Failed to install {package}: {e}")


if __name__ == "__main__":
    fix_numpy_issues()