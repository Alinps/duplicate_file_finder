
import pytest

from pathlib import Path

from services.duplicate_finder import find_duplicates


def test_identical_files_with_different_names(tmp_path):
    file1 = tmp_path / "report.txt"
    file2 = tmp_path / "report_copy.txt"

    file1.write_bytes(b"Duplicate content")
    file2.write_bytes(b"Duplicate content")

    result = find_duplicates([file1, file2])

    assert len(result) == 1

    group = next(iter(result.values()))

    assert file1 in group
    assert file2 in group


def test_same_filename_different_content(tmp_path):
    folder1 = tmp_path / "folder1"
    folder2 = tmp_path / "folder2"

    folder1.mkdir()
    folder2.mkdir()

    file1 = folder1 / "report.txt"
    file2 = folder2 / "report.txt"

    file1.write_bytes(b"Content A")
    file2.write_bytes(b"Content B")

    result = find_duplicates([file1, file2])

    assert result == {}


def test_files_with_different_sizes(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Hello")
    file2.write_bytes(b"Hello World")

    result = find_duplicates([file1, file2])

    assert result == {}


def test_multiple_duplicate_groups(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file3 = tmp_path / "file3.txt"
    file4 = tmp_path / "file4.txt"

    file1.write_bytes(b"Group A")
    file2.write_bytes(b"Group A")

    file3.write_bytes(b"Group B")
    file4.write_bytes(b"Group B")

    result = find_duplicates(
        [file1, file2, file3, file4]
    )

    assert len(result) == 2


def test_three_identical_files(tmp_path):
    files = []

    for index in range(3):
        file_path = tmp_path / f"copy_{index}.txt"
        file_path.write_bytes(b"Same content")
        files.append(file_path)

    result = find_duplicates(files)

    assert len(result) == 1

    group = next(iter(result.values()))

    assert len(group) == 3


def test_empty_files_are_duplicates(tmp_path):
    file1 = tmp_path / "empty1.txt"
    file2 = tmp_path / "empty2.txt"

    file1.write_bytes(b"")
    file2.write_bytes(b"")

    result = find_duplicates([file1, file2])

    assert len(result) == 1


def test_unique_files_are_not_hashed(tmp_path, monkeypatch):
    import services.duplicate_finder as finder

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Small")
    file2.write_bytes(b"A much larger file")

    def unexpected_hash(*args, **kwargs):
        pytest.fail("Unique-size files should not be hashed")

    monkeypatch.setattr(
        finder,
        "calculate_file_hash",
        unexpected_hash
    )

    result = find_duplicates([file1, file2])

    assert result == {}


def test_missing_file_is_skipped(tmp_path):
    file1 = tmp_path / "file1.txt"
    missing_file = tmp_path / "missing.txt"

    file1.write_bytes(b"Some content")

    result = find_duplicates([file1, missing_file])

    assert result == {}


def test_empty_input():
    result = find_duplicates([])

    assert result == {}


def test_single_file(tmp_path):
    file1 = tmp_path / "file1.txt"
    file1.write_bytes(b"Only one file")

    result = find_duplicates([file1])

    assert result == {}
