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
