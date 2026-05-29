import os
import shutil
import tempfile
from pathlib import Path
from app.config.settings import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class FileHandler:
    """Manages temp file storage for uploaded invoices."""

    ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".tif"}

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def save_upload(self, file_bytes: bytes, file_name: str) -> str:
        """Save uploaded bytes to upload directory, return file path."""
        suffix = Path(file_name).suffix.lower()
        if suffix not in self.ALLOWED_EXTENSIONS:
            raise ValueError(f"Unsupported file type: {suffix}")

        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
        if len(file_bytes) > max_bytes:
            raise ValueError(f"File too large (max {settings.MAX_UPLOAD_MB}MB)")

        dest = self.upload_dir / file_name
        # Avoid overwrite: add counter suffix if needed
        counter = 1
        while dest.exists():
            stem   = Path(file_name).stem
            dest   = self.upload_dir / f"{stem}_{counter}{suffix}"
            counter += 1

        with open(dest, "wb") as f:
            f.write(file_bytes)

        logger.info(f"Saved upload: {dest}")
        return str(dest)

    def cleanup(self, file_path: str):
        """Delete a file after processing."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up: {file_path}")
        except Exception as e:
            logger.warning(f"Cleanup failed for {file_path}: {e}")
