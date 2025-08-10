from pydantic import BaseSettings

class Settings(BaseSettings):
    TG_TOKEN: str
    VK_TOKEN: str
    DATABASE_URL: str
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    VK_API_V: str = "5.199"

    class Config:
        env_file = ".env"

settings = Settings()
