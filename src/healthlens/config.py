from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anomaly_z_threshold: float = 2.0
    anthropic_api_key: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
