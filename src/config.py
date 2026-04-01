"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    app_name: str = "Attrion - HR Analytics API"
    database_url: str = "sqlite:///./attrion.db"
    debug: bool = False
    csv_seed_path: str = "data/seed_employees.csv"
    ml_n_estimators: int = 100
    ml_random_state: int = 42

    model_config = {"env_prefix": "ATTRION_"}


settings = Settings()
