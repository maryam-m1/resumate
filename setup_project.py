import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"
VENV = BACKEND / ".venv"
IS_WINDOWS = os.name == "nt"
PYTHON = VENV / ("Scripts/python.exe" if IS_WINDOWS else "bin/python")


def run(*command, folder):
    print(f"\n> {' '.join(str(part) for part in command)}")
    subprocess.run([str(part) for part in command], cwd=folder, check=True)


def create_env_file():
    target = BACKEND / ".env"
    if target.exists():
        return
    text = (BACKEND / ".env.example").read_text(encoding="utf-8")
    text = text.replace("JWT_SECRET=\n", f"JWT_SECRET={secrets.token_hex(32)}\n")
    target.write_text(text, encoding="utf-8")


def main():
    if sys.version_info < (3, 11) or sys.version_info >= (3, 14):
        sys.exit(f"RESUMATE needs Python 3.11, 3.12 or 3.13. You are using {sys.version.split()[0]}.")
    npm = shutil.which("npm")
    if not npm:
        sys.exit("Node.js was not found. Install the LTS version from nodejs.org, then run this again.")
    if not PYTHON.exists():
        run(sys.executable, "-m", "venv", VENV, folder=ROOT)
    if sys.platform == "linux":
        run(PYTHON, "-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cpu", folder=BACKEND)
    run(PYTHON, "-m", "pip", "install", "-r", "requirements-dev.txt", folder=BACKEND)
    run(npm, "install", folder=FRONTEND)
    create_env_file()
    print("\nSetup is done. Next:")
    print("1. Open backend/.env and fill in MONGODB_URI and GROQ_API_KEY")
    print("2. In VS Code press Ctrl+Shift+B to start RESUMATE")
    print("3. Open http://localhost:5173")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"\nSetup stopped because a command failed: {error}")
