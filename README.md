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
- [x] Exact-device AVG5 AP download and archive MD5 verification recorded in CI; boot image preserved and parsed
- [x] Four stock DTB candidates decoded and compared; rev03 is the working candidate based on the selected-DTB property, not independent PCB proof
- [x] Exact-device Linux 3.18.14 kernel source and target defconfig pinned
- [x] Kernel-only CI builds produced `Image.gz`; latest run `51007507259` passed with TIMA/RKP, CPUSETS, MEMCG and BLK_CGROUP enabled (still not an Android 10 boot image)
- [x] Stock system path/hash/ELF inventory and selected HAL dependencies audited; retained artifact is metadata, not the complete proprietary blob payload
- [x] Touchscreen driver/DTS property names cross-checked; source parser/property names match, while physical wiring and runtime touch remain unverified
- [x] Sensor, Bluetooth, audio and Qualcomm CNSS WLAN source/init clues documented
- [x] Exact AVG5 ELF inventory summarized (543 candidate objects; 541 ELF32 ARM) and CNSS DTS/source GPIO/regulator properties cross-checked
- [x] Reproducible AVG5 ELF dependency summarizer added and tested against retained CI audit output
- [x] Read-only audit workflow expanded to capture WCNSS/HCI/rfkill/mixer paths and kernel-module firmware/dependency metadata (fresh audit run pending)
- [x] Bluetooth DTS/power GPIO mapping checked; fresh AVG5 audit confirms vendor stack and TLV firmware inventory, but HCI attach/selected firmware remain unresolved
- [x] QCA6174 Bluetooth power-controller DT compatible and three GPIO indices mapped to the exact Korean DTS; HCI transport/firmware still open
- [x] HAL wrappers, VINTF patterns, fstab/encryption, boot flow, thermal and battery/charger kernel support investigated
- [x] Master investigation closure matrix created to prevent duplicate research
- [ ] Obtain exact AVG5 PIT and establish verified partition capacities/offsets
- [ ] Obtain complete exact AVG5 system/vendor binary evidence and approve a checksum-recorded proprietary file set
- [ ] Resolve WLAN runtime module/firmware pairing and Bluetooth HCI/firmware mapping
- [ ] Resolve audio policy/mixer/effects, sensors API version, lights, thermal/health providers and remaining HAL ABI gates
- [ ] Resolve physical board revision/DTB selection and verify physical touchscreen wiring/runtime behavior
- [x] Create Android 10 device-tree research scaffold and core templates (BoardConfig/product/device/fstab/init/proprietary inventory/overlay/SELinux notes)
- [x] Cross-check a public exact-codename SM-T536 LineageOS 22.1 tree; record architecture/partition/HAL evidence as reference-only, without copying Android 15 settings
- [ ] Finalize and activate build configuration only after partition, vendor, ABI, boot and SELinux gates pass
- [ ] Integrate Android 10 first-stage init/system-as-root, fstab, init services and enforcing SELinux
- [ ] Sync/pin Android 10 source and run a reproducible full ROM build
- [ ] Validate ROM/boot artifacts and preserve a complete verified stock restore route before any device testing

## Important documents
- [Master investigation closure matrix — use this to avoid repeating completed research](docs/SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md)
- [Direct Android 10 port plan](docs/ANDROID_10_DIRECT_PORT_PLAN.md)\n- [LineageOS 17.1 source baseline snapshot](docs/SM_T536_ANDROID10_SOURCE_BASELINE.md)
- [Build readiness tracker](docs/BUILD_READINESS.md)
- [Stage 4/5 build and verification gate](docs/SM_T536_ANDROID10_STAGE4_STAGE5_BUILD_GATE.md)
- [Batch execution report — all remaining stages](docs/SM_T536_ANDROID10_BATCH_EXECUTION_REPORT.md)
- [Device-tree draft status](docs/SM_T536_ANDROID10_DEVICE_TREE_DRAFT_STATUS.md)
- [Exact-codename newer device-tree cross-check (reference only)](docs/SM_T536_ANDROID10_EXTERNAL_DEVICE_TREE_CROSSCHECK.md)
- [AVG5 vendor/HAL and driver cross-check](docs/SM_T536_ANDROID10_VENDOR_HAL_CROSSCHECK.md)
- [Exact AVG5 ELF audit summary](docs/SM_T536_ANDROID10_AVG5_ELF_AUDIT_SUMMARY.md)\n- [Fresh AVG5 driver/firmware/HAL audit (2026-12-22)](docs/SM_T536_ANDROID10_AVG5_DRIVER_FIRMWARE_AUDIT_20261222.md)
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

## Firmware verification boundary
The exact KOO AVG5 AP archive was downloaded in a prior GitHub Actions run and its Samsung archive MD5 verification completed successfully. The boot image was extracted and preserved with a recorded SHA-256. However, this does **not** mean that a complete system/vendor blob set, exact PIT, partition geometry, or full stock restore package is available. The retained system audit artifact contains paths, hashes and ELF metadata rather than all proprietary file bytes and configuration payloads. See the [master investigation closure matrix](docs/SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md) and [build readiness](docs/BUILD_READINESS.md).


## Read-only PIT inspection tools
- `tools/extract_samsung_pit_from_archive.py` streams only the specifically named `MATISSE10WIFI_KOR_OPEN.pit` member from a ZIP archive; it does not extract large firmware payloads.
- Windows example: `py -3 tools\\extract_samsung_pit_from_archive.py firmware.zip MATISSE10WIFI_KOR_OPEN.pit`
- `tools/inspect_samsung_pit.py` parses a local Samsung PIT into JSON metadata without device access or flashing.
- Windows example: `py -3 tools\\inspect_samsung_pit.py MATISSE10WIFI_KOR_OPEN.pit --output pit-report.json`
- Parser report: `docs/SM_T536_ANDROID10_PIT_PARSER_IMPLEMENTATION.md`; archive helper: `docs/SM_T536_ANDROID10_PIT_ARCHIVE_EXTRACTION.md`.
- Automated tests validate synthetic inputs only. Exact AVG5 geometry remains unverified until the actual matching PIT binary is inspected.
