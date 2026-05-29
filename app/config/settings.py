from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://invoiceuser:invoicepass@localhost:5432/invoicedb"
    GLINER_MODEL: str = "urchade/gliner_medium-v2.1"
    UPLOAD_DIR: str = "./uploads"
    LOG_LEVEL: str = "INFO"
    APP_TITLE: str = "Invoice Analytics Platform"
    MAX_UPLOAD_MB: int = 20

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Ensure upload directory exists
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
