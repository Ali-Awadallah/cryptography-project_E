"""
Central logging utilities for the Digital Document Signing and Verification System.
All modules should call get_logger(__name__) to get a logger.

Log file: logs/app.log (relative to project root)
"""

import logging
import os
from config import LOGS_DIR

# Path: <project>/logs/app.log
LOG_FILE = os.path.join(LOGS_DIR, "app.log")

# Configure root logging ONCE
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def get_logger(name: str) -> logging.Logger:
    """Return a logger for the given module name."""
    return logging.getLogger(name)
