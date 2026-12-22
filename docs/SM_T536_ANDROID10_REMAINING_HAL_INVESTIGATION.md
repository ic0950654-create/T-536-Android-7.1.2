# SM-T536 AVG5 remaining HAL compatibility and API investigation

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos 7870 / KOO / T536KXU1AVG5
Scope: exact-AVG5 preserved system audit metadata plus LineageOS 17.1 HIDL wrapper source inspection. Static research only.

## Evidence re-opened

Exact AVG5 system audit:
- Workflow run: `50805191248`
- Artifact: `sm-t536-avg5-system-audit`, ID `17438534170`
- Artifact digest: `sha256:dd7c4f9332b83a70d622827b7000a63d425401306015243830f57945c0fe5c69`
- Exact system image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`
- Audit report contains ELF metadata for 543 objects and focused gralloc/HWC reports. It does not contain raw proprietary ELF payloads or data-section dumps for every HAL.

Android source inspected from LineageOS 17.1 `android_hardware_interfaces`:
- Audio core all-versions default implementation (`DevicesFactory.cpp`, `Device.cpp`, `PrimaryDevice.cpp`, `StreamOut.cpp`, `Android.bp`)
- GNSS 1.0 default service and implementation
- Bluetooth 1.0 default service
- Camera provider 2.4 default service
- Lights 2.0 default service and implementation
- Memtrack 1.0 default service and implementation
- Previously audited allocator 2.0, composer 2.1, sensors 1.0 and audio HIDL layout.

## Confirmed exact AVG5 module metadata

| Module | Confirmed metadata | Meaning |
|---|---|---|
| `gralloc.exynos5.so` | module API 0.2; common HAL field 0.0 | Direct decode from HMI/data bytes |
| `hwcomposer.exynos5.so` | module API 0.1; common HAL field 1.0 | Direct decode from HMI/data bytes |
| HWC device family | HWC1 | Exported functions use `hwc_composer_device_1`, `hwc_display_contents_1`, `hwc_procs`, HWC1 callbacks |
| HWC opened device version | Not established | Retained analysis has no unambiguous decoded value from the opened device structure |

The HWC module API value 0.1 is not the HWC device API version. The common HAL field 1.0 is not the device API version either. The stock HWC1 family is confirmed; the exact device version is not.

## Remaining exact AVG5 API-version status

The following are **unknown**, not presumed compatible:

| AVG5 module | Existing evidence | Missing evidence / gate |
|---|---|---|
| `sensors.universal7870.so` | ELF32 ARM; direct dependencies recorded | Exact `hw_module_t.module_api_version` and opened `sensors_poll_device_t.version` unavailable. Android 10 Sensors 1.0 wrapper explicitly requires legacy device API >= 1.3. This remains a hard blocker. |
| `audio.primary.universal7870.so` | ELF32 ARM; Samsung audio/tinyalsa/tinycompress/audioroute dependencies recorded | Module API and `audio_hw_device_t.common.version` unavailable. Must verify legacy audio open contract, stream methods, effects and policy before selecting HIDL 5.0. |
| `power.exynos5.so` | ELF32 ARM; dependency names recorded | Module API and power device interface version unavailable. Need exact supported legacy callbacks and whether Android 10 power HIDL wrapper maps them correctly. |
| `gps.default.so` | ELF32 ARM; GPS HAL object and location dependency candidates recorded | Exact module/device API and GPS interface version unavailable. Need exact location-library paths, symlinks and callback support before GNSS 1.0 wrapper selection. |
| `bluetooth.default.so` / `libbt-vendor.so` | ELF32 ARM; Samsung helper dependencies recorded | Exact Bluetooth HAL module API and transport contract unavailable. HIDL Bluetooth 1.0 service alone does not prove controller transport works. |
| `camera.universal7870.so` | ELF32 ARM; Exynos camera/ION/JPEG dependencies recorded | Exact camera module API and camera device API generations unavailable. Camera is low priority but shared dependencies must remain until proven removable. |
| `memtrack.exynos5.so` | ELF32 ARM; memtrack HAL object and dependencies recorded | Exact module API metadata unavailable. Android 10 Memtrack 1.0 passthrough calls `hw_get_module(MEMTRACK_HARDWARE_MODULE_ID)`, then legacy `memtrack_module_t::init/getMemory`; callback/data behavior must be checked. |
| `lights` | Inventory lists only `lights.goldfish.so`, no device-specific lights module | Do not ship emulator goldfish lights as target HAL. Need establish whether the device has a supported lights implementation or whether a small target-specific implementation is required. |
| `thermal` / `health` | No exact target thermal or health module identified in audited `lib/hw` inventory | Do not declare a passthrough service without a provider. Need determine whether kernel sysfs/thermal-zone and charging data can support a target implementation. |
| `vibrator` | Inventory has `vibrator.default.so` and emulator goldfish module; no Exynos-specific vibrator module identified | Determine whether default is a functional generic implementation or stub, and confirm kernel vibrator interface before selecting it. |

## Android 10 wrapper source findings and implications

### Audio

The Android 10 default audio implementation is a real legacy adapter, not an automatic conversion based on HIDL declarations:
- `DevicesFactory.cpp` uses `hw_get_module_by_class(AUDIO_HARDWARE_MODULE_ID, moduleName, ...)`.
- It then calls `audio_hw_device_open()` and wraps the resulting `audio_hw_device_t`.
- The default implementation calls legacy methods such as `init_check`, `set_mic_mute`, `get_input_buffer_size`, `open_output_stream`, stream `write`, latency and presentation-position callbacks.
- The build defines separate implementation libraries for Audio HIDL 2.0, 4.0 and 5.0 over shared adapter source.

Implication: the target audio blob may be a candidate for a HIDL wrapper only after its module/device version and required function pointers are verified. The existence of HIDL 5.0 source does not prove compatibility. Samsung effects, audio policy, RIL-related libraries and route configuration are additional integration gates.

### GNSS

The Android 10 GNSS 1.0 default service initializes `/dev/vndbinder` and starts the passthrough service. Its implementation wraps a legacy `gps_device_t`, obtains the legacy GPS interface and translates legacy callbacks (location, status, SV, NMEA, capabilities, wakelocks, thread creation and system information) to HIDL callbacks.

Implication: the AVG5 `gps.default.so` name and ELF dependencies are not sufficient. The exact GPS module/device API, callback struct size/fields, and required Qualcomm/IZat libraries must be checked. The seven candidate unresolved dependency names from the previous audit remain path-resolution candidates, not confirmed loader failures.

### Bluetooth

The Android 10 Bluetooth 1.0 service is a passthrough HIDL service with a five-thread pool. This service only establishes the HIDL-side process entry point. It does not validate Samsung's vendor library, controller transport, firmware/configuration, UART/SDIO wiring, permissions or coexistence behavior.

Implication: retain the stock Bluetooth and radio-related inventory for offline mapping. Do not transplant a different device's vendor transport configuration or firmware.

### Camera

The Android 10 Camera Provider 2.4 service is a passthrough provider service and initializes `/dev/vndbinder`. This does not itself adapt arbitrary camera blobs. The legacy camera module must expose the provider-compatible legacy camera interface and all Exynos camera dependencies must resolve.

Implication: camera remains low priority per project requirements, but its binary and shared Exynos dependencies are not removed from the audit set. No camera service should be declared until its exact provider path is validated.

### Lights

The Android 10 Lights 2.0 default implementation loads `LIGHTS_HARDWARE_MODULE_ID`, opens each named logical light and calls the legacy `set_light` callback. The audited AVG5 system inventory has only `lights.goldfish.so`, an emulator-named module, and no target-specific Exynos/Samsung lights module.

Implication: do not package the goldfish module as the tablet's lights HAL. A target implementation or further evidence from another exact partition/source is needed.

### Memtrack

The Android 10 Memtrack 1.0 passthrough loads `MEMTRACK_HARDWARE_MODULE_ID`, then calls the legacy `memtrack_module_t` interface, including `init` and `getMemory`. The target object exists as `memtrack.exynos5.so`, but its version and runtime data behavior are not present in the retained report.

Implication: plausible wrapper candidate, not validated. GPU/ION accounting and record flags need exact source/binary/runtime validation.

### Power, health and thermal

The exact target has a `power.exynos5.so` candidate, but no confirmed API version. The reviewed paths did not yield an exact target-specific thermal or health HAL module in the audited hardware-module inventory.

Implication: do not infer Android 10 Power/Health/Thermal service availability from kernel support or from the presence of battery sysfs nodes. Inspect the kernel's thermal zones, charger/fuel-gauge drivers, sysfs permissions and the matching Android 10 service implementation before authoring any manifest or init entries.

## Additional observations from the exact AVG5 inventory

- The audited module set is predominantly ELF32 ARM; this supports keeping 32-bit primary userspace as the initial test direction, not as final proof of complete ABI closure.
- The exact device module inventory contains target-specific gralloc, HWC, sensors, audio, GPS, camera, power and memtrack objects.
- No target-specific lights module was identified; the only lights object in the `lib/hw` inventory is emulator-named `lights.goldfish.so`.
- No target-specific thermal or health module was identified in the audited hardware-module path list.
- The generic `vibrator.default.so` exists, but the inventory does not prove that it drives this tablet's vibrator hardware.
- The previous seven candidate unresolved dependency names remain unresolved until exact path/symlink/partition closure is available. Do not convert them into definite missing-library claims.
- Security modules and provisioning data remain quarantined; do not copy Gatekeeper/Keystore/Trustonic/MobiCore or secure-storage identifiers into a provisional vendor set.

## Overall result

Completed as far as the preserved metadata and public Android 10 source allow:
- Gralloc module API 0.2 confirmed.
- HWC module API 0.1 and common HAL field 1.0 confirmed; HWC1 family confirmed.
- Audio, Sensors, Power, GNSS, Bluetooth, Camera and Memtrack exact module/device API versions remain unknown because the retained artifact lacks their raw module data/structure fields.
- Sensors >= 1.3 remains a hard unresolved wrapper prerequisite.
- Target-specific Lights, Thermal and Health providers are not established by the audited inventory.
- Audio/GNSS/Bluetooth/Camera/Memtrack generic wrapper source paths and legacy callback contracts have been mapped.

No proprietary payload was committed. No device tree, VINTF manifest, init service, SELinux rule, product package or boot image was created/activated. No ROM was built, and no tablet operation or flashing occurred.

## Next evidence gate

The remaining exact API-version work cannot be truthfully completed from ELF class, SONAME, dependency names or symbol names alone. It requires either:
1. a permitted local copy of the exact AVG5 HAL ELF files for read-only `.data`/relocation/disassembly analysis, or
2. an expanded audit artifact containing the relevant HMI data sections and opened device-version assignments for each HAL.

After that, the next independent gates are exact vendor dependency closure, lights/thermal/health provider design, and runtime validation. Keep the Android 10 ROM build blocked until those gates are met.
