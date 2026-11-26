
import pytest

from utils.validators import validate_directory


def test_valid_directory(tmp_path):
    result = validate_directory(str(tmp_path))

    assert result == tmp_path.resolve()


def test_empty_directory_path():
    with pytest.raises(ValueError):
        validate_directory("")


def test_nonexistent_directory():
    with pytest.raises(FileNotFoundError):
        validate_directory("/nonexistent_folder_12345")


def test_file_instead_of_directory(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello World")

    with pytest.raises(NotADirectoryError):
        validate_directory(str(file_path))


def test_directory_with_subdirectories(tmp_path):
    nested_directory = tmp_path / "documents"
    nested_directory.mkdir()

    result = validate_directory(str(nested_directory))

    assert result == nested_directory.resolve()


def test_whitespace_directory_path():
    with pytest.raises(ValueError):
        validate_directory("   ")
