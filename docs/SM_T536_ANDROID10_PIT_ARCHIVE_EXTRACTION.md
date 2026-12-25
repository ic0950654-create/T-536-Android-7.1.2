# SM-T536 PIT archive extraction helper

Date: 2026-12-25  
Target PIT basename: `MATISSE10WIFI_KOR_OPEN.pit`

## Purpose

A small Python-standard-library utility was added for a low-resource Windows host. It opens a downloaded ZIP archive read-only and extracts only the specifically named PIT member. It does not extract the multi-gigabyte AP/BL/CSC payloads.

## Use

Windows with Python 3:

```bat
py -3 tools\extract_samsung_pit_from_archive.py firmware.zip MATISSE10WIFI_KOR_OPEN.pit
py -3 tools\inspect_samsung_pit.py MATISSE10WIFI_KOR_OPEN.pit --output pit-report.json
```

The first command accepts one unambiguous member with the expected basename, rejects missing/duplicate/oversized members, and streams only that member to disk. The second command parses the resulting local PIT file. Keep the original firmware archive unchanged and record its source, size and SHA-256 separately.

## Evidence limits

Public archive listings identify the filename inside the Korean KOO APD1 archive, but that is not proof of the actual PIT bytes or equivalence to AVG5. An APD1 PIT report must remain an APD1 candidate until compared with matching AVG5 evidence. Do not set BoardConfig partition sizes from filename evidence or an unverified geometry interpretation.

## Safety

This helper does not invoke Odin/Heimdall, contact a tablet, repartition, flash, or modify the input archive. It extracts only a local file. Do not enable Odin Re-Partition or flash any PIT based on this helper's output.
