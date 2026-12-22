"""Environment-based application configuration."""
from pathlib import Path
import os


def get_database_path() -> Path:
    """Return the SQLite database path, configurable through MCP_DATABASE_PATH."""
    configured = os.getenv("MCP_DATABASE_PATH", "data/interview_prep.sqlite3")
    path = Path(configured).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
