from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # MongoDB
    mongo_uri: str = "mongodb://mongo:27017"
    mongo_db: str = "urbanhub_alertes"

    # Kafka
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_topic: str = "urbanhub.alertes"
    kafka_group_id: str = "ms-alerte-group"

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000


settings = Settings()