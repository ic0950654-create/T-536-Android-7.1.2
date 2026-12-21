# SM-T536 Android 7.1.2 → 8.1 → 9 → 10 upgrade roadmap

Last updated: 2026-12-21

## User goal

Prepare a device-specific Android upgrade series for Samsung Galaxy Tab 4 Advanced **SM-T536** (`matisse10wifikx`), starting with Android 7.1.2 and then using the verified work as a technical foundation for Android 8.1, Android 9, and Android 10.

This is a staged engineering roadmap. It is not a promise that every version can be completed or made fully functional. Each Android release has different framework, HAL, SELinux, build-system, kernel-interface, and vendor-blob requirements.

## Target release sequence

| Stage | Android version | Candidate LineageOS generation | Status |
|---|---:|---|---|
| 1 | 7.1.2 Nougat | LineageOS 14.1 | Current first target; research and preparation only |
| 2 | 8.1 Oreo | LineageOS 15.1 | Planned after 7.1.2 has a reproducible build and tested baseline |
| 3 | 9 Pie | LineageOS 16.0 | Planned after 8.1 feasibility and compatibility audit |
| 4 | 10 Q | LineageOS 17.1 | Planned after 9 feasibility and compatibility audit |

LineageOS labels are candidate source baselines, not proof of SM-T536 support.

## Shared foundation to preserve from the first port

The following device-specific research can be reused where the later Android release still supports the same interfaces:

- Exact model/codename identity: SM-T536 / `matisse10wifikx`.
- Korean KOO firmware baseline and verified stock boot-image research.
- Exynos 7870 platform and board DTS / DTB revision analysis.
- Revision-aware GPIO, pinctrl, battery, touchscreen, display and peripheral mapping.
- Exact-device kernel source history, config audit, and driver-source findings.
- Stock ramdisk/module inventory and documented init/fstab/SELinux behavior.
- Hardware test matrix and verified stock recovery research.

Reuse means re-checking the evidence against each target release. Do not blindly copy Android 7.1.2 files into later branches.

## Mandatory gates before moving to the next version

### Stage 1 — Android 7.1.2

Do not call Stage 1 complete until all of the following have evidence:

1. Exact SM-T536 baseline, hardware revision and stock recovery path documented.
2. Exact partition geometry and boot/recovery image constraints verified from trusted sources.
3. Kernel source/toolchain/config can build reproducibly on a host.
4. Complete Android 7.1.2 device tree and vendor interface mapping are implemented.
5. Required firmware, proprietary HALs and licenses/provenance are inventoried.
6. ROM and boot/recovery artifacts pass static validation.
7. Controlled device testing is performed only with an experienced adult and a verified stock restore route.
8. Functional results are recorded separately for display, touch, Wi-Fi, Bluetooth, audio, camera, sensors, USB, charging, storage, suspend/resume and SELinux.

A successful compile alone does not mean the tablet boots or all hardware works.

### Stage 2 — Android 8.1

Before implementation:
- Pin a known LineageOS 15.1 source manifest and exact revisions.
- Check Exynos 7870 kernel compatibility and required backports.
- Re-audit HIDL-era HAL expectations, vendor interface versions, SELinux policy, init language and VNDK/vendor layout.
- Re-evaluate proprietary blobs; Android 7.1.2 blobs must not be assumed compatible.
- Create a separate Android 8.1 product/device configuration and build records.

### Stage 3 — Android 9

Before implementation:
- Pin a known LineageOS 16.0 source manifest.
- Re-check kernel requirements, binder interfaces, HIDL services, sepolicy, init, partition and vendor compatibility.
- Determine whether the existing kernel can be safely adapted or whether substantial kernel work is needed.
- Rebuild or replace incompatible HAL/vendor components where legally and technically possible.
- Maintain a separate Android 9 configuration and test matrix.

### Stage 4 — Android 10

Before implementation:
- Pin a known LineageOS 17.1 source manifest.
- Audit Android 10 vendor/HAL, SELinux, system-as-root/boot image, dynamic partition assumptions and VNDK requirements against the actual SM-T536 partition layout.
- Do not assume Android 10's common build expectations fit this older device.
- Decide feasibility before investing in a full port; document blockers honestly.
- Keep Android 10 isolated from the earlier release configurations.

## Repository organization proposal

Keep the existing repository as the central device research and first-port record. When each later stage is actually ready to start, use separate branches or clearly separated release directories, each with:
- pinned source manifest and build instructions,
- its own device/product configuration,
- kernel compatibility notes and patches,
- vendor/firmware provenance list,
- build logs and artifact checksums,
- independent functional test results,
- explicit known issues and stop conditions.

Do not mix generated output or unverified flashable files between versions.

## Current verified status (2026-12-21)

- Android 7.1.2: research and non-buildable scaffolding only; no ROM ZIP, recovery image or boot image has been built.
- Stock AVG5 boot image and ramdisk have been preserved and inspected.
- Selected running DTB property reports revision 3 (rev03); this is DTB evidence, not an independent physical PCB measurement.
- Stock ramdisk contains `cnss_sdio.ko` and loads it from `init.wifi.rc`; system-side QCA6174 firmware/CLD/HAL inventory remains incomplete.
- Partition map/PIT geometry remains unverified.
- Android 8.1, 9 and 10 are future targets only; no port/build has started for them.
- No tablet partitions, bootloader, recovery or firmware have been modified.

## Safety and release policy

- Never use another Galaxy Tab 4 model's ROM as if it were SM-T536-compatible.
- Never flash an artifact until exact target partition, boot format, board revision, integrity and stock restore path are verified.
- Never bypass FRP or secure-download protections.
- All physical device testing and flashing must be supervised by an experienced adult.
- If a later Android release cannot meet the technical gates, stop and document the blocker rather than publishing a misleading or unsafe build.
