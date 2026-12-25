# SM-T536 Android 10 — Read-only Samsung PIT parser implementation

Date: 2026-12-25  
Target: Samsung SM-T536 / matisse10wifikx / Exynos 7870  
Tool: `tools/inspect_samsung_pit.py`

## Work completed

A Python-standard-library-only, read-only parser was added for the standard Samsung PIT structure:
- 28-byte header with little-endian magic `0x12349876` and entry count.
- 132-byte partition records.
- Header metadata strings and logical-unit count.
- Raw entry fields: binary/device type, partition ID, attributes, update attributes, block-size field, block-count field, file-offset field, file-size field, partition name, flash filename, and FOTA filename.
- Input SHA-256, duplicate partition-name detection, malformed/truncated file rejection, and JSON output.

The parser preserves raw geometry values. It emits `block_size_raw * block_count_raw` only as a capacity candidate; this is deliberately not accepted as verified SM-T536 partition geometry until checked against the exact PIT and independent stock-image/partition evidence.

## Tests

Four synthetic-fixture unit tests passed:
1. Parse a one-entry synthetic PIT.
2. Reject invalid magic.
3. Reject a truncated entry.
4. Reject an unreasonable entry count.

These tests validate parser behavior only. They do not validate the user's actual `MATISSE10WIFI_KOR_OPEN.pit`.

## Run

```bash
python3 tools/inspect_samsung_pit.py MATISSE10WIFI_KOR_OPEN.pit --output pit-report.json
```

Windows with Python 3:
```bat
py -3 tools\inspect_samsung_pit.py MATISSE10WIFI_KOR_OPEN.pit --output pit-report.json
```

## Evidence and limitations

The standard header/record sizes and field layout were cross-checked against public independent implementations:
- Heimdall-derived PIT structure in Brokkr: https://github.com/Gabriel2392/brokkr-flash/blob/1ef40628dc56847e55473d7b1c3a5a3037b11d01/src/protocol/odin/pit.hpp
- PIT parser with explicit 28-byte header / 132-byte records: https://github.com/MasterTeniment/otg-flasher/blob/f57f17a67d5c3873d4eed54f8726dcb33ccd39c0/src/protocol/pitParser.ts

No actual PIT binary was parsed in this implementation step. The previously documented exact AVG5 PIT input gate remains open. The repository's earlier filename lead `MATISSE10WIFI_KOR_OPEN.pit` is not proof of exact AVG5 provenance.

## Safety

This utility only reads a local file and writes an optional JSON report. It does not communicate with a tablet, invoke Odin/Heimdall, alter partition tables, generate PIT files, or flash anything. Do not enable Odin Re-Partition or flash a PIT based on this report.

**Disposition:** parser implementation and synthetic tests PASS; exact SM-T536 PIT parsing and partition-capacity verification remain BLOCKED — INPUT.
