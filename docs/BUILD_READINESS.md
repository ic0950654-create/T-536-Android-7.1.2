# Build readiness tracker

Last updated: 2026-12-21

## Current state
- Documentation: prepared.
- Kernel candidate: located, source-reviewed at a basic level; not built.
- Device tree: non-buildable templates only.
- Vendor blobs: none collected or approved.
- Boot image parameters: unknown.
- Partition map: unknown.
- Stock restore package: not verified in this repository.
- ROM ZIP / boot image: not built.

## Build gates
| Gate | Required evidence | Status |
| --- | --- | --- |
| Exact identity | SM-T536 and matisse10wifikx confirmed on device | Pending |
| Stock baseline | Exact firmware build and fingerprint | Pending |
| Architecture | Stock ABI properties and vendor ELF classes | Pending |
| Boot format | Header, page size, offsets, DTB arrangement | Pending |
| Partitions | Exact names, sizes, filesystem types | Pending |
| Kernel | Source/config/toolchain match and successful host build | Pending |
| Device tree | Complete Android 7.1.2 product and board config | Pending |
| Vendor | Compatible HALs/blobs with provenance and license | Pending |
| Recovery | Verified stock restore path | Pending |
| ROM | Reproducible host build and artifact validation | Blocked |

## Release rule
Do not publish or install a flashable artifact until every required gate is passed. Never treat a successful compile as proof that the tablet will boot or that its hardware will work.

## Community availability cross-check
- [x] Checked current Galaxy Tab 4 community firmware index: Android 7.1.2 packages are listed for SM-T530/SM-T531, not SM-T536.
- [x] Checked a January 2026 SM-T536 discussion: community moderator reports no unofficial ROM for the Korean Exynos SM-T536 and warns against using global Snapdragon-model builds.
- Result: confirms there is no verified prebuilt SM-T536 Android 7.1.2 package in the reviewed sources. A device-specific port remains research/build work, not an install-ready download.


## PIT / partition-map research — 2026-12-21

- Samsung's official update page confirms the baseline firmware record: SM-T536, build T536KXU1AVG5, Android 6.0.1, release date 2022-07-18.
- Public PIT indexes list a Korean SM-T536-specific PIT filename: `MATISSE10WIFI_KOR_OPEN.pit`.
- This is a filename/index-level lead only. The actual PIT binary has not been obtained from a trusted source or parsed; no partition offsets, block counts, or BOOT/RECOVERY sizes are asserted.
- A third-party firmware listing identifies the full KOO firmware package and AP/BL/CSC components, but it is not a substitute for validating the exact package checksum and extracting its PIT locally.
- Do not download or flash a PIT from an unverified mirror. Do not enable Odin Re-Partition. A wrong PIT can damage the device's partition layout.
- Next evidence gate: obtain the exact official T536KXU1AVG5 package through a trusted Samsung firmware channel, verify its checksum, inspect the CSC archive for the embedded PIT, parse it read-only, then compare BOOT and RECOVERY partition capacities with the stock images. No flashing is part of this research step.


## Stock firmware package identification — 2026-12-21

Reference baseline:
- Model: `SM-T536`
- CSC: `KOO`
- PDA/AP: `T536KXU1AVG5`
- CSC build: `T536KOO1AVG5`
- Android: `6.0.1`
- Package listing size: approximately 1.37 GB
- Third-party index reports MD5: `002ed3d2cb766483ba0105ae48ab2717`
- Official Samsung update history: https://doc.samsungmobile.com/SM-T536/000191170327/kor.html
- Package metadata listing: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5

Important limitation:
- The firmware archive has not been downloaded or inspected in this environment. The listed MD5 is a third-party index value, not independently verified here.
- Do not treat the package listing as proof that a PIT is embedded in a particular archive or that boot/recovery partition sizes are known.
- No download, extraction, PIT parsing, or flashing was performed as part of this research.
- Next offline analysis (with adult supervision): obtain the exact KOO package from a trusted Samsung firmware source, verify the full archive hash against an independently trusted value, list archive members, identify the AP/BL/CSC contents, and inspect any PIT read-only. Keep Odin Re-Partition disabled; do not flash a PIT.


## Firmware archive member inventory (listing metadata only) — 2026-12-21

The SamFw package listing exposes these child archive names and approximate sizes:
- AP: `AP_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 1.31 GB.
- BL: `BL_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 1.13 MB.
- CSC: `CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 29.36 MB.
- The listing does not show a separate CP child archive for this Wi-Fi tablet package.

This is web listing metadata only. The archives have not been downloaded, their contents have not been listed locally, and no boot/recovery image or PIT has been extracted. Do not infer exact image names, sizes, or partition capacities from these archive sizes. Next inspection requires the actual verified archive files and read-only extraction.


## Archive-content access check — 2026-12-21

- Rechecked the SamFw listing. It confirms the AP, BL, and CSC child archive names and listed sizes, but the page's download controls require an interactive download/login flow.
- The web research environment could not retrieve the archive bytes; therefore no claim is made about the actual contents of AP/BL/CSC.
- Samsung's public update-history page confirms only the software release metadata; it does not expose the firmware archive for direct inspection.
- Result: boot.img, recovery.img, DTB, PIT, and partition capacities remain unverified. Do not create device configuration values from archive filenames or package sizes.
- To continue binary inspection, the actual package must be downloaded locally from a trusted source and supplied as an uploaded file. Until then, work is limited to source/document research; no tablet-side action or flashing is needed.


## Existing public stock-dump asset discovery — 2026-12-21

A previously recorded public exact-model stock dump repository was re-opened and its root contents inspected:
- Repository: https://github.com/Exynos7870-labs/samsung_matisse10wifikx_dump
- Branch: `matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`
- README identifies Samsung, codename `matisse10wifikx`, Android 6.0.1, build `T536KXU1APF4`, fingerprint `samsung/matisse10wifikx/matisse10wifikx:6.0.1/MMB29K/T536KXU1APF4:user/release-keys`, and userspace ABI `armeabi-v7a,armeabi`.
- Root listing contains `boot.img` (17,279,264 bytes), `recovery.img` (17,938,720 bytes), plus extracted `boot/`, `recovery/`, `bootimg/`, `bootdts/`, and `system/` directories and `all_files.txt`.
- The inventory lists `boot/kernel` and `recovery/kernel` at 14,169,904 bytes, and `bootimg/00_kernel` at 16,820,224 bytes.

This is valuable existing reference material and means the user does NOT need to upload the large SamFW archive just to begin preliminary boot/recovery research. However, this dump is APF4, not AVG5. Its boot/recovery images and proprietary files are reference-only until their build compatibility with AVG5 is checked. The dump is not the original SamFW firmware package, does not establish the AVG5 PIT/partition map, and must not be flashed. Binary image header/DTB inspection and partition geometry remain pending; repository file listing alone is not a binary validation.
