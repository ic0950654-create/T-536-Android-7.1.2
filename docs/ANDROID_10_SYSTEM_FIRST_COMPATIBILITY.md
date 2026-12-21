# Android 10 system-first compatibility study — SM-T536

Last updated: 2026-12-21

## Purpose and policy

This document records an Android 10 / LineageOS 17.1 reference-device study for the exact SM-T536 port. The implementation priority is to retain the existing SM-T536 kernel, drivers, and AVG5 vendor components wherever possible. This study does not authorize copying another device's configuration or flashing anything.

## Exact target baseline

- Device: Samsung Galaxy Tab 4 Advanced, SM-T536
- Codename: `matisse10wifikx`
- SoC: Exynos 7870
- Stock firmware: Android 6.0.1, `T536KXU1AVG5` / KOO
- Stock userspace ABI: 32-bit ARM (`armeabi-v7a,armeabi`)
- Existing kernel baseline: Linux 3.18.14
- Preserved boot image: legacy Android boot header v0, 2048-byte page, Samsung DTBH container with four FDT candidates
- Exact SM-T536 boot partition parameters, PIT sizes, and final board-revision-to-DTB match must remain sourced from the preserved target artifacts; never substitute another model's values.

## Android 10 reference examined

Reference repository: `Valera1978/android_device_samsung_gtaxllte`, branch `lineage-17.1`, for Samsung SM-T585 / Galaxy Tab A. This is an Exynos 7870 Android 10-era device configuration, but it is NOT an SM-T536 configuration.

Files examined:
- `BoardConfig.mk`
- `device.mk`
- `lineage_gtaxllte.mk`
- `AndroidProducts.mk`
- `README.md`

Reference repository: https://github.com/Valera1978/android_device_samsung_gtaxllte/tree/lineage-17.1

## Reusable Android 10 design patterns (not copied settings)

1. Android 10 can expose legacy graphics components through HIDL graphics services and the `libhwc2on1adapter` path. This supports investigating whether the SM-T536 HWC1 implementation can be retained. It does not prove this specific HWC binary is compatible.
2. A 32-bit secondary ABI can coexist with a 64-bit Android build in the reference configuration. The SM-T536 stock image is 32-bit only, so this is not proof that its vendor blobs can run in a 64-bit-primary configuration. ABI direction and binder width must be decided from actual target kernel/vendor evidence.
3. Legacy ION support is explicitly retained in the reference product. This is consistent with investigating the SM-T536 stock ION stack rather than replacing it immediately. Exact ioctl, compat, allocator, heap and synchronization behavior remains target-specific.
4. Device product makefiles separate framework packages, init/ramdisk files, graphics services, Wi-Fi, Bluetooth, audio and other HAL dependencies. This is a useful structure for an SM-T536-specific compatibility inventory.
5. The reference uses a Samsung Exynos 7870 platform family and 3.18-era kernel conventions. That is architectural guidance only; its board, DTB, boot image and hardware settings are not transferable.

## Target HAL / ABI matrix

A subsystem-by-subsystem evidence matrix and initial ABI direction are recorded
in `docs/SM_T536_ANDROID10_HAL_ABI_MATRIX.md`. Its conservative working
hypothesis is to investigate a 32-bit ARM primary userspace first, because the
exact AVG5 userspace, zygote and audited graphics binaries are 32-bit. This is
not yet an enabled build setting: Android 10 source-tree support, binder width
and every HAL service dependency must be checked first.

## Target-specific blockers and decisions still open

### Graphics / memory
- Stock SM-T536 gralloc is 32-bit ARM and imports ION APIs.
- HWC1 binary reports HWC 1.5 in the earlier static audit; HWC2-on-HWC1 may be a viable adapter route.
- Exact gralloc module API major, callback layout, private native_handle metadata, buffer stride/alignment, Mali EGL/GLES compatibility, ION 32-bit compat and sync behavior are unresolved.
- Do not switch to a different allocator or composer implementation until the exact stock binaries and their dependencies have been mapped.

### Kernel retention
- Existing kernel source baseline builds for its stock-era configuration, but Android 10 runtime compatibility has not been proven.
- Investigate minimum kernel requirements, binder/ashmem behavior, SELinux, namespaces, seccomp, ION and vendor module ABI without changing the kernel first.
- The known Exynos MFC NFW heap registration mismatch is a media-functionality risk. It is not currently proof that Android 10 boot or the display path requires replacing the kernel. Defer remediation unless it blocks bring-up or essential media operation.

### Vendor / HAL
- AVG5 is an Android 6.0.1 vendor baseline. HIDL service wrappers or shims may be needed around existing vendor components.
- Build a per-HAL compatibility table before selecting services: graphics, audio, sensors, power, lights, Bluetooth, Wi-Fi, USB, health, DRM and media.
- Camera is low priority per user preference, but do not remove its HAL or shared dependencies until dependency analysis proves it safe.

### Boot / partition / init
- The SM-T536 boot image uses a Samsung DTBH container and four candidate DTBs. The correct board revision and DTB selection must be retained from exact-device evidence.
- Do not copy the SM-T585 reference's kernel offsets, partition sizes, fstab, init scripts, mount points, Wi-Fi module path, or board flags.
- Exact SM-T536 PIT and filesystem details must be confirmed from preserved target firmware before producing images.

## Immediate implementation sequence

1. Create a target-specific Android 10 compatibility matrix for each stock HAL/blob and framework service.
2. Inspect the SM-T536 boot ramdisk, init scripts, fstab and build properties already extracted/preserved; map Android 6 assumptions to Android 10 init/service expectations.
3. Decide the initial userspace ABI based on actual SM-T536 binary ELF classes and kernel support; do not assume the SM-T585 64-bit-primary arrangement applies.
4. Draft a minimal, clearly marked non-buildable product/device configuration from verified SM-T536 values only.
5. Run host-side build/configuration checks; do not flash until image layout, stock restore and runtime gates are satisfied.

## Safety and status

- No SM-T536 partitions, bootloader, recovery or firmware have been modified.
- No Android 10 ROM, boot image or recovery image has been produced.
- This report is an evidence-based planning artifact, not a build or boot success claim.
- Kernel/driver replacement remains deferred unless a specific, documented blocker makes a minimal change unavoidable.
