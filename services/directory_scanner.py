
"""
Recursive directory scanning service.
"""

import logging

from pathlib import Path


logger = logging.getLogger(__name__)


def scan_directory(directory: Path) -> list[Path]:
    """
    Recursively scan a directory and return discovered files.

    Args:
        directory: Validated directory path.

    Returns:
        list[Path]: List of discovered file paths.

    Note:
        Symbolic links are skipped.
        Inaccessible files are skipped and logged.
    """

    discovered_files = []

    try:
        for file_path in directory.rglob("*"):

            try:
                # Skip symbolic links.
                if file_path.is_symlink():
                    logger.warning(
                        "Skipping symbolic link: %s",
                        file_path
                    )
                    continue

                # Include regular files only.
                if file_path.is_file():
                    discovered_files.append(file_path)

            except PermissionError:
                logger.warning(
                    "Permission denied: %s",
                    file_path
                )

            except OSError as error:
                logger.error(
                    "Unable to access %s: %s",
                    file_path,
                    error
                )

    except PermissionError:
        logger.error(
            "Permission denied while scanning directory: %s",
            directory
        )

    except OSError as error:
        logger.error(
            "Directory scanning failed for %s: %s",
            directory,
            error
        )

    logger.info(
        "Directory scanning completed. Files discovered: %d",
        len(discovered_files)
    )

    return discovered_files
