#!/usr/bin/env python3
"""
Folder Scanner CLI Tool
Scans a directory and provides file statistics.
"""

import os
import sys
from datetime import datetime
from collections import defaultdict


def format_size(size_bytes):
    """Convert bytes to human readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def scan_folder(folder_path):
    """Scan folder and collect file statistics."""
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        sys.exit(1)

    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory.")
        sys.exit(1)

    total_files = 0
    total_size = 0
    largest_file = None
    largest_size = 0
    file_types = defaultdict(int)

    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                file_size = os.path.getsize(filepath)
                total_files += 1
                total_size += file_size

                # Track largest file
                if file_size > largest_size:
                    largest_size = file_size
                    largest_file = filepath

                # Track file types
                _, ext = os.path.splitext(filename)
                ext = ext.lower() if ext else '(no extension)'
                file_types[ext] += 1
            except (OSError, PermissionError):
                # Skip files we can't access
                pass

    return {
        'total_files': total_files,
        'total_size': total_size,
        'largest_file': largest_file,
        'largest_size': largest_size,
        'file_types': dict(file_types)
    }


def generate_report(folder_path, stats):
    """Generate a formatted report."""
    report_lines = [
        "=" * 60,
        "FOLDER SCAN REPORT",
        "=" * 60,
        f"Scanned folder: {folder_path}",
        f"Scan date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "SUMMARY",
        "-" * 40,
        f"Total files: {stats['total_files']}",
        f"Total size: {format_size(stats['total_size'])}",
        "",
    ]

    if stats['largest_file']:
        report_lines.extend([
            "LARGEST FILE",
            "-" * 40,
            f"Path: {stats['largest_file']}",
            f"Size: {format_size(stats['largest_size'])}",
            "",
        ])

    report_lines.extend([
        "FILE TYPES BREAKDOWN",
        "-" * 40,
    ])

    # Sort by count descending
    sorted_types = sorted(stats['file_types'].items(), key=lambda x: x[1], reverse=True)
    for ext, count in sorted_types:
        report_lines.append(f"  {ext}: {count} files")

    report_lines.append("=" * 60)

    return "\n".join(report_lines)


def save_report(report, output_path):
    """Save report to a text file."""
    with open(output_path, 'w') as f:
        f.write(report)
    print(f"\nReport saved to: {output_path}")


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python3 scanner.py <folder_path> [output_file]")
        print("Example: python3 scanner.py /Users/yourname/Documents report.txt")
        sys.exit(1)

    folder_path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "scan_report.txt"

    print(f"Scanning folder: {folder_path}")
    print("Please wait...")

    stats = scan_folder(folder_path)
    report = generate_report(folder_path, stats)

    # Print to console
    print("\n" + report)

    # Save to file
    save_report(report, output_file)


if __name__ == "__main__":
    main()
