import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    app_language: str = os.getenv("APP_LANGUAGE", "es")
    screen_width: int = int(os.getenv("SCREEN_WIDTH", 1280))
    screen_height: int = int(os.getenv("SCREEN_HEIGHT", 720))
    pixel_scale: int = int(os.getenv("PIXEL_SCALE", 2))

    db_user: str = os.getenv("DB_USER", "root")
    db_password: str = os.getenv("DB_PASSWORD", "")
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", 3306))
    db_name: str = os.getenv("DB_NAME", "granja_financiera")

    @property
    def database_url(self) -> str:
        # mysql+pymysql://user:password@host:port/dbname?charset=utf8mb4
        user = self.db_user
        pwd = self.db_password
        host = self.db_host
        port = self.db_port
        name = self.db_name
        return f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{name}?charset=utf8mb4"

settings = Settings()
