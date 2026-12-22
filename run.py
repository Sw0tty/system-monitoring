import os
import sys
import time
import argparse
import subprocess
from pathlib import Path



ROOT_DIR = Path(__file__).resolve().parent
SERVER_DIR = ROOT_DIR / "server_core"
UI_DIR = ROOT_DIR / "server_ui"

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-serve", "--backend",
        action="store_true",
    )
    parser.add_argument(
        "-ui", "--frontend",
        action="store_true",
    )
    return parser.parse_args()

def get_python_executable() -> str:
    """Автоматически ищет Python внутри .venv или venv, если он существует."""
    for venv_name in (".venv", "venv"):
        if os.name == "nt":
            venv_python = ROOT_DIR / venv_name / "Scripts" / "python.exe"
        else:
            venv_python = ROOT_DIR / venv_name / "bin" / "python"
        if venv_python.exists():
            return str(venv_python)
    return sys.executable

def run_backend_on_windows(env, python_exe):
    print(f"🚀 Открываем консоль Backend...")
    return subprocess.Popen(
        [
            "cmd",
            "/k",
            python_exe,
            "-m",
            "uvicorn",
            "server_core.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
        ],
        cwd=ROOT_DIR,
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )

def run_frontend_on_windows():
    print("🚀 Открываем консоль Frontend...")
    return subprocess.Popen(
        ["cmd", "/k", "npm start"],
        cwd=UI_DIR,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )

def run_bot(env, python_exe):
    print("🚀 Запускаем бота...")
    return subprocess.Popen(
        [
            "cmd",
            "/k",
            python_exe,
            "telebot/main.py",
        ],
        cwd=ROOT_DIR,
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )

def main():
    args = parse_args()
    processes = []
    is_windows = os.name == "nt"
    python_exe = get_python_executable()

    # Добавляем и корень проекта, и папку server_core в PYTHONPATH
    env = os.environ.copy()
    python_paths = [str(ROOT_DIR), str(SERVER_DIR)]
    if "PYTHONPATH" in env:
        python_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(python_paths)

    try:
        if is_windows:
            if not args.backend and not args.frontend:
                backend_proc = run_backend_on_windows(env, python_exe)
                processes.append(backend_proc)
                bot_proc = run_bot(env, python_exe)
                processes.append(bot_proc)
                ui_proc = run_frontend_on_windows()
                processes.append(ui_proc)
            else:
                if args.backend:
                    backend_proc = run_backend_on_windows(env, python_exe)
                    processes.append(backend_proc)
                if args.frontend:
                    ui_proc = run_frontend_on_windows()
                    processes.append(ui_proc)
                
        else:
            print("🚀 Запуск сервисов...")
            backend_proc = subprocess.Popen(
                [python_exe, "-m", "uvicorn", "server_core.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
                cwd=ROOT_DIR,
                env=env,
            )
            ui_proc = subprocess.Popen(["npm", "start"], cwd=UI_DIR)
            processes.extend([backend_proc, ui_proc])

        print("\n✅ Оба окна запущены. Нажмите Ctrl+C здесь, чтобы закрыть оба окна.\n")

        while True:
            for proc in processes:
                if proc.poll() is not None:
                    print("\n⚠️ Одно из окон было закрыто. Завершаем работу...")
                    return
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n🛑 Остановка сервисов...")

    finally:
        for proc in processes:
            if proc.poll() is None:
                if is_windows:
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                else:
                    proc.terminate()


if __name__ == "__main__":
    main()
