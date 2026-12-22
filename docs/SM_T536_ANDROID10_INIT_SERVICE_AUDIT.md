# SM-T536 Android 10 init/service dependency audit

Date: 2026-12-22
Scope: static review of the public exact-model APF4 stock dump as a reference, plus existing AVG5 evidence. No tablet-side operations, no service activation, and no binary redistribution.

## Provenance boundary

The init files reviewed here come from the public exact-model `SM-T536 / matisse10wifikx` APF4 Android 6.0.1 dump:
`Exynos7870-labs/samsung_matisse10wifikx_dump`, branch
`matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`.

They are APF4 reference evidence, not the exact AVG5 ramdisk. Do not treat them as byte-identical to AVG5 or copy the old Android 6 init files wholesale into Android 10.

## Wi-Fi startup dependency chain

APF4 `init.samsungexynos7870.rc` imports `init.wifi.rc`.
The Wi-Fi rc:
- Creates Wi-Fi/DHCP runtime directories on `post-fs-data`.
- Loads `/lib/modules/cnss_sdio.ko` on the `boot` trigger.
- Sets `wifi.interface` to `wlan0`.
- Declares supplicant, DHCP, P2P, hostapd and manufacturing/test services.

This confirms a legacy CNSS SDIO module load path in the APF4 reference. It does not prove the module is compatible with the current candidate kernel or Android 10. Earlier AVG5 evidence also identified a QCA CLD WLAN module in the system image; the module, firmware, board data, regulator/GPIO, host-wake, kernel driver and Android Wi-Fi HAL must be treated as one chain. Do not transplant the APF4 module or start Wi-Fi services until exact AVG5 dependencies and ABI are resolved.

## Wi-Fi-only model / cellular services

The APF4 `init.rilcommon.rc` includes a `ro.radio.noril=yes` property handler that stops `ril-daemon`. In `init.samsungexynos7870.rc`, the corresponding property assignment is commented out.

The reference tree also contains baseband-related init files and modem-oriented service declarations. The target is a Wi-Fi model; do not enable RIL, modem boot, CP boot, AT distributor or carrier services merely because they exist in a shared Samsung init file. The final Android 10 product should omit cellular services unless exact-device evidence shows a real dependency. Avoid assuming a property alone is sufficient to disable every modem-related service.

## Security / provisioning services: do not port blindly

The APF4 init file includes references to RPMB, MobiCore, secure storage, parameter preparation and EFS. These interact with device security/provisioning state and privileged partitions. They are not generic Android startup requirements.

- Do not copy secure-storage, RPMB, MobiCore/TEE, keymaster, gatekeeper or provisioning daemons/configuration into the port without a supported Android 10 implementation and explicit security review.
- Never copy EFS contents, MAC identity files, calibration/provisioning state, secure-storage records, certificates or per-device secrets into the ROM repository.
- EFS must not be formatted or used as a test partition.
- Preserve only the generic hardware interfaces needed by validated Android 10 components; keep device identity and secrets out of source control.

## Init migration guidance

1. Use Android 10 / LineageOS 17.1 init service definitions and property triggers as the baseline.
2. Reconstruct only hardware-specific actions that are proven necessary: panel/display, touch, sensors, audio, Bluetooth, Wi-Fi, storage and power.
3. Replace legacy ownership/mode rules with Android 10 ueventd and SELinux policy; do not carry broad legacy permissions forward.
4. Remove obsolete Samsung factory/test services unless a documented user-facing feature requires them.
5. Do not mount debugfs or expose debug interfaces in production configuration by default.
6. Do not carry over `androidboot.selinux=disabled`; target must use enforcing SELinux with reviewed policy.
7. Treat service ordering as unresolved until Android 10 init import graph and actual module/HAL readiness are validated.

## Remaining evidence

- Exact AVG5 ramdisk init scripts and imports (APF4 is reference only).
- Exact AVG5 WLAN module, firmware, board-data and init ordering validation against the target kernel.
- Android 10 HAL service declarations and VINTF compatibility.
- SELinux enforcing policy for each retained service and sysfs/device node.
- Host-side init parser/build checks using the pinned LineageOS 17.1 source tree.
- Runtime tests for Wi-Fi, Bluetooth, sensors, audio, display, charging and suspend/resume.

## Result

The APF4 reference establishes a useful list of legacy hardware startup hooks and highlights Wi-Fi-only and security-service hazards. It does not supply an Android 10-ready init configuration. Keep the active device config uncreated until exact AVG5 dependencies and Android 10 service interfaces are validated.
