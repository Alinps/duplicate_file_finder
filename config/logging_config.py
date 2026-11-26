
"""
Application logging configuration.
"""

import logging

from pathlib import Path


def configure_logging() -> None:
    """Configure console and file logging."""

    log_directory = Path("logs")
    log_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    log_file = log_directory / "duplicate_file_finder.log"

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                log_file,
                encoding="utf-8"
            )
        ],
        force=True
    )
