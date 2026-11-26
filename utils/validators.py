
"""
Directory validation utilities.
"""

from pathlib import Path


def validate_directory(directory_path: str) -> Path:
    """
    Validate the user-provided directory path.

    Args:
        directory_path: Directory path provided by the user.

    Returns:
        Path: Resolved and validated directory path.

    Raises:
        ValueError: If the path is empty or invalid.
        FileNotFoundError: If the directory does not exist.
        NotADirectoryError: If the path points to a file.
        PermissionError: If the directory cannot be accessed.
    """

    if not directory_path or not directory_path.strip():
        raise ValueError("Directory path cannot be empty.")

    directory = Path(directory_path).expanduser()

    try:
        if not directory.exists():
            raise FileNotFoundError(
                f"Directory does not exist: {directory}"
            )

        if not directory.is_dir():
            raise NotADirectoryError(
                f"The specified path is not a directory: {directory}"
            )

        directory = directory.resolve(strict=True)

        return directory

    except (FileNotFoundError, NotADirectoryError):
        raise

    except PermissionError:
        raise PermissionError(
            f"Permission denied while accessing: {directory_path}"
        ) from None

    except OSError as error:
        raise ValueError(
            f"Unable to validate directory: {error}"
        ) from error
