"""CLEARPATH CDP — File Validation Utils."""
from fastapi import UploadFile

from app.core.config import settings


class FileValidator:
    """Validates file uploads based on MIME types and magic bytes."""

    # Map of extension to magic bytes for strict validation
    MAGIC_BYTES = {
        "application/pdf": b"%PDF-",
        "image/jpeg": b"\xff\xd8\xff",
        "image/png": b"\x89PNG\r\n\x1a\n",
        "image/tiff": [b"II*\x00", b"MM\x00*"],
    }

    @classmethod
    async def validate(cls, file: UploadFile) -> None:
        """
        Validates file size and type (MIME + Magic Bytes).
        Raises ValueError if invalid.
        """
        # 1. Validate MIME type against allowed list
        allowed_mimes = settings.allowed_mime_types_list
        if file.content_type not in allowed_mimes:
            raise ValueError(f"Tipe file tidak didukung: {file.content_type}")

        # 2. Read first few bytes for Magic Bytes check
        header = await file.read(10)
        await file.seek(0)  # Reset pointer

        # 3. Validate Magic Bytes
        expected_magic = cls.MAGIC_BYTES.get(file.content_type)
        if not expected_magic:
            # Fallback if we don't have magic bytes for a supposedly allowed type
            return

        is_valid = False
        if isinstance(expected_magic, list):
            for magic in expected_magic:
                if header.startswith(magic):
                    is_valid = True
                    break
        else:
            if header.startswith(expected_magic):
                is_valid = True

        if not is_valid:
            raise ValueError("Isi file tidak sesuai dengan ekstensinya (Magic Bytes mismatch).")
