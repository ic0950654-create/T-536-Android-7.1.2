# SM-T536 AVG5 Stock System Image / ABI Audit

## Scope and source

Host-side review of the read-only system-image audit artifact for Samsung SM-T536 KOO AVG5. The audit contains paths, hashes, and ELF metadata; proprietary binary payloads are not redistributed. No device was connected or changed.

- Firmware: `T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`
- GitHub Actions artifact: `sm-t536-avg5-system-audit`
- Artifact ID: `17438534170`
- Workflow run: `50805191248`
- Image format: Android sparse image v1.0
- Expanded image size: 768,000 × 4096 = 3,145,728,000 bytes (about 2.93 GiB); this is the image's expanded size, not proof of the physical partition size.
- System image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`
- Mount status in audit: read-only.

## Confirmed stock Android ABI

Stock `build.prop` reports:

- Android 6.0.1 / SDK 23.
- `ro.product.cpu.abi=armeabi-v7a`
- `ro.product.cpu.abilist=armeabi-v7a,armeabi`

The audited target HALs and sampled native libraries under `/system/lib` are ELF32 ARM. Combined with the boot ramdisk's `ro.zygote=zygote32`, this confirms the stock Android userspace is 32-bit ARM even though the stock kernel image is ARM64.

**Porting consequence:** preserve a 32-bit ARM userspace compatibility path as the evidence-based baseline. Do not switch to a 64-bit-only userspace or assume 64-bit vendor HAL compatibility merely because the kernel is ARM64. Any mixed-ABI Android 10 design needs explicit build-system and linker validation.

## Target HAL inventory from stock system

Target-specific modules identified under `/system/lib/hw` include:

- `audio.primary.universal7870.so`
- `camera.universal7870.so`
- `gralloc.exynos5.so`
- `hwcomposer.exynos5.so`
- `memtrack.exynos5.so`
- `power.exynos5.so`
- `sensors.universal7870.so`

Other discovered modules include `gps.default.so`, `bluetooth.default.so`, and `vibrator.default.so`. These names alone do not prove hardware functionality or Android 10 compatibility.

Notable gaps in the audited stock `/system/lib/hw` inventory:

- Only `lights.goldfish.so` was identified; no target-specific lights HAL was found.
- No target-specific thermal or health HAL module was identified.

The absence in this inventory is not proof that the hardware has no corresponding function; it means a suitable target provider has not been identified here.

## Dependency findings

- `audio.primary.universal7870.so` is ELF32 ARM and depends on TinyALSA/TinyCompress, audio utility/routing libraries, Samsung audio processing libraries, and Samsung RIL-related libraries (including `libsecril-client.so` and `libaudio-ril.so`). These dependencies need a deliberate Android 10 closure review; do not copy the HAL alone.
- `camera.universal7870.so` is ELF32 ARM and depends on Exynos camera/utility, V4L2, JPEG, CSC, ION, and camera metadata libraries. Camera is low priority for the user's intended use, but its dependencies should not be deleted until shared-library and framework dependencies are checked.
- `sensors.universal7870.so` is ELF32 ARM. This inventory does not establish its exact legacy Sensors HAL device API version.
- `gralloc.exynos5.so` and `hwcomposer.exynos5.so` are ELF32 ARM. The separate module metadata audit identifies gralloc module API 0.2 and an HWC1-family module; exact runtime buffer compatibility remains unproven.
- The dependency report is a static ELF inventory, not a runtime linker test. A listed dependency is not automatically a confirmed Android 10 loader failure.

## Porting implications

1. A 32-bit ARM vendor/HAL compatibility strategy is mandatory to evaluate early; the stock kernel architecture alone is misleading.
2. The stock vendor implementation is largely located under the system image's `/system/lib` and `/system/lib/hw` paths. The Android 10 product layout must account for legacy vendor blobs and their linker namespaces.
3. The audio HAL has a wide Samsung-specific dependency chain. It is a higher-risk integration area than a simple HAL copy.
4. Lights, thermal, and health providers remain implementation gaps based on the audited inventory.
5. Since this is a Wi-Fi-only SM-T536, GPS and cellular-related dependencies should be classified by actual board usage before inclusion; their presence in the stock image does not make them mandatory for the intended ROM.
6. No proprietary binary files are included in this report or artifact; only inventory and hashes are retained.

## Still unresolved

- Exact Android 10 vendor partition / system-as-root layout and linker namespace design.
- Exact API versions and runtime compatibility of sensors, audio, power, GPS, Bluetooth, and other legacy HALs.
- Complete dependency closure and licensing/redistribution decisions for proprietary blobs.
- Target lights, thermal, and health implementation.
- Full Android 10 build and runtime validation.

## Status

The stock system image and its 32-bit ARM ABI baseline have been audited. This is static evidence only. It does not create an active product configuration, proprietary vendor tree, Android 10 build, flashable ZIP, or runtime-tested ROM.
