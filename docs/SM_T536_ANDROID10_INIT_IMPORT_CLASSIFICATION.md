# SM-T536 APF4 init import and service classification

Date: 2026-12-22
Reference only: public exact-model APF4 Android 6.0.1 dump, not AVG5.
No services were copied, enabled, or executed.

## Import graph observed

The APF4 `init.samsungexynos7870.rc` imports:
- `init.samsungexynos7870.usb.rc`
- `init.baseband.rc`
- `init.wifi.rc`
- `init.fac.rc`
- `init.remove_recovery.rc`

This means the common Samsung init file is not a self-contained hardware configuration. The imported files must be audited individually before any Android 10 migration. In particular, the existence of a baseband import in a shared Exynos init file is not evidence that a Wi-Fi-only SM-T536 should start cellular services.

## Service and trigger inventory from the common init file

| Item | APF4 behavior observed | Android 10 port decision |
|---|---|---|
| `argos-daemon` | Starts as system user; groups system/radio | Unknown proprietary dependency; defer until purpose and exact binary dependency closure are proven |
| `start_hci_filter` / `wcnss_filter` | Triggered by `wc_transport.start_hci` property | Bluetooth transport-specific; validate controller/transport and Android 10 Bluetooth HAL before retaining |
| `rpmbd` | Starts in main class with drmrpc group | Security/provisioning-sensitive; do not port without exact need and supported secure implementation |
| `VC-daemon` / `vcd` | Starts in main class | Purpose and vendor dependencies unresolved; defer |
| `fuse_sdcard`, `fuse_usb1` | Legacy sdcard FUSE services | Android 10 storage/vold architecture differs; do not copy legacy service declarations |
| `IPSecService` | Legacy IPsec daemon | Retain only if Android 10 framework integration and binary dependencies are proven |
| `gpsd` | Starts with `/system/etc/gps.xml` | GPS candidate only; confirm exact GPS HAL/service model and location stack before enabling |
| `umount_service` | Legacy preload unmount helper | Preload partition is not yet proven required; defer |
| `prepare_param` | Runs helper against PARAM with explicit SELinux domain | Device-specific provisioning; do not port without source review and security policy |
| `secure_storage` | Property-triggered secure storage daemon | Security/provisioning-sensitive; exclude unless Android 10 secure-storage support is proven |
| charger-mode mounts | Mount SYSTEM and EFS in charger mode | Rebuild using Android 10 boot-mode design; do not copy old mount commands |
| debugfs/tracing | Debugfs mounted and permissions adjusted in boot trigger | Do not expose debug interfaces by default in production |

## Wi-Fi and Bluetooth ordering

- Wi-Fi import declares a CNSS SDIO module load on the boot trigger and supplicant/DHCP/hostapd services.
- Bluetooth transport uses a property trigger to start/stop `wcnss_filter`.
- These are old Android 6 service declarations. Android 10 HAL/service ownership, init trigger timing, module loading, firmware availability and SELinux policy must be reconciled before writing replacement rc files.
- Do not start supplicant, hostapd, DHCP or Bluetooth filter services just because the old rc file declares them; Android 10 framework/HAL may own some of these processes.

## Required per-import follow-up

Before writing an Android 10 init graph, retrieve and inspect the exact APF4 imported files and compare them with AVG5:
1. USB gadget init
2. Baseband init
3. Wi-Fi init
4. Factory/factory-test init
5. Recovery-removal init

Only retain user-facing hardware functions with verified Android 10 service contracts. Exclude factory, modem, provisioning, debug and security daemons unless an exact-device requirement and safe implementation are demonstrated.

## Result

The common init file imports five additional rc files and declares several legacy services beyond the previously mapped Wi-Fi/RIL/security set. The correct migration strategy is selective reconstruction, not wholesale reuse. This is static reference analysis only; it does not establish Android 10 service compatibility or successful boot.
