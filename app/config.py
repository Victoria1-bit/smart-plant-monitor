from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Values are read from the .env file, which is never committed
    app_name: str = "Smart Plant Monitor"
    environment: str = "development"

    database_url: str

    secret_key: SecretStr
    session_https_only: bool = False

    # Simulated readings are only for working on the app without the Pi.
    # They are switched off on the live server.
    simulate_readings: bool = True

    # MQTT: the app listens for readings from the Pi
    mqtt_enabled: bool = False
    mqtt_broker: str = "127.0.0.1"
    mqtt_port: int = 1883
    mqtt_username: str = ""
    mqtt_password: SecretStr = SecretStr("")
    mqtt_tls: bool = False
    mqtt_topic: str = "plant/+/readings"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
