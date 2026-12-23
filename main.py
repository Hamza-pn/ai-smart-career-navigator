"""Start AI Smart Career Navigator. In VS Code, open this file and press Run.

The first start installs the libraries in the .venv folder. After that, this file
only starts the app, and the browser opens by itself. start.bat does the same job.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
VENV = FOLDER / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
REQUIREMENTS = FOLDER / "requirements.txt"
# A copy of requirements.txt, made after a complete installation.
INSTALLED = VENV / "installed.txt"


def venv_can_run(*arguments):
    """Check that the Python inside .venv exists and can run a command."""
    try:
        return subprocess.run([PYTHON, *arguments], capture_output=True).returncode == 0
    except OSError:
        return False


def is_installed():
    return (INSTALLED.exists()
            and INSTALLED.read_bytes() == REQUIREMENTS.read_bytes()
            and venv_can_run("-c", ""))


def install():
    """Create the .venv folder and install the libraries in it."""
    if sys.version_info < (3, 10):
        sys.exit("This app needs Python 3.10 or newer. Install it from "
                 "https://www.python.org/downloads/ and run main.py again.")
    print("Setting up the app. This is needed only once and can take several minutes.")
    print("Stay connected to the internet.\n", flush=True)
    try:
        if not venv_can_run("-m", "pip", "--version"):
            subprocess.run([sys.executable, "-m", "venv", "--clear", VENV], check=True)
        subprocess.run([PYTHON, "-m", "pip", "install", "--disable-pip-version-check",
                        "-r", REQUIREMENTS], check=True)
    except subprocess.CalledProcessError:
        sys.exit("\nThe setup did not finish. Check the internet connection, and keep the "
                 "project\nin a short place such as the Desktop. Then run main.py again.")
    shutil.copyfile(REQUIREMENTS, INSTALLED)


def start_app():
    """Run app.py with Streamlit. "localhost" keeps the app on this computer."""
    print("\nStarting the app. Your browser opens by itself.")
    print("To stop the app, click in this terminal and press Ctrl + C.", flush=True)
    # cwd matters: Streamlit reads the theme from the .streamlit folder there.
    return subprocess.run([PYTHON, "-m", "streamlit", "run", "app.py",
                           "--server.address", "localhost"], cwd=FOLDER).returncode


def main():
    try:
        if not is_installed():
            install()
        sys.exit(start_app())
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
