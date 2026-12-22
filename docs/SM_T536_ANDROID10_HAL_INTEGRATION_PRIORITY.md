# SM-T536 Android 10 HAL integration priority

Date: 2026-12-23  
Device: Samsung Galaxy Tab 4 SM-T536 / `matisse10wifikx` / Exynos7870  
Target: Android 10 / LineageOS 17.1

## Purpose and status

This is a staged engineering order based on the existing master closure matrix and HAL/VINTF dependency matrix. It is **not** a claim that every listed HAL is mandatory under Android 10 VINTF. Exact mandatory HAL requirements depend on the selected target FCM level, Android 10 branch, launch-device compatibility rules and actual service set; those are not yet finalized.

No active device configuration, HAL service, VINTF declaration, init rule or SELinux rule is created by this prioritization. No ROM build or device test is claimed.

## P0 — Build and boot foundation (hard blockers)

These gates precede HAL implementation:

1. Lock a fully resolved LineageOS 17.1 manifest and exact project revisions.
2. Obtain/verify the complete exact KOO AVG5 AP/vendor payload and reproducible extraction manifest.
3. Obtain trusted exact AVG5 PIT / authoritative partition map; determine first-stage mount and system-as-root design.
4. Prove physical board revision and selected DTB rather than treating rev03 as confirmed.
5. Complete Android 10 kernel adaptation, ABI and module compatibility.
6. Finalize ABI/vendor dependency closure and a real product/device/vendor tree.
7. Select the Android 10 target FCM and HAL service set based on actual implementations; only then author minimal VINTF manifests/matrices.
8. Author the exact Android 10 init service graph and SELinux enforcing policy.
9. Preserve a complete trusted stock restore route before any device-side validation.

## P1 — Minimum usable device

| Subsystem | Why it comes early | Evidence / remaining gate |
|---|---|---|
| Display / GPU / allocator / composer | A usable UI and stable composition depend on a matched kernel/userspace graphics stack. | Gralloc API 0.2 and HWC1 family known; exact HWC version, EGL/GLES/ION closure, buffer/fence compatibility and runtime unknown. |
| Touchscreen / input | Required for practical UI interaction. | FTS7 property names/source investigated; Android input mapping, permissions and runtime still need validation. |
| Storage / vold / encryption | Required for reliable boot, user data and package installation. | Exact partition map, first-stage fstab and Android 10 encryption design unresolved; stock `encryptable=footer` is not accepted as a complete Android 10 design. |
| Health / battery / charging | Battery reporting and safe charging/shutdown are safety-critical. | SM5703 source path known; Health HAL 2.x/sysfs mapping, charger behavior and runtime thresholds unproven. |
| Thermal | Prevents unsafe thermal behavior and incorrect throttling. | TMU/kernel source path known; Android 10 Thermal HAL 2.0 provider, zones, units, trip/cooling map and runtime unproven. |
| Wi-Fi | Core connectivity for this Wi-Fi-only tablet. | CNSS SDIO wiring/source properties known; stock QCA module is AArch64 with 3.18.14 vermagic; exact kernel ABI, firmware/NVRAM, HAL and runtime unresolved. |
| Audio | Core device functionality; Android 10 requires XML audio policy rather than legacy `audio_policy.conf`. | RT5659 machine path best-supported; exact mixer XML/routes, HAL ABI and XML policy migration incomplete. |

These P1 rows describe engineering priority, not a claim that every subsystem is required to reach the Android home screen. Health and thermal must be treated as safety gates before sustained runtime testing.

## P1b — Basic platform completeness

| Subsystem | Planned treatment | Remaining gate |
|---|---|---|
| Sensors | Start with proven sensor types and Android 10 HIDL 1.0 passthrough candidate for the legacy module. | Exact module API, event behavior, sensor list, calibration and runtime. Do not invent sensors. |
| Power | Integrate only after exact API/hint behavior is identified. | `power.exynos5.so` exists; API/version and hint set unknown. |
| Bluetooth | Support QCA6174 only after transport and firmware chain is established. | HCI attach, UART configuration, firmware/NVM pair, address and vendor HAL dependency closure unknown. |
| Lights / backlight | Implement only verified display backlight behavior; notification LED is not established. | Exact backlight sysfs node, permissions, max brightness/curve and provider unknown. |

## P2 — Feature-dependent / safely deferred

| Subsystem | Decision |
|---|---|
| Media codecs | Needed for hardware-accelerated media features; complete OMX/C2 libraries, XML, firmware and dependencies remain unconfirmed. Defer until core boot/UI/network/audio path is stable; assess software fallback separately. |
| Camera | User priority is low and exact camera provider/API/config/runtime are unresolved. Retain dependencies and drivers; defer camera provider work. |
| DRM / Widevine | Protected playback is optional; TEE/OEMCrypto/trust chain and provisioning are unproven. Never copy or manipulate security keys/provisioning. |
| Memtrack | Useful accounting/diagnostics but not a first boot/UI gate; raw module/API/accounting remain unverified. |
| GNSS / GPS | User does not use GPS. Explicitly deferred; not a base OS blocker absent a proven dependency. |

## Out of scope for current product

- **NFC:** no target controller, driver, DT node or provider evidence. Do not advertise NFC.
- **Cellular telephony:** SM-T536 is Wi-Fi-only; modem/SIM/RIL/IMS/carrier stack is out of scope. Preserve RIL-named audio libraries until their actual audio dependency role is resolved.

## Execution order

P0 evidence and source gates → graphics/input/mount architecture → health/thermal safety mapping → Wi-Fi/audio → sensors/power/lights/Bluetooth → optional media/camera/DRM/memtrack/GNSS.

Do not implement a service by adding a manifest line alone. Each HAL must have a verified implementation, dependency closure, service instance, init declaration, VINTF declaration (when applicable), SELinux contexts/policy and a later runtime validation plan.

## Current overall result

**NOT BUILDABLE / NOT FLASHABLE.** The kernel-only compile is a useful prerequisite but not an Android 10 ROM. Exact PIT/partition map, complete AVG5 vendor payload, board/DTB proof, resolved LineageOS 17.1 source revisions, active device/vendor implementation, Android 10 kernel integration and trusted restore route remain blockers.

No ADB command, tablet operation, bootloader unlock, wipe, repartition, recovery replacement or flash is authorized by this document.
