# SM-T536 Android 10 — Combined stages 1–3 audit

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx / Exynos 7870  
Target OS: Android 10 / LineageOS 17.1-compatible port  
Scope: combined host-side review of hardware/stock research, Android 10 device configuration, and kernel/boot/hardware integration.

## Executive result

Stages 1, 2 and 3 were reviewed together using the preserved T536 AVG5 stock evidence, the pinned T536 kernel source, the existing project audits, and a related SM-T580 Android 10 reference.

**This is a consolidated research milestone, not completion of all three engineering stages.** The evidence is sufficient to define several device-specific candidates and to preserve a known-good kernel-only compile baseline. It is not sufficient to create a safe active Android 10 product configuration or an Android 10 boot image.

No tablet-side command was run. No bootloader, partition, recovery, firmware or user data was changed. Nothing was flashed.

## Stage 1 — Hardware and stock-firmware research

### Confirmed

- Exact target: SM-T536 / matisse10wifikx / Exynos 7870.
- Reference stock firmware: T536KXU1AVG5, KOO, Android 6.0.1.
- Stock userspace evidence: 32-bit ARM (armeabi-v7a / armeabi); zygote32.
- Stock kernel baseline: Linux 3.18.14; source pin `moooonje/matisse10wifikx_kernel` commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Preserved stock boot image: legacy v0-style header, 2048-byte page, gzip ramdisk and Samsung DTBH v2 with four candidate DTBs.
- Stock by-name namespace: `/dev/block/platform/13540000.dwmmc0/by-name/`.
- Stock fstab evidence: SYSTEM, CACHE, USERDATA, EFS and HIDDEN; ext4 definitions recorded in the AVG5 ramdisk audit.
- Source-level driver candidates:
  - STM FTS7 touchscreen driver; rev03 DTS I2C address 0x49.
  - K2HH accelerometer; I2C address 0x1D; driver input name `accelerometer_sensor`.
  - Universal7870 RT5659 sound-card path; RT5659 machine driver enabled in target defconfig.
  - Qualcomm CNSS SDIO WLAN path is present in stock init and kernel config, but conflicts with an earlier `ar6k_wlan` / `0271:0701` observation.
  - Bluetooth DTS uses `qca,qca6174`; RFKILL power-control match is understood, but HCI transport and firmware pairing are not.
- Related SM-T580 / gtaxlwifi Android 10 and LineageOS 17.1 sources provide comparison material for common Exynos 7870 platform components only.

### Still missing

- Exact SM-T536 PIT and partition geometry (names, order, block counts, sizes and offsets).
- A complete, verified AVG5 stock firmware/system extraction and approved proprietary binary set.
- Physical PCB revision and proof of the bootloader-selected DTB.
- Complete exact-device WLAN and Bluetooth controller/module/firmware mapping.
- Full stock audio mixer/policy contents and runtime route confirmation.
- Complete panel/touch firmware and userspace dependency closure.

## Stage 2 — Android 10 device configuration

### Prepared

- Research-only templates exist under `device/samsung/matisse10wifikx/` for device init, fstab, SELinux and overlays.
- Android 10 / LineageOS 17.1 init source flow has been reviewed.
- The stock Android 6 init import chain and major actions have been audited. Main device init, USB, baseband and Wi-Fi fragments require selective redesign; they must not be copied wholesale.
- Candidate initial userspace architecture is 32-bit ARM, based on stock ELF32 HALs and zygote32. This remains a candidate pending full vendor ABI closure.
- A related T580 Android 10 tree was inspected as a common-platform reference. Its device-specific board files, partition sizes, DTB, vendor blobs and peripherals are explicitly not reusable without T536 proof.

### Not safe to finalize

- No active `BoardConfig.mk`, `device.mk`, `AndroidProducts.mk` or product makefile is approved.
- Partition-size variables cannot be populated without the exact PIT.
- First-stage mount, system-as-root, vendor split, AVB and userdata encryption strategy remain unresolved.
- No final Android 10 fstab, VINTF manifest, SELinux policy or service ownership map is validated.
- No proprietary-file extraction manifest is approved; inventory metadata is not the binary files.

**Decision:** keep templates as templates. Do not fill unknown values from the T580 or newer T536 LineageOS 22.1 tree.

## Stage 3 — Kernel, boot and hardware integration

### Confirmed

- The pinned T536 kernel source and `matisse10wifi_00_defconfig` successfully compiled to ARM64 `Image.gz` in a kernel-only CI probe.
- Recorded output SHA-256: `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.
- The preserved artifact contains the build log and summary, not the Image.gz binary itself.
- Driver source/Kconfig linkage was confirmed for FTS7, K2HH, Exynos DECON/FIMC-IS2 and RT5659.
- Stock boot header/DTBH and Android 10 init flow have been analyzed at source level.

### Still missing

- Android 10 kernel feature/config compatibility review (Binder, ashmem, namespaces, seccomp, cgroups and related requirements).
- Correct board-revision DTB selection and Android 10 DTB packaging.
- CNSS/CLD module build, ABI/vermagic, firmware and WLAN HAL pairing.
- Bluetooth HCI transport and firmware request mapping.
- Audio mixer route selection and HAL compatibility.
- Display/gralloc/HWC/Mali/ION runtime compatibility.
- Android 10 ramdisk, first-stage fstab, init services and enforcing SELinux integration.
- Exact boot-image repacking recipe and partition-fit checks against PIT capacities.
- Retained reproducible kernel binary artifact and full integration build.

**Decision:** the kernel-only compile is a successful source-build checkpoint, not a bootable Android 10 kernel package. Do not flash it.

## Required evidence to close stages 1–3

1. Obtain the exact SM-T536 KOO AVG5 AP/CSC/PIT from a trusted source; verify hashes and parse PIT read-only.
2. Preserve a complete exact-device stock extraction; record proprietary file hashes, ELF metadata and dependency closure without redistributing binaries.
3. Resolve the WLAN CNSS/CLD versus earlier ar6k observation, and prove Bluetooth HCI/firmware pairing.
4. Confirm physical board revision/DTB and inspect touchscreen firmware, audio mixer/policy and sensor runtime mappings.
5. Pin the LineageOS 17.1 source manifest and required common Exynos 7870 components to immutable commits.
6. Only then turn research templates into active T536 product/device configuration, integrate the kernel/DTB/ramdisk, and run configuration and build checks.

## Safety and release rule

Do not create a placeholder ROM ZIP or label the project build-ready. Do not unlock, repartition, wipe, flash, or replace recovery. Before any future device-side test, preserve a verified exact-stock restore package and have an experienced adult supervise the procedure.

## Current stage status

| Stage | Result |
|---|---|
| 1. Hardware/stock research | Substantially researched; PIT, full stock blobs and several hardware mappings remain open |
| 2. Android 10 device configuration | Research templates only; active configuration blocked |
| 3. Kernel/boot/hardware integration | Kernel-only compile passed; Android 10 integration and boot packaging blocked |
| 4. Full Android 10 ROM build | Not started |
| 5. ROM validation/test preparation | Blocked; no ROM exists |

This report consolidates the current evidence without upgrading any unverified assumption into a device setting.


## Additional public firmware/PIT source check (2026-12-21)

- Samsung's official update history confirms SM-T536 / T536KXU1AVG5 / Android 6.0.1 / KOO release metadata.
- A third-party firmware index lists the matching AP, BL and CSC archive names and a package MD5, but this is listing metadata; the archive bytes have not been downloaded and independently verified in this pass.
- Public PIT indexes list the model-specific filename `MATISSE10WIFI_KOR_OPEN.pit`. The actual PIT binary has not been obtained, parsed or hash-verified. A filename listing is not partition geometry evidence.
- Therefore this search does not close the PIT gate. Continue to require the exact PIT binary from a trusted matching firmware source and parse it read-only before assigning any partition-size variables.
