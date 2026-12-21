# SM-T536 Android 10 Graphics Stack Compatibility Audit

Date: 2026-12-21

## Scope
Read-only source comparison for SM-T536 (matisse10wifikx) Android 10 bring-up. No tablet operations, flashing, or runtime claims.

## Verified exact-device references
Source: `ancalina/android_device_samsung_matisse10wifikx`, branch `main`.

- BoardConfig declares 64-bit ARM userspace with 32-bit ARM secondary ABI (Cortex-A53).
- Graphics flags include `BOARD_USES_EXYNOS5_COMMON_GRALLOC := true`, `BOARD_USES_DECON_64BIT_ADDRESS := true`, and `BOARD_USES_EXYNOS_GRALLOC_VERSION := 1`.
- Device manifest advertises HIDL Graphics Allocator 2.0, Composer 2.1, and Mapper 2.1. Mapper is declared passthrough for 32+64 bit.
- Device product configuration packages allocator 2.0 implementation/service, Composer 2.1 service, Mapper 2.0 implementation-2.1, `libhwc2on1adapter`, and device-named `t536_gralloc_exynos5` and `t536_libGLES_mali`.
- It sets `ro.hardware.egl=mali` and `debug.hwc.force_gpu=1`.
- The exact-device proprietary manifest lists 32-bit `lib/hw/gralloc.exynos5.so` and `vendor/lib/egl/libGLES_mali.so`; the prior AVG5 system audit independently identified stock `hwcomposer.exynos5.so` as 32-bit ARM. The newer proprietary manifest does not list that HWC binary, so its provenance/replacement path must be reconciled rather than assumed.

## Android 10-era related reference
Source: `Valera1978/android_device_samsung_gtaxlwifi`, branch `lineage-17.1` (SM-T580, not T536).

- Uses Exynos5 common gralloc and DECON 64-bit-address flags.
- Product package set includes allocator 2.0 impl/service, Composer 2.1 impl, Mapper 2.0 impl-2.1, and `libhwc2on1adapter`.
- This is useful evidence that the Exynos7870 family used a HWC2-on-legacy-HWC adaptation path in an Android 10 ROM. It is not proof that T580 binaries or panel-specific settings can be used on T536.

## Stock AVG5 facts carried forward
- Stock Android userspace HALs audited so far are 32-bit ARM.
- Stock graphics files include `gralloc.exynos5.so` and `hwcomposer.exynos5.so`; Mali EGL/GLES binary is present.
- Kernel uses legacy Samsung DECON/framebuffer path; DRM is disabled in the pinned T536 kernel defconfig. ION and Exynos IOMMU are enabled.
- These facts are compatible with investigating a legacy Exynos gralloc/HWC adaptation, but do not establish that the stock binaries implement Android 10 HIDL interfaces.

## Integration decision
1. Keep a 64-bit Android 10 system with 32-bit compatibility for the existing Samsung blobs as the current working hypothesis; confirm every HAL executable and dependency before locking the ABI plan.
2. Treat the HWC2 adapter and legacy Exynos gralloc path as the leading integration route to test. Do not assume stock `hwcomposer.exynos5.so` is directly a Composer 2.1 service.
3. Keep the Composer 2.1 / Allocator 2.0 / Mapper 2.0-2.1 package combination as a source-backed candidate, not a proven final manifest. Reconcile the device manifest, service binaries, mapper transport, and build packages as one set.
4. Verify buffer handle layout, pixel formats, stride/alignment, ION heap names, DECON plane capabilities, sync fences, and 64-bit DECON address handling against the exact T536 kernel and vendor sources.
5. Do not copy T580 display/panel configuration or newer Android 15 partition/boot settings into the Android 10 target.

## Remaining blockers
- No Android 10 boot/runtime test of SurfaceFlinger, HWC, gralloc, EGL/GLES, or hardware overlays.
- No verified source-level mapping from stock HWC binary to the Composer 2.1 service/adapter.
- No full dependency/ELF symbol compatibility check for all graphics blobs against Android 10 bionic and HIDL.
- No confirmation that the T536 custom gralloc and Mali packages are built from compatible source revisions.
- No confirmation of actual DECON buffer allocation/import/fence operation.

## Status
Graphics integration is now narrowed to a plausible architecture, but remains unvalidated. This audit does not mark graphics complete and does not imply an Android 10 ROM has been built.


## ABI architecture hypothesis update — 2026-12-22

A direct comparison of Android 10-era LineageOS 17.1 Exynos7870 SM-T580
product configuration and the newer exact-device T536 product makefile
shows both inherit `core_64_bit.mk`. The exact-device newer T536 BoardConfig
also defines ARM64 primary and ARM 32-bit secondary ABI. Meanwhile the
preserved T536 AVG5 system audit identifies the Samsung HAL userspace as
32-bit ARM. Together these facts make a 64-bit Android system with 32-bit
compatibility a stronger Android 10 working hypothesis than a 32-bit-only
product.

This does NOT yet authorize activation. The actual Android 10 source branch
must be synced and checked for product inheritance, binder ABI, linker
namespaces, vendor ELF dependencies and each HAL/service multilib setting.
The stock kernel's 32-bit compatibility and binder options are necessary
evidence but do not alone prove the complete userspace arrangement.

The BoardConfig template comments were revised to reflect this stronger
hypothesis; it remains template-only and all architecture assignments remain
commented. No active build config was created.

References:
- Android 10-era SM-T580 product config (LineageOS 17.1): https://github.com/Valera1978/android_device_samsung_gtaxlwifi/blob/lineage-17.1/lineage_gtaxlwifi.mk
- Exact-device SM-T536 newer product config: https://github.com/ancalina/android_device_samsung_matisse10wifikx/blob/main/lineage_matisse10wifikx.mk
- Exact AVG5 stock ABI evidence: existing project stock system audit.


## Android 10 reference BoardConfig cross-check — 2026-12-22

Read-only inspection of the SM-T580 Exynos7870 LineageOS 17.1 BoardConfig,
product makefile and device manifest yielded useful Android 10-era patterns:

- ARM64 primary ABI plus ARM 32-bit secondary ABI, both Cortex-A53.
- `TARGET_USES_64_BIT_BINDER := true`.
- `TARGET_BOARD_PLATFORM := exynos5` with `TARGET_SOC := exynos7870`.
- Legacy vendor layout candidate `TARGET_COPY_OUT_VENDOR := system/vendor`.
- Legacy Samsung boot packaging uses custom mkbootimg, separated DTB and
  an Exynos DTB tool.
- Android 10 manifest uses HIDL services including Audio 5.0, Wi-Fi 1.3,
  graphics allocator 3.0 / composer 2.1 / mapper 3.0, Keymaster 3.0 and
  Health 2.0. These are T580's declared interfaces, not automatically T536's.

### Explicitly not transferred
The T580 BoardConfig contains its own boot/recovery/system/cache/userdata
partition sizes, boot parameters, fstab, Wi-Fi module names and panel/recovery
settings. None are copied: T580 is a different board and its values cannot
establish SM-T536 AVG5 PIT geometry or bootloader behavior.

### SM-T536 next checks
- Confirm the Android 10 branch's binder implementation and T536 kernel
  binder configuration before enabling 64-bit binder.
- Confirm T536 Android 10 vendor partition strategy and whether system/vendor
  is required by the selected LineageOS 17.1 branch.
- Reconstruct mkbootimg + separated-DTB packaging from the exact T536 stock
  boot image and DTBH/DTB evidence; do not use T580 offsets or DTB tool blindly.
- Reconcile T536 HIDL manifest against the exact stock blobs and chosen HAL
  adapters. T580 manifest is reference-only.

The inactive BoardConfig template now records these as commented candidates.
No partition sizes, boot arguments, active HIDL manifest, fstab or device
configuration was promoted. No build or tablet operation was performed.
