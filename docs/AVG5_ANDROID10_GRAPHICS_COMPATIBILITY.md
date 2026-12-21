# SM-T536 AVG5 graphics compatibility audit for Android 10

Date: 2026-12-21  
Source: exact SM-T536 KOO AVG5 system-image audit artifact  
Audit workflow run: 50790837385  
Audit commit: 1ddfe980e461f11c35a721aa96ac416fd1ce94db

## Result

The symbol inventory completed successfully. This is a static ELF/dynamic-symbol audit of the stock Android 6.0.1 userspace. It does **not** establish that these libraries load or work on Android 10.

The inspected graphics stack is a tightly coupled Samsung/Exynos userspace set, not just two interchangeable HAL files:

- `gralloc.exynos5.so`
- `hwcomposer.exynos5.so`
- `libGLES_mali.so`
- `libEGL.so` and `libGLESv2.so`
- `libion.so`
- `libexynosv4l2.so`, `libexynosutils.so`, `libhwcutils.so`
- `libdisplay.so`, `libmpp.so`, `libexynosgscaler.so`

All selected objects are 32-bit ARM in this firmware.

## Compatibility risks shown by the symbol inventory

1. **Private Android C-library symbols:** several objects import symbols tagged `LIBC_PRIVATE`, including ARM runtime helpers. These are not a stable application/vendor ABI contract. Their availability and symbol versioning must be checked against the exact Android 10 linker/libc build before reuse.
2. **Private framework C++ ABI:** the graphics libraries import Android framework C++ classes and methods such as `android::String8`, `android::VectorImpl`, `android::SortedVectorImpl`, `android::Thread`, `android::RefBase`, `android::Region`, `android::BlobCache`, and tracing helpers. Matching names alone do not guarantee matching C++ ABI, object layout, ownership rules, or behavior in Android 10.
3. **Legacy HWC1 interface:** `hwcomposer.exynos5.so` exports the `exynos5_open`, `exynos5_prepare`, `exynos5_set`, and related `hwc_composer_device_1` entry points. This is a legacy HWC1-style implementation. The Android 10 composer service/interface integration must be verified; do not assume it can be loaded directly as a modern composer HAL.
4. **Legacy ION allocator:** `gralloc.exynos5.so` imports `ion_alloc_fd`, `ion_free`, `ion_import`, `ion_open`, and `ion_sync_fd`. Compatibility depends on the Android 10 userspace allocator interface and the target kernel's ION device/ioctl behavior.
5. **Samsung-specific dependency coupling:** HWC imports Exynos display classes and service symbols, while the display/MPP libraries import Android framework container/thread/refcount symbols. Copying only gralloc, HWC, or Mali will not satisfy the dependency graph.

## Current conclusion

- **Reuse unchanged on Android 10:** not proven.
- **Potentially reusable with compatibility work:** kernel-facing Exynos display/V4L2/MPP libraries and Mali userspace, subject to ABI, ioctl, and kernel-driver checks.
- **Known areas requiring explicit work:** HWC1-to-Android-10 composer integration, gralloc/ION interface, private framework C++ ABI, and private libc symbol availability.
- **Not yet tested:** actual Android 10 linker loading, HAL service startup, EGL initialization, buffer allocation/import, display composition, suspend/resume, and touchscreen interaction.

## Next validation steps

1. Compare every undefined symbol and symbol version against the exact Android 10 target's exported linker/libc/framework symbols. Flag unresolved and private imports.
2. Inspect the target Android 10 graphics HAL service configuration and determine whether an HWC1 adapter path is available or whether a new HWC2 implementation is required.
3. Compare the stock kernel's ION, framebuffer/DRM, V4L2, MPP, and Exynos display ioctl interfaces with the Android 10 kernel/userspace expectations.
4. Build a test-only compatibility plan. Do not copy proprietary binaries into the repository or flash the tablet until the licensing, ABI, kernel, SELinux, and recovery requirements are resolved.

## Safety/status

This audit did not modify the tablet. No Android 10 ROM, boot image, recovery image, or flashable package has been built. No partition has been flashed.
