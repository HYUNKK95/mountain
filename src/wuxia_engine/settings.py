"""애플리케이션 설정 (plan.md §1-5)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """환경변수·.env 기반 설정. 공급자 독립 (MASTER_PROMPT §0-2)."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- LLM ---
    llm_provider: Literal["google", "anthropic", "openai"] = "google"
    llm_model_planner: str = "gemini-2.5-pro"
    llm_model_writer: str = "gemini-2.5-pro"
    llm_model_state: str = "gemini-2.0-flash"
    llm_model_summary: str = "gemini-2.0-flash"
    google_api_key: str = ""
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    llm_offline_stub: bool = True

    # --- 데이터/경로 ---
    db_url: str = f"sqlite+aiosqlite:///{(PROJECT_ROOT / 'data' / 'game.db').as_posix()}"
    data_dir: Path = PROJECT_ROOT / "data"
    seed_dir: Path = PROJECT_ROOT / "seed"
    prompt_dir: Path = PROJECT_ROOT / "prompts"
    config_dir: Path = PROJECT_ROOT / "config"

    # --- Retrieval (plan.md §6-3) ---
    retrieval_top_k: int = 5
    retrieval_alpha: float = 3.0
    retrieval_beta: float = 1.5
    retrieval_gamma: float = 1.0
    retrieval_delta: float = 0.5
    retrieval_epsilon: float = 2.0

    # --- 실행 ---
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    log_level: str = "INFO"

    # --- 기타 ---
    project_root: Path = Field(default=PROJECT_ROOT, exclude=True)

    def ensure_dirs(self) -> None:
        (self.data_dir / "saves" / "auto").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "saves" / "manual").mkdir(parents=True, exist_ok=True)
        (self.data_dir / "logs").mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_dirs()
    return settings
