#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

def get_header(csv_path):
    """Read the first non-empty row (header) from a CSV file."""
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if any(cell.strip() for cell in row):  # skip empty lines
                return [cell.strip() for cell in row]
    return []

def normalize_header(header):
    """
    Return a normalized version of the header, ignoring any columns
    whose name starts with 'HE_'.
    """
    return [col for col in header if not col.startswith("HE_")]

def main(directory):
    directory = Path(directory)
    if not directory.is_dir():
        print(f"ERROR: {directory} is not a directory")
        sys.exit(1)

    csv_files = sorted(directory.glob("*.csv"))
    if not csv_files:
        print("No .csv files found in directory.")
        sys.exit(0)

    header_patterns = {}

    for csv_file in csv_files:
        raw_header = get_header(csv_file)
        norm_header = normalize_header(raw_header)
        header_tuple = tuple(norm_header)

        header_patterns.setdefault(header_tuple, []).append(csv_file.name)

    # Print summary of distinct patterns
    if len(header_patterns) == 1:
        print("All CSV files share the same header pattern (ignoring HE_* columns). 🎉\n")
        # Optionally show that common pattern:
        (common_hdr,), files = list(header_patterns.items())[0]
        print(f"Pattern ( {len(common_hdr)} columns, HE_* ignored )")
        print("  Columns:", ", ".join(common_hdr))
        print("  Files:")
        for name in files:
            print(f"    - {name}")
    else:
        print("Found multiple distinct header patterns (ignoring HE_* columns):\n")
        for i, (hdr, files) in enumerate(header_patterns.items(), start=1):
            print(f"Pattern {i}: ({len(hdr)} columns)")
            print("  Columns: " + ", ".join(hdr))
            print("  Files:")
            for name in files:
                print(f"    - {name}")
            print()

if __name__ == "__main__":
    # Usage:
    #   python check_header_patterns_ignore_he.py /path/to/your/csv_directory
    if len(sys.argv) < 2:
        print("Usage: python check_header_patterns_ignore_he.py /path/to/csv_directory")
        sys.exit(1)
    main(sys.argv[1])
