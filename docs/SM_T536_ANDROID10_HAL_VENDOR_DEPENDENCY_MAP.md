# SM-T536 Android 10 HAL and vendor dependency map

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Candidate base: LineageOS 17.1 (Android 10)
Status: evidence map only; not an active vendor configuration or compatibility approval.

## Purpose

Map what is known about the stock AVG5 hardware-facing userspace and identify
which Android 10 interfaces must be reconciled before a product can build or
boot. This is not a complete proprietary-file manifest.

## Known stock graphics path

| Component | Exact-device evidence | Android 10 assessment |
|---|---|---|
| Gralloc | `gralloc.exynos5.so` is ELF32 ARM; imports ION functions including alloc/free/import/open/sync | Preserve as a candidate only; allocator/mapper compatibility, private handles, stride and runtime behavior untested |
| HWC | Stock module reports HWC 1.5 | LOS 17.1 HWC1-on-HWC2 adapter source supports HWC1.1+ at framework level; exact module behavior and display composition untested |
| EGL/GLES | Stock Mali graphics stack exists in preserved AVG5 system inventory | Exact EGL/GLES versions, dependencies, kernel UAPI and Android 10 compatibility not yet fully audited |
| ION | Exact kernel selects Exynos ION implementation; stock gralloc expects ION APIs | Kernel/userspace ioctl compatibility is partial and requires runtime validation; do not replace ION or allocator speculatively |

### Graphics port decision

Keep the stock graphics stack as a preservation/reference candidate. Do not
declare it Android 10 compatible solely because HWC1.5 is accepted by a
framework adapter or because the library loads as ELF32. Validate the full
dependency closure, native_handle/private metadata, ION calls, Mali userspace
and kernel interfaces, and actual SurfaceFlinger composition before deciding
whether a shim or replacement is needed.

## Known Wi-Fi and Bluetooth path

| Component | Exact-device evidence | Android 10 assessment |
|---|---|---|
| WLAN platform | Kernel defconfig enables Qualcomm CNSS SDIO module; DTS has CNSS compatible and power GPIO/regulator | Source-backed candidate, but conflict with earlier `ar6k_wlan` / `0271:0701` observation remains unresolved |
| WLAN CLD | Stock system inventory includes `qca_cld_wlan.ko` | Exact module ABI, ID table, firmware lookup and matching kernel revision not fully inspected |
| WLAN firmware | Inventory includes bdwlan30/32, qwlan30, otp30, WCNSS_cfg.dat, qcom_cfg.ini | Names alone do not prove which binary requests which firmware or board-data variant |
| Wi-Fi framework | Stock init defines supplicant/P2P, DHCP, hostapd and macloader services | Android 10 service/HAL ownership and SELinux domains need a deliberate port; do not copy stock init fragment unchanged |
| Bluetooth | Defconfig enables QCA9377 Bluetooth; stock inventory includes vendor Bluetooth libraries and TLV/NVM files | Exact controller identity, UART/rfkill wiring, firmware pairing and Android 10 Bluetooth HAL interface remain to be proven |

### Connectivity port decision

Do not activate WLAN or Bluetooth init/services yet. First reconcile the
physical/controller identity, kernel module aliases and vermagic, firmware
requests, board data, power controls, Android 10 HAL/service implementation,
and SELinux policy. Preserve existing firmware and module artifacts as
reference material.

## Other hardware interface families

| Family | Evidence currently available | Required Android 10 work |
|---|---|---|
| Sensors | Stock init audit records sensor/IIO permissions | Identify exact sensor HAL binary/service, device nodes, sysfs paths and SELinux labels |
| Audio | Not enough exact module/dependency evidence in the retained summaries | Inventory audio primary/effects modules, mixer paths, routes, audio policy and kernel controls |
| Camera | User-facing camera use is not a priority, but no hardware/driver dependency may be removed on that basis | Preserve camera stack until device tree, multimedia and dependency effects are understood; no camera removal in initial port |
| USB | Stock init imports Samsung USB rc fragment | Trace USB gadget config and Android 10 ConfigFS/USB HAL ownership; avoid bulk-copying old triggers |
| Radio/baseband | Stock init imports baseband rc and references RADIO/cbd in earlier audit | Confirm exact SKU hardware and partition/service presence; hold unrelated modem actions |
| Media codec | Exynos MFC / ION audit identifies a potential NFW heap mismatch | Treat as playback/codec risk; not established as boot/display blocker |
| Power/thermal/devfreq | Stock init has Exynos devfreq/CPU sysfs permissions | Map each node to the selected Android 10 power/thermal framework and SELinux; remove stale permissions only after mapping |

## HAL compatibility gates

Before a clean Android 10 build can be called device-ready, establish:

1. Complete ELF inventory for every retained proprietary executable and shared library: ELF class, machine, SONAME, NEEDED entries, symbol requirements and dependency closure.
2. HAL/service inventory: HIDL/AIDL or legacy module interface, service names, init definitions, manifest declarations, VINTF compatibility and SELinux domains.
3. Graphics: gralloc/HWC/EGL/GLES compatibility, ION/native-handle semantics and SurfaceFlinger runtime.
4. Connectivity: WLAN/BT hardware identity, module/firmware pairing, HAL/service ownership and power control.
5. Audio/sensors/USB/media/power: matching Android 10 framework interface, kernel nodes and permissions.
6. Vendor partition and VNDK strategy: do not assume a vendor partition exists; PIT/AP evidence and system-as-root/vendor split remain unresolved.

## Current conclusions

- Stock graphics evidence is promising but incomplete: ELF32 gralloc and HWC1.5 are known; runtime compatibility is not.
- Wi-Fi is not resolved: CNSS/CLD is the leading source-backed candidate, but the earlier ar6k observation conflicts.
- Bluetooth has Qualcomm-oriented source clues, but the exact controller and HAL pairing are unverified.
- Audio and full sensors HAL dependency closure remain insufficiently inventoried.
- No stock HAL has been certified for Android 10 and no proprietary file list is approved for copying.

## Current result and safety

This document is a research map only. It does not activate any init service,
copy proprietary files into an Android 10 tree, change kernel config, or
create a flashable image. No Android build was run and no device partition,
bootloader, recovery, firmware or user data was changed.
