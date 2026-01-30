from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # Supabase
    supabase_url: str
    supabase_key: str
    
    # App
    environment: str = "development"
    log_level: str = "INFO"
    
    # Scheduler
    enable_scheduled_tests: bool = False
    schedule_interval_minutes: int = 15
    
    # Notifications
    slack_webhook_url: str = ""
    
    # Security
    api_token: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
