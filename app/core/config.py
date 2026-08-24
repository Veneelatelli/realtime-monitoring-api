from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration and environment variables."""

    PROJECT_NAME: str = "Real-Time Monitoring API"
    VERSION: str = "1.0.0"
    API_PREFIX: str = ""
    DATABASE_URL: str = "sqlite:///./monitoring.db"
    LOG_LEVEL: str = "INFO"
    DEFAULT_PAGINATION_LIMIT: int = 50
    MAX_PAGINATION_LIMIT: int = 200

    # Configurable deterministic thresholds for health telemetry
    TEMP_NORMAL_MIN: float = 36.0
    TEMP_NORMAL_MAX: float = 37.5
    TEMP_WARNING_MIN: float = 35.0
    TEMP_WARNING_MAX: float = 38.5

    HR_NORMAL_MIN: int = 60
    HR_NORMAL_MAX: int = 100
    HR_WARNING_MIN: int = 50
    HR_WARNING_MAX: int = 130

    SPO2_NORMAL_MIN: float = 95.0
    SPO2_WARNING_MIN: float = 90.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
