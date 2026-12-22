# SM-T536 AVG5 legacy HAL module API metadata audit

Date: 2026-12-22
Target: Samsung SM-T536 / matisse10wifikx / KOO / T536KXU1AVG5

## Evidence source

Re-opened the preserved exact-AVG5 system audit artifact:
- Workflow run: `50805191248`
- Artifact: `sm-t536-avg5-system-audit` (ID `17438534170`)
- Artifact SHA-256: `dd7c4f9332b83a70d622827b7000a63d425401306015243830f57945c0fe5c69`
- System image SHA-256 recorded in the report: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`

The artifact is a metadata-only report. It contains ELF metadata and selected section/symbol/disassembly reports, not the proprietary shared-object payloads. The relevant extra reports are `gralloc-module-metadata.txt` and `hwc-static-analysis.txt`. No proprietary binary was added to the repository.

## How the module versions were decoded

The LineageOS 17.1 `hardware.h` definition lays out the 32-bit `hw_module_t` prefix as:
- 32-bit tag
- 16-bit `module_api_version`
- 16-bit `hal_api_version`
- followed by pointers to module ID/name/author/methods/DSO.

The tag bytes in both dumps are `54 4d 57 48`, which decode little-endian to `HARDWARE_MODULE_TAG` (`HWMT`). The next two 16-bit fields can therefore be read from the section bytes. API versions use Android's major/minor encoding; e.g. bytes `02 00` mean `0x0002` = API 0.2, not 2.0.

## Confirmed module metadata

| AVG5 module | module_api_version | hal_api_version | Additional evidence | Confidence |
|---|---:|---:|---|---|
| `lib/hw/gralloc.exynos5.so` | 0.2 (`0x0002`) | 0.0 (`0x0000`) | HMI symbol at 0x7004; data bytes at 0x7004 begin `54 4d 57 48 02 00 00 00` | Direct field decode |
| `lib/hw/hwcomposer.exynos5.so` | 0.1 (`0x0001`) | 1.0 (`0x0100`) | HMI symbol at 0x8008; bytes begin `54 4d 57 48 01 00 00 01` | Direct field decode |

Important distinction: `module_api_version` is the derived module's own interface version. `hal_api_version` versions the common `hw_module_t`/HAL structures; it is not the HWC device API version. Do not confuse either field with the `hw_device_t.version` populated when the module opens a device.

## Composer generation evidence

The AVG5 HWC exports functions with HWC1-era types and callbacks, including:
- `exynos5_open(const hw_module_t*, ..., hw_device_t**)`
- `exynos5_prepare(hwc_composer_device_1*, ..., hwc_display_contents_1**)`
- `exynos5_set(hwc_composer_device_1*, ..., hwc_display_contents_1**)`
- `exynos5_registerProcs(hwc_composer_device_1*, hwc_procs const*)`
- HWC1 display/event/power callbacks and `exynos5_hwc_composer_device_1_t`.

This is strong static evidence that the stock composer is an HWC1 implementation, not a native HWC2 module. The precise `hw_device_t.version` returned at open was not conclusively decoded from the retained report. Therefore, do not claim an exact HWC device API minor version yet. Android 10 Composer 2.1 passthrough may only be considered through a verified HWC1 adapter path; adapter presence alone is not proof of compatibility.

## Still unresolved

The retained artifact does not include a raw data-section dump for these modules, so their `hw_module_t` version fields cannot be read from the available evidence:
- `lib/hw/sensors.universal7870.so`
- `lib/hw/audio.primary.universal7870.so`
- `lib/hw/power.exynos5.so`
- `lib/hw/gps.default.so`
- `lib/hw/bluetooth.default.so`
- `lib/hw/camera.universal7870.so`
- `lib/hw/memtrack.exynos5.so`

In particular, the Sensors device API version required by Android 10's default Sensors 1.0 wrapper (minimum 1.3) remains unknown. ELF class, SONAME, dependency list, or the mere presence of an `HMI` symbol cannot establish that version. Audio's legacy module API is also unresolved.

## Result and next gate

- Gralloc legacy module API: confirmed 0.2.
- Composer module metadata: module API 0.1; common HAL structure field 1.0.
- Composer implementation family: HWC1 confirmed from exported type/signature evidence; exact opened device API version remains unresolved.
- Sensors/audio and other listed HAL versions: unknown, not guessed.
- No device configuration, VINTF, init, SELinux, vendor payload, build, flash or tablet operation was changed/performed.

Next evidence gate: obtain a permitted local copy of the exact AVG5 HAL ELF files (or an audit artifact that includes their relevant `.data`/relocation metadata) and decode each module's `hw_module_t` prefix plus device API version where applicable. Until then, the Android 10 sensors wrapper compatibility gate remains blocked.
