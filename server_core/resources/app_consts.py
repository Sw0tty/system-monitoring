import os
from pathlib import Path
from dotenv import load_dotenv



load_dotenv()

SYSTEMS_CONFIGS_DIR_PATH = Path(
    os.getenv("SYSTEMS_CONFIGS_DIR_PATH", "systems_configs")
)

APP_DATA_DIR_PATH = Path(
    os.getenv("APP_DATA_DIR_PATH", "./app_data")
)

# SYSTEM_CONFIG_DIR_PATH = os.getenv("SYSTEMS_CONFIGS_DIR_PATH")
# if (not SYSTEMS_CONFIGS_DIR_PATH):
#     print("⚠️ Файл env не содержит ключа...")
