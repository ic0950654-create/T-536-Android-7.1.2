# Android 7.1.2 port implementation plan — SM-T536

## Goal

Prepare a device-specific LineageOS 14.1 / Android 7.1.2 port for Samsung Galaxy Tab 4 Advanced (SM-T536, matisse10wifikx).

This is an engineering plan, not a working ROM. No flashable ZIP or boot image is produced by this document.

## Phase 0 — exact device baseline
- [ ] Confirm the model string is SM-T536 in Android Settings and Download Mode.
- [ ] Record the full build number, baseband (if present), security patch, and kernel version.
- [ ] Confirm the installed firmware build. Existing notes mention AVG5; a public stock dump candidate is APF4. These must not be treated as interchangeable without comparison.
- [ ] Record bootloader/recovery version and partition layout without changing them.
- [ ] Obtain a complete, verified stock firmware package and a tested restore procedure with an experienced adult.

## Phase 1 — source validation
- [x] Locate a kernel repository with MATISSE10 WIFI Korean board DTS and target defconfig names.
- [x] Record kernel candidate commit and source warnings in docs/KERNEL_AUDIT.md.
- [ ] Validate all board DTS includes and hardware revision values against SM-T536 stock firmware.
- [ ] Verify the kernel version, toolchain, config, modules, and boot image format.
- [ ] Inventory stock vendor files and their provenance. Do not publish proprietary files unless redistribution is allowed.
- [ ] Find Android 7.1.2-compatible Exynos 7870 HALs and Samsung blobs with matching interfaces.

## Phase 2 — Android device configuration
Create a clean device tree under device/samsung/matisse10wifikx/.
Expected files to be authored and validated, not copied blindly:
- AndroidProducts.mk
- BoardConfig.mk
- device.mk
- lineage.mk or the appropriate LineageOS 14.1 product makefile
- rootdir init and fstab files, based on the exact stock partition layout
- overlay only where required
- sepolicy rules appropriate to Android 7.1.2
- proprietary-files.txt with source and license notes

The device tree must use the exact codename and correct ARM/ARM64 userspace assumptions. Do not infer architecture from a different Exynos 7870 device tree.

## Phase 3 — kernel integration
- Use the verified MATISSE10 WIFI board defconfig only after reviewing all options.
- Remove developer-specific absolute toolchain paths from build settings.
- Select a compatible Android 7.1.2-era compiler/toolchain after checking kernel source requirements.
- Verify DTB selection, ramdisk integration, modules, and boot image header/version.
- Build on a computer first. No device flashing during initial compile/debug.

## Phase 4 — build and validation
- [ ] Sync a known LineageOS 14.1 source baseline and pin manifest revisions.
- [ ] Build the target product reproducibly.
- [ ] Run build artifact and image-format checks.
- [ ] Verify boot/recovery images against the exact partition map.
- [ ] Test in a controlled process with a verified stock restore package available.

Functional test checklist:
- boot and recovery
- display, brightness, touch, hardware keys
- Wi-Fi and Bluetooth
- audio, microphone, speakers, headphone jack
- cameras
- sensors and orientation
- USB, MTP, charging, battery reporting
- sleep/wake, suspend/resume
- storage, microSD
- SELinux enforcing and logs

## Stop conditions
- Stop if the model or codename does not exactly match SM-T536 / matisse10wifikx.
- Stop if board revision or partition assumptions are uncertain.
- Stop if a required proprietary component has unknown origin or incompatible interface.
- Stop if boot image format or partition target is unknown.
- Stop if a verified stock restore path is unavailable.

## Current status
Research and planning only. Kernel candidate located, but not build-verified. Android 7.1.2 device tree not yet created. No installable ROM exists.