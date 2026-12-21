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


## 5. Kernel source deep check — stronger candidate, still unbuilt

Repository: https://github.com/moooonje/matisse10wifikx_kernel
Branch: `primary`
Pinned commit checked: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
Commit message: `T536KXU1AQF1`
Commit date: 2022-04-26
GitHub reports the commit signature as verified.

Direct source checks:
- Kernel Makefile reports Linux `3.18.14`.
- A device defconfig exists at `arch/arm64/configs/matisse10wifi_00_defconfig`.
- Device-tree sources exist for `exynos7870-matisse10wifi_kor_open_00.dts` and shared `exynos7870-matisse10wifi_common.dtsi`.
- The board DTS explicitly identifies a Samsung MATISSE10 Wi-Fi Korea open board based on Exynos7870.
- The defconfig enables Exynos7870, display, camera, Mali, USB, Bluetooth, Wi-Fi and ext4-related kernel options.
- The Makefile contains a developer-specific absolute cross-compiler path. A build environment must override/configure this; it is not a ready-to-use build command.

Assessment: this is the strongest exact-device kernel candidate found so far. It is a 2022 Samsung kernel source snapshot, not proof of Android 7.1.2 compatibility. The tree still needs a reproducible build test, correct compiler selection, exact device DTS/revision matching, and comparison with the target tablet's installed stock firmware.

### Architecture clarification

The stock dump README reports 32-bit Android userspace ABIs (`armeabi-v7a,armeabi`). That fact alone does NOT prove the kernel is 32-bit: an ARM64 kernel can run a 32-bit userspace. The candidate kernel defconfig is ARM64. The final ROM architecture must be established by checking the actual stock boot image, kernel image, vendor libraries, and framework compatibility; do not infer it from the ABI list alone.

### Device tree caution

The device DTS includes a Korea open revision-00 board identity and a common device-tree include. Before selecting it, compare the tablet's hardware revision and stock DTB/DTBO (if present). Do not assume every SM-T536 revision uses this exact DTS.


## 6. Community ROM availability cross-check — 2026-12-21

Reference thread: https://4pda.to/forum/index.php?showtopic=597536&st=4260

- The thread's Android 7.1.2 section lists LineageOS 14.1 builds specifically for SM-T530 and SM-T531, not SM-T536.
- A January 2026 discussion explicitly asks about custom ROM support for a Korean SM-T536; the thread moderator response says there are no unofficial firmware builds for that model and warns that the global Snapdragon-model ROMs are hardware-incompatible with the Korean Exynos model.
- Therefore, the existence of Android 7.1.2 files for the broader Galaxy Tab 4 family is not evidence of SM-T536 support.
- Decision unchanged: no T530/T531/T535 image may be treated as an SM-T536 candidate.

This cross-check reinforces the need for a device-specific port. It does not prove that porting is impossible; it means no verified prebuilt T536 ROM was found.
