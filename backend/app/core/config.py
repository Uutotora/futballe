"""Application configuration via environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FUTBALLE_", env_file=".env", extra="ignore")

    app_name: str = "Futballe API"
    version: str = "0.1.0"
    environment: str = "development"

    # Deterministic seed for the data generator — same seed => same universe.
    data_seed: int = 20260705

    # Monte Carlo simulation size (matches the product's "100k simulations" claim).
    monte_carlo_sims: int = 100_000

    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Ensemble blend weights (Poisson/Dixon-Coles vs ELO-logistic).
    ensemble_poisson_weight: float = 0.62
    ensemble_elo_weight: float = 0.38


@lru_cache
def get_settings() -> Settings:
    return Settings()
