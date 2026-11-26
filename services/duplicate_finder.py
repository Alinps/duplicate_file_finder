
"""
Duplicate file detection service.

Uses file sizes as an initial filter and SHA-256
hashes to identify files with identical content.
"""

import logging
import stat

from collections import defaultdict
from pathlib import Path

from services.file_hasher import calculate_file_hash


logger = logging.getLogger(__name__)


def find_duplicates(
    files: list[Path]
) -> dict[tuple[int, str], list[Path]]:
    """
    Identify duplicate files using size filtering and SHA-256.

    Args:
        files: List of discovered file paths.

    Returns:
        Dictionary containing duplicate groups.

        Key:
            Tuple containing (file_size, sha256_hash).

        Value:
            List of file paths with identical content.

    Files that cannot be accessed or hashed are skipped.
    """

    files_by_size = defaultdict(list)

    # Stage 1: Group files by their sizes.
    for file_path in files:

        try:
            if file_path.is_symlink():
                logger.warning(
                    "Skipping symbolic link: %s",
                    file_path
                )
                continue

            metadata = file_path.stat()

            if not stat.S_ISREG(metadata.st_mode):
                continue

            files_by_size[metadata.st_size].append(file_path)

        except OSError:
            logger.exception(
                "Unable to access file: %s",
                file_path
            )

    duplicate_groups = {}

    # Stage 2: Hash files having identical sizes.
    for file_size, candidate_files in files_by_size.items():

        # A single file cannot be a duplicate.
        if len(candidate_files) < 2:
            continue

        files_by_hash = defaultdict(list)

        for file_path in candidate_files:

            try:
                # Verify that the file still has its original size.
                if file_path.stat().st_size != file_size:
                    logger.warning(
                        "File size changed during scanning: %s",
                        file_path
                    )
                    continue

                file_hash = calculate_file_hash(file_path)

                # Verify size again after hashing.
                if file_path.stat().st_size != file_size:
                    logger.warning(
                        "File changed during hashing: %s",
                        file_path
                    )
                    continue

                files_by_hash[file_hash].append(file_path)

            except OSError:
                logger.exception(
                    "Unable to hash file: %s",
                    file_path
                )

        # Stage 3: Retain groups containing duplicates.
        for file_hash, matching_files in files_by_hash.items():

            if len(matching_files) > 1:

                group_key = (file_size, file_hash)

                duplicate_groups[group_key] = matching_files

                logger.info(
                    "Duplicate group found. Size: %d, Files: %d",
                    file_size,
                    len(matching_files)
                )

    return duplicate_groups





def test_inaccessible_file_is_skipped(tmp_path, monkeypatch):
    import services.duplicate_finder as finder

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Same content")
    file2.write_bytes(b"Same content")

    original_hash = finder.calculate_file_hash

    def mock_hash(file_path):
        if file_path == file1:
            raise PermissionError("Access denied")

        return original_hash(file_path)

    monkeypatch.setattr(
        finder,
        "calculate_file_hash",
        mock_hash
    )

    result = finder.find_duplicates([file1, file2])

    # Only one file could be hashed successfully.
    # Therefore, no duplicate group should be returned.
    assert result == {}
