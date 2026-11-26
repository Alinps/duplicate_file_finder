
import pytest

from utils.file_utils import format_file_size


def test_format_zero_bytes():
    assert format_file_size(0) == "0 B"


def test_format_bytes():
    assert format_file_size(512) == "512 B"


def test_format_kilobytes():
    assert format_file_size(1024) == "1.00 KB"


def test_format_megabytes():
    assert format_file_size(1024 ** 2) == "1.00 MB"


def test_format_gigabytes():
    assert format_file_size(1024 ** 3) == "1.00 GB"


def test_format_terabytes():
    assert format_file_size(1024 ** 4) == "1.00 TB"


def test_format_fractional_size():
    assert format_file_size(1536) == "1.50 KB"


def test_negative_size_raises_error():
    with pytest.raises(ValueError):
        format_file_size(-100)
