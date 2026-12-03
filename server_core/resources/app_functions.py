from typing import TYPE_CHECKING
from datetime import datetime, timezone



def get_now_date():
    return datetime.now().strftime("%Y-%m-%d")

def get_now_datetime(separator=' ', time_separator=':'):
    return datetime.now(timezone.utc).strftime(f"%Y-%m-%d{separator}%H{time_separator}%M{time_separator}%S")
