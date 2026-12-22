# SM-T536 Android 10 HAL / VINTF interface dependency matrix

Date: 2026-12-22

## Scope and evidence labels

Read-only compatibility planning for SM-T536 (matisse10wifikx, Exynos7870),
targeting Android 10 / LineageOS 17.1.

- AVG5 fact: derived from the preserved exact-model AVG5 system-image ELF
  audit and earlier static HAL inventory.
- Android 10 reference: interface patterns visible in Android 10-era
  AOSP/LineageOS reference manifests or source. Not proof that target blobs
  implement the same interface.
- Unknown: requires exact blob metadata, source inspection, build-time VINTF
  checks, or runtime testing.

No proprietary binaries were copied, no device configuration was activated,
and no device-side operation or ROM build was performed.

## Interface dependency matrix

| Subsystem | AVG5 evidence | Android 10 interface / service consideration | Status and safe next check |
|---|---|---|---|
| Graphics allocator | AVG5: 32-bit ARM gralloc/ION-related vendor objects are present. | Android 10 references use graphics.allocator HIDL, commonly 2.0. Mapper is separate; Android 10 reference manifests can use mapper 2.0 passthrough. | Unknown: exact gralloc exports, mapper ABI, allocator service and ION handle compatibility. Do not infer mapper version from filenames. |
| Hardware composer | AVG5: vendor HWC object is ELF32 ARM. | Android 10 reference manifests use composer HIDL 2.1. AOSP provides hwc2on1adapter and hwc2onfbadapter components, but their existence does not prove a legacy module is compatible. | High risk: determine HWC1/HWC2 module API, display configs, fences and framebuffer path. Adapter is only a candidate after API inspection and integration tests. |
| GPU / EGL | AVG5: Mali/T83x and graphics dependencies are present; GPU-related objects are ELF32 ARM. | Android framework consumes EGL/GLES and gralloc; a VINTF declaration alone does not solve this stack. | Unknown: exact EGL/GLES exports, kernel driver compatibility, ION interfaces, linker namespaces and buffer sharing. Keep kernel and userspace driver stack matched. |
| Audio | AVG5: audio HAL objects are ELF32 ARM; RT5659 kernel support exists in target kernel source. | Android 10 references commonly declare audio and audio.effect HIDL 5.0. | Unknown: whether AVG5 is legacy audio.primary or already HIDLized; wrapper path, mixer paths, use-case XML, effects, routing and suspend/resume require inspection. |
| Sensors | AVG5: sensors HAL object is ELF32 ARM; K2HH accelerometer is in target DTS. | Android 10 references use sensors HIDL 1.0. | Unknown: legacy Sensors HAL API, poll/event behavior, sensor list, batching and flush. HIDL version is not the same as legacy module API version. |
| Power | AVG5: power HAL object is ELF32 ARM. | Android 10 references show power HIDL versions varying by device; an Android 10 GSI reference includes 1.1 and other device manifests use later revisions. | Unknown: blob interface and hint set. Do not copy a version from another device manifest. |
| Lights | Exact AVG5 lights HAL metadata is not separately resolved in the retained audit. | Android 10-era manifests commonly declare light HIDL 2.0. | Unknown: identify module, legacy API, notification/backlight behavior and whether framework fallback is sufficient. |
| Bluetooth | AVG5: Bluetooth HAL object is ELF32 ARM; APF4 reference init has a vendor Bluetooth transport/filter path. | Android 10 references use bluetooth HIDL 1.0; Bluetooth audio is separate and optional. | Unknown: HCI transport, vendor library ABI, firmware and init requirements. APF4 transport settings remain reference-only. |
| Wi-Fi | AVG5: WLAN firmware/config and AArch64 qca_cld_wlan.ko candidate identified; kernel ABI mismatch remains a blocker. | Android 10 references use wifi HIDL plus separate supplicant and optional hostapd interfaces; versions vary. | Blocked: do not load stock AArch64 module into candidate kernel without exact vermagic/symbol/config match. Determine legacy HAL vs HIDL wrapper, CNSS SDIO, firmware and supplicant contract. |
| GNSS / GPS | AVG5: GPS HAL object is ELF32 ARM; location-related dependency names need exact path resolution. | Android 10 uses GNSS HIDL; reference manifests commonly declare 1.0 or later. | Unknown: Wi-Fi model; confirm actual GNSS hardware and location behavior. Old gpsd init entry is not proof of a complete Android 10 GNSS HAL. |
| Camera | AVG5: camera HAL object is ELF32 ARM; target DTS contains SR544/SR259 sensor nodes. | Android 10 camera provider references commonly use HIDL 2.4. | Low priority / unresolved: legacy camera HAL compatibility, provider wrapper, calibration and metadata unknown. Camera can be deferred; do not remove drivers before core stability. |
| Health / charging | SM5703 PMIC/fuel-gauge/charger nodes are in target DTS; no Android 10 health service validation exists. | Android 10 references may declare health HIDL 2.0; older charger paths vary. | Unknown / safety-critical: battery status, charging, shutdown thresholds and thermal reporting must be validated before device tests. |
| Thermal | Kernel thermal support and userspace service mapping have not been proven together. | Android 10 references commonly declare thermal HIDL 1.0. | Unknown: inspect thermal zones, cooling devices, units and service implementation. Do not ship a fake thermal service. |
| Memtrack | AVG5 ELF inventory includes a memtrack HAL object. | Android 10 references commonly use memtrack HIDL 1.0. | Unknown: verify interface generation and dependencies; nonessential to initial display bring-up. |
| Keymaster / Gatekeeper | AVG5: security HAL objects exist in ELF audit. | Android 10 security interfaces depend on device-specific secure hardware integration. | Quarantined: do not blindly copy security, key provisioning, certificates, secure storage or TEE payloads. Separate security audit required. |

## VINTF and service registration rules

1. A VINTF manifest entry describes service interface/version/instance; it
   does not convert a legacy hw_get_module HAL into a HIDL service.
2. Determine actual module API and exported symbols before selecting a HIDL
   wrapper, passthrough implementation, adapter or replacement.
3. Device manifest, framework compatibility matrix, init declarations,
   VINTF fragments, SELinux policy and installed service binaries must agree.
   A syntactically valid manifest does not prove a service works.
4. Do not copy a complete manifest from another device. Android 10 goldfish
   ARM GSI and unrelated LineageOS manifests are comparison references only.
5. ELF class identifies process ABI, not HAL interface generation or
   service transport.
6. Security-sensitive HALs and provisioning data remain excluded from blind
   extraction or redistribution.

## Build and validation order

1. Inventory exact AVG5 HAL module names, ELF exports, SONAMEs, direct
   dependencies and module API generation.
2. Resolve candidate missing libraries by exact path, symlink and partition;
   basename-only mismatch is not a confirmed linker failure.
3. Map each selected legacy HAL to a supported Android 10 implementation:
   direct legacy module, HIDL wrapper, passthrough, adapter or replacement.
4. Create a minimal device VINTF manifest only after implementation and
   service binary selection.
5. Run VINTF compatibility checks and product package resolution against a
   pinned LineageOS 17.1 checkout.
6. Validate service registration before subsystem functional testing.
   Hardware tests remain blocked until safe trusted device access and a
   verified restore path exist.

## Reference sources

- Android 10 ARM GSI reference manifest:
  https://android.googlesource.com/device/generic/goldfish/+/refs/heads/android10-gsi/manifest-arm.xml
- Android 10-era LineageOS 17.1 example manifest (different Qualcomm device):
  https://github.com/LineageOS/android_device_realme_RMX1801/blob/lineage-17.1/manifest.xml
- AOSP graphics composer 2.1 service build definition, including adapter
  components in service dependencies:
  https://android.googlesource.com/platform/hardware/interfaces/+/main/graphics/composer/2.1/default/Android.bp
- Android documentation: composer AIDL is introduced from Android 13;
  Android 10 belongs to the earlier HIDL generation:
  https://source.android.com/docs/core/graphics/aidl-hwc

## Result

This stage defines Android 10 interface questions and a subsystem test order.
It does not establish that AVG5 vendor HALs are Android 10 compatible.
Graphics/HWC, audio, Wi-Fi, health/charging, thermal and security remain
major unresolved integration risks.

No active product files were created or enabled. No vendor blobs were copied.
No ROM build or tablet-side operation was performed.
