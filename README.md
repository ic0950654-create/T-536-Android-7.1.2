# Samsung Galaxy Tab 4 Advanced (SM-T536) — Android 7.1.2 Port

> **Status: non-flashable preparation scaffold. No installable ROM, recovery, or boot image exists.**

This repository investigates a device-specific Android 7.1.2 Nougat port for the Samsung Galaxy Tab 4 Advanced **SM-T536**. It is separate from the LCH OS project.

## Target device
- Model: Samsung Galaxy Tab 4 Advanced (SM-T536)
- Device codename: `matisse10wifikx`
- Known stock firmware previously recorded: `T536KXU1AVG5` (reconfirmation required)
- Stock Android version: Android 6.0.1
- Target Android version: Android 7.1.2 Nougat
- Candidate base: LineageOS 14.1 (not yet validated for this exact device)

## Current work
- [x] Separate Android-upgrade repository
- [x] Source audit and kernel candidate review
- [x] Non-flashable device-tree scaffolding
- [x] Exact-device baseline checklist
- [ ] Verify stock boot image, partition layout, architecture, and hardware revision
- [ ] Validate kernel source and Android 7.1.2 toolchain compatibility
- [ ] Identify compatible vendor components and licensing
- [ ] Convert templates into a complete device tree
- [ ] Build and test on a development computer
- [ ] Validate stock restore path before controlled device testing

## Important documents
- [Source audit](docs/SOURCE_AUDIT.md)
- [Kernel audit](docs/KERNEL_AUDIT.md)
- [Additional driver source audit](docs/ADDITIONAL_DRIVER_SOURCE_AUDIT.md)
- [AVG5 system dependency audit workflow](.github/workflows/audit-avg5-system.yml)
- [Android 7 port plan](docs/ANDROID_7_PORT_PLAN.md)
- [Android 7.1.2 → 8.1 → 9 → 10 roadmap](docs/ANDROID_7_TO_10_ROADMAP.md)
- [Required stock-device baseline](docs/DEVICE_BASELINE_REQUIRED.md)
- [Device-tree scaffold notes](device/samsung/matisse10wifikx/README.md)

## Important safety notice
- SM-T530, SM-T531, SM-T535, and other Galaxy Tab 4 builds are **not interchangeable** with SM-T536.
- Files ending in `.template` are intentionally incomplete. Do not rename them into active build files.
- Do not flash unverified images, recoveries, kernels, or ROM ZIPs.
- Preserve a complete, verified stock-firmware recovery path before any device testing.
- Never bypass FRP, secure download protections, or account locks.
- Device flashing must be supervised by an experienced adult.

## Device-tree scaffold
The directory `device/samsung/matisse10wifikx/` contains template files only. Unknown boot-image values, partition sizes, filesystem types, and userspace architecture are deliberately not guessed. No proprietary binaries are included.

## Contribution rule
Every source, patch, and binary must record its origin, exact device compatibility, license, and verification status. Unverified files must never be presented as flashable.