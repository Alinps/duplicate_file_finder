
from pathlib import Path

from services.report_generator import (
    generate_duplicate_report,
    print_duplicate_report
)


def test_generate_duplicate_report(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"
    file3 = tmp_path / "file3.txt"

    content = b"Duplicate content"

    file1.write_bytes(content)
    file2.write_bytes(content)
    file3.write_bytes(content)

    file_size = len(content)

    file_hash = "test_hash"

    duplicate_groups = {
        (file_size, file_hash): [
            file1,
            file2,
            file3
        ]
    }

    report = generate_duplicate_report(duplicate_groups)

    assert "DUPLICATE FILE REPORT" in report
    assert "Group #1" in report
    assert "Files in group: 3" in report
    assert "Duplicate copies: 2" in report
    assert "Potential savings:" in report
    assert str(file1) in report
    assert str(file2) in report
    assert str(file3) in report


def test_report_with_multiple_groups(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file3 = tmp_path / "file3.txt"
    file4 = tmp_path / "file4.txt"

    file1.write_bytes(b"Group A")
    file2.write_bytes(b"Group A")

    file3.write_bytes(b"Group B")
    file4.write_bytes(b"Group B")

    duplicate_groups = {
        (7, "hash_a"): [file1, file2],
        (7, "hash_b"): [file3, file4]
    }

    report = generate_duplicate_report(duplicate_groups)

    assert "Group #1" in report
    assert "Group #2" in report
    assert "Duplicate groups: 2" in report
    assert "Duplicate copies: 2" in report


def test_report_total_storage_savings(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"
    file3 = tmp_path / "file3.txt"

    file1.write_bytes(b"1234567890")
    file2.write_bytes(b"1234567890")
    file3.write_bytes(b"1234567890")

    duplicate_groups = {
        (10, "test_hash"): [file1, file2, file3]
    }

    report = generate_duplicate_report(duplicate_groups)

    # Two duplicate copies × 10 bytes = 20 bytes.
    assert "Potential storage savings: 20 B" in report


def test_empty_duplicate_groups():

    report = generate_duplicate_report({})

    assert report == "No duplicate files found."


def test_print_duplicate_report(tmp_path, capsys):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Same content")
    file2.write_bytes(b"Same content")

    duplicate_groups = {
        (12, "test_hash"): [file1, file2]
    }

    print_duplicate_report(duplicate_groups)

    captured = capsys.readouterr()

    assert "DUPLICATE FILE REPORT" in captured.out
    assert "Duplicate copies: 1" in captured.out
