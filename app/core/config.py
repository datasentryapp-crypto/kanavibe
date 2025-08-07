from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_BUCKET_NAME: str
    EMBEDDING_MODEL: str = "models/embedding-001"  # Default ke Gemini
    EMBEDDING_MODEL2: str = "models/gemini-pro"  # Model untuk Gemini 2
    GEMINI_API_KEY: str
    # Konfigurasi SMTP
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_STARTTLS: Optional[bool] = True
    MAIL_SSL_TLS: Optional[bool] = False

    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC_MATERIAL_UPLOADED: str = "material_uploaded"

    class Config:
        env_file = ".env"

settings = Settings()