# AVG5 DTB comparison with exact-device kernel DTS sources

Date: 2026-12-21  
Device family: Samsung SM-T536 / MATISSE10 WIFI KOR / Exynos7870  
Kernel source: `moooonje/matisse10wifikx_kernel`, pinned commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Method and scope

The four FDT blobs were extracted from the Samsung DTBH payload in the exact KOO AVG5 stock boot image. Their FDT headers and token streams were parsed locally with a small read-only parser, and the results were compared with the matching Korean board DTS files plus the common DTSI in the pinned source archive.

This is a structural/property inspection, not a full `dtc` decompile/recompile or kernel build. The parser validated each FDT magic, declared total size, structure/string block bounds, node/property traversal, root model, compatible strings, and selected nodes/properties. A proper `dtc`/libfdt round-trip and source-to-binary exhaustive comparison remain future checks.

## Four FDT identities

| Extracted blob | Root model | Source DTS hardware revision | FDT size | SHA-256 |
|---|---|---:|---:|---|
| `dtb1.dtb` | MATISSE10 WIFI KOR rev00 | 0..0 | 113,508 | `2973671bbfc565e7d4c4713709bb1be1c3a1e6cfcea608431f767f3a0d457fc9` |
| `dtb2.dtb` | MATISSE10 WIFI KOR rev01 | 1..1 | 113,538 | `88e59d73b61c2ea44fda4e33a88a5b0d4c570d2a06a543f9ecc55a449a83b2ba` |
| `dtb3.dtb` | MATISSE10 WIFI KOR rev02 | 2..2 | 113,366 | `3d4661e4497ac7b06b628f22296ddd4961ff0dd0d7e541025dbfbeebc393b32f` |
| `dtb4.dtb` | MATISSE10 WIFI KOR rev03 | 3..255 | 113,418 | `ef9002289f84f88653be7ba25ecf2828013d97b9ceec18347bdf38832e836c50` |

All four root compatible lists include the board-specific MATISSE10 WIFI KOR OPEN revision string and `samsung,exynos7870`. Their models and revision ranges match the source DTS files `exynos7870-matisse10wifi_kor_open_00.dts` through `_03.dts`.

The FDT parser observed approximately 588–590 nodes and 4,038–4,048 properties per blob. Revisions differ in hundreds of property values, especially pinctrl/GPIO references and some peripheral configuration; they are not interchangeable copies.

## Important revision-specific difference: touchscreen

This is the clearest functional difference found:

- **rev00** adds an Atmel maXTouch node at I²C address `0x4a` (`atmel,mxt_t`) with firmware `tsp_atmel/mxt1664t_matisse.fw`. The common-DTSI STM FTS node at address `0x49` is explicitly disabled in the rev00 board DTS.
- **rev01, rev02 and rev03** inherit the common-DTSI STM FTS touchscreen node at I²C address `0x49` (`stm,fts_touch`). The Atmel node is absent.
- The common node identifies a 1280×800 coordinate range and project strings `matisse` / `T536`.

Therefore, choosing the wrong revision DTB may select the wrong touchscreen controller and GPIO/pinctrl configuration. Do not select a DTB based only on the model name or appearance.

## Other observed shared configuration

All four blobs identify Exynos7870 and contain board-specific device configuration for:
- Exynos pin controllers, I²C/SPI, eMMC/SD, display and MIPI DSI.
- Battery and SM5703 charger-related configuration.
- Camera sensor nodes including SR544 and SR259.
- QCA CNSS SDIO WLAN and QCA6174 Bluetooth strings.
- GPIO keys and board-specific power/display control pins.

Some properties, especially GPIO/phandle values, vary between revisions. Even where peripheral names match, the electrical pin mapping must not be copied from a different revision.

## Security issue retained by stock DTBs

All four stock `/chosen/bootargs` strings contain `androidboot.selinux=disabled`. This is a stock firmware property, not a recommendation. An Android 7.1.2 port must establish a device-specific SELinux policy and enforcing boot configuration; do not blindly carry forward the disabled setting.

## Revision selection remains unresolved

The source DTS declares the revision ranges above, but the tablet's actual hardware revision has not been read from the device. The bootloader may select a DTB based on board revision data, but its exact DTBH table semantics and selection algorithm have not yet been independently verified.

Before choosing a DTB for any test:
1. Read the physical unit's board/hardware revision using a trusted, read-only method.
2. Correlate it with the Samsung bootloader's selection behavior and the stock boot log/property data, if available.
3. Confirm the touchscreen controller and GPIO/pinctrl hardware match that revision.
4. Keep a verified stock restore path; no experimental DTB should be flashed as a guess.

## Current conclusion

The four AVG5 DTBs strongly correspond to the four exact-device Korean board DTS variants in the collected kernel source. The most important confirmed difference is the touchscreen-controller change between rev00 (Atmel) and rev01–03 (STM FTS), alongside many pinctrl/GPIO changes.

This substantially improves the board-revision understanding, but it does **not** identify which revision the user's physical tablet uses, validate the complete DTBH selection logic, or prove Android 7.1.2 compatibility. No kernel was built and no tablet was flashed.


## Correction: exact DTBH record table decoded from AVG5

A byte-level re-check of the original AVG5 `boot.img` at the DTB payload start corrected an earlier offset interpretation. The DTBH container begins at image offset `16,887,808`; the DTB area size recorded in the Android boot header is `460,800` bytes. The DTBH table itself occupies the first 2,048 bytes of that area (the earlier note describing a 288-byte DTBH header was incorrect).

Decoded little-endian DTBH fields:

- Magic: `DTBH`
- Version: `2`
- Record count: `4`
- Each record: 8 × 32-bit words
- Platform code: `0x50a6`
- Subtype code: `0x217584da`
- Chip code: `7870` (Exynos7870)
- Record delimiter/space field: `0x20`
- Table is padded to 2,048 bytes; DTB records are each allocated 114,688 bytes (56 × 2,048).

| Record | Chip | Platform | Subtype | HW rev start | HW rev end | DTB offset in DTBH area | Allocated size |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 7870 | 0x50a6 | 0x217584da | 0 | 0 | 2,048 | 114,688 |
| 1 | 7870 | 0x50a6 | 0x217584da | 1 | 1 | 116,736 | 114,688 |
| 2 | 7870 | 0x50a6 | 0x217584da | 2 | 2 | 231,424 | 114,688 |
| 3 | 7870 | 0x50a6 | 0x217584da | 3 | 255 | 346,112 | 114,688 |

Each record's FDT begins exactly at its declared offset. Its FDT `totalsize` is smaller than the allocated record area; the remainder is page padding. The 288 bytes after the boot-header-declared 460,800-byte DTBH area begin with `SEANDROIDENFORCE`; they are outside the DTBH table and are not part of its header.

This directly verifies that the stock image packages the four revision ranges in DTBH metadata. It does **not** independently prove the precise S-BOOT matching algorithm or reveal the physical unit's revision. The record ranges are strong evidence of intended matching, not a reason to flash a guessed DTB.

## Corrected DTB offsets

The FDT offsets within the DTBH area are `2,048`, `116,736`, `231,424`, and `346,112`. Earlier provisional offsets in this document (1,760 / 116,448 / 231,136 / 345,824) were incorrect and are superseded by the table above.


## User-device selected-DTB property result — 2026-12-21

The running SM-T536 was queried through its already-authorized ADB shell:

- `/proc/device-tree/model_info-hw_rev` exists.
- `wc -c` reports 4 bytes.
- `toybox od -An -t u4` reports decimal `50331648`.
- On the device's little-endian ARM64 CPU, this corresponds to the raw big-endian device-tree cell `00 00 00 03`.

Therefore, the **currently selected DTB reports `model_info-hw_rev = 3` (rev03)**. This supersedes the earlier statement in this document that the user's tablet revision had not been read.

Qualification: this is the revision encoded in the selected running DTB, not an independent physical PCB measurement. It is strong evidence for using the AVG5 rev03 FDT as the working candidate, but physical board revision should still be cross-checked if independent service/PCB evidence becomes available.

The pinned rev03 source DTS directly includes `exynos7870-matisse10wifi_kor_open_gpio_02.dtsi` and `exynos7870-matisse10wifi_kor_open_battery_00.dtsi`. This is intentional source evidence; do not assume rev03 must include files ending in `_03`. See [REV03_KERNEL_DTS_AUDIT.md](REV03_KERNEL_DTS_AUDIT.md) for the source-level audit and unresolved checks.

Updated conclusion:
- Running selected-DTB property: rev03.
- Working DTB candidate: AVG5 rev03.
- Physical PCB revision independent confirmation: pending.
- S-BOOT matching algorithm: not independently verified.
- Full source-to-binary comparison and DTB build validation: pending.
- No kernel build or flashing has been performed.
