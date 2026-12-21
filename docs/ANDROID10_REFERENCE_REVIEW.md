# SM-T536 Android 10 port — reference review

Date: 2026-12-21
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Selected OS target: Android 10 directly
Status: research only; not a buildable or flashable ROM

## Exact AVG5 evidence

- Firmware: T536KXU1AVG5 / KOO; stock Android 6.0.1, API 23.
- Stock system reports only 32-bit ARM userspace: `armeabi-v7a,armeabi`.
- Graphics modules include `lib/hw/gralloc.exynos5.so`, `lib/hw/hwcomposer.exynos5.so`, `vendor/lib/egl/libGLES_mali.so`, and `lib/libion.so`.
- HWC exports HWC1 callbacks and imports `hwcHasApiVersion(const hwc_composer_device_1*, uint32_t)`; the dynamic symbol table alone does not disclose the version written into the device structure.
- The first disassembly attempt used the host objdump and produced only an ELF format header, not ARM instructions. A later workflow revision installs ARM binutils and records ELF sections plus ARM disassembly. Do not infer HWC1.1+ until that report actually contains instructions resolving the version field.
- Kernel baseline includes Exynos ION and Mali T83x support, but Android 10 userspace compatibility is not demonstrated.

## Third-party same-model reference

Public source inspected: `ancalina/android_device_samsung_matisse10wifikx`, commit `9c9a322075664b8ae03edec4c65c00374708f5a4`. It advertises LineageOS 22.1 / Android 15 for SM-T536. It is a reference only; no third-party ROM binary was installed or validated.

Useful implementation clues in that Android 15 tree:
- Declares a 64-bit primary userspace plus 32-bit secondary ABI, while stock AVG5 itself is 32-bit. This may be a deliberate compatibility arrangement, but must be proven against each copied blob and dependency.
- Declares Composer 2.1, allocator 2.0 and mapper 2.1 services, plus `libhwc2on1adapter`.
- Adds device-specific `t536_gralloc_exynos5` and `t536_libGLES_mali` packages, and retains `libion`.
- Its product makefile points at Samsung Exynos BSP, Qualcomm WLAN support, camera/audio/GNSS/sensor services, and a large set of vendor firmware and blobs.
- Its BoardConfig declares boot/system/userdata/cache sizes and boot-image/DTB construction values. These are third-party build values, not verified partition facts for this project.
- Its Wi-Fi module path is `/vendor/lib/modules/wlan.ko`, while the exact AVG5 inventory contains `qca_cld_wlan.ko` and the boot ramdisk contains `cnss_sdio.ko`. This discrepancy must be resolved rather than copied.
- Its audio, camera, GNSS, sensor, memory, and SELinux configuration has not been validated against AVG5 or Android 10.

## Do not copy these values blindly

1. The reference partition sizes, boot base/offsets, DTB tool and recovery layout are not confirmed against the exact device PIT and AVG5 boot image.
2. The reference kernel branch/defconfig differs from the exact stock kernel source pinned by this project.
3. Android 15-specific framework patches, HAL service versions, package lists, and SELinux rules are not automatically suitable for Android 10.
4. Its 64-bit primary ABI is not the same as the stock 32-bit userspace. A 64-bit build must be a deliberate compatibility choice, not an assumption.
5. Its Wi-Fi module naming/path conflicts with the currently inventoried stock module set.
6. The advertised external ROM download and real-device boot behavior have not been independently verified.

## Required gates before a first Android 10 build

- Resolve HWC minor version from ARM disassembly or another trustworthy source.
- Map exact gralloc/mapper/allocator interfaces and ION ioctl/heap behavior against Android 10.
- Confirm EGL/GLES and Exynos private-library dependency closure.
- Decide 32-bit vs 64-bit primary userspace based on exact blob ABI and framework requirements.
- Reconcile Wi-Fi and Bluetooth hardware/driver paths against kernel source, stock ramdisk and system modules.
- Resolve touchscreen controller/regulator wiring and select correct board-revision DTB.
- Build Android 10 device configuration, init/fstab, VINTF manifest/matrix, sepolicy and vendor integration.
- Adapt and build the exact-device kernel for Android 10; enforce SELinux.
- Parse the exact PIT and verify all partition boundaries and image-fit limits.
- Establish a verified stock restore procedure before any on-device test.

## Current safety state

No tablet partition, bootloader, recovery, or firmware has been changed. No Android 10 boot image, recovery, OTA, or installable ROM has been produced. This repository remains research/scaffold material only.


## HWC audit result from completed artifact — 2026-12-21

Downloaded and inspected the completed artifact from workflow run `50795190821` (artifact `17433659971`). The HWC report confirms:
- ELF32 little-endian ARM shared object.
- HWC1 device callback exports, including `exynos5_open`, `exynos5_prepare`, `exynos5_set`, `exynos5_registerProcs`, `exynos5_query`, `exynos5_eventControl`, and `exynos5_getDisplayConfigs`.
- The module imports Android's `hwcHasApiVersion(const hwc_composer_device_1*, uint32_t)`.
- It depends on Exynos-specific display/resource-manager classes and Android `String8`.

Important limitation: this artifact still contains only an ELF format header under the disassembly heading; no ARM instructions were emitted. Therefore the exact HWC API minor version remains unknown. The corrected workflow version now installs `binutils-arm-linux-gnueabi` and records section headers and ARM disassembly, but its latest run (`50795721079`) was still in progress when this note was written. Do not claim HWC1.1+ support until the actual version assignment is identified.

This confirms the legacy HWC1 architecture but does not prove Android 10 adapter acceptance. Gralloc/mapper, ION, Mali EGL/GLES and Exynos private dependencies remain separate blockers.
