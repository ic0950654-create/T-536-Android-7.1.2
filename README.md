# Samsung Galaxy Tab 4 Advanced (SM-T536) — Direct Android 10 Upgrade

> **Target: Android 10 (LineageOS 17.1 candidate). Status: research/preparation only; no flashable ROM exists.**

This repository is for upgrading the Samsung Galaxy Tab 4 Advanced **SM-T536** to Android 10. It is not an LCH OS build.

## Target device
- Model: Samsung Galaxy Tab 4 Advanced (SM-T536)
- Device codename: `matisse10wifikx`
- Stock baseline: Android 6.0.1, firmware `T536KXU1AVG5` / KOO
- SoC: Exynos 7870
- Target Android version: **Android 10**
- Candidate base: LineageOS 17.1 (not yet validated for this exact device)

## Current work
- [x] Exact-device AVG5 boot image preserved, parsed and ramdisk inspected
- [x] Four stock DTB candidates extracted and compared; bootloader/physical revision selection remains unknown
- [x] Exact-device Linux 3.18.14 kernel source and target defconfig pinned
- [x] Kernel-only CI build successfully produced `Image.gz` (not an Android 10 boot image)
- [x] Stock system path/hash/ELF inventory and selected HAL dependencies audited
- [x] Touchscreen driver/DTS property names cross-checked at source level; physical wiring and runtime remain untested
- [x] Sensor, Bluetooth, audio and Qualcomm CNSS WLAN source/init clues documented
- [x] Direct Android 10 port plan, partition checklist, boot-flow plan and hardware dependency audits recorded
- [ ] Obtain exact AVG5 PIT and establish verified partition capacities/offsets
- [ ] Obtain and inspect a complete exact AVG5 system/vendor binary extraction; approve a checksum-recorded proprietary file set
- [ ] Resolve WLAN runtime module/firmware pairing and Bluetooth HCI/firmware mapping
- [ ] Verify audio mixer/HAL, graphics/ION/Mali, sensors and other vendor interfaces
- [ ] Create active Android 10 device/product configuration after partition and vendor gates pass
- [ ] Integrate kernel, Android 10 boot flow, init/fstab and enforcing SELinux
- [ ] Sync/pin Android 10 source and run a reproducible full ROM build
- [ ] Validate ROM/boot artifacts and preserve a complete verified stock restore route before device testing

## Important documents
- [Direct Android 10 port plan](docs/ANDROID_10_DIRECT_PORT_PLAN.md)
- [Build readiness tracker](docs/BUILD_READINESS.md)
- [Stage 4/5 build and verification gate](docs/SM_T536_ANDROID10_STAGE4_STAGE5_BUILD_GATE.md)
- [Batch execution report — all remaining stages](docs/SM_T536_ANDROID10_BATCH_EXECUTION_REPORT.md)
- [Device-tree draft status](docs/SM_T536_ANDROID10_DEVICE_TREE_DRAFT_STATUS.md)
- [Partition layout checklist](docs/SM_T536_ANDROID10_PARTITION_LAYOUT_CHECKLIST.md)
- [Boot-flow port plan](docs/SM_T536_ANDROID10_BOOT_FLOW_PORT_PLAN.md)
- [Hardware source/driver audit](docs/SM_T536_ANDROID10_HARDWARE_SOURCE_DRIVER_AUDIT.md)
- [HAL/vendor dependency map](docs/SM_T536_ANDROID10_HAL_VENDOR_DEPENDENCY_MAP.md)
- [Kernel audit](docs/KERNEL_AUDIT.md)
- [AVG5 boot and DTB analysis](docs/AVG5_BOOT_ANALYSIS.md)
- [APF4 exact-device stock dump cross-check](docs/SM_T536_ANDROID10_APF4_STOCK_DUMP_CROSSCHECK.md)

## Important safety notice
- SM-T530, SM-T531, SM-T535, and other Galaxy Tab 4 builds are **not interchangeable** with SM-T536.
- Files ending in `.template` are intentionally incomplete. Do not rename them into active build files.
- Do not flash unverified images, recoveries, kernels, or ROM ZIPs.
- Preserve a complete, verified stock-firmware recovery path before any device-side test.
- Never bypass FRP, secure download protections, or account locks.
- Device flashing must be supervised by an experienced adult.

## Device-tree scaffold
The directory `device/samsung/matisse10wifikx/` contains research templates only. Unknown boot-image values, partition sizes, filesystem types, vendor dependencies and Android 10 boot settings are deliberately not guessed. No proprietary binaries are included.

## Repository history
The repository began with Android 7.1.2 research. The active goal is now a **direct Android 10 upgrade**; Android 7/8/9 are not prerequisites.

## Contribution rule
Every source, patch, and binary must record its origin, exact device compatibility, license, and verification status. Unverified files must never be presented as flashable.


## Firmware source verification boundary
The Samsung update-history page confirms the exact KOO AVG5 release metadata. A third-party firmware index publishes a matching package identifier and MD5, but the archive has not yet been downloaded and that MD5 has not been independently checked. The firmware is therefore identified but not yet locally verified or approved for extraction. See [build readiness](docs/BUILD_READINESS.md) for the source and verification notes.
