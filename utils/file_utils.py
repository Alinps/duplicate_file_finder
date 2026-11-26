
"""
General file utility functions.
"""


def format_file_size(size_bytes: int) -> str:
    """
    Convert a file size in bytes into a human-readable format.

    Args:
        size_bytes: File size in bytes.

    Returns:
        str: Human-readable file size.

    Raises:
        ValueError: If the file size is negative.
    """

    if size_bytes < 0:
        raise ValueError("File size cannot be negative.")

    units = ["B", "KB", "MB", "GB", "TB"]

    size = float(size_bytes)

    for unit in units:

        if size < 1024 or unit == units[-1]:

            if unit == "B":
                return f"{int(size)} {unit}"

            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} TB"
