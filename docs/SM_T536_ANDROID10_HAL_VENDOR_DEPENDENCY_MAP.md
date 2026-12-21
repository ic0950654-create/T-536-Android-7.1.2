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


## Exact AVG5 audio/sensors/Bluetooth ELF inventory update (2026-12-21)

The latest preserved exact-device system audit artifact
`sm-t536-avg5-system-audit` (artifact ID `17438534170`) was inspected.
It reports the AVG5 system image SHA-256 as
`ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`.
The artifact contains paths, SHA256 hashes and ELF metadata only; it does
not redistribute proprietary binaries.

### Audio

Exact stock module:
- `/system/lib/hw/audio.primary.universal7870.so`
- ELF32 ARM EABI5; SONAME `audio.primary.universal7870.so`
- SHA-256 `556661600b9ac2dcf19820e3f22fd3f60df26625744cc6911b8fc1b01466924b`
- Direct NEEDED libraries include `libtinyalsa.so`, `libtinycompress.so`,
  `libaudioutils.so`, `libaudioroute.so`, `libaudio-ril.so`,
  `libsecril-client.so`, Samsung post/pre-processing libraries and NXP
  preprocessing.
- `/system/lib/hw/audio_policy.default.so` is also ELF32 ARM;
  SHA-256 `f3f867984cfb46c8d940fb9d1999b8a454f46c54613067726961fafa6f50a30b`.
- Legacy policy/effect configuration files exist:
  `/system/etc/audio_policy.conf` and
  `/system/etc/audio_effects.conf`.

Interpretation: this is a Samsung/Exynos 7870 legacy audio HAL stack with
nontrivial vendor dependencies. Presence and ELF metadata do not prove it
can run against Android 10 audio HIDL/framework interfaces. The
`libaudio-ril.so` dependency is a dependency clue only, not proof of cellular
hardware in this Wi-Fi model. Audio policy and mixer/control routing still
need source/config inspection and Android 10 compatibility analysis.

### Sensors

Exact stock module:
- `/system/lib/hw/sensors.universal7870.so`
- ELF32 ARM EABI5; SONAME `sensors.universal7870.so`
- SHA-256 `f65c5c534520cd49ef016f8a28013d0dd05f10eeb7eb9e1bfe31a660b6b617e0`
- Direct NEEDED libraries: liblog, libcutils, libdl, libutils, libc++,
  libc and libm.

Interpretation: a device-specific Exynos 7870 sensors module is present.
This does not reveal its complete sensor list, sysfs/input nodes, calibration
files or Android 10 service interface. Match it to the previously audited
sensor/IIO permissions and exact kernel nodes before considering reuse.

### Bluetooth

Exact stock modules:
- `/system/lib/hw/bluetooth.default.so`
- ELF32 ARM EABI5; SHA-256
  `a8e5362cdb137904fb931e9a6a92ede85441cf0a21873f15e35d2c4269b09d40`
- Direct NEEDED includes libpower, libbt-iopdb, libedmnativehelper and
  Samsung native-feature support.
- `/system/lib/libbt-vendor.so`
- ELF32 ARM EABI5; SHA-256
  `df47c3038434206fae37a4bc6239f396f3c1b9462039d2a0936cee4e531529c4`
- Direct NEEDED includes libcutils, liblog, libc++, libdl, libc and libm.

Interpretation: the stock image has a legacy Bluetooth HAL module plus a
vendor library. This establishes the stock userspace path, but not the
controller chip, transport, firmware protocol or Android 10 HIDL
compatibility. Do not assume that the stock legacy HAL can simply be
registered as an Android 10 Bluetooth service.

### Power and GPS cross-check

The audit also identifies `power.exynos5.so` (ELF32 ARM, SHA-256
`f792385a8dd6c866cbd1ef8f7e0ecce0a903c066aa20f440809d5b898b9f6fe3`)
and `gps.default.so` (ELF32 ARM, SHA-256
`346472f6ea0118bb5f4eed243337003b49cf7bc19d436a73df02513474eea5b4`).
The GPS module SONAME is `gps.samsungT0EVOLightandroid.so`; it is not
evidence by itself that GPS hardware is populated or functional.

### ABI and packaging implications

The candidate device-specific audio, sensors, Bluetooth, power and GPS
modules found in this audit are ELF32 ARM. The candidate dependency-path
inventory did not list matching `/system/lib64/hw` copies of these
device-specific modules. This supports continuing the provisional
32-bit-primary-userspace investigation, but it is not a complete system-wide
ABI inventory and does not settle Android 10 VNDK/vendor placement.

No proprietary binary was copied into a device tree, no service or manifest
was enabled, and no Android 10 runtime compatibility test was performed.


## AVG5 configuration-path cross-check (artifact 17438534170)

The preserved audit's complete path inventory confirms the following
configuration files are present in the stock system image:

### Audio configuration
- `/system/etc/audio_policy.conf`
- `/system/etc/audio_effects.conf`
- `/system/etc/mixer_gains.xml`
- `/system/etc/mixer_paths.xml`
- `/system/etc/mixer_paths_rev03.xml`

The presence of both generic and rev03 mixer path files is important:
do not choose one for the Android 10 product until the physical board
revision and stock init/property selection logic are verified. The audit
artifact is a path/hash/ELF inventory, not a copy of these configuration
file contents, so route names, mixer controls and policy declarations have
not yet been reviewed. This is a concrete next investigation, not a
compatibility conclusion.

### Sensor feature declaration
- `/system/etc/permissions/android.hardware.sensor.accelerometer.xml`
- `/system/lib/hw/sensors.universal7870.so`

The permission XML establishes an accelerometer feature declaration in the
stock image. It does not enumerate all physical sensors, prove gyro/light/
proximity hardware, or map the HAL to kernel input/IIO nodes. The complete
sensor list remains open.

### Bluetooth firmware/configuration inventory
The stock path inventory includes:
- `/system/etc/bluetooth/bt_stack.conf`
- `/system/etc/bluetooth/bt_did.conf`
- `/system/etc/bluetooth/auto_pair_devlist.conf`
- `/system/etc/bluetooth/av_performance.conf`
- `/system/etc/bluetooth/iop_bt.db`
- `/system/etc/bluetooth/iop_device_list.conf`
- Firmware candidates `nvm_tlv*.bin` and `rampatch_tlv*.tlv`.

Multiple TLV firmware variants are present. Their presence alone does not
identify the tablet's controller or tell us which NVM/rampatch pair is
correct. Controller identity, transport, kernel UART/rfkill path and
firmware request behavior must be matched before selecting any file.

### Scope limitation
The audit confirms paths and ELF metadata, not file contents for the
configuration files listed above. No audio routes were copied, no sensor
features were added, no Bluetooth firmware variant was selected, and no
Android 10 service/manifest/init entry was activated.


## Kernel-source correlation: K2HH / RT5659 / Bluetooth model conflict

A read-only audit of the exact kernel repository and rev03 device-tree
source has now added stronger evidence; see
`docs/SM_T536_ANDROID10_HARDWARE_SOURCE_DRIVER_AUDIT.md`.

- Sensor: `CONFIG_SENSORS_K2HH=y`; driver
  `drivers/sensors/k2hh.c`; rev03 DTS declares `k2hh-i2c@1D` on
  `i2c@138D0000`, with X/Y/Z axes mapped 0/1/2 and all negated. The
  driver uses `/efs/FactoryApp/accel_calibration_data`. The other
  optical/proximity/grip/magnetic/heart-rate options in this sensor family
  are disabled in the target defconfig. This supports the accelerometer
  path but does not prove the absence of any unrepresented hardware.
- Audio: common DTS sound card is `samsung,universal7870-rt5659`;
  rev03 declares RT5659 at I2C 0x1b and a COD3026X node at 0x04.
  Defconfig enables the Universal7870 RT5659 machine driver and RT5659
  codec; COD3026X machine-card options are disabled. RT5659 is therefore
  the best-supported machine-driver candidate in this kernel config.
- Bluetooth: the apparent QCA6174/QCA9377 mismatch is clarified. The
  `CONFIG_BT_QCA9377` option builds a legacy RFKILL/power-control driver
  whose OF table explicitly accepts `qca,qca6174`; the option name alone
  does not identify the radio. The generic HCI UART driver is disabled in
  this defconfig, so the complete HCI transport and firmware request path
  remain unresolved. No firmware variant is selected.
- Revision: stock boot DTBH rev03 reports hw revision 3, and the kernel tree
  contains a corresponding `kor_open_03.dts`. This pairing is suggestive,
  not proof of the physical PCB revision or bootloader DT selection.

These findings are source-level evidence only. They do not establish that
the Android 10 HALs run, that mixer file selection is correct, or that
Bluetooth works. Keep all service and manifest entries disabled pending
the remaining evidence and runtime tests.


## Extracted ELF dependency and WLAN alias verification (2026-12-21)

A focused read of the preserved AVG5 `elf-metadata.txt` now confirms the following exact stock dependencies:

| Module | ELF / SONAME | Direct NEEDED dependencies observed |
|---|---|---|
| `audio.primary.universal7870.so` | ELF32 ARM; same SONAME | liblog, libutils, libcutils, libtinyalsa, libtinycompress, libaudioutils, libaudioroute, libsecril-client, libaudio-ril, libsecnativefeature, libcodecdump, Samsung post/pre-process libraries, NXP preprocessing library, libc++ and Android C libraries |
| `gralloc.exynos5.so` | ELF32 ARM; same SONAME | liblog, libcutils, libion, libutils, libc++ and Android C libraries |
| `hwcomposer.exynos5.so` | ELF32 ARM; same SONAME | libEGL, libGLESv1_CM, libhardware, libhardware_legacy, libsync, Exynos V4L2/utilities, HWC/display/HDMI/MPP/GSCALER/virtual-display libraries, libc++ and Android C libraries |
| `sensors.universal7870.so` | ELF32 ARM; same SONAME | liblog, libcutils, libdl, libutils, libc++ and Android C libraries |
| `libbt-vendor.so` | ELF32 ARM; same SONAME | libcutils, liblog, libc++, libdl and Android C libraries |

The stock `qca_cld_wlan.ko` is ELF64 AArch64 and reports vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`. Its SDIO alias list explicitly includes `sdio:c*v0271d0701*` (alongside a range of 0271 device IDs). This directly reconciles the earlier `0271:0701` observation with the presence of the stock CLD module: that ID is supported by the module's alias table. It is strong evidence that the two observations are compatible, rather than proof that the module was loaded on the physical tablet at runtime.

Engineering impact:
- WLAN source-level ambiguity is narrowed: retain Qualcomm CLD as the leading exact-stock candidate and preserve the 0271:0701 match. Still verify the physical device's loaded driver, firmware request names and module compatibility with the selected Android 10 kernel.
- Audio has a notably large Samsung/NXP dependency closure; do not copy only the primary HAL file.
- Graphics depends on a matching Exynos library family and ION. Do not mix HWC/gralloc with unrelated Mali/Exynos userspace versions.
- This remains static ELF evidence from Android 6.0.1. It does not certify any of these modules against Android 10 or authorize enabling their services.


## Kernel release compatibility check for stock WLAN module (2026-12-21)

The actual Image.gz from kernel build artifact `17430943867` was downloaded and inspected. Its embedded release/vermagic string is:
```
3.18.14-g0b788fd1-dirty SMP preempt mod_unload modversions aarch64
```
The exact AVG5 stock `qca_cld_wlan.ko` reports:
```
3.18.14-11698733 SMP preempt mod_unload modversions aarch64
```
These release strings do not match. Therefore the stock CLD WLAN module cannot be treated as directly loadable against the current baseline kernel build. It needs a matching source rebuild or a carefully validated compatibility solution; neither is currently available. The kernel artifact contains Image.gz, build log and summary only, not a rebuilt CLD module or complete module installation tree. No Android 10 compatibility or runtime load has been proven.
