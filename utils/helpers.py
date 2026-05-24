"""
utils/helpers.py — Shared utility functions for ReelBot.

This module is imported by all agents and the pipeline runner.
It handles: config loading, ENV token resolution, output directory
management, and centralised logging setup.

WHY THIS EXISTS:
    Centralising these small utilities avoids copy-pasting them across
    every agent and makes future changes (e.g. moving to a database for
    client configs) a one-file edit.
"""

# ── Standard library ──────────────────────────────────────────────────────────
import json
import logging
import os
from pathlib import Path
from datetime import datetime

# ── Third-party ───────────────────────────────────────────────────────────────
from dotenv import load_dotenv

# ── Load environment variables from .env at import time ───────────────────────
load_dotenv()

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Root of the project (the folder containing this utils/ directory)
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

# Where all generated reels + assets are saved
OUTPUTS_DIR: Path = PROJECT_ROOT / "outputs"

# Where client JSON configs live
CLIENTS_DIR: Path = PROJECT_ROOT / "clients"

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------


def setup_logging(level: int = logging.INFO) -> None:
    """
    Configures the root logger with a clean timestamp format.

    Should be called once at the top of pipeline.py or dashboard.py.
    Individual agents use module-level loggers that inherit this config.

    Args:
        level (int): Logging level (e.g. logging.DEBUG, logging.INFO).

    Returns:
        None
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),  # Print to terminal
        ],
    )


def get_run_logger(client_name: str) -> logging.Logger:
    """
    Returns a logger named after the current client + timestamp.
    Used inside pipeline.py to tag every log line with the client context.

    Args:
        client_name (str): The client's name key (e.g. "dave_dits").

    Returns:
        logging.Logger: Configured logger instance.
    """
    return logging.getLogger(f"reelbot.{client_name}")


# ---------------------------------------------------------------------------
# Client config
# ---------------------------------------------------------------------------


def load_client_config(name: str) -> dict:
    """
    Loads and returns a client's configuration from clients/<name>.json.

    ENV token values (formatted as "ENV:VAR_NAME") are automatically
    resolved to their actual environment variable values before returning.

    Args:
        name (str): Client name key matching the JSON filename (e.g. "dave_dits").

    Returns:
        dict: Fully resolved client configuration dictionary.

    Raises:
        FileNotFoundError: If the client JSON file does not exist.
        ValueError: If a required ENV variable referenced in the config is missing.
    """
    config_path = CLIENTS_DIR / f"{name}.json"

    if not config_path.exists():
        raise FileNotFoundError(
            f"Client config not found: {config_path}\n"
            f"Available clients: {list_clients()}"
        )

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    # Resolve ENV tokens recursively across the config dict
    config = _resolve_env_tokens(config)

    return config


def list_clients() -> list[str]:
    """
    Returns a list of available client names (based on JSON files in clients/).

    Returns:
        list[str]: Client name strings without the .json extension.
    """
    return [
        p.stem
        for p in CLIENTS_DIR.glob("*.json")
        if not p.stem.startswith("client_template")
        and not p.stem.startswith("_")
    ]


def _resolve_env_tokens(obj: object) -> object:
    """
    Recursively walks a dict/list structure and replaces any string value
    formatted as "ENV:VAR_NAME" with the actual environment variable value.

    Args:
        obj: Any JSON-compatible Python object (dict, list, str, etc.).

    Returns:
        The same structure with ENV tokens resolved.

    Raises:
        ValueError: If a referenced environment variable is not set.
    """
    if isinstance(obj, dict):
        return {k: _resolve_env_tokens(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_env_tokens(item) for item in obj]
    elif isinstance(obj, str) and obj.startswith("ENV:"):
        var_name = obj[4:]  # Strip "ENV:" prefix
        value = os.getenv(var_name)
        if value is None:
            raise ValueError(
                f"Required environment variable '{var_name}' is not set in .env"
            )
        return value
    return obj


# ---------------------------------------------------------------------------
# Output directory management
# ---------------------------------------------------------------------------


def ensure_output_dir(client_name: str, run_id: str | None = None) -> Path:
    """
    Creates and returns the output directory for a client's run.

    Directory structure:
        outputs/<client_name>/<run_id>/
    where <run_id> defaults to the current date-time string if not provided.

    Args:
        client_name (str): Client name key (e.g. "dave_dits").
        run_id (str | None): Optional run identifier. Defaults to current timestamp.

    Returns:
        Path: Absolute path to the created output directory.
    """
    if run_id is None:
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_path = OUTPUTS_DIR / client_name / run_id
    output_path.mkdir(parents=True, exist_ok=True)

    return output_path


def ensure_temp_dir(client_name: str) -> Path:
    """
    Creates and returns a temp directory for intermediate files (audio, raw clips).
    Temp files here are not committed to git and are cleaned up after each run.

    Args:
        client_name (str): Client name key.

    Returns:
        Path: Absolute path to the temp directory.
    """
    temp_path = PROJECT_ROOT / "temp" / client_name
    temp_path.mkdir(parents=True, exist_ok=True)
    return temp_path


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def slugify(text: str) -> str:
    """
    Converts a string to a filesystem-safe slug.
    Used for naming output files based on topic titles.

    Example:
        slugify("Bhai yeh engineering life 😭") → "bhai_yeh_engineering_life"

    Args:
        text (str): Any string to slugify.

    Returns:
        str: Lowercase, underscore-separated, ASCII-safe slug (max 50 chars).
    """
    import re
    # Remove non-ASCII characters (emojis, etc.)
    text = text.encode("ascii", "ignore").decode("ascii")
    # Replace spaces and special chars with underscores
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[\s-]+", "_", text).strip("_")
    return text[:50]


def format_duration(seconds: float) -> str:
    """
    Formats a number of seconds into a human-readable MM:SS string.

    Args:
        seconds (float): Duration in seconds.

    Returns:
        str: Formatted duration string like "1:23".
    """
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins}:{secs:02d}"
