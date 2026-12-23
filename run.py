import argparse
import asyncio
import os
import uvicorn
import subprocess
import sys
import threading
import time
from pathlib import Path


IS_FROZEN = getattr(sys, "frozen", False)

MEIPASS = getattr(sys, "_MEIPASS", None)

BUNDLE_DIR = Path(MEIPASS) if IS_FROZEN and MEIPASS else Path(__file__).resolve().parent
SERVER_DIR = BUNDLE_DIR / "server_core"
UI_DIR = BUNDLE_DIR / "server_ui"

# Добавляем корень и папку server_core в sys.path ДО импорта server_core.main
for p in (str(BUNDLE_DIR), str(SERVER_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Теперь импорт пройдет без ModuleNotFoundError
from server_core.main import app





def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("-serve", "--backend", action="store_true")
    parser.add_argument("-ui", "--frontend", action="store_true")
    parser.add_argument("--no-bot", action="store_true")
    return parser.parse_args()


# --- БЛОК ДЛЯ СОБРАННОГО .EXE (БЕЗ SUBPROCESS) ---

async def run_frozen_async(with_bot: bool) -> None:
    """Запуск FastAPI (со вшитым UI) и асинхронного бота в одном event loop."""
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, reload=False)
    server = uvicorn.Server(config)

    tasks = [server.serve()]

    # if with_bot:
    #     from telebot.main import start_bot
    #     tasks.append(start_bot())

    await asyncio.gather(*tasks)


def run_frozen(args) -> None:
    print("🚀 Запуск itsm-worker (Релизная сборка)...")
    print("🌐 Интерфейс доступен по адресу: http://127.0.0.1:8000")

    with_bot = not args.no_bot and not (args.backend and not args.frontend)
    
    asyncio.run(run_frozen_async(with_bot=with_bot))


# --- БЛОК ДЛЯ РАЗРАБОТКИ (ВАШ ТЕКУЩИЙ КОД) ---

def get_python_executable() -> str:
    for venv_name in (".venv", "venv"):
        venv_python = (
            BUNDLE_DIR / venv_name / "Scripts" / "python.exe"
            if os.name == "nt"
            else BUNDLE_DIR / venv_name / "bin" / "python"
        )
        if venv_python.exists():
            return str(venv_python)
    return sys.executable


def run_backend_on_windows(env, python_exe):
    print("🚀 Открываем консоль Backend...")
    return subprocess.Popen(
        ["cmd", "/k", python_exe, "-m", "uvicorn", "server_core.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=BUNDLE_DIR,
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


def run_bot_on_windows(env, python_exe):
    print("🚀 Запускаем бота...")
    return subprocess.Popen(
        ["cmd", "/k", python_exe, "telebot/main.py"],
        cwd=BUNDLE_DIR,
        env=env,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


def main():
    args = parse_args()

    # Если это собранный .exe — запускаем напрямую без подпроцессов
    if IS_FROZEN:
        run_frozen(args)
        return

    # Ниже остается ваша логика разработки с отдельными консолями
    processes = []
    is_windows = os.name == "nt"
    python_exe = get_python_executable()

    env = os.environ.copy()
    python_paths = [str(BUNDLE_DIR), str(SERVER_DIR)]
    if "PYTHONPATH" in env:
        python_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(python_paths)

    try:
        if is_windows:
            if not args.backend and not args.frontend:
                processes.append(run_backend_on_windows(env, python_exe))
                if not args.no_bot:
                    processes.append(run_bot_on_windows(env, python_exe))
                processes.append(run_frontend_on_windows())
            else:
                if args.backend:
                    processes.append(run_backend_on_windows(env, python_exe))
                if args.frontend:
                    processes.append(run_frontend_on_windows())
        else:
            print("🚀 Запуск сервисов...")
            backend_proc = subprocess.Popen(
                [python_exe, "-m", "uvicorn", "server_core.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
                cwd=BUNDLE_DIR,
                env=env,
            )
            ui_proc = subprocess.Popen(["npm", "start"], cwd=UI_DIR)
            processes.extend([backend_proc, ui_proc])

        print("\n✅ Окна запущены. Нажмите Ctrl+C здесь, чтобы закрыть их.\n")

        while True:
            for proc in processes:
                if proc and proc.poll() is not None:
                    print("\n⚠️ Одно из окон было закрыто. Завершаем работу...")
                    return
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n🛑 Остановка сервисов...")

    finally:
        for proc in processes:
            if proc and proc.poll() is None:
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
