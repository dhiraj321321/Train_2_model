from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    SECRET_KEY: str = "supersecret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    DATABASE_URL: str = "sqlite:///./doctalk.db"

    OPENROUTER_API_KEY: str = ""

    HR_CONTACT_EMAIL: str = "hr@company.com"
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    VECTOR_STORE_PATH: str = "./vector_store"
    UPLOAD_DIR: str = "./uploads"

    class Config:
        env_file = ".env"


settings = Settings()