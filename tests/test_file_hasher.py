
import hashlib

import pytest

from pathlib import Path

from services.file_hasher import calculate_file_hash


def test_calculate_file_hash(tmp_path):
    file_path = tmp_path / "sample.txt"

    content = b"Hello Python Programming"

    file_path.write_bytes(content)

    result = calculate_file_hash(file_path)

    expected = hashlib.sha256(content).hexdigest()

    assert result == expected


def test_identical_files_have_same_hash(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Duplicate content")
    file2.write_bytes(b"Duplicate content")

    hash1 = calculate_file_hash(file1)
    hash2 = calculate_file_hash(file2)

    assert hash1 == hash2


def test_different_files_have_different_hashes(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Content A")
    file2.write_bytes(b"Content B")

    hash1 = calculate_file_hash(file1)
    hash2 = calculate_file_hash(file2)

    assert hash1 != hash2


def test_empty_file_hash(tmp_path):
    file_path = tmp_path / "empty.txt"

    file_path.write_bytes(b"")

    result = calculate_file_hash(file_path)

    expected = hashlib.sha256(b"").hexdigest()

    assert result == expected


def test_large_file_hash(tmp_path):
    file_path = tmp_path / "large.bin"

    content = b"A" * (3 * 1024 * 1024)

    file_path.write_bytes(content)

    result = calculate_file_hash(file_path)

    expected = hashlib.sha256(content).hexdigest()

    assert result == expected


def test_nonexistent_file(tmp_path):
    file_path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        calculate_file_hash(file_path)


def test_permission_error(tmp_path, monkeypatch):
    file_path = tmp_path / "restricted.txt"

    file_path.write_bytes(b"Restricted content")

    def mock_open(*args, **kwargs):
        raise PermissionError("Access denied")

    monkeypatch.setattr(Path, "open", mock_open)

    with pytest.raises(PermissionError):
        calculate_file_hash(file_path)
