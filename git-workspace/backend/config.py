"""Configuration management for Vimigo Check-in application."""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Vimigo credentials
    vimigo_email: Optional[str] = None
    vimigo_password: Optional[str] = None

    # Fixed GPS location
    fixed_latitude: float = 3.1390
    fixed_longitude: float = 101.6869

    # Backend configuration
    backend_host: str = "localhost"
    backend_port: int = 8000
    automation_api_key: Optional[str] = None
    history_file: str = "data/history.jsonl"

    # Vimigo API endpoints
    # Note: Login at stg-ap-southeast, but redirects to stg-fw-ap-southeast after auth
    vimigo_base_url: str = "https://stg-ap-southeast.vimigoapp.com"
    vimigo_login_url: str = "https://stg-ap-southeast.vimigoapp.com/login"
    vimigo_api_base: str = "https://stg-ap-southeast.vimigoapp.com/api/v3"
    vimigo_dashboard_url: str = "https://stg-fw-ap-southeast.vimigoapp.com/dashboard"
    vimigo_timesheet_url: str = "https://stg-ap-southeast.vimigoapp.com/dashboard/attendance/timeSheet"
    vimigo_timelog_url: str = "https://stg-ap-southeast.vimigoapp.com/dashboard/attendance/timeLog"

    # Optional: Auto check-in scheduling
    auto_checkin_time: Optional[str] = None
    auto_checkout_time: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
