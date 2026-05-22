from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    
    GOOGLE_MAPS_API_KEY: str
    
    TWILIO_SID: str
    TWILIO_TOKEN: str
    TWILIO_PHONE: str
    
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 720
    
    API_RATE_LIMIT_PER_MINUTE: int = 10
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001"
    
    CACHE_TTL_SHOPS: int = 300
    CACHE_TTL_POSTS: int = 60
    
    DEFAULT_SEARCH_RADIUS_KM: float = 2.0
    MAX_SEARCH_RADIUS_KM: float = 10.0
    
    CELERY_BROKER_URL: str = ""
    CELERY_RESULT_BACKEND: str = ""
    CELERY_ALERT_CHECK_INTERVAL_MINUTES: int = 30
    
    DEBUG: bool = False
    
    USE_MOCK_AI: bool = True
    USE_MOCK_SMS: bool = True
    
    USE_OLLAMA_AI: bool = False
    USE_EMAIL_OTP: bool = False
    
    SMTP_EMAIL: str = ""
    SMTP_PASSWORD: str = ""
    
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = f"{self.REDIS_URL}/0"
        if not self.CELERY_RESULT_BACKEND:
            self.CELERY_RESULT_BACKEND = f"{self.REDIS_URL}/0"


settings = Settings()
