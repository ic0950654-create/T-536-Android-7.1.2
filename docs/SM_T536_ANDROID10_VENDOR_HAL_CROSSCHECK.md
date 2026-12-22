# SM-T536 Android 10 — AVG5 vendor/HAL and driver cross-check

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / AVG5 / Android 10 candidate
Status: static evidence only; no active vendor tree or driver configuration created.

## Evidence sources

1. Preserved AVG5 stock boot/ramdisk artifact and system audit artifact recorded in this repository.
2. Exact-device Linux 3.18.14 kernel source/defconfig and successful kernel-only CI probe.
3. Public exact-codename SM-T536 LineageOS 22.1 device-tree source, inspected only as a later-version reference. Its README says proprietary blobs are excluded.

The newer tree's `proprietary-files.txt` has 129 candidate paths: 25 app/TEE, 3 binary, 33 etc/config/firmware, 57 library/module/OMX, and 11 vendor paths. This is a checklist, not the binary payload and not a validated AVG5 extraction manifest.

## Driver and HAL matrix

| Subsystem | Exact AVG5 / pinned-kernel evidence | Newer exact-codename reference | Android 10 decision |
|---|---|---|---|
| Wi-Fi | Stock init loads `/lib/modules/cnss_sdio.ko`; kernel has CNSS SDIO. Stock QCA CLD module reports SDIO alias `0271:0701` and ARM64 vermagic `3.18.14-11698733 ... aarch64`. | Manifest includes `qca_cld_wlan.ko`, QCA firmware families (`rampatch_tlv*`, `nvm_tlv*`, `bdwlan*`, `qwlan*`, `otp30.bin`) and WCNSS configs. BoardConfig instead points to `/vendor/lib/modules/wlan.ko`; init's driver insertion is commented. | Do not rename modules or copy its module path. Need exact AVG5 firmware/NVRAM filenames, firmware request map, module dependency/symbol/vermagic checks, CNSS-to-CLD handoff, WLAN HAL/driver command library and board-data/GPIO/regulator mapping. |
| Bluetooth | Stock clues: `/dev/ttySAC0`, `wcnss_filter`, `rfkill0`, BT_EN/WAKE/HOST_WAKE. Exact controller and firmware request map remain unknown. | QCOM Rome/HCI UART and QTI `libbt-vendor` sources. bdroid local name is incorrectly “Samsung Galaxy Tab A”, showing stale config risk. | Do not select Rome or copy UART settings until controller identity and stock HCI init/firmware are verified. |
| Audio | Stock HAL `audio.primary.universal7870.so`; known dependency family includes tinyalsa/tinycompress, audioroute, Samsung post/pre-process and NXP preprocessing. Exact policy/mixer/effect payload closure incomplete. | Audio policy/mixer XML and HIDL 5.0 package choices. | Android 10 HAL API/version and exact AVG5 mixer route/config must be reconciled. Do not import LOS22.1 audio packages. |
| Sensors | Stock `sensors.universal7870.so`, K2HH driver/device-tree evidence. | HIDL 1.0 passthrough wrapper around legacy HAL. | Check exact legacy HAL symbols/API, sensor list, permissions, calibration and Android 10 service model before selecting wrapper. |
| Graphics | Stock 32-bit ARM gralloc/HWC1 family, Mali T83x, ION/IOMMU. | Allocator 2.0, composer 2.1, mapper 2.1 and HWC1 adapter are declared. | Runtime and API compatibility unproven; no automatic HWC2 conversion or newer mapper assumptions. |
| Media | Stock Exynos OMX codecs and MFC support. | Declares Exynos OMX modules and Android 15-era media config. | Verify codec XML, OMX plugin ABI, MFC firmware and Android 10 media service compatibility. |
| Lights/thermal/health | No target-specific lights/thermal/health provider found in retained stock audit; kernel thermal and power_supply drivers exist. | Newer tree packages Lineage lights service and has battery/charger paths. | Implement Android 10 provider only after exact sysfs/backlight/thermal/power_supply node evidence. Do not infer from LOS22.1. |
| TEE/DRM | AVG5 security/provisioning payloads are quarantined pending trust-chain review. | 25 app/TEE candidates and Widevine/DRM/McClient/McRegistry files. | Keep security payloads excluded until exact versions, ownership, dependencies and redistribution basis are established. |

## Exact CNSS SDIO platform wiring cross-check

The pinned kernel source and all four Korean SM-T536 DTS variants were checked directly.

The `cnss_sdio.c` platform driver:
- Requires the `vdd-wlan` regulator supply.
- Requires `wlan-en-gpio` and `wlan-host-wake` GPIO properties.
- Optionally accepts `vdd-wlan-io`, `vdd-wlan-xtal`, `vdd-wlan-sp2t`, and `wlan-soc-swreg` supplies.
- Drives WLAN_EN high, waits the configured 10 ms enable delay, enumerates SDIO, then initializes its board-data cache.
- Exports CNSS registration/board-data functions for the WLAN driver side; this file is the platform power/SDIO glue, not the QCA CLD WLAN data driver itself.

All four exact-device DTS variants contain the same WLAN node wiring:
- `compatible = "qcom,cnss_sdio"`
- `wlan-en-gpio = <&gpd3 6 0x1>`
- `wlan-host-wake = <&gpa2 2 0>`
- `vdd-wlan-supply = <&cnss_dcdc_en>`
- Default pinctrl references `cnss_wlanen` and `cfg_wlanhostwake`.

The shared fixed regulator `cnss_dcdc_en` is active-high, uses GPIO `gpa0 6`, and declares a 4000-us startup delay. The CNSS source property names match the DTS node names. This closes a source-level property-name mismatch concern, but it does not prove physical PCB wiring or runtime power sequencing.

The exact stock AVG5 init audit says `cnss_sdio.ko` is inserted on boot. The system audit separately finds `qca_cld_wlan.ko` with SDIO alias `0271:0701`. The exact loader/registration sequence between the platform glue and QCA CLD module is still not proven from the retained init audit. Do not assume that inserting the platform module alone creates wlan0, or that the QCA module can be loaded independently.

## Bluetooth power-controller cross-check

The exact-device rev03 DTS identifies the Bluetooth node as
`compatible = "qca,qca6174"` and supplies three GPIOs in order:
1. BT_EN: GPD4_0
2. BT_WAKE: GPA1_2
3. BT_HOST_WAKE: GPA1_6

The pinned kernel's `drivers/bluetooth/bluetooth-power.c` match table includes
`qca,qca6174`. Its DT parser reads GPIO indices 0, 1 and 2 in exactly that
order, sets host-wake as input and BT_WAKE/BT_EN as outputs, and registers an
rfkill control. This closes the source-level compatible/GPIO-order check.

Important caveat: the pinned defconfig has `CONFIG_BT_QCA9377=y`, which
builds this RFKILL/power-control file, but `CONFIG_BT_HCIUART` is disabled.
Therefore the previous UART/HCI assumption is not proven by the kernel
config. The external LineageOS 22.1 tree's QCOM Rome/HCI UART settings must
not be copied. The actual Android 6 Bluetooth transport, HCI attach mechanism,
firmware loader and exact firmware request names still need to be recovered
from AVG5 init/vendor binary behavior. The power-control driver alone does
not implement the Bluetooth HCI transport.

## Exact AVG5 Bluetooth init behavior rechecked from preserved ramdisk

The preserved boot artifact `17421315347` was downloaded again and the
original CPIO ramdisk inspected. Exact stock init lines show:
- `/dev/ttySAC0` is owned by `bluetooth:net_bt` with mode 0660.
- Bluetooth address is read from `/efs/bluetooth/bt_addr`.
- `/sys/class/rfkill/rfkill0/state` and `/sys/class/rfkill/rfkill0/device/extldo`
  are exposed to the Bluetooth user.
- `wc_transport.start_hci=true` starts `/system/bin/wcnss_filter`;
  setting it false stops that service. The service runs as root with
  `bluetooth qcom_diag` groups.

Combined with the QCA6174 DTS node and the kernel rfkill/power driver, this
confirms a Qualcomm-specific Bluetooth power/transport integration path.
It explains why generic kernel `CONFIG_BT_HCIUART` being disabled does not
by itself disprove a vendor userspace transport path. The exact firmware
request filenames and the HCI attach sequence still need inspection of the
matching AVG5 `wcnss_filter` and Bluetooth vendor binary behavior; do not
copy the later ROM's settings unchanged.

## Exact AVG5 config/firmware file presence

The retained full SYSTEM path inventory confirms these exact files exist:
- Audio: `etc/audio_policy.conf`, `etc/audio_effects.conf`,
  `etc/mixer_gains.xml`, `etc/mixer_paths.xml`,
  `etc/mixer_paths_rev03.xml`.
- Wi-Fi: `etc/firmware/bdwlan30.bin`, `bdwlan32.bin`,
  `qwlan30.bin`, `qwlan30_ibss.bin`, `otp30.bin`,
  `etc/firmware/wlan/WCNSS_cfg.dat`,
  `etc/firmware/wlan/qcom_cfg.ini`, and `grippower.info`.
- Qualcomm TLV firmware family: `rampatch_tlv.img`,
  `rampatch_tlv_1.3.tlv`, `rampatch_tlv_2.1.tlv`,
  `rampatch_tlv_3.0.tlv`, `rampatch_tlv_3.2.tlv`,
  `rampatch_tlv_tf_1.1.tlv`, and corresponding `nvm_tlv*` files.

Presence in the image inventory does not identify which exact firmware file
is requested by the QCA WLAN module or `wcnss_filter`. The audit workflow
was updated to include mixer/WCNSS/HCI/rfkill paths and to collect module
`depends`, `firmware`, `srcversion`, and targeted firmware strings on the
next audit run. No new full firmware audit run has yet been verified.

## Bluetooth AVG5 boot-path reconciliation

A second pass over the preserved AVG5 ramdisk's complete init import audit found **no Bluetooth HCI attach, UART initialization, Bluetooth firmware loader, or Bluetooth service definition** among the retained 54 CPIO entries. The main device rc has no explicit Bluetooth actions in the line audit. This means the prior `/dev/ttySAC0`, `wcnss_filter` and rfkill clues are not enough to define a complete Android 10 Bluetooth bring-up path.

The kernel evidence also has a naming inconsistency that must be preserved rather than guessed away:
- DTS compatible: `qca,qca6174`.
- Bluetooth power driver's OF match table: `qca,qca6174`.
- Defconfig option: `CONFIG_BT_QCA9377=y`.
- Kconfig help text describes this option as a QCA9377 RFKILL driver (for Exynos54xx), although the same source match table includes QCA6174.

So the confirmed part is only the board power-control node and GPIO sequence. The HCI transport, firmware delivery, Android vendor library protocol and why the defconfig option is named QCA9377 remain open. Do not enable HCI UART merely because another Android version's device tree uses it.

## Important conclusions

1. The later tree is not a drop-in port. It is LineageOS 22.1 and includes Android 15-era product, HIDL, first-stage fstab, security and recovery decisions.
2. Its own WLAN setup is internally inconsistent: manifest says `qca_cld_wlan.ko`, BoardConfig says `wlan.ko`, and the init fragment comments out module insertion.
3. Its Bluetooth configuration is QCOM Rome/HCI UART, but the exact AVG5 controller identity is not established.
4. Its 64-bit primary + 32-bit secondary product conflicts with the known AVG5 zygote32 and 32-bit HAL baseline. The Android 10 ABI remains undecided pending full ELF/dependency closure.
5. A proprietary file list is not a blob set. No binary payload was imported or copied from this reference.

## Fresh exact AVG5 ELF audit artifact re-opened (2026-12-22)

The existing CI artifact `sm-t536-avg5-system-audit` (artifact ID `17438534170`) was downloaded again and its text reports inspected directly. This avoids repeating the firmware download and does not require tablet access.

### ELF class result

The audit contains metadata for **543 candidate ELF/module objects** from the exact AVG5 SYSTEM image:
- 541 are ELF32 / ARM.
- 2 are ELF64 / AArch64: `lib/modules/qca_cld/qca_cld_wlan.ko` and `lib64/libSecMMCodec.so`.
- A 32-bit `lib/libSecMMCodec.so` with the same SONAME also exists.

This strongly reinforces 32-bit ARM as the first Android 10 userspace configuration to test. The 64-bit `libSecMMCodec.so` may be an optional parallel implementation because a 32-bit same-SONAME copy exists, but its callers and actual usage have not been traced. Keep the ABI decision provisional until that is checked; this is not a complete inventory of every runtime-loaded binary.

### Confirmed core dependency groups

- Audio primary HAL is ELF32 ARM and directly needs `libtinyalsa.so`, `libtinycompress.so`, `libaudioutils.so`, `libaudioroute.so`, Samsung audio processing libraries, NXP preprocessing, `libaudio-ril.so`, and Samsung RIL client libraries. Some RIL-named dependencies may be legacy Samsung audio integration; do not strip them without symbol/runtime evidence, even though this is a Wi-Fi-only tablet.
- Camera HAL is ELF32 ARM and directly needs Exynos camera/V4L2/scaler/JPEG/ION and camera metadata libraries.
- Gralloc is ELF32 ARM and directly needs `libion.so`.
- HWC is ELF32 ARM and directly needs Exynos V4L2/utils, HWC utils, display, HDMI, MPP, GSCALER and virtual-display libraries.
- Sensors HAL is ELF32 ARM and has a comparatively small direct dependency set (`liblog`, `libcutils`, `libdl`, `libutils`, `libc++`, `libc`, `libm`).
- QCA CLD WLAN kernel module is ELF64 AArch64, with vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64` and SDIO alias `0271:0701`.

### Candidate unresolved DT_NEEDED names

A basename cross-check of the audited ELF `DT_NEEDED` entries against all paths in the retained AVG5 SYSTEM file list found seven names not present in that image:
- `libloc_core.so` (4 references)
- `libgps.utils.so` (4)
- `liblbs_core.so` (3)
- `libfrsdk.so` (1)
- `libGLESv3.so` (1)
- `libseckeyprov.so` (1)
- `libloc_api_v02.so` (1)

These are **candidate dependency-closure gaps, not confirmed loader failures**. Several are referenced by vendor location/FLP libraries, one by a face-detection filterpack, one by a vision library, and one by a SmartManager JNI library. They may be optional, unused on this Wi-Fi-only model, or loaded only in another feature path. The next step is to map each referring ELF to an enabled Android 10 service/package and check whether the library is provided elsewhere in the exact matching firmware set before deciding whether it is required.

### Result

This is new static evidence from the already preserved AVG5 artifact. It does not add binary payloads to the repository, and it does not validate runtime HAL behavior or Android 10 linker/VNDK compatibility.

## Next safe host-side gates

- Obtain and inspect exact AVG5 system/vendor binaries, including module files and firmware, then record SHA-256 and source path.
- Check every required ELF's class, machine, DT_NEEDED entries, SONAME, RPATH and symlink closure.
- For kernel modules, compare vermagic, symbol versions, dependencies and firmware request strings against the exact Android 10 kernel candidate.
- Map WLAN board data, firmware, regulators, GPIO and host-wake as one chain.
- Map Bluetooth controller, UART/rfkill, HCI attach and TLV firmware as one chain.
- Only then choose Android 10 HAL wrappers, VINTF declarations and SELinux domains.

## Safety/status

This was read-only source comparison and documentation. No active device config, vendor binary, firmware, boot image or ROM was created. No tablet-side commands or modifications were made.


## Bluetooth transport follow-up: power driver is not an HCI transport

Static review of the pinned kernel source `drivers/bluetooth/bluetooth-power.c` and `drivers/bluetooth/Kconfig` adds these facts:

- The device-tree match table explicitly accepts `qca,qca6174`; the platform driver is an rfkill power controller, not an HCI transport driver.
- The same source defines `BT_UPORT 0` and enables `BT_LPM_ENABLE`, referencing Samsung S3C UART wake-peer support. This is evidence of UART low-power coordination, but by itself does not prove the Android HCI attach command, UART device node, baud rate, protocol, or firmware filename.
- `CONFIG_BT_QCA9377` Kconfig describes this option as adding the QCA RFKILL driver; it must not be mistaken for a complete QCA6174 HCI stack.
- `CONFIG_BT_HCIUART` being disabled in the preserved defconfig remains a material integration gap if AVG5 uses UART HCI. Do not enable HCI UART or invent an hciattach command until the stock userspace/firmware path is recovered.

Disposition: retain the verified GPIO/rfkill power-control mapping; mark HCI transport, firmware loader and firmware request names unresolved. No active config changed.


## Fresh exact AVG5 driver/firmware inventory — 2026-12-22

A newer read-only audit artifact is now available: `sm-t536-avg5-system-audit`, artifact ID `17525404422`, workflow run `51011139283`. It re-opened the exact AVG5 SYSTEM image (SHA-256 unchanged at `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`) and retained expanded ELF/module metadata plus paths and hashes.

Newly confirmed:
- Exact `qca_cld_wlan.ko` metadata: ELF64/AArch64, vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`, dependency `cnss_sdio`, and SDIO aliases including `0271:0701`.
- Exact AVG5 WLAN firmware/config paths and hashes: `bdwlan30.bin`, `bdwlan32.bin`, `qwlan30.bin`, `qwlan30_ibss.bin`, `wlan/WCNSS_cfg.dat`, and `wlan/qcom_cfg.ini`.
- Bluetooth userspace files `bluetooth.default.so`, `libbt-vendor.so`, `bt_stack.conf`, and `wcnss_filter`; the latter retains `/dev/ttySAC0` and WCNSS filter strings. Multiple `rampatch_tlv*`, `nvm_tlv*`, and `otp30.bin` candidates exist in `etc/firmware`.
- Exact target `audio.primary.universal7870.so`, `audio_policy.default.so`, `sensors.universal7870.so`, and mixer files `mixer_paths.xml` / `mixer_paths_rev03.xml`.
- The only lights module identified is emulator-named `lights.goldfish.so`; no target Health/Thermal HAL provider was identified in this SYSTEM inventory.

This advances the static inventory and closes the earlier absence of exact AVG5 QCA module metadata. It does **not** prove which firmware/NVM files are requested at runtime, which board-data variant is selected, Bluetooth HCI attach details, XML route contents, HAL API compatibility, or hardware operation. The artifact is metadata/path/hash output only; it does not redistribute proprietary binary or XML payloads. See `docs/SM_T536_ANDROID10_AVG5_DRIVER_FIRMWARE_AUDIT_20261222.md` for hashes and remaining gates.


## Android 10 audio-policy compatibility finding (2026-12-22)

AOSP's Android 10 audio-policy documentation explicitly states that support for the legacy `USE_XML_AUDIO_POLICY_CONF` build flag and the old `audio_policy.conf` format was removed in Android 10. Android 7 had introduced the XML topology format, and Android 10 requires the XML path. Therefore the AVG5 inventory entry `/system/etc/audio_policy.conf` is provenance/reference evidence only; it must not be copied as the active Android 10 policy configuration. A target `audio_policy_configuration.xml` must be authored from verified device topology and validated against the Android 10 schema/VTS expectations.

AOSP's HIDL Audio HAL documentation also describes the default Core HAL implementation as a wrapper around pre-Treble legacy shared-library HALs. This establishes that a legacy vendor audio module is not automatically unusable solely because it is legacy; however, it does not prove this specific `audio.primary.universal7870.so` is compatible. Its ABI, required symbols/libraries, service registration, effects configuration and runtime behavior still need exact binary/source evidence and tests.

For this target, no audio-policy routes or mixer controls are inferred from filenames. The exact contents of `mixer_paths.xml`, `mixer_paths_rev03.xml`, `mixer_gains.xml`, and `audio_effects.conf` are still absent from the retained audit artifact. Keep the active audio configuration blocked until those contents and the selected board revision are established. Do not activate the stock `audio_policy.conf` or fabricate an XML replacement.


## Android 10 sensors HAL compatibility boundary (2026-12-22)

AOSP Android 10 documentation confirms that Sensors HAL 2.0 is available for Android 10 and newer upgraded devices. HAL 2.0 is not backward-compatible with HAL 1.0: it changes event delivery to FMQs and requires the implementation to provide the complete `ISensors` 2.0 interface. AOSP also documents HIDL passthrough wrapping for conventional/legacy HALs on devices upgraded from earlier Android releases.

For this SM-T536 port, the retained exact AVG5 evidence is only that `sensors.universal7870.so` is an ELF32 legacy sensor module and its seven direct dependency basenames are present in the SYSTEM inventory. The retained artifact does not contain the raw module bytes, exported symbol table, complete sensor list, calibration data or runtime behavior. The K2HH accelerometer driver path is known, but that alone does not establish the complete sensor inventory.

**Safe integration direction:** keep the legacy module intact as a candidate and evaluate the Android 10 HIDL Sensors 1.0 passthrough wrapper first, because this is an upgrade from a pre-Treble stock system. Do not claim it works until the exact legacy `sensors_poll_device_1` contract, exported module symbols, sensor list/handles, permissions, calibration and Android 10 framework/VINTF service registration are checked. Do not relabel the legacy module as Sensors HAL 2.0: HAL 2.0 requires a real FMQ-based `ISensors` implementation or a separately validated adapter.

This closes the version-selection research boundary only. The exact wrapper build, service registration and device/runtime validation remain open.


## Android 10 Power HAL compatibility boundary (2026-12-22)

The retained exact AVG5 audit identifies `power.exynos5.so` as an ELF32 ARM legacy power HAL candidate, but does not provide its raw bytes, exported symbols, power-module API version, sysfs operations or hint behavior. Therefore its actual implementation contract is not yet known.

AOSP's Android 10-era compatibility matrix (FCM level 4) lists `android.hardware.power@1.0-3` as an optional HIDL HAL. AOSP's default HIDL Power 1.0 implementation accepts a legacy `power_module_t*` and implements `setInteractive`, `powerHint`, `setFeature` and low-power-stat callbacks around that module. This gives a plausible migration route: preserve the stock module as a candidate and evaluate the standard HIDL Power 1.0 wrapper first, rather than inventing a new vendor Power HAL or assuming that the module itself is already a binderized service.

This does not prove that `power.exynos5.so` exports a compatible `HAL_MODULE_INFO_SYM` / `power_module_t`, that its sysfs nodes still exist under the Android 10 kernel integration, or that its hint actions are safe and correct. Do not invent CPU/GPU frequencies, governor writes, boost values or sysfs paths. Exact binary symbol inspection, stock init/sysfs mapping, SELinux rules, service registration/VINTF and runtime tests remain open. Power hints must be conservative; never disable thermal or battery safeguards.


## Android 10 Thermal HAL compatibility boundary (2026-12-22)

AOSP's Android 10 thermal documentation specifies the HIDL Thermal HAL 2.0 contract for reporting device temperatures and throttling severity. The interface extends the 1.0 polling contract with current-temperature queries, static thresholds, thermal-change callbacks and current cooling-device information. Android 9-and-earlier Thermal HAL 1.0 exposes temperature polling but does not report current throttling severity, so it is not a complete substitute for the Android 10 thermal mitigation interface.

For this SM-T536, the retained kernel/source investigation establishes an Exynos TMU/thermal framework path and CPU/GPU cooling-related source, but it does not establish the actual runtime thermal-zone names, sensor-to-type mapping, valid trip thresholds, cooling-device states or policy. No target Thermal HAL provider was found in the retained SYSTEM inventory. Therefore the appropriate Android 10 target is a real HIDL Thermal 2.0 provider backed by verified kernel thermal data, not a guessed generic provider or fabricated temperatures.

Keep thermal integration blocked until exact zone/sysfs enumeration and semantics, sensor naming/type mapping, threshold/severity policy, cooling-device controls, permissions/SELinux and service/VINTF registration are established. Runtime behavior requires controlled device validation. Never disable or bypass kernel thermal throttling, framework thermal mitigation or shutdown safeguards.

This closes the Android 10 interface/version-selection research boundary only; no Thermal HAL implementation or runtime compatibility is claimed.


## Android 10 Health HAL compatibility boundary (2026-12-22)

AOSP's Android 10-era Health HAL documentation identifies HIDL Health 2.0 (IHealth) as the target interface. It replaces the legacy healthd/battery-properties path with callbacks and queries for charge counter, current, capacity, energy counter, charge status and a consolidated HealthInfo structure. The AOSP implementation is built around libhealthservice/health@2.0-impl and reads verified /sys/class/power_supply/* attributes. Health 2.1 belongs to Android 11; do not select it as the Android 10 baseline.

For SM-T536, the SM5703 fuel-gauge/charger driver path is known from kernel source, but the retained audit does not establish the exact runtime power_supply device names, available attributes, units, sign conventions, battery presence/health semantics or charging-state mapping. No target Health HAL provider was identified in the retained SYSTEM inventory. Therefore preserve the kernel driver path and evaluate the AOSP Health 2.0 implementation only after the exact sysfs interface is verified; do not invent a board-specific libhealthd or battery mapping.

The Health implementation must also serve the normal framework, off-mode charger and recovery battery checks. Recovery's battery-safety checks must not be replaced with a stub that always reports a healthy battery. Exact permissions/SELinux, service/VINTF registration and runtime charge/discharge validation remain open. No Health HAL implementation or runtime compatibility is claimed.


## Android 10 Memtrack HAL compatibility boundary (2026-12-22)

AOSP Android 10 provides the HIDL Memtrack 1.0 interface (`android.hardware.memtrack@1.0`). Its IMemtrack contract reports memory records for a process and memory category, including sizes and flags; it is a binderized HAL service contract, and AOSP's default passthrough service can load a legacy libhardware module behind the interface. AOSP Android 10 device examples package a device-specific memtrack module together with the generic 1.0 implementation and service. This establishes a supported integration pattern, not compatibility of any particular Samsung binary.

The retained SM-T536 AVG5 inventory identifies `memtrack.exynos5.so` only as a candidate. The audit does not preserve its raw bytes, exported symbols, module API/version, record semantics, allocator/ION or graphics accounting hooks, or runtime output. The exact vendor module must not be presumed compatible simply from its filename. Keep it as a candidate and first verify its `memtrack_module_t` interface, exports, required dependencies and whether the Android 10 framework receives meaningful per-process GPU/graphics memory records. Do not replace it with a dummy implementation returning fabricated or always-zero accounting.

No active Memtrack product packages, service rc, VINTF declaration or SELinux policy are added at this stage. Exact binary/source evidence and later runtime validation remain open. This closes the Android 10 interface-selection research boundary only; implementation and compatibility are not claimed.


## Android 10 Lights HAL compatibility boundary (2026-12-22)

For an Android 10 target, the applicable standard interface is HIDL `android.hardware.light@2.0` (`ILight`). AOSP's default implementation provides a compatibility bridge that can load a legacy libhardware lights module through `hw_get_module`, so a pre-Treble lights module can be evaluated behind the HIDL interface. The later Lights AIDL interface was introduced as a successor to the HIDL design; it is not the baseline selected for this Android 10 port.

The retained SM-T536 AVG5 SYSTEM inventory identified only `lights.goldfish.so`, which is emulator-specific and is not evidence of a T536 lights provider. No target-specific `lights.universal7870.so` or verified equivalent was identified. The actual LCD backlight sysfs node, maximum brightness, brightness units/curve, and any notification/button LED devices and triggers are not established in the retained evidence. Therefore do not package the goldfish module, invent a backlight path, or claim LED support. First obtain exact stock init/ueventd/sysfs evidence and verify the panel backlight driver interface; if a legacy target module is recovered, validate its module API and then evaluate the AOSP HIDL 2.0 wrapper.

Keep the Lights HAL provider, service rc, VINTF declaration, ueventd permissions and SELinux policy inactive until the physical backlight/LED mappings are proven. This closes the Android 10 interface-selection research boundary only; no target Lights HAL implementation or runtime compatibility is claimed.


## Android 10 Bluetooth and Wi-Fi compatibility boundary (2026-12-22)

### Bluetooth
Android 10 uses the HIDL Bluetooth HCI boundary (`android.hardware.bluetooth@1.0`); HIDL 1.1 is also present in the Android 10-era AOSP interface set and adds the 1.1 callback/ISO-data extension. AOSP's Bluetooth stack talks to the controller at HCI level, while transport, firmware loading, power sequencing and board-specific initialization remain vendor/device responsibilities. AOSP Android 10 device examples package vendor Bluetooth implementations, but those examples do not establish this tablet's chipset or transport.

For SM-T536, the retained evidence does not prove the Bluetooth controller identity, HCI transport (UART/USB/other), baud/flow-control settings, firmware/NVM filenames, reset/regulator GPIO sequence, BD_ADDR source, vendor Bluetooth HAL binary or its dependencies. The Wi-Fi driver name alone must not be used to infer the Bluetooth controller or reuse a Qualcomm Bluetooth HAL. Keep Bluetooth service, firmware, init sequence, VINTF, permissions and SELinux policy inactive until exact AVG5 evidence is extracted and matched.

### Wi-Fi
Android 10's Wi-Fi framework uses HIDL interfaces (the AIDL transition applies to Android 14+). The three surfaces are Vendor Wi-Fi HAL, Supplicant HAL (`wpa_supplicant`) and Hostapd HAL (`hostapd`). AOSP documents the Vendor HAL as optional for ordinary STA/SoftAP operation, while the supplicant/hostapd surfaces provide the daemon interfaces. AOSP retains a legacy-HAL shim path, and Android 10 reference products can use `android.hardware.wifi@1.0-service` with `wificond`, `wpa_supplicant`, `hostapd` and board-specific WLAN firmware/config files.

The retained SM-T536 evidence identifies the kernel-side `qca_cld_wlan` driver family, but this alone does not prove the exact matching userspace HAL, firmware revision, configuration set, regulatory database, module parameters, device node/netlink behavior or service/init dependencies. The complete exact AVG5 proprietary payload is still missing. Do not transplant another Qualcomm device's WCNSS files or HAL package based only on the shared driver family. Do not claim Wi-Fi Direct, SoftAP, Aware or RTT until the corresponding capabilities and interfaces are proven. Keep the device Wi-Fi product packages, firmware copies, service rc, VINTF and SELinux rules uncommitted/inactive pending exact stock extraction and dependency checks.

AOSP references: https://source.android.com/docs/core/connect/wifi-hal ; https://source.android.com/docs/core/connect/bluetooth ; Android 10 Qualcomm reference example (not a T536 donor): https://android.googlesource.com/device/google/marlin/+/refs/heads/android10-mainline-networking-release/device-common.mk .

This closes only the Android 10 framework/interface compatibility research boundary. Neither Bluetooth nor Wi-Fi HAL implementation, firmware integration or runtime operation is claimed.


## Android 10 DRM / Widevine compatibility boundary (2026-12-22)

Android 10's pre-Android-11 DRM architecture uses the native MediaDrm framework and binderized vendor DRM plugins exposed through the HIDL DRM HAL family. AOSP Android 10 reference product `device/google/sunfish` packages `android.hardware.drm@1.0-impl`, `android.hardware.drm@1.0-service`, and separate `android.hardware.drm@1.2-service.clearkey` / `android.hardware.drm@1.2-service.widevine` services. This is useful evidence that HIDL DRM 1.2 services were used in Android 10 products; it is not proof that SM-T536 can use the same binaries. AOSP ClearKey is an open reference/test scheme and is not a substitute for Widevine.

The retained AVG5 audit has a quarantined security/DRM group (25 app/TEE candidates plus Widevine/DRM/McClient/McRegistry-related files). Their exact raw bytes, versions, ABI, dependencies, TEE client API pairing, secure-world trustlet compatibility, provisioning state and device-specific credentials have not been validated. These are not ordinary reusable blobs. Do not extract, publish, copy into the ROM, alter, attempt to provision, or claim Widevine L1/L3 support from filenames or inventory counts. Do not expose keybox/device credentials or secure-world material in logs, commits or artifacts. DRM plugin, OEMCrypto, TEE client libraries and secure-world trustlet must be treated as a matched security chain; a mismatch may break playback or weaken device security.

No verified SM-T536 DRM service/plugin, supported scheme, provisioning status, secure decoder path, secure buffer path or security level is established. Keep all DRM/Widevine vendor packages, service rc, VINTF declarations and SELinux policy inactive until the exact legal/authorized AVG5 vendor package provenance and complete TEE/DRM compatibility can be verified. Do not promise protected streaming playback. This closes only the Android 10 framework/interface research boundary; target DRM implementation and runtime compatibility remain blocked.


## Android 10 Media Codec / OMX / Codec2 compatibility boundary (2026-12-22)

Prior evidence already established that the AVG5 stock image contains Exynos OMX codec candidates and that the kernel has MFC support. This pass did not repeat component discovery; it checked the Android 10 framework contract and narrowed the remaining proof gaps.

Android 10 CDD requires a multimedia-capable device to provide codec support through OMX and/or Codec 2.0, and strongly recommends Codec 2.0. If a device does not implement Codec2, corresponding AOSP OMX software codecs must still be provided for the supported formats. AOSP Android 10 reference product `sunfish` declares both `android.hardware.media.c2@1.0` (`IComponentStore`) and `android.hardware.media.omx@1.0` (`IOmx`/`IOmxStore`) in its manifest. AOSP's Android 10 OMX service is built as 32-bit, matching the current SM-T536 first-build ABI hypothesis, but this is a generic service detail, not proof that any particular T536 vendor OMX binary is compatible.

The existing SM-T536 inventory lists Exynos OMX modules and MFC support, but does not yet establish exact codec library filenames/bytes, OMX core/component registration, component names and capabilities, codec XML contents, firmware blobs, MFC driver version/ioctl contract, ION/DMABUF buffer interoperability, gralloc/GraphicBuffer compatibility, linker dependencies, or whether a vendor Codec2 component store exists. `libSecMMCodec.so` (both 32-bit and 64-bit candidates) is security/DRM-related and must not be assumed to be a normal video codec or activated as one without direct symbol/caller evidence.

Do not transplant codec XML, OMX libraries, MFC firmware or Codec2 components from another Exynos device. Keep hardware codec packages, service rc, manifest/VINTF declarations and SELinux rules inactive until exact AVG5 files and kernel/userspace ABI are proven. AOSP software codecs may provide a baseline path, but hardware-accelerated decode/encode and supported formats/resolutions cannot be claimed yet. This closes the Android 10 API/architecture research boundary only; target codec implementation and runtime validation remain blocked.


## Android 10 USB gadget / USB port compatibility boundary (2026-12-22)

The closure matrix already recorded Samsung Android USB gadget/MTP kernel support. This pass did not repeat that kernel feature discovery; it checked the Android 10 framework/HAL choices and the evidence still needed to select the correct path.

Android 10-era AOSP exposes USB port role/status control through HIDL `android.hardware.usb@1.0` (`IUsb`) and USB peripheral gadget function control through HIDL `android.hardware.usb.gadget@1.0` (`IUsbGadget`). The gadget interface selects functions asynchronously and reports completion through its callback. AOSP also retains a legacy USB handling path when a gadget HAL is absent, so adding a HIDL service is not automatically required for every legacy device. Later gadget HIDL extensions exist, but no need for a later revision is established for this USB 2.0-era tablet.

The Android 10 AOSP reference implementation demonstrates ConfigFS/FunctionFS composition for MTP/PTP, while Linux gadget Kconfig makes clear that MTP gadget support depends on the relevant gadget/configfs kernel functions. These are architecture references, not proof that SM-T536 uses ConfigFS. The retained T536 evidence establishes Samsung Android USB gadget/MTP support, but does not establish the exact active controller driver, legacy `android_usb` versus ConfigFS mode, supported functions (ADB/MTP/PTP/RNDIS), FunctionFS endpoint setup, USB IDs/descriptors, role/OTG host behavior, port-status reporting, charger/data role behavior or charging current negotiation.

Do not copy the Android 10 Pixel ConfigFS implementation or assume `/config/usb_gadget` exists on the T536 kernel. Before selecting the legacy framework path or a HIDL gadget implementation, recover exact AVG5 init/ueventd/property configuration and kernel config/source for the USB controller and gadget functions. Preserve safe charging behavior; do not force host/device role or alter charging controls without device evidence. Keep USB HAL service, VINTF and SELinux additions inactive until the actual kernel gadget interface and supported functions are verified. USB host mode, OTG, MTP and charging/data operation remain runtime-unvalidated. This closes only the Android 10 USB architecture research boundary.

AOSP references: https://android.googlesource.com/platform/hardware/interfaces/+/eb96d75ccffefaf66586d3e20814a3dd40f41a97/usb/gadget/1.0/IUsbGadget.hal ; https://android.googlesource.com/device/google/crosshatch/+/android-10.0.0_r26/usb/UsbGadget.cpp ; https://android.googlesource.com/kernel/msm/+/android-10.0.0_r0.87/drivers/usb/gadget/Kconfig .


## Android 10 eMMC / microSD / vold compatibility boundary (2026-12-22)

The current closure matrix was checked first. Existing evidence already records eMMC, EXT4 and microSD-related kernel support, AVG5 stock fstab mount labels/paths, and the absence of exact PIT geometry. This pass did not repeat those discoveries; it evaluated the Android 10 storage framework requirements and their implications.

Android 10 fs_mgr distinguishes first-stage mounts from vold-managed volumes. Entries marked `voldmanaged` are intentionally skipped by the ordinary fs_mgr mount pass and are handled by vold; raw partition entries are not mounted as filesystems. The Android 10 CDD requires shared application storage to be mounted by default at `/sdcard` or linked there. Removable storage can be portable, while adoptable storage is a separate optional mode that repartitions and encrypts the card and formats it as ext4 or f2fs. AOSP's storage configuration guidance shows `voldmanaged` fstab patterns and notes that adoptable media requires suitable filesystems and kernel support.

For SM-T536, the exact eMMC block-device symlink names, by-name partition mapping, userdata filesystem and mount flags, sdcard host/device path, card filesystem support matrix, vold disk discovery path, filesystem checker binaries, FUSE/sdcardfs arrangement, adoptable-storage capability, and encryption/key handling are not fully proven by the retained material. Stock fstab mount labels are known, but exact partition capacities/offsets and the final Android 10 first-stage fstab remain blocked on the exact AVG5 PIT and boot strategy. Kernel support indicators do not prove that the complete Android userspace stack can safely mount or repair a filesystem.

Do not generate a final fstab from guessed `/dev/block/mmcblk*` numbers, do not format or repartition eMMC/microSD, and do not enable adoptable storage or FBE merely because Android 10 supports them. Keep userdata encryption design and recovery fsck behavior unresolved until the exact stock fstab, kernel config/driver and partition map are proven. Shared storage must be exposed in a CDD-compatible way, but no runtime mount, hotplug, fsck, encryption or recovery test has been performed. This closes only the Android 10 storage architecture review boundary.

References: Android 10 fs_mgr implementation (https://android.googlesource.com/platform/system/core/%2B/refs/tags/android-10.0.0_r1/fs_mgr/fs_mgr.cpp); Android 10 CDD storage requirements (https://source.android.com/docs/compatibility/10/android-10-cdd.pdf); AOSP storage configuration (https://source.android.com/docs/core/storage/config); adoptable storage behavior (https://source.android.google.cn/docs/core/storage/adoptable?hl=en).


## Android 10 linker namespace / legacy vendor ELF compatibility (2026-12-22)

The current closure matrix and existing ELF audit were checked first. The 543-object ELF class inventory, direct `DT_NEEDED` basename pass, three confirmed direct path closures, and seven candidate missing dependency names were already recorded; those scans were not repeated. This pass evaluates the Android 10 linker namespace boundary and what can safely be concluded from that evidence.

AOSP documents three relevant configurations: legacy for non-Treble devices, VNDK Lite for devices using Treble linker namespaces without full VNDK isolation, and full VNDK isolation. The VNDK full-isolation model separates system and vendor libraries and restricts which namespace can load a library. The AOSP documentation explicitly associates full VNDK requirements with devices launched on Android 9 or later, VNDK Lite with Android 8.x launches, and legacy linker configuration with non-Treble devices. The SM-T536 originated on Android 6.0.1 and its present project scaffold does not establish a Treble vendor interface or a VNDK snapshot. Therefore do not set `BOARD_VNDK_VERSION := current` or enable full Treble linker namespaces merely because the target framework is Android 10. The launch-era compatibility baseline is legacy/non-Treble unless a deliberate, separately evidenced Treble conversion is designed.

For the retained AVG5 ELF inventory, the existing seven unresolved names remain candidates rather than proven loader failures: `libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, `libfrsdk.so`, `libGLESv3.so`, `libseckeyprov.so`, and `libloc_api_v02.so`. A basename missing from the SYSTEM inventory may exist in another exact firmware partition, be loaded dynamically, or belong to a package/service not selected for this Wi-Fi-only product. Conversely, a basename being present does not prove ABI, symbol-version, SONAME/symlink, transitive dependency or runtime compatibility. The exact raw ELF files and complete SYSTEM/VENDOR payload are still missing, so no namespace-specific closure can be certified.

Implementation gate: retain the Android 10 non-Treble legacy linker path as the provisional baseline; do not fabricate `ld.config` overrides, widen namespace paths, copy libraries from another device, or remove optional dependencies based only on names. Before enabling each HAL/service, trace its selected executable and all `DT_NEEDED` plus `dlopen()` edges across the exact AVG5 SYSTEM/VENDOR payload, verify ELF class/machine/SONAME/symlinks/symbols, and then validate the actual generated linker configuration in a controlled build/runtime. This closes only the architecture/selection research boundary; actual vendor linker compatibility remains blocked on exact raw payloads and build validation.

References: AOSP linker namespace documentation (https://source.android.com/docs/core/architecture/vndk/linker-namespace); Android 10 system/core linker configuration source (https://android.googlesource.com/platform/system/core/+/refs/tags/android-10.0.0_r1/rootdir/etc/ld.config.legacy.txt).


## Android 10 Keymaster / Gatekeeper / TEE security boundary (2026-12-22)

- Android 10 introduced Keymaster HIDL 4.1. A Keymaster service/HAL is only the normal-world interface; hardware-backed security requires a matching secure-world trusted application, secure IPC/driver, persistent hardware-backed secrets, and any required secure storage/provisioning.
- Gatekeeper handles lock-screen credential enrollment/verification and retry throttling in a TEE-backed design. A generic HIDL/service declaration does not supply the device-specific trusted application or its secrets.
- The exact AVG5 inventory notes security-related Trustonic/MobiCore candidates, but the preserved audit does not prove a complete TEE OS + Keymaster TA + Gatekeeper TA + secure storage/RPMB chain, compatible API versions, provisioning state, or a safe Android 10 integration. Candidate names are not proof of a functioning security stack.
- Do not copy, extract, publish, regenerate, or modify keyboxes, attestation keys, RPMB keys, trustlets, secure-storage contents, or provisioning data. Do not substitute software-backed or fake hardware-backed services while claiming hardware security. Do not wipe secure storage or alter RPMB.
- Android 10 compatibility requirements for secure lock-screen implementations include isolated execution, secure credential verification, and hardware-protected key operations; the CDD has a legacy-launch exemption in the relevant clause, but the exact feature declarations and applicability for this target must be checked before claiming compliance.
- Status: architecture boundary researched; target TEE/TA pairing, Keymaster/Gatekeeper API, RPMB provisioning and runtime validation remain blocked. No service, manifest, init, SELinux or product package was enabled.

References: AOSP Keymaster overview (https://source.android.com/docs/security/features/keystore); AOSP Gatekeeper (https://source.android.com/docs/security/features/authentication/gatekeeper); Android 10 CDD security requirements (https://aosp.org.cn/static/docs/compatibility/10/android-10-cdd.pdf).


## Android 10 OTA / recovery architecture review — 2026-12-22

- Static review documented in docs/SM_T536_ANDROID10_OTA_RECOVERY_REVIEW.md.
- No exact AVG5 PIT geometry, verified stock recovery image/capacity, A/B slot metadata or boot-control behavior is established. Do not enable A/B, Virtual A/B, slot suffixes, update_engine or boot_control HAL.
- Non-A/B recovery-based OTA is only a provisional investigation candidate, not an approved implementation. It remains blocked on exact PIT, stock recovery/restore evidence, Samsung recovery-entry behavior, signed-package verification and controlled recovery validation.
- Android 10 CDD requires signed update verification and offline OTA via reboot for Wi-Fi-capable devices; A/B support is recommended, not assumed mandatory for this legacy target.
- No recovery/OTA package was built or installed; no device, partition or bootloader operation occurred.


## Android 10 Thermal HAL / Health HAL compatibility boundary — 2026-12-23

### Thermal HAL
- AOSP Android 10 introduces Thermal HAL 2.0 and the framework thermal service. For Android 10 through Android 13, the vendor-facing IThermal HAL contract is HIDL; Android 14 moves this interface to AIDL.
- Thermal HAL 2.0 exposes current thermal sensor information, cooling-device information and severity-change callbacks. Android 10 framework clients consume thermal status and mitigation events; the reported severity must accurately represent the required mitigation level.
- The SM-T536 kernel TMU path is already identified in the project evidence. That does not establish an Android Thermal HAL provider, its sensor names/types, sysfs paths, units, thresholds, cooling-device mapping, callback behavior, or runtime registration.
- Safe integration direction: implement a target-specific HIDL Thermal 2.0 provider only after the exact TMU/thermal sysfs ABI and thermal-zone mapping are verified. Preserve kernel and framework thermal mitigation; do not suppress sensors, invent temperatures/thresholds, or disable throttling/shutdown behavior. Runtime thermal validation remains outstanding.

### Health HAL
- Android 10 integration must be evaluated against the Health HIDL 2.0 contract. The interface reports battery and charger properties through IHealth and callbacks; AOSP's Health implementation can bridge legacy battery-monitor/sysfs inputs, but the existence of that helper does not prove target-specific sysfs compatibility.
- SM-T536's SM5703 battery/charger kernel path is identified, but exact /sys/class/power_supply nodes, property units, status/health/technology mapping, current/voltage sign conventions, capacity behavior, charger detection, and off-mode charger/recovery integration are not verified from the available raw payload.
- Safe integration direction: retain the existing kernel battery/charger drivers and derive a Health 2.0 provider from exact stock sysfs evidence. Do not fabricate battery values, hard-code capacity, or alter charging/protection limits. Verify BatteryService, charger and recovery consumers separately.

### Evidence boundary / status
- These are AOSP interface and integration-boundary findings, not proof that either HAL is implemented or operational on SM-T536.
- No HAL binary/service, VINTF declaration, init rule, SELinux policy, product package, threshold table or sysfs mapping was created or activated. No build, flash, ADB or device operation occurred.
- Remaining blockers: exact AVG5 raw SYSTEM/VENDOR payload and init/ueventd configuration; exact thermal-zone and power-supply sysfs inventory; validated property units and semantics; provider implementation; VINTF/init/SELinux integration; controlled build and runtime thermal/charging tests.

References: AOSP Thermal mitigation (https://source.android.com/docs/core/power/thermal-mitigation); Android 10 release notes (https://source.android.com/docs/whatsnew/android-10-release); AOSP Performance and Health (https://android.googlesource.com/platform/docs/source.android.com/+/02a62fc2556af74122fd3ab113a393961bec4ec7/en/devices/tech/health/index.md); Health 2.1 implementation documentation (https://source.android.com/docs/core/perf/health/implementation-2-1).


## Android 10 DRM / MediaDrm compatibility boundary — 2026-12-23

- Android 10 is pre-Android-11 for DRM architecture. The framework uses the legacy HIDL DRM plugin path rather than the Android 13+ AIDL-only launch requirement. The HIDL DRM interface family includes 1.0, 1.1 and 1.2 by the Android 10 era; the exact version required by a vendor plugin must match its implementation and framework expectations.
- The DRM framework's MediaDrm/MediaCrypto APIs are only the client-facing contract. Protected playback additionally requires a scheme-specific plugin, compatible CryptoPlugin, secure codec/buffer path where required, and any hardware-backed TEE/OEMCrypto/secure-output chain claimed by the security level.
- The retained AVG5 inventory includes security/TEE and DRM-related candidates, including `libSecMMCodec.so` variants, but no complete matching Widevine plugin + OEMCrypto + trusted application + TEE OS/driver + secure storage/provisioning chain is established. A filename or isolated binary is not evidence of a usable Widevine implementation. `libSecMMCodec.so` must not be treated as a video codec or DRM plugin without caller/symbol proof.
- Preserve the existing security boundary: do not extract, publish, copy, regenerate, alter, or attempt to provision attestation keys, keyboxes, RPMB secrets, trustlets, secure-storage contents or vendor licensing credentials. Do not spoof Widevine L1/L3 or claim a security level without authorized end-to-end validation. Do not replace hardware-backed security with a fake service.
- No DRM service, plugin, VINTF entry, init rule, SELinux policy, key material or provisioning data was created/activated. No protected playback test was performed. Status: architecture research only; target compatibility and licensing/provisioning remain blocked.

References: AOSP DRM architecture (https://source.android.com/docs/core/media/drm); Android 10 HIDL DRM 1.2 interface (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-release/drm/1.2/); AOSP DRM HIDL 1.0 implementation (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-release/drm/1.0/).


## Android 10 Camera HAL compatibility boundary — 2026-12-23

The existing exact-AVG5 inventory was reviewed; camera ELF architecture and dependency families were not rediscovered. It records the target camera HAL as ELF32 ARM with direct dependencies in the Exynos camera/V4L2/scaler/JPEG/ION and camera-metadata families. This confirms that the target camera path is not just an isolated generic AOSP camera module: it depends on the Samsung/Exynos camera stack and matching kernel interfaces.

Android 10 uses the HIDL Camera HAL boundary (Android 8.0 introduced HIDL for camera); a binderized provider exposes `ICameraProvider`, `ICameraDevice` and `ICameraDeviceSession`. AOSP's legacy provider wrapper can adapt a legacy `camera_module_t` implementation, but that does not automatically convert a HAL1-only implementation into a compliant HAL3 pipeline. Camera HAL1 is deprecated and HAL3 is recommended for devices launching on Android 9 or later. Android 10 defines camera device HAL 3.5 and provider/module version updates, but the exact version implemented by this T536 binary must be read from its module/device version fields and symbols; do not assign 3.5 by platform version alone.

Still unverified for SM-T536: exact raw `camera.*.so` bytes and exports; module and device API versions; whether the device exposes HAL1 or HAL3; camera sensor IDs/model and count; sensor/actuator/EEPROM wiring and V4L2 subdevice graph; supported formats/resolutions/stream combinations; camera metadata/static characteristics; firmware and tuning files; JPEG/scaler/ION/gralloc buffer interoperability; full `DT_NEEDED` and `dlopen()` closure; required init/ueventd/SELinux permissions; and successful Android 10 provider enumeration/capture. Existing external camera/emulator providers are not substitutes for the integrated Exynos camera path.

No provider service, camera package, VINTF declaration, init rc, XML, firmware, ueventd permission or SELinux policy was created or enabled. Camera use is low priority for this user, but the HAL remains in the compatibility inventory and is not declared working. Status: Android 10 interface/wrapper research closed; target implementation/runtime validation blocked on exact AVG5 payload and sensor/kernel evidence.

References: AOSP Camera HAL architecture (https://source.android.com/docs/core/camera/camera3); Camera HAL version history (https://source.android.com/docs/core/camera/versioning).


## Android 10 GNSS / location compatibility boundary — 2026-12-23

The preserved AVG5 location audit was reviewed; its package/config discovery was not repeated. It records the stock FusedLocation package/service, Samsung SLocation metadata and a legacy `gps.xml` with Broadcom UART/GPIO/LBS settings (including `/dev/ttySAC1` and a Samsung GPS power sysfs path). These are stock software/config references only: they do not prove that the Wi-Fi-only SM-T536 board has an installed GNSS receiver, that the referenced UART/GPIO nodes exist on this board, or that a compatible native GPS HAL is present. Treat the legacy config as a candidate artifact, not a wiring recipe.

For Android 10, the relevant GNSS framework boundary is HIDL `android.hardware.gnss@2.0`, inheriting 1.1/1.0 interfaces; Android 10 AOSP source defines `IGnss` 2.0 and its service registration. The later HIDL 2.1 interface is not required merely because it exists in newer AOSP branches. A native GNSS HAL still requires an actual receiver/transport, matching vendor binary and dependencies, firmware/config, power/permission rules, and runtime callback/location validation. The fused network location provider is a separate software service and does not establish satellite GNSS hardware.

No GNSS provider service, manifest/VINTF declaration, init rule, GPS config, firmware, permissions or SELinux policy was enabled or copied. GPS remains explicitly optional/deferred per user requirement; do not spend implementation effort unless the project goal changes or board evidence proves a receiver is required. No GPS function or location accuracy is claimed.

References: Android 10 AOSP GNSS HIDL 2.0 interface (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-dev/gnss/2.0/IGnss.hal); AOSP HAL architecture and wrapped legacy HALs (https://source.android.com/docs/core/architecture/hal).


## NFC and cellular telephony product-scope disposition — 2026-12-23

The current SM-T536 closure matrix and retained stock/kernel inventory were checked. No target NFC controller, NFC kernel driver/device-tree node, NFC HAL provider or NFC-specific firmware has been identified. Android 10 has an NFC framework/HAL architecture, but framework availability does not establish physical NFC hardware. Do not add `android.hardware.nfc` feature declarations, NFC service packages, firmware, VINTF entries or permissions for this product absent exact board evidence.

The target is the Wi-Fi-only SM-T536 variant. Cellular modem, SIM, RIL, IMS, carrier configuration and telephony data services are not product requirements. This exclusion is limited to the cellular product stack: the audited audio HAL has direct dependencies with RIL-related names (including `libaudio-ril.so` and Samsung RIL client libraries). Their actual role may be legacy audio integration; do not strip, stub or omit them solely because the tablet is Wi-Fi-only. Keep them in dependency closure review until exact symbols and runtime loading establish whether they are required.

No NFC or telephony packages/services/features/VINTF/init/SELinux configuration were added or activated. These are product-scope exclusions, not a successful runtime test. Reopen only if exact hardware evidence contradicts the Wi-Fi-only/no-NFC inventory.
