# SM-T536 Android 10 WLAN and Graphics Compatibility Audit

Date: 2026-12-21

## 1. WLAN: exact-device tree clarifies packaging, but exposes an unresolved path mismatch

Inspected exact-device repository `ancalina/android_device_samsung_matisse10wifikx` (LineageOS 22.1 reference), including `BoardConfig.mk`, `device.mk`, `ramdisk/init.wifi.rc`, `proprietary-files.txt`, `setup-makefiles.sh` and `manifest.xml`.

Evidence:

- BoardConfig selects `BOARD_WLAN_DEVICE := qcwcn`, NL80211, `lib_driver_cmd_qcwcn`, module name `wlan`, and module path `/vendor/lib/modules/wlan.ko`.
- The proprietary manifest contains the exact stock-named `lib/modules/qca_cld/qca_cld_wlan.ko`.
- `setup-makefiles.sh` packages that module under `/system/lib/modules/qca_cld/qca_cld_wlan.ko`; its generated module declaration sets `LOCAL_MULTILIB := 32`. That packaging metadata is not proof of the ELF architecture or kernel compatibility.
- `ramdisk/init.wifi.rc` has explicit `insmod` and status-property commands commented out. It configures Wi-Fi data directories, sets `wifi.interface wlan0`, adjusts permissions for `/sys/module/wlan/parameters/fwpath`, and starts a vendor `macloader` service.
- The newer device tree is a useful integration reference, not a working Android 10 proof.

This makes it unsafe to treat `/vendor/lib/modules/wlan.ko` as a confirmed real path: the exact-device reference also packages the stock-named module at a different path and comments out direct insertion.

**WLAN decision:** keep module loading and final path unresolved. Require a coherent Android 10 package/service/init arrangement that identifies the actual module file, exact kernel vermagic and exported symbols, firmware/configuration, and HAL/private-library versions. Do not rename the stock module or copy the newer tree's paths blindly.

## 2. Android 10 WLAN userspace reference from SM-T580

The related SM-T580 LineageOS 17.1 device tree declares:

- `BOARD_WLAN_DEVICE := qcwcn`, NL80211 and `lib_driver_cmd_qcwcn`;
- vendor module path `lib/modules/wlan.ko`;
- `android.hardware.wifi@1.0-service`, `wificond`, `wpa_supplicant`, and Qualcomm Wi-Fi configuration/firmware files;
- HIDL supplicant integration in its manifest/init configuration.

Its proprietary list includes `qca_cld_wlan.ko`, `gralloc.exynos5.so`, and `vendor/lib/egl/libGLES_mali.so`. This is a strong Android 10-era Exynos 7870 reference for package names and interface generations, but SM-T580 is not SM-T536. Its binaries and board-specific settings are not approved for reuse without exact binary and hardware validation.

## 3. Graphics: Android 10-era Exynos 7870 software stack identified

The SM-T580 LineageOS 17.1 reference uses:

- `BOARD_USES_EXYNOS5_COMMON_GRALLOC := true`;
- `android.hardware.graphics.allocator@2.0`;
- `android.hardware.graphics.mapper@2.0-impl-2.1`;
- `android.hardware.graphics.composer@2.1-impl`;
- Samsung Exynos graphics hardware support;
- proprietary `gralloc.exynos5.so` and Mali GLES library.

The exact-device SM-T536 newer tree independently uses the Exynos 5 common gralloc family and declares allocator 2.0, mapper 2.0 and a composer 2.1 service. It additionally carries a T536-specific gralloc package, a Mali GLES package, and `libhwc2on1adapter`. Its BoardConfig explicitly says Exynos 7870 uses legacy gralloc metadata and selects gralloc version 1 consistently for the HWC integration.

This cross-reference supports a likely Android 10 design direction: legacy Exynos gralloc metadata with the matching Samsung/Exynos composer adapter and Mali userspace, rather than assuming a modern DRM/KMS stack. It does not establish that the newer T536 package can be ported back to Android 10 unchanged.

## 4. Kernel/display compatibility boundary

The pinned SM-T536 kernel configuration has the legacy Samsung Exynos DECON/DECON7870, MIPI-DSI and framebuffer path enabled, while DRM is disabled. ION and Exynos IOMMU are enabled. This is consistent with investigating the Samsung Exynos legacy gralloc/HWC path, but the kernel options alone do not prove the Android 10 composer can use the display hardware.

Open checks before a real Android 10 device configuration can be accepted:

1. Identify the exact T536 AVG5 Mali/GLES, gralloc, HWC and allocator binaries and their 32/64-bit ELF class and dependencies.
2. Compare their symbols and dependencies against Android 10 framework and the selected Exynos graphics HAL source revision.
3. Trace the composer-to-kernel interface: DECON, framebuffer, ION buffers, IOMMU and fences/sync.
4. Confirm pixel formats, buffer usage flags, gralloc metadata version, display dimensions/refresh and hardware composer capabilities.
5. Confirm SELinux labels and service declarations for allocator, mapper, composer and vendor graphics services.

The stock AVG5 audit already establishes 32-bit ARM graphics/HAL userspace as a constraint; the newer device tree's ARM64 kernel and 32-bit compatibility choices cannot be copied without matching the actual blobs and Android 10 build architecture.

## 5. Current decision and scope

- WLAN remains a blocking integration item because the stock module has no matching source in the pinned kernel tree, its vermagic differs from the current build, and the exact-device reference has a module-path/loading inconsistency.
- Graphics is now narrowed to the Exynos legacy gralloc/HWC + Mali stack, but exact blob ABI and kernel-interface compatibility remain unverified.
- No source defconfig, kernel source, active device configuration or ROM build was changed by this audit. No tablet-side action occurred.
