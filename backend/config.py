from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_username: str
    database_password: str
    verification_secret: str
    jwt_secret: str
    smtp_password: str
    smtp_email: str
    redis_host: str
    redis_port: int
    redis_password: str


@lru_cache
def get_settings():
    return Settings()
