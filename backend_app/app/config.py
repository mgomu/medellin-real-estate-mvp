"""Medellín Real Estate API — Configuration"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""
    database_url: str = "postgresql+asyncpg://realestate:realestate@localhost:5432/realestate"
    database_echo: bool = False
    api_title: str = "Medellín Real Estate API"
    api_version: str = "1.0.0"
    api_description: str = (
        "REST API for the Medellín georeferenced real estate knowledge base. "
        "Supports property CRUD, price observations, transactions, geospatial "
        "queries (bounding box, radius), and aggregation by neighborhood/type."
    )
    cors_origins: list[str] = ["*"]

    model_config = {"env_prefix": "REALESTATE_"}


settings = Settings()
