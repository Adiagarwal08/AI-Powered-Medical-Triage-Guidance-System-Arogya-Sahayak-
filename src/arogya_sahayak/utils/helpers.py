"""
Helper utility functions
"""
from datetime import datetime
from pathlib import Path
from src.arogya_sahayak.config.settings import settings


def get_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()


def ensure_data_dir():
    """Ensure data directories exist"""
    Path(settings.vector_db_path).parent.mkdir(parents=True, exist_ok=True)
    Path(settings.log_db_path).parent.mkdir(parents=True, exist_ok=True)
    Path(settings.log_json_path).parent.mkdir(parents=True, exist_ok=True)

