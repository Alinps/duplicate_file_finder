
import pytest

from services.file_hasher import calculate_file_hash
from services.file_remover import remove_duplicate_files


def create_duplicate_files(tmp_path, count=2):
    """Create identical test files."""

    content = b"Duplicate content for testing"

    files = []

    for index in range(count):

        file_path = tmp_path / f"file{index}.txt"

        file_path.write_bytes(content)

        files.append(file_path)

    file_size = len(content)
    file_hash = calculate_file_hash(files[0])

    duplicate_groups = {
        (file_size, file_hash): files
    }

    return files, duplicate_groups


def test_deletion_requires_confirmation(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=False
    )

    assert deleted_files == []

    for file_path in files:
        assert file_path.exists()


def test_removes_duplicates_after_confirmation(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=3
    )

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert len(deleted_files) == 2

    # First file must be retained.
    assert files[0].exists()

    # Remaining duplicates must be deleted.
    assert not files[1].exists()
    assert not files[2].exists()


def test_original_file_is_always_retained(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert files[0].exists()


def test_changed_file_is_not_deleted(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    # Modify the second file after duplicate detection.
    files[1].write_bytes(b"Different content")

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert files[0].exists()
    assert files[1].exists()

    assert deleted_files == []


def test_missing_file_is_skipped(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    files[1].unlink()

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert deleted_files == []
    assert files[0].exists()


def test_empty_duplicate_groups():

    deleted_files = remove_duplicate_files(
        {},
        confirm=True
    )

    assert deleted_files == []


def test_single_file_group(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=1
    )

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert deleted_files == []
    assert files[0].exists()


def test_permission_error_is_handled(tmp_path, monkeypatch):

    import services.file_remover as remover

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    def mock_unlink(self, *args, **kwargs):
        if self == files[1]:
            raise PermissionError("Access denied")

        return None

    monkeypatch.setattr(
        remover.Path,
        "unlink",
        mock_unlink
    )

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert deleted_files == []
    assert files[0].exists()
    assert files[1].exists()


def test_symbolic_link_is_not_deleted(tmp_path):

    files, duplicate_groups = create_duplicate_files(
        tmp_path,
        count=2
    )

    link_path = tmp_path / "duplicate_link.txt"

    try:
        link_path.symlink_to(files[1])
    except (OSError, NotImplementedError):
        pytest.skip("Symbolic links are unavailable")

    # Use the symlink as the duplicate candidate.
    duplicate_groups = {
        next(iter(duplicate_groups)): [
            files[0],
            link_path
        ]
    }

    deleted_files = remove_duplicate_files(
        duplicate_groups,
        confirm=True
    )

    assert deleted_files == []
    assert files[0].exists()
    assert files[1].exists()
    assert link_path.is_symlink()
