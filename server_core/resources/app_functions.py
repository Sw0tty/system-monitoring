import sys
from pathlib import Path
from datetime import datetime, timezone



def app_dir_path():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    else:
        return Path(__file__).resolve().parent.parent.parent

def get_now_date():
    return datetime.now().strftime("%Y-%m-%d")

def get_now_datetime(separator=' ', time_separator=':'):
    return datetime.now(timezone.utc).strftime(f"%Y-%m-%d{separator}%H{time_separator}%M{time_separator}%S")
