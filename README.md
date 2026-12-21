# Samsung Galaxy Tab 4 Advanced (SM-T536) — Direct Android 10 Port

> **Active target: Android 10 (LineageOS 17.1 candidate). Status: research/preparation only; no flashable ROM exists.**

This repository investigates a device-specific Android 10 port for the Samsung Galaxy Tab 4 Advanced **SM-T536**. It is separate from the LCH OS project.

## Target device
- Model: Samsung Galaxy Tab 4 Advanced (SM-T536)
- Device codename: `matisse10wifikx`
- Stock baseline: Android 6.0.1, firmware `T536KXU1AVG5` / KOO
- SoC: Exynos 7870
- Target Android version: **Android 10**
- Candidate base: LineageOS 17.1 (not yet validated for this exact device)

## Current work
- [x] Exact-device stock AVG5 boot image preserved and inspected
- [x] Four stock DTB revisions extracted and compared
- [x] Exact-device kernel source candidate pinned and reviewed
- [x] Initial touchscreen, sensor, SM5703 power and CNSS source checks
- [x] Direct Android 10 port plan recorded
- [x] A7 Lite 8.7-inch display integration research started; direct compatibility not established
- [ ] Complete exact AVG5 system/vendor/firmware inventory
- [ ] Reconcile older ADB hardware observations with AVG5 DTB and kernel
- [ ] Resolve rev03 touchscreen regulator binding mismatch
- [ ] Establish Android 10 kernel/toolchain feasibility and successful host kernel build
- [ ] Complete Android 10 device tree, vendor mapping, init/fstab and SELinux policy
- [ ] Build and audit Android 10 ROM on a development computer
- [ ] Verify complete stock restore route before any device-side test

## Important documents
- [Direct Android 10 port plan](docs/ANDROID_10_DIRECT_PORT_PLAN.md)
- [A7 Lite 8.7-inch display integration audit](docs/A7_LITE_87_DISPLAY_INTEGRATION_AUDIT.md)
- [Build readiness tracker](docs/BUILD_READINESS.md)
- [Source audit](docs/SOURCE_AUDIT.md)
- [Kernel audit](docs/KERNEL_AUDIT.md)
- [Additional driver source audit](docs/ADDITIONAL_DRIVER_SOURCE_AUDIT.md)
- [AVG5 boot and DTB analysis](docs/AVG5_BOOT_ANALYSIS.md)
- [DTB revision comparison](docs/DTB_REVISION_COMPARISON.md)
- [AVG5 system dependency audit workflow](.github/workflows/audit-avg5-system.yml)
- [Exact-device baseline checklist](docs/DEVICE_BASELINE_REQUIRED.md)

## Important safety notice
- SM-T530, SM-T531, SM-T535, and other Galaxy Tab 4 builds are **not interchangeable** with SM-T536.
- Files ending in `.template` are intentionally incomplete. Do not rename them into active build files.
- Do not flash unverified images, recoveries, kernels, or ROM ZIPs.
- Preserve a complete, verified stock-firmware recovery path before any device testing.
- Never bypass FRP, secure download protections, or account locks.
- Device flashing must be supervised by an experienced adult.

## Device-tree scaffold
The directory `device/samsung/matisse10wifikx/` contains template files only. Unknown boot-image values, partition sizes, filesystem types, and userspace architecture are deliberately not guessed. No proprietary binaries are included.

## Repository history
The repository was initially created for Android 7.1.2 research. The active target has since been changed to a **direct Android 10 port**. Earlier Android 7/8/9 research is reference material only and is not a required stepping stone.

## Contribution rule
Every source, patch, and binary must record its origin, exact device compatibility, license, and verification status. Unverified files must never be presented as flashable.
