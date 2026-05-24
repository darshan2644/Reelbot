"""
logger.py
Central logging setup.
Every agent imports this so all logs look the same.
"""

import logging
import os
from config import LOG_LEVEL, IS_PRODUCTION

def get_logger(name: str) -> logging.Logger:
    """
    Returns a logger for the given module name.

    Usage in any file:
        from logger import get_logger
        logger = get_logger(__name__)
        logger.info("Something happened")
        logger.error("Something broke")
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))
    return logger
