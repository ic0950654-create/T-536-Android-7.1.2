# SM-T536 Android 10 partition-layout readiness checklist

Date: 2026-12-21
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Status: evidence checklist only — no partition geometry has been inferred.

## Known from preserved AVG5 boot and ramdisk

- Stock block-device namespace:
  `/dev/block/platform/13540000.dwmmc0/by-name/`
- Stock named entries observed in the stock fstab:
  `SYSTEM`, `CACHE`, `USERDATA`, `EFS`, `HIDDEN`.
- Stock system, cache, userdata and EFS filesystems were ext4 in the
  Android 6.0.1 ramdisk fstab.
- Stock ramdisk used a legacy boot image layout; preserved boot image
  analysis records page size 2048 and legacy header-style layout.
- Stock boot image contains a DTBH with four Exynos7870 DTB entries.
- The stock ramdisk fstab is not an Android 10 first-stage fstab.

## Critical unknowns — do not guess

| Item | Current state | Evidence required before setting build variables |
|---|---|---|
| PIT partition names / order | Not available in retained artifact inventory | Exact SM-T536 PIT or trustworthy partition map |
| BOOT partition size | Unknown | Exact PIT / partition table |
| RECOVERY partition size | Unknown | Exact PIT / partition table |
| SYSTEM partition size | Unknown | Exact PIT / partition table |
| CACHE partition size | Unknown | Exact PIT / partition table |
| USERDATA partition size | Unknown | Exact PIT / partition table |
| EFS / HIDDEN sizes | Unknown | Exact PIT / partition table |
| VENDOR partition | Not established | Exact partition map; do not assume a vendor partition exists |
| PRODUCT / ODM / SUPER | Not established | Exact partition map; do not assume dynamic partitions |
| Boot image base / offsets / cmdline | Incomplete | Exact stock boot header and bootloader expectations |
| Recovery boot strategy | Unknown | Exact partition map and bootloader/recovery behavior |
| System-as-root | Unknown | Android 10 target design and bootloader/ramdisk compatibility |
| AVB / vbmeta behavior | Unknown | Exact boot chain and device-specific verification behavior |
| Encryption footer / metadata | Stock fstab says encryptable=footer; Android 10 design unresolved | Exact userdata layout and Android 10 fs_mgr/encryption design |

## Android 10 build-system implications

LineageOS 17.1 `core/board_config.mk` explicitly tracks image-size and
filesystem variables including:
- `BOARD_BOOTIMAGE_PARTITION_SIZE`
- `BOARD_RECOVERYIMAGE_PARTITION_SIZE`
- `BOARD_SYSTEMIMAGE_PARTITION_SIZE`
- `BOARD_CACHEIMAGE_PARTITION_SIZE`
- `BOARD_USERDATAIMAGE_PARTITION_SIZE`
- `BOARD_VENDORIMAGE_PARTITION_SIZE` and vendor filesystem type
- product/ODM image size and filesystem variables
- dynamic partition / super variables

These variables must only be populated from exact device evidence. Do not
copy sizes or dynamic-partition settings from another Samsung tablet.

## Safe next evidence collection

1. Obtain an exact, legally sourced SM-T536 stock firmware package and/or PIT.
2. Verify model and region/build match (SM-T536, T536KXU1AVG5/KOO where possible).
3. Extract PIT metadata offline and cross-check partition names, sizes and
   block geometry against the stock firmware package.
4. Reconcile boot image header, DTB placement and bootloader expectations.
5. Design Android 10 fstab only after first-stage mount, AVB, encryption and
   recovery choices are evidence-based.
6. Record image-size margins before any actual build.

## Safety status

- No partition size, offset or boot parameter has been invented.
- No active BoardConfig or Android 10 fstab has been created.
- No partition has been written, resized, formatted or flashed.
- No flashable ROM, boot image or recovery image exists yet.


## PIT provenance investigation update — 2026-12-21

A model-specific PIT filename is now corroborated by multiple public listings:

1. A Korean SM-T536 firmware package listing identifies
   `T536KXU1APD1_KOO1APD1` and explicitly lists
   `MATISSE10WIFI_KOR_OPEN.pit` as an archive member, together with AP,
   BL and CSC tar.md5 files. The package is identified as SM-T536, KOO,
   Android 6.0.1. Source:
   https://www.service-gsm.net/Samsung/T536/T536KXU1APD1_KOO1APD1.zip/
2. A separate firmware-support forum post gives the same PIT filename
   inside a Korea KOO SM-T536 APD1 repair package. Source:
   https://www.gem-flash.com/vb/threads/527273
3. A separate PIT index maps SM-T536 specifically to
   `MATISSE10WIFI_KOR_OPEN.pit`, while listing different PIT filenames
   for SM-T530/T535 and other regional variants. Source:
   https://www.mymobitips.com/2022/04/samsung-pit-files-download.html
4. Samsung's official update history identifies APD1 as an SM-T536
   Android 6.0.1 update dated 2016-04-15. Source:
   https://doc.samsungmobile.com/SM-T536/000191170327/kor.html

### Evidence classification

- PIT filename ↔ SM-T536/KOO/APD1 archive membership: corroborated by
  public archive inventories.
- PIT binary integrity, exact bytes, partition entries, capacities,
  block sizes and offsets: **not verified**. No PIT binary was downloaded
  or parsed in this investigation.
- APD1 PIT ↔ later AVG5 partition-layout equivalence: **not verified**.
  APD1 is an older firmware build; its PIT must not be assumed identical
  to the partition map on the AVG5 target without comparison.
- Therefore all partition-size and offset fields in BoardConfig remain
  unresolved. No PIT should be supplied to repartitioning tools and no
  image-size variables should be populated from these filename listings.

### Safe acceptance procedure once a binary is obtained

1. Preserve the original archive and record its source URL, file size and
   SHA-256 before extraction.
2. Extract only the PIT as a file; do not load it into Odin or use any
   repartition option.
3. Parse it offline with a read-only PIT parser and record the PIT header,
   entry count, partition names, identifiers, binary type, device type,
   block size, block count and byte capacity.
4. Cross-check the resulting table against exact SM-T536 stock AP/BL/CSC
   image contents and the preserved AVG5 by-name inventory.
5. Treat any discrepancy between APD1 and AVG5 as unresolved until a
   matching AVG5 PIT or stronger device evidence is found.

No device-side operation was performed. The project remains non-flashable.


## Latest public firmware-index cross-check — AVG5 versus APD1

Checked public package listings for the exact Korean SM-T536 target:

- APD1 KOO archive listing explicitly enumerates four members, including
  `MATISSE10WIFI_KOR_OPEN.pit`:
  https://www.service-gsm.net/Samsung/T536/T536KXU1APD1_KOO1APD1.zip/
- A second archive listing independently describes the APD1 KOO repair
  package as containing the firmware tar and the same PIT:
  https://www.gem-flash.com/vb/threads/527273
- The AVG5 KOO full-firmware listing identifies AP, CSC, Android 6.0.1,
  build/changelist and firmware MD5. Its visible child-file inventory lists
  AP, BL and CSC downloads, but does not list a PIT as a child file:
  https://samfw.com/firmware/sm-t536/KOO/T536KXU1AVG5
- Another AVG5 package listing identifies the package filename,
  size and date:
  https://samfrew.com/download/Galaxy__Tab__4__Advanced__/42qs/KOO/T536KXU1AVG5/T536KOO1AVG5
- A model-index page independently maps SM-T536 to
  `MATISSE10WIFI_KOR_OPEN.pit`, while listing distinct PIT names for
  T530/T535/T537 variants:
  https://www.full-repair-firmware.com/p/pit-files.html

Interpretation:
- APD1 PIT archive membership is explicitly documented.
- The visible AVG5 package inventory does not advertise a PIT download.
  This is not proof that no PIT exists elsewhere or that the archive
  contents are complete.
- No PIT binary was downloaded or parsed. The APD1 PIT is still only a
  candidate for read-only comparison, not an accepted AVG5 partition map.
- Do not set any partition-size variables or flash/repartition based on
  these package listings.

This update changes documentation only; no firmware download, tablet
connection, or device-side operation was performed.


## Additional PIT-host lead review — 2026-12-22

A public page at AndroidDataHost advertises an archive named `SM-T536_PIT_File.zip`, with a listed size of approximately 1.30 KB. This is only a filename/size claim. The page does not expose a trustworthy cryptographic hash, the PIT's internal header/entries, a verified source firmware build, or evidence that the payload is the same `MATISSE10WIFI_KOR_OPEN.pit` documented in the APD1 KOO archive.

Decision: do not treat this host listing as an accepted PIT source. Do not download or use it for partition decisions unless its archive can be independently authenticated and the extracted PIT can be parsed read-only and cross-checked. A tiny ZIP size alone does not establish integrity or correctness. A GitHub code search for the exact PIT filename returned no indexed repository result in this check; that is not proof the file is unavailable elsewhere.

The strongest public provenance found remains the APD1 KOO archive inventory, which explicitly lists `MATISSE10WIFI_KOR_OPEN.pit`. However, it is an older APD1 package, not AVG5. No PIT bytes have been obtained or parsed, and no partition sizes, offsets or BoardConfig image limits are approved. The AVG5 partition gate remains blocked.

Reference reviewed: https://androiddatahost.com/juefe (listing metadata only; not approved as a source).


## New PIT retrieval route from the AVG5 CSC archive — 2026-12-22

A useful distinction emerged from Samsung firmware archive documentation: Samsung PIT data is commonly packaged inside the CSC `.tar.md5` archive, rather than appearing as a separately advertised child download. A public extraction reference describes extracting the CSC archive as a TAR and inspecting its contents for the PIT; a separate postmarketOS engineering note documents reading partition entries from a PIT with Heimdall's read-only `print-pit --file` mode and calculating eMMC partition capacity from block count and block size.

For this target, the exact AVG5 package index lists `CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` (29.36 MB). This makes the AVG5 CSC archive the best next candidate to inspect for an embedded PIT, even though the SamFW child-file table does not list a separate PIT member. It is only a candidate: no CSC bytes have been downloaded or opened, and the PIT's presence is not confirmed.

### Safe offline inspection sequence (host files only)

1. Obtain the exact SM-T536 KOO AVG5 CSC archive from a reputable source; preserve the original ZIP unchanged.
2. Verify the source-published checksum where available and calculate a local SHA-256. Do not infer authenticity from a filename or `.md5` suffix.
3. Work on a copy. Extract the CSC ZIP, then inspect the `.tar.md5` as an archive without invoking Odin or connecting the tablet.
4. If a `.pit` member exists, copy it to a separate evidence folder and record its byte length and SHA-256.
5. Parse it read-only with a trusted Heimdall build (`heimdall print-pit --file <file>`), preserving the complete output. Do not use `flash`, `download-pit` against a device, repartition, or any write command.
6. Check that the PIT names the expected MATISSE10WIFI KOR layout and record every entry's identifier, block size/offset, block count, and derived capacity according to the PIT version/device type. Cross-check boot/recovery/system/cache/userdata against the preserved AVG5 evidence.
7. Only if a PIT is actually found and provenance is adequate, compare its hash and entries with the older APD1 `MATISSE10WIFI_KOR_OPEN.pit`. Similar names or equal sizes alone do not prove equivalence.

References:
- Exact AVG5 package and CSC child archive metadata: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5
- Samsung CSC/PIT extraction background: https://droidwin.com/extract-pit-file-from-samsung-firmware-unbrick-guide/
- Read-only PIT parsing and eMMC block-capacity example: https://gitlab.com/postmarketOS/pmaports/-/merge_requests/5365
- PIT field layout background: https://samsung-loki.github.io/samsung-docs/docs/PIT/

### Current evidence status

- Exact AVG5 CSC archive identity/size: publicly indexed.
- PIT embedded in AVG5 CSC: plausible and now the preferred inspection target, but **not confirmed**.
- PIT binary hash, partition table and geometry: **not available**.
- APD1 PIT equivalence to AVG5: **not established**.
- No partition-size values may be entered in BoardConfig until the actual AVG5 PIT is parsed and independently cross-checked.

No firmware was downloaded or extracted in this investigation. No device connection, ADB, Odin, flashing, or partition operation was performed.


## CSC archive PIT-content evidence strengthened — 2026-12-22

A second exact AVG5 listing confirms the KOO CSC child archive filename and 29.36 MB listed size:
`CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip`.
The SamFW page exposes AP, BL and CSC child archives but does not expose their individual MD5 values in the retrieved table.

Independent Samsung-firmware extraction references describe the PIT as commonly stored inside the ordinary CSC `.tar.md5` archive and demonstrate extracting the CSC TAR and locating a `.pit` member. A Samsung Members discussion also describes inspecting a copied CSC archive and notes that PIT presence is common but not universal. This supports the method, not the contents of this particular AVG5 archive.

Evidence classification update:
- Exact SM-T536 KOO AVG5 CSC archive name and listed size: corroborated by the exact-model firmware listing.
- General method (inspect ordinary CSC TAR for PIT): supported by multiple independent guides/discussion.
- PIT actually present in this exact AVG5 CSC archive: **still unverified**; no archive bytes have been obtained or inspected.
- PIT binary/hash/partition entries/capacities and APD1 equivalence: **unverified**.

The correct next host-side task is now narrowly defined: obtain the exact CSC archive, preserve/hash it, inspect its TAR contents offline, and parse a discovered PIT read-only. Do not use HOME_CSC as a substitute; the indexed exact package currently exposes the ordinary `CSC_KOO_...` member. No Odin/device/repartition operation is part of this task.

References:
- Exact AVG5 CSC child archive listing: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5
- Samsung CSC PIT extraction method: https://www.droidviews.com/extract-samsung-pit-file-from-firmware/
- Independent CSC/PIT extraction explanation: https://droidwin.com/extract-pit-file-from-samsung-firmware-unbrick-guide/
- Samsung Members discussion of CSC PIT presence and inspection: https://stg-r1.community.samsung.com/t5/%EA%B8%B0%ED%83%80/%EC%98%A4%EB%94%98/m-p/39773973


## Exact AVG5 public child-list recheck — 2026-12-22

The current SamFW exact-model page again lists three child downloads for
T536KXU1AVG5: AP (1.31 GB), BL (1.13 MB), and ordinary KOO CSC (29.36 MB).
No separate PIT child download is shown in that table. This is only the
public child-download inventory; it does not show the internal members of
the CSC TAR and therefore cannot confirm either presence or absence of an
embedded PIT.

The page's download instructions concern flashing and are not part of this
project's workflow. Do not follow them. The only accepted next step remains
offline acquisition and read-only inspection of the exact CSC archive by an
experienced adult, after preserving and verifying the archive. Until then:
no PIT hash, no partition table, no capacities, no APD1/AVG5 equivalence,
and no BoardConfig partition limits are approved.

Reference: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5
(inspected 2026-12-22).

No archive download, extraction, device connection, ADB, Odin or write
operation was performed.
