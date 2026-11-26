
import csv

from pathlib import Path

from services.csv_exporter import (
    export_duplicate_report,
    CSV_HEADERS
)


def read_csv(file_path: Path) -> list[dict]:
    """Read CSV contents as dictionaries."""

    with file_path.open(
        mode="r",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        return list(reader)


def test_csv_file_creation(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Same content")
    file2.write_bytes(b"Same content")

    duplicate_groups = {
        (12, "test_hash"): [file1, file2]
    }

    output_path = tmp_path / "reports" / "duplicate_report.csv"

    result = export_duplicate_report(
        duplicate_groups,
        output_path
    )

    assert result == output_path
    assert output_path.exists()
    assert output_path.is_file()


def test_csv_headers(tmp_path):

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        {},
        output_path
    )

    with output_path.open(
        mode="r",
        newline="",
        encoding="utf-8"
    ) as csv_file:

        reader = csv.reader(csv_file)

        headers = next(reader)

    assert headers == CSV_HEADERS


def test_csv_contains_duplicate_files(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    file1.write_bytes(b"Duplicate data")
    file2.write_bytes(b"Duplicate data")

    duplicate_groups = {
        (14, "test_hash"): [file1, file2]
    }

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        duplicate_groups,
        output_path
    )

    rows = read_csv(output_path)

    assert len(rows) == 2

    paths = [row["File Path"] for row in rows]

    assert str(file1) in paths
    assert str(file2) in paths


def test_csv_duplicate_count(tmp_path):

    files = []

    for index in range(3):

        file_path = tmp_path / f"file{index}.txt"

        file_path.write_bytes(b"Same content")

        files.append(file_path)

    duplicate_groups = {
        (12, "test_hash"): files
    }

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        duplicate_groups,
        output_path
    )

    rows = read_csv(output_path)

    for row in rows:
        assert row["Duplicate Copies"] == "2"


def test_csv_potential_storage_savings(tmp_path):

    files = []

    for index in range(3):

        file_path = tmp_path / f"file{index}.txt"

        file_path.write_bytes(b"1234567890")

        files.append(file_path)

    duplicate_groups = {
        (10, "test_hash"): files
    }

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        duplicate_groups,
        output_path
    )

    rows = read_csv(output_path)

    for row in rows:
        assert row["Potential Savings (Bytes)"] == "20"


def test_csv_contains_human_readable_size(tmp_path):

    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"

    content = b"A" * 1024

    file1.write_bytes(content)
    file2.write_bytes(content)

    duplicate_groups = {
        (1024, "test_hash"): [file1, file2]
    }

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        duplicate_groups,
        output_path
    )

    rows = read_csv(output_path)

    assert rows[0]["File Size (Readable)"] == "1.00 KB"


def test_multiple_duplicate_groups(tmp_path):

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

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        duplicate_groups,
        output_path
    )

    rows = read_csv(output_path)

    assert len(rows) == 4

    group_ids = {row["Group ID"] for row in rows}

    assert group_ids == {"1", "2"}


def test_empty_duplicate_groups(tmp_path):

    output_path = tmp_path / "report.csv"

    export_duplicate_report(
        {},
        output_path
    )

    assert output_path.exists()

    rows = read_csv(output_path)

    assert rows == []


def test_default_output_path(tmp_path, monkeypatch):

    import services.csv_exporter as exporter

    monkeypatch.setattr(
        exporter,
        "REPORT_DIRECTORY",
        str(tmp_path / "reports")
    )

    monkeypatch.setattr(
        exporter,
        "DEFAULT_REPORT_NAME",
        "test_report.csv"
    )

    result = exporter.export_duplicate_report({})

    assert result.exists()
    assert result.name == "test_report.csv"
