import os
import sys
from pathlib import Path

os.environ.setdefault("LLM_OFFLINE_STUB", "1")
os.environ.setdefault(
    "DB_URL", "sqlite+aiosqlite:///./data/game_test.db"
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
