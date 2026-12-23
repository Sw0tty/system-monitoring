import os
import sys
import shutil
import subprocess
from pathlib import Path



ROOT_DIR = Path(__file__).resolve().parent
UI_DIR = ROOT_DIR / "server_ui"
UI_DIST = UI_DIR / "dist" / "server-ui" / "browser"
RELEASE_DIR = ROOT_DIR / "dist" / "itsm-worker"

def run_step(cmd: list[str], cwd: Path) -> None:
    print(f"\n>>> Запуск: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=cwd, check=True, shell=(os.name == "nt"))

def main() -> None:
    run_step(
        ["npm", "run", "build", "--", "--output-path", str(UI_DIR / "dist" / "server-ui")],
        cwd=UI_DIR
    )

    if not UI_DIST.exists():
        raise FileNotFoundError(f"Папка сборки Angular не найдена: {UI_DIST}")
    
    sep = ";" if os.name == "nt" else ":"

    hidden_imports = [
        "aiosqlite",
        "sqlalchemy.sql.default_comparator",
        "uvicorn.logging",
        "uvicorn.loops",
        "uvicorn.loops.auto",
        "uvicorn.protocols",
        "uvicorn.protocols.http",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.websockets",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.lifespan",
        "uvicorn.lifespan.on",
    ]

    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",
        "--name", "itsm-worker",
        "--specpath", "build",
        "--paths", "server_core",
        *[arg for mod in hidden_imports for arg in ("--hidden-import", mod)],
        "--add-data", f"{UI_DIST}{sep}ui_dist",
        "--exclude-module", "debug",
        "run.py",
    ]
    run_step(pyinstaller_cmd, cwd=ROOT_DIR)

    (RELEASE_DIR / "app_data").mkdir(exist_ok=True)
    env_example = ROOT_DIR / ".env-example"
    if env_example.exists():
        shutil.copy(env_example, RELEASE_DIR / ".env-example")

    print(f"\n✅ Собранный пак лежит в: {RELEASE_DIR}")

if __name__ == "__main__":
    main()
