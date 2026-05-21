"""CLEARPATH CDP — General utility functions."""
import uuid
from pathlib import Path


def generate_secure_filename(original_filename: str) -> str:
    """Generate a secure, random filename while preserving the extension."""
    ext = Path(original_filename).suffix.lower()
    return f"{uuid.uuid4().hex}{ext}"


def safe_float(value: str | None, default: float = 0.0) -> float:
    """Safely convert string to float."""
    if not value:
        return default
    try:
        # Handle comma as decimal separator common in some locales
        cleaned = value.replace(",", "")
        return float(cleaned)
    except ValueError:
        return default
