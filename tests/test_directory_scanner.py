
from services.directory_scanner import scan_directory


def test_scan_directory_with_files(tmp_path):
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_text("Hello")
    file2.write_text("World")

    result = scan_directory(tmp_path)

    assert len(result) == 2
    assert file1 in result
    assert file2 in result


def test_scan_nested_directories(tmp_path):
    nested = tmp_path / "documents" / "projects"
    nested.mkdir(parents=True)

    file1 = tmp_path / "root.txt"
    file2 = nested / "nested.txt"

    file1.write_text("Root file")
    file2.write_text("Nested file")

    result = scan_directory(tmp_path)

    assert len(result) == 2
    assert file1 in result
    assert file2 in result


def test_empty_directory(tmp_path):
    result = scan_directory(tmp_path)

    assert result == []


def test_directory_without_nested_files(tmp_path):
    (tmp_path / "folder1").mkdir()
    (tmp_path / "folder2").mkdir()

    result = scan_directory(tmp_path)

    assert result == []


def test_skip_symbolic_links(tmp_path):
    original = tmp_path / "original.txt"
    link = tmp_path / "linked.txt"

    original.write_text("Original content")

    try:
        link.symlink_to(original)
    except (OSError, NotImplementedError):
        return

    result = scan_directory(tmp_path)

    assert original in result
    assert link not in result
