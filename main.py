
"""
Main entry point for Duplicate File Finder.

Coordinates directory validation, scanning, duplicate detection,
report generation, CSV export, and safe duplicate removal.
"""

import logging

from pathlib import Path

from utils.validators import validate_directory
from services.directory_scanner import scan_directory
from services.duplicate_finder import find_duplicates
from services.report_generator import print_duplicate_report
from services.csv_exporter import export_duplicate_report
from services.file_remover import remove_duplicate_files
from config.logging_config import configure_logging


logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure application logging."""

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S"
    )


def get_directory_input() -> Path:
    """
    Get and validate the directory provided by the user.

    Returns:
        Path: Validated directory path.
    """

    while True:

        directory_input = input(
            "\nEnter the directory path to scan: "
        ).strip()

        try:
            return validate_directory(directory_input)

        except (ValueError, FileNotFoundError, NotADirectoryError,
                PermissionError) as error:

            print(f"Invalid directory: {error}")


def display_removal_candidates(
    duplicate_groups: dict[tuple[int, str], list[Path]]
) -> list[Path]:
    """
    Display duplicate files proposed for removal.

    The first file in each group is retained.
    File sizes are displayed in human-readable format.

    Returns:
        list[Path]: Files proposed for removal.
    """

    from utils.file_utils import format_file_size

    removal_candidates = []

    print("\nFILES PROPOSED FOR REMOVAL")
    print("=" * 80)

    for group_number, (group_key, file_paths) in enumerate(
        duplicate_groups.items(),
        start=1
    ):

        file_size, file_hash = group_key

        if len(file_paths) < 2:
            continue

        duplicate_count = len(file_paths) - 1

        potential_savings = file_size * duplicate_count

        readable_size = format_file_size(file_size)

        print(f"\nGroup #{group_number}")
        print("-" * 80)

        print(f"File size: {readable_size}")

        print(f"Files in group: {len(file_paths)}")

        print(f"Duplicate copies: {duplicate_count}")

        print(
            f"Potential savings: "
            f"{format_file_size(potential_savings)}"
        )

        print(f"\nRetained original: {file_paths[0]}")
        print(f"  Size: {readable_size}")

        print("\nFiles proposed for removal:")

        for file_path in file_paths[1:]:

            print(f"  Duplicate: {file_path}")
            print(f"  Size: {readable_size}")

            removal_candidates.append(file_path)

    print("\n" + "=" * 80)

    print(
        f"Total files proposed for removal: "
        f"{len(removal_candidates)}"
    )

    return removal_candidates



def handle_duplicate_removal(
    duplicate_groups: dict[tuple[int, str], list[Path]]
) -> None:
    """Handle explicitly confirmed duplicate removal."""

    candidates = display_removal_candidates(duplicate_groups)

    if not candidates:
        print("\nNo duplicate files available for removal.")
        return

    print(f"\nTotal files proposed for removal: {len(candidates)}")

    confirmation = input(
        "\nDo you want to remove these duplicate files? "
        "Type YES to confirm: "
    ).strip()

    if confirmation != "YES":
        print("\nDeletion cancelled. No files were removed.")
        logger.info("User cancelled duplicate removal.")
        return

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    print("\nDUPLICATE REMOVAL SUMMARY")
    print("=" * 60)
    print(f"Files successfully deleted: {len(deleted_files)}")

    if deleted_files:
        print("\nDeleted files:")

        for file_path in deleted_files:
            print(f"  - {file_path}")

    print("=" * 60)


def main() -> None:
    """Execute the Duplicate File Finder application."""

    configure_logging()

    print("=" * 60)
    print("DUPLICATE FILE FINDER")
    print("=" * 60)

    try:
        # Step 1: Validate directory.
        directory = get_directory_input()

        print(f"\nScanning directory: {directory}")

        # Step 2: Scan directory.
        discovered_files = scan_directory(directory)

        print(f"Files discovered: {len(discovered_files)}")

        if not discovered_files:
            print("\nNo files found in the specified directory.")
            return

        # Step 3: Detect duplicates.
        print("\nAnalyzing files for duplicates...")

        duplicate_groups = find_duplicates(discovered_files)

        # Step 4: Generate terminal report.
        print_duplicate_report(duplicate_groups)

        if not duplicate_groups:
            return

        # Step 5: Export CSV report.
        try:
            csv_path = export_duplicate_report(duplicate_groups)

            print(f"\nCSV report saved: {csv_path}")

        except OSError as error:
            logger.exception("CSV export failed.")
            print(f"\nUnable to export CSV report: {error}")

        # Step 6: Offer safe duplicate removal.
        handle_duplicate_removal(duplicate_groups)

    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user.")
        logger.warning("Application interrupted by user.")

    except Exception:
        logger.exception("Unexpected application error.")
        print("\nAn unexpected error occurred. Check the application logs.")


if __name__ == "__main__":
    main()
