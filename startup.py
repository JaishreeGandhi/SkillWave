from __future__ import annotations

import os
import subprocess
import sys
import time
import webbrowser
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND_DIR = ROOT / "skillwave-backend"
FRONTEND_DIR = ROOT / "skillwave-frontend"
BACKEND_VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"


def resolve_windows_command(*candidates: str) -> str:
    for candidate in candidates:
        if shutil.which(candidate):
            return candidate
    raise FileNotFoundError(f"Could not find any of: {', '.join(candidates)}")


def find_python() -> str:
    if BACKEND_VENV_PY.exists():
        return str(BACKEND_VENV_PY)
    return sys.executable


def ensure_backend_environment(python_exe: str) -> None:
    if not BACKEND_VENV_PY.exists():
        print("[startup] Creating .venv for backend...")
        subprocess.run([python_exe, "-m", "venv", str(ROOT / ".venv")], check=True)

    backend_python = str(BACKEND_VENV_PY)
    requirements = BACKEND_DIR / "requirements.txt"
    print("[startup] Installing backend dependencies...")
    subprocess.run([backend_python, "-m", "pip", "install", "-r", str(requirements)], check=True)


def ensure_frontend_dependencies() -> None:
    node_modules = FRONTEND_DIR / "node_modules"
    package_lock = FRONTEND_DIR / "package-lock.json"

    if node_modules.exists():
        return

    print("[startup] Installing frontend dependencies...")
    npm_executable = resolve_windows_command("npm.cmd", "npm")
    npm_command = [npm_executable, "install"]
    if package_lock.exists():
        npm_command = [npm_executable, "ci"]

    subprocess.run(npm_command, cwd=str(FRONTEND_DIR), check=True)


def start_backend() -> subprocess.Popen:
    backend_python = str(BACKEND_VENV_PY if BACKEND_VENV_PY.exists() else Path(find_python()))
    print("[startup] Starting backend on http://localhost:5000 ...")
    return subprocess.Popen(
        [backend_python, "run.py"],
        cwd=str(BACKEND_DIR),
        creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
    )


def start_frontend() -> subprocess.Popen:
    print("[startup] Starting frontend on http://localhost:3000 ...")
    npx_executable = resolve_windows_command("npx.cmd", "npx")
    command = [npx_executable, "vite", "--host", "0.0.0.0", "--port", "3000"]
    return subprocess.Popen(
        command,
        cwd=str(FRONTEND_DIR),
        creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
    )


def main() -> None:
    os.chdir(ROOT)
    python_exe = find_python()

    try:
        ensure_backend_environment(python_exe)
    except Exception as exc:
        print(f"[startup] Backend setup failed: {exc}")
        raise

    try:
        ensure_frontend_dependencies()
    except Exception as exc:
        print(f"[startup] Frontend setup failed: {exc}")
        raise

    backend_process = start_backend()
    frontend_process = start_frontend()

    print("[startup] Waiting for the frontend to become available...")
    time.sleep(5)
    webbrowser.open("http://localhost:3000/")

    print("[startup] SkillWave is running.")
    print("[startup] Frontend: http://localhost:3000/")
    print("[startup] Backend:  http://localhost:5000/")
    print("[startup] Close the backend/frontend console windows to stop the app.")

    try:
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
