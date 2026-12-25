#!/usr/bin/env python3
"""Extract one specifically named Samsung PIT from a ZIP archive, without flashing.

The archive is opened read-only. Only the selected PIT member is streamed to
the requested output path; firmware payloads are never extracted.
"""
import argparse
import shutil
import sys
import zipfile
from pathlib import Path, PurePosixPath

DEFAULT_PIT_NAME = "MATISSE10WIFI_KOR_OPEN.pit"
MAX_PIT_BYTES = 1024 * 1024

def find_pit_member(archive, expected_name=DEFAULT_PIT_NAME):
    matches = []
    for info in archive.infolist():
        # ZIP member names use forward slashes by specification.
        if PurePosixPath(info.filename).name.casefold() == expected_name.casefold():
            matches.append(info)
    if not matches:
        raise ValueError(f"Archive does not contain {expected_name}")
    if len(matches) != 1:
        raise ValueError(f"Archive contains {len(matches)} members named {expected_name}; refusing ambiguity")
    member = matches[0]
    if member.is_dir():
        raise ValueError("Matching PIT member is a directory")
    if member.file_size <= 0 or member.file_size > MAX_PIT_BYTES:
        raise ValueError(f"Unexpected PIT member size: {member.file_size} bytes")
    return member

def extract_pit(archive_path, output_path, expected_name=DEFAULT_PIT_NAME):
    archive_path = Path(archive_path)
    output_path = Path(output_path)
    if archive_path.resolve() == output_path.resolve():
        raise ValueError("Output path must not overwrite the input archive")
    with zipfile.ZipFile(archive_path, "r") as archive:
        member = find_pit_member(archive, expected_name)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with archive.open(member, "r") as src, output_path.open("wb") as dst:
            shutil.copyfileobj(src, dst, length=64 * 1024)
    return {"member": member.filename, "size_bytes": member.file_size, "output": str(output_path)}

def main():
    parser = argparse.ArgumentParser(description="Safely extract only the SM-T536 PIT from a ZIP archive")
    parser.add_argument("archive", help="Downloaded ZIP archive containing the PIT")
    parser.add_argument("output", help="Destination PIT file path")
    parser.add_argument("--name", default=DEFAULT_PIT_NAME, help="Exact PIT basename to select")
    args = parser.parse_args()
    try:
        result = extract_pit(args.archive, args.output, args.name)
    except (OSError, zipfile.BadZipFile, ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Extracted member: {result['member']}")
    print(f"Size: {result['size_bytes']} bytes")
    print(f"Output: {result['output']}")
    print("Archive opened read-only; no firmware payloads or device partitions were changed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
