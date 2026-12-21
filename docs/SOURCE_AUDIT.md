# SM-T536 Android 7.1.2 source audit

Date checked: 2026-12-21

## Target

- Device: Samsung Galaxy Tab 4 Advanced
- Model: SM-T536
- Device codename: `matisse10wifikx`
- Intended target: Android 7.1.2 / LineageOS 14.1
- Current known stock baseline: Android 6.0.1
- This document records source leads only. It does not certify a flashable ROM.

## Findings

### 1. Device-specific kernel source — candidate

Repository: https://github.com/moooonje/matisse10wifikx_kernel

- GitHub repository description identifies it as the kernel source for `matisse10wifikx (SM-T536)`.
- Default branch: `primary`.
- The repository contains Linux kernel build files, a `.config`, and a `COPYING` file.
- It is a useful source lead, but its exact kernel revision, defconfig suitability, toolchain requirements, and Android 7.1.2 compatibility have not yet been validated.
- Do not build or flash a kernel from this repository until those checks are complete.

### 2. Matching stock firmware dump — reference material

Repository: https://github.com/Exynos7870-labs/samsung_matisse10wifikx_dump

- Repository branch identifies the dump as `matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`.
- Its README identifies manufacturer Samsung, codename `matisse10wifikx`, Android 6.0.1, and incremental build `T536KXU1APF4`.
- This is an exact-model stock reference and may help inventory proprietary files and boot image layout.
- It is APF4, not the previously recorded AVG5 firmware. Do not assume the proprietary files are interchangeable until hashes and versions are compared.
- Do not copy proprietary blobs into this public repository unless redistribution rights are confirmed.

### 3. Newer device tree — research reference only, NOT Android 7.1.2-ready

Repository: https://github.com/ancalina/android_device_samsung_matisse10wifikx

Its README labels it a LineageOS 22.1 device tree. It is not an Android 7.1.2 tree.

Audit warnings:
- `extract-files.sh` sets `DEVICE=gtaxlwifi`, which does not match this project target's `matisse10wifikx` vendor path.
- Its BoardConfig is written for a much newer Android build environment and sets 64-bit primary architecture, while the stock dump README reports only `armeabi-v7a,armeabi` CPU ABIs. This discrepancy must be resolved against the actual SM-T536 hardware and boot image before reuse.
- Its paired manifest's `SOURCES.lock` pins a kernel branch named `lineage-19.1-gtaxl`, not a verified Android 7.1.2 kernel baseline.
- The device-tree repository has no GitHub Releases entries at the time of this audit.

Conclusion: do not copy this tree wholesale and do not use its linked ROM download as a trusted installation package. Individual configuration ideas may be inspected later, line by line.

### 4. Android 7.1.2 / LineageOS 14.1

No verified, ready-to-build SM-T536 LineageOS 14.1 source tree or verified Android 7.1.2 ROM artifact has been confirmed in this audit.

## Current decision

Status: RESEARCH ONLY — NO FLASHABLE ROM.

Next engineering tasks, in order:
1. Obtain and verify the exact SM-T536 stock firmware baseline (prefer the device's own installed firmware; compare AVG5 and APF4 before using either).
2. Inventory the stock boot image, partition map, kernel version, device tree, and proprietary libraries.
3. Inspect the candidate kernel's revision, defconfigs, toolchain, and source license.
4. Create a clean Android 7.1.2 device tree for `matisse10wifikx`; do not inherit Android 15 assumptions.
5. Check every proprietary component's version and redistribution license.
6. Build and run static checks on a host computer before any controlled device test.
7. Prepare a verified stock restore path before considering any flash.

## Safety

- Never flash files for SM-T530, SM-T531, SM-T535, or another model onto SM-T536.
- Never bypass FRP, secure download, or other device security protections.
- Never test an unverified image on the tablet.
- Device flashing should only happen with an experienced adult supervising, after a verified backup and restore plan.

Additional kernel check: the kernel repository's top-level `README` is the generic upstream Linux 3.x README, not a device build guide. Therefore it does not independently prove that the current branch builds or boots on SM-T536.
