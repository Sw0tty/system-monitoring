import os
from pathlib import Path
from dotenv import load_dotenv



load_dotenv()

SYSTEMS_CONFIGS_DIR_PATH = Path(
    os.getenv("SYSTEMS_CONFIGS_DIR_PATH", "systems_configs")
)

APP_DATA_DIR_PATH = os.getenv("APP_DATA_DIR_PATH")
if not APP_DATA_DIR_PATH:
    APP_DATA_DIR_PATH = Path("./app_data")
    if not os.path.exists(APP_DATA_DIR_PATH):
        os.mkdir(APP_DATA_DIR_PATH)
else:
    APP_DATA_DIR_PATH = Path(APP_DATA_DIR_PATH)
    
# SYSTEM_CONFIG_DIR_PATH = os.getenv("SYSTEMS_CONFIGS_DIR_PATH")
# if (not SYSTEMS_CONFIGS_DIR_PATH):
#     print("⚠️ Файл env не содержит ключа...")
