import re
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

def get_now_datetime(separator=' ', time_separator=':', with_timezone=True):
    return datetime.now(tz=(timezone.utc if with_timezone else None)).strftime(f"%Y-%m-%d{separator}%H{time_separator}%M{time_separator}%S")

def is_selector(value: str) -> bool:
    s = value.strip()
    if s.startswith(("#", ".", "[", "/", "(", "css=", "xpath=", "text=", "id=", "role=")):
        return True
    if re.search(r"^[a-zA-Z0-9_-]+([.#\[])|(\s[>+~]\s)", s):
        return True
    return False
