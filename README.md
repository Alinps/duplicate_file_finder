# Duplicate File Finder

A Python-based application that scans directories recursively, identifies duplicate files using SHA-256 hashing, generates reports, and provides an option to safely remove duplicate copies.

The application uses file-size filtering and chunk-based hashing to improve efficiency when processing large directories.

## Features

- **Recursive Directory Scanning:** Scans directories and their subdirectories.
- **Duplicate Detection:** Identifies files with identical content regardless of their filenames.
- **SHA-256 Hashing:** Uses SHA-256 to verify file contents.
- **File Size Filtering:** Groups files by size before calculating hashes to reduce unnecessary processing.
- **Chunk-Based Reading:** Reads files in chunks to avoid loading entire files into memory.
- **Duplicate Grouping:** Groups files containing identical content.
- **Readable Reports:** Displays duplicate groups, file paths, file sizes, duplicate counts, and potential storage savings.
- **CSV Export:** Exports duplicate information into a CSV report.
- **Safe Duplicate Removal:** Requires explicit user confirmation before deleting duplicate copies.
- **Logging:** Records application activities and errors in console and log files.
- **Exception Handling:** Handles inaccessible files, permission errors, and filesystem errors.
- **Unit Testing:** Uses pytest to test individual application components.

## Technologies Used

- Python 3.14
- hashlib
- pathlib
- csv
- logging
- pytest

## Project Structure

```text
duplicate_file_finder/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── logging_config.py
│
├── services/
│   ├── __init__.py
│   ├── directory_scanner.py
│   ├── file_hasher.py
│   ├── duplicate_finder.py
│   ├── report_generator.py
│   ├── csv_exporter.py
│   └── file_remover.py
│
├── utils/
│   ├── __init__.py
│   ├── file_utils.py
│   └── validators.py
│
├── reports/
│   └── .gitkeep
│
├── tests/
│   ├── __init__.py
│   ├── test_directory_scanner.py
│   ├── test_file_hasher.py
│   ├── test_duplicate_finder.py
│   ├── test_report_generator.py
│   ├── test_csv_exporter.py
│   ├── test_file_remover.py
│   └── test_file_utils.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Alinps/duplicate_file_finder
```

### 2. Navigate to the project directory

```bash
cd duplicate_file_finder
```

### 3. Create a virtual environment

```bash
python3 -m venv .venv
```

### 4. Activate the virtual environment

**Linux / macOS:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Run the application

```bash
python main.py
```

### Application workflow

1. Enter the directory path you want to scan.
2. The application validates the directory.
3. Files are discovered recursively.
4. Files are grouped by size.
5. SHA-256 hashes are calculated for files with matching sizes.
6. Files with identical hashes are grouped as duplicates.
7. A duplicate report is displayed in the terminal.
8. A CSV report is generated inside the `reports/` directory.
9. The application displays duplicate removal candidates.
10. The user can explicitly confirm or cancel deletion.

### Example

Suppose the directory contains:

```text
test_data/
│
├── folder1/
│   ├── file1.txt
│   ├── file3.txt
│   └── unique.txt
│
└── folder2/
    ├── file2.txt
    └── file4.txt
```

File contents:

| File | Content |
|---|---|
| file1.txt | Duplicate content A |
| file2.txt | Duplicate content A |
| file3.txt | Duplicate content B |
| file4.txt | Duplicate content B |
| unique.txt | Unique content |

Expected result:

- Total files discovered: 5
- Duplicate groups: 2
- Duplicate copies: 2
- Unique files: 1

## Duplicate Detection Algorithm

The application follows a multi-stage duplicate detection process.

### Stage 1: Directory Scanning

Uses `pathlib` to recursively discover files within the specified directory.

Symbolic links are skipped.

### Stage 2: File Size Filtering

Files are grouped according to their sizes.

Files with unique sizes are excluded from further duplicate comparison because identical files must have identical sizes.

### Stage 3: Hash Calculation

The application calculates SHA-256 hashes for files belonging to the same size group.

Files are read in binary mode using configurable chunks.

### Stage 4: Duplicate Identification

Files having both the same size and the same SHA-256 hash are grouped as duplicates.

### Algorithm Flow

```text
Start
  |
  v
Validate Directory
  |
  v
Scan Directory Recursively
  |
  v
Group Files by Size
  |
  v
Calculate SHA-256 Hashes
  |
  v
Compare File Hashes
  |
  v
Identify Duplicate Groups
  |
  v
Generate Duplicate Report
  |
  v
Export CSV Report
  |
  v
Display Removal Candidates
  |
  v
User Confirmation?
  |
  +------ No ------> Cancel Deletion
  |
  +------ Yes -----> Verify Files Again
                          |
                          v
                     Remove Duplicates
                          |
                          v
                         End
```

## CSV Report

The application exports duplicate information into:

```text
reports/duplicate_report.csv
```

The CSV report contains the following columns:

| Column | Description |
|---|---|
| Group ID | Identifier for the duplicate group |
| File Path | Location of the file |
| File Size (Bytes) | File size in bytes |
| File Size (Readable) | Human-readable file size |
| SHA-256 | SHA-256 hash of the file |
| Duplicate Copies | Number of additional copies |
| Potential Savings (Bytes) | Estimated storage savings |

Each file in a duplicate group is represented by a separate CSV row.

## Safe Duplicate Removal

The application is designed to prevent accidental file deletion.

Safety measures include:

- Files are never deleted automatically.
- The application displays duplicate file paths before deletion.
- The first file in each duplicate group is retained.
- The user must explicitly type `YES` to confirm deletion.
- Files are checked again before deletion.
- Files that have changed since scanning are skipped.
- Symbolic links and non-regular files are not deleted.
- Permission and filesystem errors are handled.

**Important:** Always review the proposed deletion candidates before confirming. Test the application using temporary directories before scanning important personal or production data.

## Configuration

Application settings are maintained in:

```text
config/settings.py
```

Current configuration:

```python
HASH_ALGORITHM = "sha256"

CHUNK_SIZE = 1024 * 1024

REPORT_DIRECTORY = "reports"

DEFAULT_REPORT_NAME = "duplicate_report.csv"
```

The chunk size is configured as 1 MB.

## Logging

Application logging is configured in:

```text
config/logging_config.py
```

Logs are written to:

```text
logs/duplicate_file_finder.log
```

The application also displays log messages in the terminal.

## Running Tests

The project uses pytest for unit testing.

Run all tests:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest tests/test_duplicate_finder.py -v
```

Run tests with coverage (optional):

```bash
pip install pytest-cov
pytest --cov=. --cov-report=term-missing
```

## Error Handling

The application handles common filesystem errors, including:

- Invalid directory paths
- Non-existent directories
- Paths pointing to files instead of directories
- Permission errors
- Inaccessible files
- Missing files
- Files modified during scanning
- CSV report generation failures

Inaccessible files are logged and skipped where possible.

## Limitations

- Duplicate identification is based on file size and SHA-256 hash comparison.
- The first file in each duplicate group is retained; the application does not determine which copy is most valuable to the user.
- The application does not automatically restore deleted files.
- Files modified during scanning may be skipped.
- Symbolic links are excluded from scanning and deletion.

## Future Improvements

Potential enhancements include:

- Graphical user interface using Tkinter or PyQt.
- Progress bar for large directory scans.
- Parallel file hashing for improved performance.
- Configurable hash algorithms.
- Option to select which duplicate copy to retain.
- HTML report generation.
- File-type filtering.
- Additional safeguards against files changing between verification and deletion.

## License

This project is intended for educational and portfolio purposes. Add an appropriate open-source license before distributing it publicly.

## Author

Developed as a Python application demonstrating:

- Modular application architecture
- File system operations
- Hash-based duplicate detection
- Exception handling
- Logging
- CSV report generation
- Unit testing
- Safe file management
