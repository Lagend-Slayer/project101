import os
import subprocess
import sys

def build():
    print("Building RealityCheck AI Executable...")
    
    # Ensure pyinstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Run PyInstaller
    command = [
        "pyinstaller",
        "--name=RealityCheck_AI",
        "--onefile",
        "--windowed", # Don't show console window
        "--noconfirm", # Overwrite output directory
        "--clean",
        # Ignore torchvision and torch warnings if they clutter build, but required
        "--hidden-import=torch",
        "--hidden-import=torchvision",
        "--hidden-import=bcrypt",
        "--hidden-import=speedtest",
        "main.py"
    ]
    
    try:
        subprocess.check_call(command)
        print("Build successful! Check the 'dist' folder for the executable.")
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")

if __name__ == "__main__":
    build()
