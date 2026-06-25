import os
from datetime import datetime


SUPPORTED_FORMATS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".wma"}


def is_audio_file(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in SUPPORTED_FORMATS


def get_file_size_mb(filepath: str) -> float:
    return os.path.getsize(filepath) / (1024 * 1024)


def generate_filename(prefix: str = "summary") -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.txt"
