
"""
Duplicate file report generation service.

Generates readable reports containing duplicate groups,
file information, duplicate counts, and potential savings.
"""

import logging

from pathlib import Path

from utils.file_utils import format_file_size


logger = logging.getLogger(__name__)


def generate_duplicate_report(
    duplicate_groups: dict[tuple[int, str], list[Path]]
) -> str:
    """
    Generate a readable duplicate file report.

    Args:
        duplicate_groups:
            Dictionary containing duplicate groups.

            Key: (file_size, file_hash)
            Value: List of duplicate file paths.

    Returns:
        str: Formatted duplicate report.
    """

    if not duplicate_groups:
        return "No duplicate files found."

    report_lines = []

    total_groups = len(duplicate_groups)
    total_duplicate_files = 0
    total_potential_savings = 0

    report_lines.append("=" * 60)
    report_lines.append("DUPLICATE FILE REPORT")
    report_lines.append("=" * 60)

    for group_number, (group_key, file_paths) in enumerate(
        duplicate_groups.items(),
        start=1
    ):

        file_size, file_hash = group_key

        duplicate_count = len(file_paths) - 1

        potential_savings = file_size * duplicate_count

        total_duplicate_files += duplicate_count
        total_potential_savings += potential_savings

        report_lines.append("")
        report_lines.append(f"Group #{group_number}")
        report_lines.append("-" * 60)

        report_lines.append(
            f"File size: {format_file_size(file_size)}"
        )

        report_lines.append(
            f"Files in group: {len(file_paths)}"
        )

        report_lines.append(
            f"Duplicate copies: {duplicate_count}"
        )

        report_lines.append(
            f"Potential savings: "
            f"{format_file_size(potential_savings)}"
        )

        report_lines.append(
            f"SHA-256: {file_hash}"
        )

        report_lines.append("File paths:")

        for index, file_path in enumerate(file_paths, start=1):

            report_lines.append(
                f"  {index}. {file_path}"
            )

    report_lines.append("")
    report_lines.append("=" * 60)
    report_lines.append("SUMMARY")
    report_lines.append("=" * 60)

    report_lines.append(
        f"Duplicate groups: {total_groups}"
    )

    report_lines.append(
        f"Duplicate copies: {total_duplicate_files}"
    )

    report_lines.append(
        f"Potential storage savings: "
        f"{format_file_size(total_potential_savings)}"
    )

    report_lines.append("=" * 60)

    logger.info(
        "Duplicate report generated. Groups: %d, "
        "Duplicate copies: %d, Potential savings: %d bytes",
        total_groups,
        total_duplicate_files,
        total_potential_savings
    )

    return "\n".join(report_lines)


def print_duplicate_report(
    duplicate_groups: dict[tuple[int, str], list[Path]]
) -> None:
    """
    Print the duplicate report to the terminal.

    Args:
        duplicate_groups: Detected duplicate file groups.
    """

    report = generate_duplicate_report(duplicate_groups)

    print(report)
