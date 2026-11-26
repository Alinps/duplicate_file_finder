
"""
CSV export service.

Exports duplicate file detection results into a CSV report.
"""

import csv
import logging

from pathlib import Path

from config.settings import (
    REPORT_DIRECTORY,
    DEFAULT_REPORT_NAME
)

from utils.file_utils import format_file_size


logger = logging.getLogger(__name__)


CSV_HEADERS = [
    "Group ID",
    "File Path",
    "File Size (Bytes)",
    "File Size (Readable)",
    "SHA-256",
    "Duplicate Copies",
    "Potential Savings (Bytes)"
]


def export_duplicate_report(
    duplicate_groups: dict[tuple[int, str], list[Path]],
    output_path: Path | None = None
) -> Path:
    """
    Export duplicate file groups into a CSV file.

    Each duplicate file is written as a separate CSV row.

    Args:
        duplicate_groups:
            Dictionary containing duplicate groups.

            Key: (file_size, file_hash)
            Value: List of duplicate file paths.

        output_path:
            Optional destination path for the CSV report.

    Returns:
        Path: Path of the generated CSV report.

    Raises:
        OSError: If the CSV report cannot be created or written.
    """

    if output_path is None:
        output_path = (
            Path(REPORT_DIRECTORY) / DEFAULT_REPORT_NAME
        )

    output_path = Path(output_path)

    # Create the parent directory if it does not exist.
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    try:
        with output_path.open(
            mode="w",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            writer = csv.writer(csv_file)

            # Write CSV column headings.
            writer.writerow(CSV_HEADERS)

            # Write duplicate file information.
            for group_id, (group_key, file_paths) in enumerate(
                duplicate_groups.items(),
                start=1
            ):

                file_size, file_hash = group_key

                duplicate_count = len(file_paths) - 1

                potential_savings = (
                    file_size * duplicate_count
                )

                for file_path in file_paths:

                    writer.writerow([
                        group_id,
                        str(file_path),
                        file_size,
                        format_file_size(file_size),
                        file_hash,
                        duplicate_count,
                        potential_savings
                    ])

        logger.info(
            "CSV report generated successfully: %s",
            output_path
        )

        return output_path

    except OSError:
        logger.exception(
            "Failed to generate CSV report: %s",
            output_path
        )
        raise
