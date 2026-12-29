import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from resources.app_functions import app_dir_path


MONTHS_RU = [
    "январь", "февраль", "март", "апрель", "май", "июнь",
    "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"
]

IS_PROD = getattr(sys, "frozen", False) or os.getenv("ENV") == "prod"
APP_DIR = app_dir_path()

MEIPASS = getattr(sys, "_MEIPASS", None)
PROD_FRONTEND_DIR = Path(MEIPASS) / "ui_dist" if MEIPASS else None

load_dotenv(dotenv_path=app_dir_path() / ".env")

SYSTEMS_CONFIGS_DIR_PATH = Path(
    os.getenv("SYSTEMS_CONFIGS_DIR_PATH", "systems_configs")
)

BACKEND_PORT = int(os.getenv("BACKEND_PORT", 8899))

env_app_data_dir_path = os.getenv("APP_DATA_DIR_PATH")
if env_app_data_dir_path:
    APP_DATA_DIR_PATH = Path(env_app_data_dir_path)
    if not APP_DATA_DIR_PATH.is_absolute():
        APP_DATA_DIR_PATH = APP_DIR / APP_DATA_DIR_PATH
else:
    APP_DATA_DIR_PATH = APP_DIR / "app_data"

APP_DATA_DIR_PATH.mkdir(parents=True, exist_ok=True)
