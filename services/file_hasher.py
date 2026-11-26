
"""
File hashing service.

Calculates SHA-256 hashes using chunk-based binary reading.
"""

import hashlib
import logging

from pathlib import Path

from config.settings import HASH_ALGORITHM, CHUNK_SIZE


logger = logging.getLogger(__name__)


def calculate_file_hash(file_path: Path) -> str:
    """
    Calculate the hash of a file using chunk-based reading.

    Args:
        file_path: Path of the file to hash.

    Returns:
        str: Hexadecimal hash digest.

    Raises:
        FileNotFoundError: If the file does not exist.
        PermissionError: If the file cannot be accessed.
        OSError: If another filesystem error occurs.
    """

    hasher = hashlib.new(HASH_ALGORITHM)

    try:
        with file_path.open("rb") as file:

            while True:
                chunk = file.read(CHUNK_SIZE)

                if not chunk:
                    break

                hasher.update(chunk)

        file_hash = hasher.hexdigest()

        logger.debug(
            "Hash calculated for %s: %s",
            file_path,
            file_hash
        )

        return file_hash

    except OSError:
        logger.exception(
            "Unable to calculate hash for file: %s",
            file_path
        )
        raise
