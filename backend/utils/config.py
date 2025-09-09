"""Configuration management for the Shazam clone."""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Audio processing settings
    SAMPLE_RATE: int = 22050
    N_FFT: int = 2048
    HOP_LENGTH: int = 512
    WINDOW_SIZE: int = 2048
    
    # Peak detection settings
    NEIGHBORHOOD_TIME: int = 20
    NEIGHBORHOOD_FREQ: int = 10
    MIN_PEAK_SEPARATION_TIME: float = 0.05  # seconds
    MIN_PEAK_SEPARATION_FREQ: float = 10.0  # Hz
    PEAK_THRESHOLD_FACTOR: float = 3.0  # sigma above noise floor
    
    # Fingerprinting settings
    ANCHOR_TARGET_TIME_MIN: float = 0.1  # seconds
    ANCHOR_TARGET_TIME_MAX: float = 2.0  # seconds
    FAN_OUT_FACTOR: int = 15
    FREQ_QUANTIZATION_BITS: int = 10
    TIME_QUANTIZATION_BITS: int = 8
    HASH_SIZE_BITS: int = 32
    
    # Database settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "shazam_clone"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    
    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    MAX_UPLOAD_SIZE: int = 30 * 1024 * 1024  # 30MB
    MAX_AUDIO_DURATION: int = 30  # seconds
    
    # Recognition settings
    MIN_MATCH_CONFIDENCE: float = 0.1
    MIN_HASH_MATCHES: int = 5
    PEAK_PROMINENCE_FACTOR: float = 2.0
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()


def get_database_url() -> str:
    """Get PostgreSQL database URL."""
    return (
        f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )


def get_redis_url() -> str:
    """Get Redis connection URL."""
    auth = f":{settings.REDIS_PASSWORD}@" if settings.REDIS_PASSWORD else ""
    return f"redis://{auth}{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"
