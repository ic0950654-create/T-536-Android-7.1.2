# SM-T536 Android 7.1.2 asset collection

Last updated: 2026-12-21

This tracker separates collected files from links, metadata, and files that still need verification. Nothing in this collection is approved for flashing.

## 1. AVG5 exact-device stock firmware

| Asset | State | Evidence / next action |
|---|---|---|
| KOO firmware identity `T536KXU1AVG5` | Identified | Exact model/CSC/version recorded in BUILD_READINESS.md |
| AP archive | Downloaded in an earlier GitHub Actions run | Prior run 50642744588 in LCH-OS; full archive was in a temporary artifact, not permanently saved here |
| `boot.img` | Extracted in earlier Actions run; binary not yet preserved in this repo | 17,348,896 bytes; SHA-256 `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762` |
| Boot header / kernel / ramdisk | New workflow is attempting fresh extraction and parsing | See `.github/workflows/avg5-preserve.yml`; do not assume its run has succeeded until artifact and logs are checked |
| `recovery.img`, `system.img` | Listed as AP archive members in prior successful run | Actual bytes not yet preserved in this repository |
| PIT / partition map | Not collected | Need trusted exact KOO PIT and read-only parsing; never use Re-Partition |

## 2. Device-specific kernel source

- Upstream: https://github.com/moooonje/matisse10wifikx_kernel
- Pinned commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Branch at audit time: `primary`
- Relevant files:
  - `arch/arm64/configs/matisse10wifi_00_defconfig`
  - `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`
  - `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi`
  - all transitively included Korean board GPIO and battery DTSI files
  - top-level `Makefile`, `COPYING`, and kernel headers/source
- Status: candidate source only. Not built or boot-tested.
- Collection: workflow `.github/workflows/collect-reference-sources.yml` downloads the pinned public source archive and uploads a research artifact. The archive is source material, not a ready kernel image.

## 3. Existing APF4 stock reference dump

- Upstream: https://github.com/Exynos7870-labs/samsung_matisse10wifikx_dump
- Branch: `matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`
- Exact model/codename family: SM-T536 / `matisse10wifikx`
- Listed assets include `boot.img`, `recovery.img`, extracted boot/recovery directories, `bootdts/`, `system/`, and `all_files.txt`.
- Status: useful reference only; APF4 is not AVG5. Do not assume binary compatibility or copy proprietary blobs into this repository without checking redistribution rights.

## 4. Android 7.1.2 device-tree and vendor files

Required source/config files to assemble after the stock evidence is checked:
- active `BoardConfig.mk`, product makefiles, `device.mk`, `AndroidProducts.mk`
- exact-device init scripts, fstab, ueventd rules, sepolicy
- kernel config and matching DTB/DTS sources
- proprietary-file inventory and extraction scripts
- compatible graphics, audio, camera, Wi-Fi/Bluetooth, sensors, GPS and power HAL/vendor components

Current state: only `.template` placeholders exist in this repository. No proprietary blobs have been collected or approved. Do not promote templates to active build files yet.

## 5. Collection rules

1. Keep SM-T536-only material separate from T530/T531/T535 files.
2. Pin source repositories to exact commit IDs and record SHA-256 for downloaded archives.
3. Record whether each item is an actual file, a temporary Actions artifact, or only a web listing/link.
4. Do not commit proprietary firmware binaries or vendor blobs to a public repository unless redistribution permission is clear.
5. Never treat source archives, stock reference images, or extracted components as flashable outputs.
6. No tablet flashing, unlocking, repartitioning, FRP bypass, or security weakening is part of this collection task.
