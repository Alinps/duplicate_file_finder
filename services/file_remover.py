
"""
Safe duplicate file removal service.

Removes duplicate copies only after explicit confirmation.
The first file in each duplicate group is always retained.
"""

import logging
import stat

from pathlib import Path

from services.file_hasher import calculate_file_hash


logger = logging.getLogger(__name__)


def remove_duplicate_files(
    duplicate_groups: dict[tuple[int, str], list[Path]],
    confirm: bool = False
) -> list[Path]:
    """
    Remove duplicate files after explicit confirmation.

    The first file in each group is retained.
    Remaining files are verified before deletion.

    Args:
        duplicate_groups:
            Dictionary containing duplicate groups.

            Key: (file_size, file_hash)
            Value: List of duplicate file paths.

        confirm:
            Must be True to permit deletion.

    Returns:
        list[Path]: Successfully deleted file paths.

    Safety:
        - No deletion occurs without confirmation.
        - The first file in each group is retained.
        - Symbolic links are skipped.
        - Files are rechecked before deletion.
        - Changed or inaccessible files are skipped.
    """

    if not confirm:
        logger.warning(
            "Deletion cancelled. Explicit confirmation required."
        )
        return []

    deleted_files = []

    for group_key, file_paths in duplicate_groups.items():

        expected_size, expected_hash = group_key

        # Keep the first file as the original.
        duplicate_files = file_paths[1:]

        for file_path in duplicate_files:

            try:
                # Never delete symbolic links.
                if file_path.is_symlink():
                    logger.warning(
                        "Skipping symbolic link: %s",
                        file_path
                    )
                    continue

                metadata = file_path.stat()

                # Only regular files can be removed.
                if not stat.S_ISREG(metadata.st_mode):
                    logger.warning(
                        "Skipping non-regular file: %s",
                        file_path
                    )
                    continue

                # Verify that the file has not changed in size.
                if metadata.st_size != expected_size:
                    logger.warning(
                        "File size changed. Skipping: %s",
                        file_path
                    )
                    continue

                # Verify that the content is still identical.
                current_hash = calculate_file_hash(file_path)

                if current_hash != expected_hash:
                    logger.warning(
                        "File content changed. Skipping: %s",
                        file_path
                    )
                    continue

                # Delete only after successful verification.
                file_path.unlink()

                deleted_files.append(file_path)

                logger.info(
                    "Duplicate file removed: %s",
                    file_path
                )

            except FileNotFoundError:
                logger.warning(
                    "File no longer exists: %s",
                    file_path
                )

            except PermissionError:
                logger.exception(
                    "Permission denied while deleting: %s",
                    file_path
                )

            except OSError:
                logger.exception(
                    "Unable to remove file: %s",
                    file_path
                )

    logger.info(
        "Duplicate removal completed. Files deleted: %d",
        len(deleted_files)
    )

    return deleted_files
