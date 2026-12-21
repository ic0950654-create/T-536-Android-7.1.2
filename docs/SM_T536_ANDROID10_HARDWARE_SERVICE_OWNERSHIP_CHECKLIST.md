# SM-T536 Android 10 hardware service ownership and HAL gap checklist

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Candidate platform: LineageOS 17.1 / Android 10
Status: planning checklist; no target HAL has been approved or activated.

## 1. Why service ownership matters

Android 10 separates framework-facing hardware interfaces from many
device-specific implementations. A stock Android 6.0.1 init service or
legacy HAL library cannot be copied blindly: the Android 10 framework may
expect a HIDL service, a legacy passthrough module, a framework-owned service,
or a different init/SELinux arrangement.

For each hardware family, the port must identify exactly one intended owner
and interface. Avoid starting duplicate stock and Android 10 services for
the same device node or socket.

## 2. Target service map (expected interface families, not confirmed device facts)

| Hardware family | Android 10 interface family to evaluate | Target evidence status | Port rule |
|---|---|---|---|
| Graphics allocator | graphics allocator / mapper HIDL or compatible legacy gralloc loading path | Stock ELF32 gralloc and ION dependencies known; Android 10 runtime not tested | Select one allocator path; validate private handles and ION before enabling |
| Composer/display | composer HIDL or HWC1 compatibility path | Stock HWC1.5 identified; runtime not tested | Do not start a second composer implementation; test SurfaceFlinger first |
| EGL/GLES | vendor EGL/GLES libraries loaded by graphics stack | Exact full dependency closure not yet inventoried | Preserve matching library family; do not mix unrelated Mali blobs |
| Audio | audio HIDL service or legacy audio HAL module plus audio policy | Stock ELF32 universal7870 HAL found; kernel DTS selects RT5659 machine card; policy/mixer contents still unavailable | Keep audio disabled/unmodified until Android 10 HAL interface and exact mixer routes are audited |
| Sensors | sensors HIDL service or legacy sensors HAL | Stock sensors.universal7870.so and accelerometer feature found; K2HH is only enabled device-specific sensor driver in target defconfig; input name accelerometer_sensor | Map legacy HAL to Android 10 interface, verify runtime event node/permissions and EFS calibration access |
| Wi-Fi | Android Wi-Fi HAL/interface plus supplicant/hostapd framework services | CNSS/CLD candidate only; conflicting ar6k observation remains | Resolve chipset/module/firmware first; do not duplicate supplicant ownership |
| Bluetooth | Bluetooth HIDL/vendor interface and controller transport | DTS qca,qca6174 is accepted by the QCA RFKILL power driver; HCI transport and firmware request mapping remain unresolved | Trace transport and firmware before choosing vendor service |
| USB | Android USB HAL/configfs and framework USB service | Stock Samsung USB rc is imported; detailed port not finalized | Reconcile configfs gadget setup with Android 10 USB service; no blind stock rc copy |
| Power/thermal | power and thermal HAL/service interfaces | Stock sysfs permissions known only at broad level | Map nodes and supported hints/thermal zones before service selection |
| Media codecs | codec2/OMX vendor components and media service integration | MFC/ION risk identified; full component inventory absent | Preserve codec files; verify service registration and allocator dependencies |
| Camera | camera provider HAL and camera framework | Not a priority feature, but dependency inventory incomplete | Do not remove camera libraries/drivers in initial port |
| Radio/baseband | radio interface/HAL only if this SKU actually has supported cellular hardware | Stock baseband init import exists; SKU capability unresolved | Do not register radio services based on filenames alone |
| Health/other sensors | health HAL or legacy battery-health path; device-specific services | Not inventoried | Keep default framework path unless device-specific evidence requires a vendor service |

## 3. Per-service evidence required

For every service ultimately enabled, record:

- Exact executable or shared-library path and SHA256.
- ELF class, machine, SONAME, NEEDED libraries and unresolved symbols.
- Android interface version and whether it is HIDL, AIDL, legacy passthrough
  or a framework-native service.
- VINTF manifest declaration, compatibility matrix entry and service name,
  where applicable.
- Init service stanza, class, user/group, capabilities, sockets and triggers.
- SELinux executable type, service_contexts entry, file_contexts labels and
  allowed device-node/sysfs access.
- Kernel driver, device node, sysfs path, firmware and module ABI dependencies.
- Whether the same hardware is already owned by another framework or vendor
  service; prevent duplicate service registration and competing access.
- A test proving service registration, device open, basic operation and
  clean shutdown/restart.

## 4. Device-specific decisions that remain open

### Graphics
The stock gralloc is ELF32 and uses ION APIs; HWC is 1.5. Framework-side
adapter support is promising but does not prove vendor runtime compatibility.
Need the complete EGL/GLES/gralloc/HWC dependency closure and runtime tests.

### Wi-Fi and Bluetooth
CNSS/CLD is the leading source-backed WLAN candidate, but the earlier
ar6k_wlan / 0271:0701 observation is not reconciled. For Bluetooth, the
`CONFIG_BT_QCA9377` option builds a legacy RFKILL/power-control driver whose
OF match table accepts `qca,qca6174`; the option name is not proof of the
radio model. Stock init gives Bluetooth access to `/dev/ttySAC0` and rfkill,
and starts `wcnss_filter` when `wc_transport.start_hci=true`. This strongly
indicates a userspace UART/rfkill path, but exact HCI setup and TLV firmware
mapping remain unresolved. No connectivity service should be enabled until
these gaps are closed.

### Audio and sensors
The AVG5 inventory confirms an ELF32 `audio.primary.universal7870.so`,
`sensors.universal7870.so` and the accelerometer feature declaration.
Stock init/file_contexts map the legacy accelerometer path to
`/sys/class/sensors/accelerometer_sensor/*` and the input event device.
The stock `/dev/accelerometer_sensor` file-context entry exists, but the
inspected driver does not prove that exact node is created.
Kernel source confirms the Universal7870 RT5659 sound-card path and K2HH
accelerometer driver. The sound-card codec phandles point to RT5659; the
COD3026X node is not referenced by that card's codec array. The target
defconfig enables K2HH and disables the other optical/proximity/grip/
magnetic/heart-rate sensor options in the same driver family.

The actual stock audio policy/mixer file contents are not in the retained
path/hash/ELF audit artifact, and runtime sensor event-node permissions
remain untested. These are explicit unknowns, not evidence that the hardware
is unsupported.

### USB, power and media
The stock init imports a Samsung USB fragment and grants Exynos sysfs
permissions. Each action must be mapped to Android 10's service ownership
and the actual kernel nodes. MFC/ION findings indicate a media risk, but do
not establish a general boot blocker.

### Radio
The presence of a baseband init import and RADIO references does not prove
that this exact Wi-Fi model has cellular hardware. Hold modem services and
partition assumptions until matching model/firmware evidence is available.

## 5. Build sequencing implications

1. Finish the proprietary ELF and dependency inventory from preserved AVG5
   system contents; path/hash-only inventory is not enough for ABI approval.
2. Establish partition/vendor strategy and whether a vendor partition exists.
3. Create the product VINTF manifest only from verified service choices.
4. Port only required init services and their SELinux policy.
5. Resolve graphics and connectivity compatibility before declaring the
   device tree boot-ready.
6. Build and test incrementally; keep optional hardware families isolated
   so a missing nonessential HAL does not get mistaken for a kernel failure.

## 6. Current project state

- This is a service-ownership and evidence-gap checklist, not a VINTF
  manifest, init configuration, proprietary-files list or buildable device tree.
- No HAL service has been enabled by this document.
- No Android 10 build has been started and no flashable image exists.
- No tablet partition, bootloader, recovery, firmware or user data was changed.


## 7. Exact AVG5 HAL binaries now identified (2026-12-21)

The preserved AVG5 system audit artifact `17438534170` supplies exact
paths, ELF metadata and SHA256 hashes (not proprietary binary contents).

| Family | Exact stock module | ELF / SHA256 prefix | Key dependency or observation |
|---|---|---|---|
| Audio primary | `/system/lib/hw/audio.primary.universal7870.so` | ELF32 ARM / `55666160…` | tinyalsa, tinycompress, audioroute, audio-ril, Samsung processing and NXP preprocessing |
| Audio policy | `/system/lib/hw/audio_policy.default.so` | ELF32 ARM / `f3f86798…` | Legacy audio policy module; audio_policy.conf and audio_effects.conf exist |
| Sensors | `/system/lib/hw/sensors.universal7870.so` | ELF32 ARM / `f65c5c53…` | Device-specific Exynos 7870 sensor module; exact sensor/node mapping remains open |
| Bluetooth HAL | `/system/lib/hw/bluetooth.default.so` | ELF32 ARM / `a8e5362c…` | Legacy HAL depends on libpower and Samsung/BT support libraries |
| Bluetooth vendor | `/system/lib/libbt-vendor.so` | ELF32 ARM / `df47c303…` | Separate vendor transport/support library; controller identity still unverified |
| Power | `/system/lib/hw/power.exynos5.so` | ELF32 ARM / `f792385a…` | Device-specific Exynos power module |
| GPS | `/system/lib/hw/gps.default.so` | ELF32 ARM / `346472f6…` | SONAME identifies Samsung T0EVO Light; hardware/runtime status still unverified |

These files establish that exact-device legacy HAL modules exist. They do
not prove Android 10 HIDL compatibility, VINTF registration, SELinux access,
or runtime operation. In particular, do not create Android 10 manifest
entries or init services from filenames alone. Audio's libaudio-ril dependency
does not prove this Wi-Fi SKU has cellular hardware.

The candidate dependency-path inventory contains no matching device-specific
`/system/lib64/hw` versions of these modules. This is useful support for the
provisional ELF32 primary-userspace path, but it is not a complete ABI proof.

Next evidence required: inspect audio policy/effects configuration and
mixer paths; correlate sensor HAL with exact kernel sensor nodes; identify
Bluetooth UART/rfkill/controller and firmware; then select Android 10
service interfaces and SELinux rules. No proprietary files were copied and
no service was activated.
