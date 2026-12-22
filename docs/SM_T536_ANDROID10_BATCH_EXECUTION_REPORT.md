# SM-T536 Android 10 — Batch execution report

Date: 2026-12-22
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx / Exynos 7870
Goal: direct upgrade to Android 10. This is a device-upgrade project, not an LCH OS build.

## Executive result

The remaining project stages were reviewed together as far as verified evidence allows. A new security-enabled kernel-only CI compile has now passed, including TIMA/RKP and the Android cgroup options. The project is still **not yet buildable**: there is no complete Android 10 device tree, approved vendor blob set, Android 10 boot image, or ROM ZIP.

No commands were run on the tablet. No bootloader, partition, recovery, or firmware was changed. Nothing was flashed.

## Stage 2 — Android 10 device configuration

**Result: scaffold exists; active configuration remains blocked.**

Available:
- Exact model/codename/SoC and AVG5 stock baseline are recorded.
- Research templates exist under `device/samsung/matisse10wifikx/` for BoardConfig, product registration, device packages, fstab, init, overlays and SELinux notes.
- Stock AVG5 userspace/HAL evidence is 32-bit ARM, but a public exact-codename LineageOS 22.1 reference tree selects ARM64 primary + ARM32 secondary. Android 10 userspace architecture is therefore unresolved; neither configuration is activated.
- A newer exact-codename tree was cross-checked for platform, boot, partition, HAL and WLAN clues. Its settings are Android 15-era references only and were not copied.
- Stock partition labels and mount points are known from AVG5 fstab.

Not safe to finalize:
- Exact PIT and partition sizes/offsets/capacities are unavailable.
- Android 10 first-stage mount, system-as-root, AVB and encryption design are unresolved.
- Complete AVG5 proprietary vendor binaries are not present as an approved extractable set.
- Hardware/vendor ABI closure and VINTF requirements are incomplete.
- Physical board revision and bootloader-selected DTB are not proven.

**Decision:** keep all templates as templates. Do not create active BoardConfig/product files with guessed values. See `docs/SM_T536_ANDROID10_EXTERNAL_DEVICE_TREE_CROSSCHECK.md` for the new reference-only findings.

Fresh exact AVG5 ELF artifact re-analysis:
- Re-opened retained artifact `17438534170` (no new firmware download or device access).
- Parsed 543 candidate ELF/module records: 541 ELF32 ARM, 2 ELF64 AArch64.
- The two 64-bit objects are the QCA CLD kernel module and `lib64/libSecMMCodec.so`; a 32-bit same-SONAME `lib/libSecMMCodec.so` also exists.
- This makes ARM32 primary the first Android 10 userspace test priority, but the ABI is not finalized until the 64-bit codec usage and complete linker/HAL closure are reviewed.
- Seven DT_NEEDED basenames are absent from the retained SYSTEM path inventory; these are candidates only, not confirmed runtime failures.
- Added reproducible summarizer `tools/summarize_avg5_elf_audit.py` and report `docs/SM_T536_ANDROID10_AVG5_ELF_AUDIT_SUMMARY.md`. The script was run locally against the retained artifact and reproduced 543 objects / 7 candidate missing dependency names.


Additional driver/HAL cross-check completed:
- The exact-codename LineageOS 22.1 tree has a 129-path proprietary extraction manifest (25 app/TEE, 3 binaries, 33 etc/config/firmware, 57 lib/module/OMX, 11 vendor paths). The repository README says the blobs themselves are excluded.
- WLAN cross-check exposed an internal inconsistency in that newer tree: its manifest lists `qca_cld_wlan.ko`, while BoardConfig names `wlan.ko`; the init fragment comments out driver insertion. This cannot be used as a known-good WLAN recipe.
- Our exact AVG5 evidence remains: stock ramdisk inserts `cnss_sdio.ko`; the stock QCA CLD module advertises SDIO ID `0271:0701` and a 3.18.14 ARM64 vermagic. Firmware/NVRAM and module-to-kernel pairing remain unresolved.
- The exact CNSS source was compared with all four SM-T536 DTS variants: required `vdd-wlan-supply`, `wlan-en-gpio` and `wlan-host-wake` property names match. All four variants use WLAN_EN GPD3_6, HOST_WAKE GPA2_2 and active-high `cnss_dcdc_en` on GPA0_6. The source raises WLAN_EN, waits 10 ms and enumerates SDIO. This closes the static property-name check only; physical/runtime behavior and QCA CLD load order remain open.
- Bluetooth QCOM Rome/HCI UART configuration in the newer tree is not accepted as proof of the exact AVG5 controller.
- Follow-up AVG5 ramdisk review found no retained Bluetooth HCI attach, UART init, firmware-loader or Bluetooth service sequence. DTS/power driver agree on `qca,qca6174` and GPIO order, but defconfig calls the power-driver option `CONFIG_BT_QCA9377`; HCI transport and firmware remain unresolved.
- Exact AVG5 DTS identifies QCA6174, and the pinned kernel power-controller match table accepts `qca,qca6174`; GPIO order maps BT_EN GPD4_0, BT_WAKE GPA1_2 and HOST_WAKE GPA1_6. The defconfig enables the QCA9377 rfkill/power driver but disables HCIUART, so the Bluetooth HCI transport/firmware path is still unresolved and the newer tree's UART recipe is rejected.
- Re-opened the preserved AVG5 ramdisk: stock init grants Bluetooth access to `/dev/ttySAC0` and `rfkill0`, uses `/efs/bluetooth/bt_addr`, and starts `wcnss_filter` when `wc_transport.start_hci=true`. This supports a Qualcomm userspace HCI/filter path despite kernel HCIUART being disabled. Exact firmware request names and attach sequence remain open.
- Audio/sensors/graphics HIDL choices in the Android 15 tree are reference-only; Android 10 interface compatibility is still open.

See `docs/SM_T536_ANDROID10_VENDOR_HAL_CROSSCHECK.md` for the categorized evidence and next validation gates.

## Stage 3 — Kernel, boot and hardware integration

**Result: kernel-only baseline compile passed; Android 10 integration remains blocked.**

Verified:
- Exact-device kernel source commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Linux version: 3.18.14.
- Defconfig: `matisse10wifi_00_defconfig`.
- Earlier baseline CI produced `Image.gz` (run `50819696740`).
- New CI run `51007507259` completed successfully with `CONFIG_TIMA_RKP=y`, `CONFIG_CPUSETS=y`, `CONFIG_MEMCG=y`, and `CONFIG_BLK_CGROUP=y`.
- New `Image.gz` SHA-256: `73f4654d6981772ae57d7078cb889f87eca6ad5ae6350b333c0cca5e8d2b46a3`.
- Artifact `17525856072` preserves the kernel image, build log, generated config and summary.
- Source audits have documented the likely RT5659 audio card path, K2HH accelerometer, Bluetooth UART/rfkill clues, and Qualcomm CNSS WLAN board wiring.

Still missing:
- Android 10 kernel patch/integration and module ABI validation.
- Exact runtime WLAN module/firmware pairing and Bluetooth HCI/firmware mapping.
- Audio mixer selection and HAL route validation.
- Exact bootloader DTB selection and boot-image repacking recipe.
- Android 10 init/fstab/SELinux integration and hardware runtime tests.

**Decision:** the kernel compile is not a bootable kernel package and must not be flashed.

## Stage 4 — Full Android 10 ROM build

**Result: not started; build prerequisites are absent.**

- No complete LineageOS 17.1 source tree has been synced and pinned to resolved SHAs.
- No active SM-T536 Android 10 product/device configuration exists.
- No complete approved vendor blob set or final proprietary-files manifest exists.
- No reproducible lunch target or complete host build environment has been validated.

**Decision:** do not claim a ROM build or produce a placeholder ZIP. Start a full ROM build only after the device, vendor, kernel and partition gates are met.

## Stage 5 — ROM validation and test preparation

**Result: blocked because no ROM or boot image exists.**

Validation that cannot yet be performed:
- ROM ZIP integrity and payload checks.
- boot/recovery image header and partition-fit checks against exact PIT capacities.
- VINTF, SELinux enforcing, module loading and HAL compatibility tests.
- First boot, display/touch, Wi-Fi, Bluetooth, audio, sensors, storage, charging and sleep/wake tests.

Before any device-side test, a complete verified stock restore package and recovery procedure must be preserved. Device testing must be supervised by an experienced adult.

**Decision:** no flashing, unlocking, repartitioning, wiping or recovery replacement.

## Artifact inventory check

The main project repository's Actions artifact list was checked (27 artifacts). It contains preserved AVG5 boot/ramdisk evidence, kernel source/reference collections, system inventory audits, graphics/ION audits and kernel build probes. It does **not** contain a PIT file or complete AVG5 AP firmware archive. The system audit artifacts are inventory/hash/ELF metadata, not a complete system image or approved proprietary blob collection.

## Next hard requirements

1. Obtain and verify the exact SM-T536 KOO AVG5 firmware/PIT from a trusted source; parse PIT read-only and record partition capacities.
2. Preserve and inspect a complete exact AVG5 system/vendor extraction; build a licensed, checksum-recorded proprietary file set.
3. Resolve WLAN, Bluetooth, audio, graphics and sensors runtime compatibility.
4. Pin and sync the Android 10 source baseline; then create active product/device files using verified values only.
5. Integrate and build the Android 10 kernel/boot chain, then attempt the first full ROM build.
6. Validate all output artifacts and establish a verified stock restore path before any device test.

## Progress summary

| Stage | Current result |
| --- | --- |
| 1. Hardware/stock research | Nearly complete; evidence gaps remain |
| 2. Android 10 device configuration | Research scaffold creation complete; active build configuration blocked |
| 3. Kernel/boot/hardware integration | Kernel-only compile passed; Android 10 integration blocked |
| 4. Full Android 10 ROM build | Not started |
| 5. ROM validation/test preparation | Blocked; no ROM exists |

This report deliberately distinguishes completed research and kernel compilation from a buildable or installable Android 10 upgrade.


## New research progress — Android 10 Exynos 7870 comparison baseline (2026-12-21)

A related Samsung SM-T580 / gtaxlwifi LineageOS 17.1 and Android 10 device-tree/kernel/vendor set was located and audited. These repositories provide a realistic Android 10-era reference for common Exynos 7870 components, including ARM64+ARM32 ABI layout, 3.18 kernel family, separated DTB boot flow, Samsung HAL patterns and the shared eMMC by-name namespace.

This is a research milestone only. SM-T580 is not SM-T536. Its partition sizes, display/touch/sensor configuration, DTB, recovery settings and vendor binaries are not approved for SM-T536. The related tree has not been imported into the active build tree. The SM-T536 Android 10 device configuration therefore remains blocked pending exact PIT/partition proof, correct SM-T536 vendor extraction and Android 10 integration review.

Detailed audit: docs/SM_T536_ANDROID10_EXTERNAL_DEVICE_TREE_AUDIT.md.


## Latest continuation — exact AVG5 HAL direct dependency closure (2026-12-22)

A repeated exact AVG5 SYSTEM audit artifact (artifact ID `17527307434`, workflow run `51011001303`) reported the same SYSTEM image SHA-256 as the prior audit. A read-only direct ELF dependency check was completed for three target binaries:

- `bin/wcnss_filter`: 7/7 direct `DT_NEEDED` basenames present in the retained SYSTEM inventory.
- `lib/hw/audio.primary.universal7870.so`: 19/19 present, including tinyalsa/tinycompress/audioroute and Samsung processing/RIL-named libraries.
- `lib/hw/sensors.universal7870.so`: 7/7 present.

This closes only direct dependency basename presence for those three files. It does not establish transitive closure, Android 10 linker namespace compatibility, symbol/API compatibility, firmware selection, HAL service registration or runtime operation. The project must retain RIL-named audio dependencies until their actual role is understood.

The exact AVG5 driver/firmware audit and master closure matrix were updated with this result. No tablet-side commands or hardware changes were made.

## Remaining hard blockers — unchanged

The project cannot honestly complete a full Android 10 ROM or install package from the currently retained evidence. Exact AVG5 PIT/partition geometry, complete raw proprietary payloads/configuration, authoritative board revision, resolved source SHAs and a pinned build host are absent. Bootloader acceptance, encryption, HAL runtime, and all hardware behavior require controlled device validation after a verified stock restore path exists. These are hard evidence gates, not tasks that can be safely closed by writing guessed configuration or generating a placeholder ZIP.


## Android 10 audio-policy migration check (2026-12-22)

AOSP Android 10 documentation was checked against the exact legacy configuration filenames retained in the AVG5 inventory:

- Android 10 removes support for the legacy `audio_policy.conf` format and the `USE_XML_AUDIO_POLICY_CONF` build flag. The stock AVG5 `audio_policy.conf` is therefore reference-only and cannot be installed as the active Android 10 policy file.
- Android 10 needs an `audio_policy_configuration.xml` describing the real target audio topology. Because the retained audit artifact contains paths/hashes but not the XML bytes, no routes, ports, profiles or mixer control values were invented.
- AOSP documents a default HIDL Core Audio HAL wrapper around legacy shared-library HALs. This means legacy module format alone does not disqualify the stock Samsung HAL, but the exact module ABI, symbol/dependency compatibility, effects configuration, service registration and runtime remain unproven.

Updated the vendor/HAL cross-check and master investigation matrix. This closes the Android 10 policy-format question only; audio configuration and runtime remain blocked on the exact stock XML/binary contents and later controlled validation.


## Android 10 sensors HAL compatibility check (2026-12-22)

AOSP Sensors HAL documentation was checked against the retained AVG5 module inventory. Android 10 supports Sensors HAL 2.0 for new and upgraded devices, but HAL 2.0 is not backward-compatible with 1.0 and requires an FMQ-based `ISensors` implementation. AOSP also documents HIDL passthrough wrapping for legacy HALs on upgraded devices.

For this pre-Treble SM-T536, the safe first candidate is to retain `sensors.universal7870.so` and investigate the HIDL 1.0 passthrough wrapper, rather than relabeling the binary as HAL 2.0. The exact module bytes/exported symbols, sensor list/handles, calibration and runtime behavior are not present in the retained artifact, so wrapper compatibility is not yet proven. The exact K2HH accelerometer path remains the only established sensor hardware path; no additional sensor types are inferred.

Updated the vendor/HAL cross-check and master investigation matrix. This closes the Android 10 sensor HAL version-selection research boundary only; implementation and device validation remain open.


## Android 10 Power HAL compatibility check (2026-12-22)

The exact AVG5 audit identifies `power.exynos5.so` as an ELF32 ARM legacy power-module candidate. Android 10-era AOSP FCM level 4 allows HIDL Power HAL versions 1.0–1.3 as optional, and AOSP's default HIDL Power 1.0 implementation wraps a legacy `power_module_t`. The standard wrapper is therefore the first integration candidate to investigate.

The retained artifact does not contain the raw module bytes or exported symbols, so it is not yet proven that this Samsung binary exposes a compatible module interface. Exact sysfs nodes, CPU/GPU hint operations, service registration, SELinux policy and runtime behavior are also unverified. No frequencies, governor controls or boost values have been guessed. Thermal and battery protections must remain enabled.

Updated the vendor/HAL cross-check and master investigation matrix. This closes only the Android 10 interface-selection research boundary; Power HAL implementation remains blocked on exact binary/source evidence and controlled validation.


## Android 10 Thermal HAL compatibility check (2026-12-22)

AOSP Android 10 documentation was checked against the retained SM-T536 kernel and SYSTEM inventory. Android 10's thermal mitigation design uses HIDL Thermal HAL 2.0 to expose current temperatures, thresholds, severity-change callbacks and cooling-device information. Thermal HAL 1.0 provides only the older polling contract and does not report current throttling severity, so it is not a complete Android 10 implementation.

The SM-T536 investigation has established the Exynos TMU/thermal framework and CPU/GPU cooling source paths, but exact runtime thermal-zone enumeration, sensor type/name mapping, trip thresholds, cooling-device states and sysfs control semantics remain unknown. No target Thermal HAL provider was identified in the retained SYSTEM inventory. Therefore no provider, threshold table, or sysfs mapping was invented; implementation remains blocked on exact kernel/runtime evidence and later controlled validation. Thermal throttling and shutdown protections must remain enabled.

Updated the vendor/HAL cross-check and master investigation matrix. This closes only the Android 10 Thermal HAL interface-selection research boundary; implementation and device validation remain open.


## Android 10 Health HAL compatibility check (2026-12-22)

AOSP Health documentation was checked against the SM-T536 kernel/SYSTEM evidence. Android 10's target is HIDL Health 2.0 (IHealth), which replaces the older healthd battery-properties path with callbacks and battery/charging information queries. Health 2.1 is an Android 11-era interface and is not the baseline for this Android 10 port. AOSP's Health 2.0 implementation reads /sys/class/power_supply/* and can be reused when the board's actual sysfs interface is known.

The SM-T536 has an identified SM5703 fuel-gauge/charger driver path, but the retained evidence does not establish the actual runtime power_supply names, attributes, units, sign conventions or charging-state mapping. No target Health HAL provider was found in the retained SYSTEM inventory. The normal framework, off-mode charger and recovery must all use correct battery information; in particular, recovery battery checks must not be replaced with an always-healthy stub.

Updated the vendor/HAL cross-check and master investigation matrix. This closes only the Android 10 Health HAL version-selection research boundary; implementation, SELinux/VINTF integration and controlled battery/charging validation remain open.


## Android 10 Memtrack HAL compatibility check (2026-12-22)

AOSP Android 10 Memtrack interface/build sources were checked. The Android 10 interface is HIDL `android.hardware.memtrack@1.0`; AOSP supplies a default passthrough service for legacy libhardware modules, and Android 10 device product examples package a device-specific memtrack module alongside the generic implementation and service.

The retained SM-T536 AVG5 inventory lists `memtrack.exynos5.so`, but does not contain its raw bytes, exported symbols, module API/version, dependency closure or runtime accounting results. It is therefore a candidate only, not a proven compatible HAL. The exact `memtrack_module_t` contract and meaningful per-process GPU/graphics memory records must be verified before enabling the wrapper. No dummy or always-zero provider, active product package, service rc, VINTF entry or SELinux rule was created.

Updated the vendor/HAL cross-check and master investigation matrix. This closes only the Android 10 Memtrack interface-selection research boundary; implementation and runtime validation remain open.


## Android 10 Lights HAL compatibility check (2026-12-22)

AOSP Light HAL sources were checked for the Android 10 interface boundary. The selected interface is HIDL `android.hardware.light@2.0` (`ILight`); AOSP's default HIDL implementation can bridge a legacy libhardware lights module using `hw_get_module`. The newer AIDL Lights interface is a successor design and is not selected as the Android 10 baseline.

The retained SM-T536 AVG5 SYSTEM inventory identifies only `lights.goldfish.so`, an emulator-specific module, and no target-specific lights provider. Exact LCD backlight sysfs path, maximum brightness, brightness mapping and any physical LED devices/triggers are also unverified. No goldfish module, guessed sysfs mapping, service rc, VINTF declaration, ueventd permission or SELinux rule was activated or invented.

Updated the vendor/HAL cross-check and master investigation matrix. This closes only the Android 10 Lights HAL interface-selection research boundary; target implementation and runtime validation remain blocked on exact stock sysfs/module evidence.


## Android 10 Bluetooth and Wi-Fi compatibility check (2026-12-22)

Reviewed the Android 10 AOSP interface architecture and retained SM-T536 evidence.

Bluetooth: the Android 10 HCI HAL boundary is HIDL `android.hardware.bluetooth@1.0`; HIDL 1.1 is available as an extension. The target Bluetooth controller, transport, firmware/NVM files, power/reset sequence, address source and vendor HAL/dependencies are not proven by the current AVG5 evidence. In particular, do not infer the Bluetooth controller from the `qca_cld_wlan` WLAN driver.

Wi-Fi: Android 10 uses HIDL Vendor Wi-Fi, Supplicant and Hostapd surfaces. The Vendor HAL is optional for ordinary STA/SoftAP; AOSP supports a legacy HAL shim. The retained kernel evidence identifies `qca_cld_wlan`, but exact userspace HAL, firmware/configuration, regulatory data, module parameters and runtime capabilities remain unverified. AOSP Qualcomm device examples are architecture references only and are not valid T536 firmware/HAL donors.

No Bluetooth/Wi-Fi service, firmware copy, init sequence, VINTF declaration, ueventd permission or SELinux policy was enabled or invented. This closes only the interface compatibility research boundary; implementation and runtime validation remain blocked on complete exact AVG5 payload and hardware-specific evidence.

AOSP references: https://source.android.com/docs/core/connect/wifi-hal ; https://source.android.com/docs/core/connect/bluetooth ; https://android.googlesource.com/device/google/marlin/+/refs/heads/android10-mainline-networking-release/device-common.mk .


## Android 10 DRM / Widevine compatibility check (2026-12-22)

Checked the Android DRM architecture documentation and Android 10 AOSP product integration. Android 10 (before the Android 11 architecture change) uses the MediaDrm framework with binderized vendor DRM plugins through HIDL. An Android 10 AOSP reference product (`device/google/sunfish`) packages `android.hardware.drm@1.0-impl`, `android.hardware.drm@1.0-service`, and separate `android.hardware.drm@1.2-service.clearkey` and `android.hardware.drm@1.2-service.widevine` services. This confirms the Android 10-era HIDL 1.2 service integration pattern, but does not prove compatibility of those binaries with SM-T536. ClearKey is a reference/test DRM scheme, not a Widevine replacement.

The existing AVG5 inventory notes 25 app/TEE candidates and Widevine/DRM/McClient/McRegistry-related files in a quarantined security payload group. Their exact bytes, versions, ABI, dependency closure, TEE client/trustlet pairing and provisioning state remain unverified. No device keybox, credential, trustlet or other security-sensitive payload was copied, modified, published or tested. No supported Widevine security level, secure decoder/buffer chain or protected-stream playback is proven for this target.

No target DRM plugin/service, product package, service rc, VINTF declaration or SELinux policy was enabled. Keep these inactive until authorized exact AVG5 provenance and the complete matching TEE/DRM chain can be established. This closes only the Android 10 DRM framework/interface research boundary; target implementation and runtime compatibility remain blocked.


## Android 10 Media Codec / OMX / Codec2 compatibility check (2026-12-22)

This task was checked against the current closure matrix first. Existing findings already recorded Exynos OMX codec candidates and MFC support; that discovery was not repeated. New work was limited to Android 10 API requirements and the specific remaining compatibility gaps.

The Android 10 CDD allows multimedia codec support through OMX and/or Codec 2.0 and strongly recommends Codec2. Devices that do not support Codec2 must include the corresponding AOSP OMX software codecs for supported formats. The Android 10 AOSP `sunfish` manifest declares both HIDL `android.hardware.media.omx@1.0` (`IOmx`, `IOmxStore`) and HIDL `android.hardware.media.c2@1.0` (`IComponentStore`). AOSP's generic Android 10 OMX service is compiled 32-bit; this is consistent with the current ARM32-first T536 hypothesis but does not validate the vendor codec binaries.

For SM-T536, exact Exynos OMX library bytes, OMX core/component registration, advertised codec names/capabilities, codec XML, firmware, MFC driver/ioctl ABI, gralloc/ION/DMABUF buffer compatibility, linker closure and any vendor Codec2 component store remain unverified. The existing 32-bit and 64-bit `libSecMMCodec.so` candidates are security/DRM-related and must not be misidentified as codec plugins. No foreign-device codec blobs/configuration were imported, and no hardware codec service, VINTF entry or SELinux rule was enabled.

Conclusion: Android 10 can be brought up with the AOSP software codec baseline, but T536 hardware codec acceleration and supported formats/resolutions are not established. Target implementation/runtime validation remain blocked on exact AVG5 payload and kernel/userspace ABI evidence.

References: Android 10 CDD media codec requirements (https://source.android.com/docs/compatibility/10/android-10-cdd); AOSP Android 10 `sunfish` manifest (https://android.googlesource.com/device/google/sunfish/+/refs/tags/android-10.0.0_r45/manifest.xml); AOSP OMX service build (https://android.googlesource.com/platform/frameworks/av/+/828ade30295441e7cbd6e9749a154d111eedab86/services/mediacodec/Android.bp).


## Android 10 USB gadget / port compatibility check (2026-12-22)

The current master closure matrix was checked first. It already records Samsung Android USB gadget/MTP kernel support and that host/device mode, charging and data behavior are not validated. That kernel feature discovery was not repeated.

This pass checked the Android 10 framework/HAL boundary. AOSP Android 10-era HIDL defines `android.hardware.usb@1.0` (`IUsb`) for USB port role/status control and `android.hardware.usb.gadget@1.0` (`IUsbGadget`) for setting/querying USB gadget functions. AOSP's gadget interface is asynchronous and returns status through callbacks. The Android framework also retains a legacy USB handling path when a gadget HAL is absent, so the target must not be assigned a HIDL service solely because it is an Android 10 port. AOSP's Android 10 crosshatch example configures MTP/PTP through ConfigFS and FunctionFS; this is a reference design, not a T536-specific implementation.

The exact SM-T536 active gadget path remains unknown: legacy `android_usb` versus ConfigFS, UDC/controller driver, enabled gadget functions, FunctionFS endpoint nodes, USB descriptors/IDs, OTG host support, role switching, and charging/data negotiation. No ConfigFS node or supported function is assumed from generic kernel documentation. No HIDL service, VINTF entry, init/ueventd rule or SELinux policy was added. The next evidence needed is the exact AVG5 init/ueventd/property configuration and the pinned kernel's USB controller/gadget config/source. Runtime host/device/OTG/MTP/charging validation remains deferred.

References: AOSP HIDL gadget 1.0 interface (https://android.googlesource.com/platform/hardware/interfaces/+/eb96d75ccffefaf66586d3e20814a3dd40f41a97/usb/gadget/1.0/IUsbGadget.hal); Android 10 ConfigFS reference (https://android.googlesource.com/device/google/crosshatch/+/android-10.0.0_r26/usb/UsbGadget.cpp); Linux gadget MTP Kconfig (https://android.googlesource.com/kernel/msm/+/android-10.0.0_r0.87/drivers/usb/gadget/Kconfig).


## Android 10 eMMC / microSD / vold compatibility check (2026-12-22)

The master closure matrix was reviewed before work. It already recorded eMMC/EXT4/microSD kernel support indicators, known AVG5 fstab mount labels, unknown partition capacities/offsets, and unresolved Android 10 first-stage mount/encryption design. Those facts were not re-investigated.

New work checked the Android 10 storage framework contract. Android 10 `fs_mgr` treats `first_stage_mount` entries separately and skips entries marked `vold_managed` in the ordinary filesystem mount pass; raw `emmc` partition entries are not filesystem mounts. The Android 10 CDD requires shared application storage to be available by default at `/sdcard` or through a symlink. AOSP distinguishes portable removable storage from optional adoptable storage; adopted media is repartitioned, encrypted and formatted using a supported filesystem such as ext4 or f2fs.

SM-T536 still lacks verified exact eMMC block symlink/by-name mapping, userdata filesystem and mount flags, microSD host/discovery path, vold configuration, fsck tools, FUSE/sdcardfs behavior, adoptable-storage support and encryption/key lifecycle. Exact PIT geometry and boot strategy remain prerequisites for a final first-stage fstab. No guessed block-device paths, final fstab, formatting, repartitioning or encryption changes were made. Runtime mount, card hotplug, fsck, encryption and recovery behavior remain untested.

References: Android 10 fs_mgr (https://android.googlesource.com/platform/system/core/%2B/refs/tags/android-10.0.0_r1/fs_mgr/fs_mgr.cpp); Android 10 CDD storage (https://source.android.com/docs/compatibility/10/android-10-cdd.pdf); AOSP storage configuration (https://source.android.com/docs/core/storage/config); adoptable storage (https://source.android.google.cn/docs/core/storage/adoptable?hl=en).


## Android 10 linker namespace compatibility check (2026-12-22)

The master closure matrix and vendor ELF audit were reviewed first. Existing evidence already contains the 543-object ELF class inventory, direct dependency basename scan, three direct path-presence closures and seven candidate unresolved `DT_NEEDED` names; none of those scans were repeated.

New work checked the AOSP Android linker namespace rules. AOSP describes legacy linker configuration for non-Treble devices, VNDK Lite for Treble devices using namespace isolation without full VNDK isolation, and full VNDK isolation for devices with a versioned vendor interface. AOSP's documented VTS launch-era requirements distinguish Android 9+ launches (full VNDK), Android 8.x launches (VNDK Lite), and non-Treble devices (legacy). SM-T536's stock baseline is Android 6.0.1, and the current project has not established a Treble vendor interface or VNDK snapshot. Android 10 as the target framework alone does not justify enabling `BOARD_VNDK_VERSION := current` or full namespace isolation. The provisional architecture choice is therefore Android 10's legacy/non-Treble linker path, pending evidence for any intentional Treble conversion.

The seven already-recorded names (`libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, `libfrsdk.so`, `libGLESv3.so`, `libseckeyprov.so`, `libloc_api_v02.so`) remain candidate gaps only. Basename absence from the retained SYSTEM inventory is not proof of a load failure: a library may be in another firmware partition, dynamically loaded, or referenced by a feature not selected for this Wi-Fi-only product. Presence likewise does not prove ABI, symbol, transitive dependency or runtime compatibility. Exact raw SYSTEM/VENDOR payloads are missing, so actual namespace/dependency closure cannot be established.

No linker override, widened namespace, foreign library copy, package removal or device change was made. Before enabling a HAL/service, future work must trace selected executable dependencies and `dlopen()` edges across exact stock partitions, verify ELF class/machine/SONAME/symlink/symbol closure, then inspect the generated linker configuration and validate in a controlled build/runtime. This is an architecture selection milestone only; vendor linker compatibility remains blocked.

References: AOSP linker namespace documentation (https://source.android.com/docs/core/architecture/vndk/linker-namespace); Android 10 legacy linker config (https://android.googlesource.com/platform/system/core/+/refs/tags/android-10.0.0_r1/rootdir/etc/ld.config.legacy.txt).


## Android 10 Thermal HAL / Health HAL research — 2026-12-23

The master closure matrix and prior hardware/HAL findings were reviewed first; the existing TMU and SM5703 kernel-driver discoveries were not repeated. AOSP documentation confirms Android 10's HIDL Thermal HAL 2.0 framework contract and the Health HIDL 2.0 integration model. Thermal 2.0 supplies sensor/cooling information and severity-change events; the framework relies on accurate severity reporting and thermal mitigation must not be disabled. Health 2.0 supplies battery/charger properties and callbacks; AOSP helper implementations can bridge legacy battery-monitor inputs, but do not prove the target's sysfs ABI.

For SM-T536, the kernel TMU and SM5703 battery/charger paths are known candidates only. Exact thermal-zone and power_supply sysfs nodes, units, thresholds, current/voltage semantics, property mapping, charger detection, and off-mode charger/recovery behavior remain unverified because the complete raw AVG5 payload/configuration is unavailable. No target HAL provider, VINTF entry, init rule, SELinux policy, product package or guessed mapping was created or activated. No build, flash, ADB or tablet operation occurred. Next evidence required: exact AVG5 sysfs/init/ueventd inventory, followed by provider implementation and controlled build/runtime validation.

References: AOSP Thermal mitigation (https://source.android.com/docs/core/power/thermal-mitigation); Android 10 release notes (https://source.android.com/docs/whatsnew/android-10-release); AOSP Performance and Health (https://android.googlesource.com/platform/docs/source.android.com/+/02a62fc2556af74122fd3ab113a393961bec4ec7/en/devices/tech/health/index.md).


## Lights HAL / Memtrack HAL Android 10 research closure — 2026-12-23

The existing Lights and Memtrack investigations were checked first; no hardware discovery was repeated. The closure matrix now distinguishes interface research from target implementation.

- Lights: Android 10's applicable interface is HIDL `android.hardware.light@2.0`. AOSP supplies a legacy libhardware wrapper pattern. The T536 backlight PWM/KTD3156B hardware path is already documented, but the retained stock inventory only found emulator-specific `lights.goldfish.so`; exact backlight sysfs node, maximum value, brightness curve, and LED devices remain unknown. Do not package the emulator module or invent sysfs mappings.
- Memtrack: Android 10 provides HIDL `android.hardware.memtrack@1.0`; AOSP's default passthrough service can bridge a legacy libhardware module. `memtrack.exynos5.so` remains a filename-level candidate only: raw ELF, `memtrack_module_t` exports/API, dependency closure, and meaningful per-process GPU/graphics accounting are not verified. Do not substitute fabricated or always-zero records.
- Neither HAL was implemented or enabled. No product packages, service rc, VINTF declarations, ueventd rules, SELinux policy, or device configuration were changed. No build, flash, ADB or tablet operation occurred.
- Remaining blockers: exact raw AVG5 payload and init/ueventd/sysfs evidence; target module/API inspection; accurate mapping and permissions; provider/service/VINTF/SELinux integration; controlled build and runtime brightness/memory-accounting tests.

References: AOSP HAL overview (https://source.android.com/docs/core/architecture/hal); Android 10 device example showing Light and Memtrack HIDL packages (https://android.googlesource.com/device/google/sunfish/+/refs/heads/android10-d4-release/device.mk); AOSP Memtrack 1.0 interface and passthrough service (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-release/memtrack/1.0/).


## Android 10 DRM / MediaDrm research — 2026-12-23

The master closure matrix and prior TEE/security inventory were reviewed first. Existing Trustonic/MobiCore and `libSecMMCodec.so` candidate discoveries were not repeated. AOSP documents the pre-Android-11 DRM architecture separately from the Android 11+ architecture; Android 10 uses the legacy HIDL plugin model, with HIDL DRM interface versions available through the 1.x family (including 1.2). MediaDrm/MediaCrypto framework availability alone does not provide a working scheme plugin or hardware-backed protection.

For SM-T536, the exact matching Widevine DRM plugin, OEMCrypto library, TEE OS/driver, trusted applications, secure storage/RPMB provisioning and secure codec/output path are not established. The existing 32-bit/64-bit `libSecMMCodec.so` candidates are not proven to be a DRM plugin or ordinary codec. No security keys, keyboxes, trustlets or provisioning data were accessed or modified; no DRM service, VINTF, init or SELinux configuration was enabled. No protected playback or security-level claim is made. Implementation remains blocked on authorized exact vendor payload/trust-chain evidence and controlled validation.

References: AOSP DRM architecture (https://source.android.com/docs/core/media/drm); Android 10 HIDL DRM 1.2 interface (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-release/drm/1.2/).


## Bluetooth/Wi-Fi Android 10 integration gate recheck — 2026-12-23

The existing detailed Bluetooth/Wi-Fi crosscheck was reviewed before this pass; no GPIO, DTS, module, firmware-candidate or UART discovery was repeated. The official AOSP Wi-Fi interface description confirms three distinct surfaces: Vendor Wi-Fi HAL, Supplicant HAL and Hostapd HAL. Vendor HAL is optional for ordinary infrastructure STA and SoftAP, but required for Wi-Fi Aware and RTT; AOSP provides a HIDL shim path over the legacy Wi-Fi HAL. Therefore the minimum Wi-Fi goal should remain ordinary STA first; do not package optional Vendor HAL features or advertise Aware/RTT without evidence. Android 10 predates the AIDL migration, so use the HIDL-era contracts.

Bluetooth remains on the HIDL HCI boundary (`android.hardware.bluetooth@1.0`, with 1.1 extension available). The service interface alone does not implement the controller-specific UART/transport, firmware download, reset/power, address, or vendor initialization. The retained T536 evidence still lacks a proven controller/transport mapping and complete HCI bring-up sequence. In particular, WLAN's QCA CLD driver does not identify the Bluetooth controller.

No packages, service rc, firmware files, VINTF declarations, ueventd permissions or SELinux rules were added or activated. No device/ADB/runtime test occurred. Wi-Fi and Bluetooth interface research is closed; implementation remains blocked on exact AVG5 raw payload, controller-specific evidence and later supervised runtime validation.

References: AOSP Wi-Fi HAL overview (https://source.android.com/docs/core/connect/wifi-hal); Android 10-era HIDL Bluetooth 1.1 interface definition (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-release/bluetooth/1.1/).


## Android 10 Camera HAL compatibility check — 2026-12-23

The current closure matrix and vendor crosscheck were inspected first. Existing stock audit already records an ELF32 ARM camera HAL and Exynos camera/V4L2/scaler/JPEG/ION/metadata dependency families; that discovery was not repeated. Public AOSP Android 10 architecture research confirms the HIDL camera provider/device/session boundary and the availability of a legacy provider wrapper around `camera_module_t`. Camera HAL1 remains supported for legacy devices but is deprecated; HAL3 is recommended for devices launching on Android 9 or later. Android 10 adds camera device HAL 3.5 and camera module updates, but platform version alone does not prove the T536 vendor module implements those versions.

Target gaps remain: raw camera HAL binary and exports; module/device API version; HAL1-vs-HAL3 support; actual sensor IDs/count and V4L2 subdevice topology; metadata and stream capability tables; tuning/firmware; JPEG/scaler/ION/gralloc buffer compatibility; full dependency closure; init/ueventd/SELinux requirements; and provider enumeration/capture runtime evidence. The emulator/external camera provider is not a substitute for the integrated Exynos hardware stack.

No camera provider service, product package, VINTF entry, init rule, XML, firmware, permissions or SELinux policy was created/activated. No build or device test occurred. Camera is low priority but retained in the system compatibility checklist. Result: interface research closed; target implementation/runtime remains blocked.

References: AOSP Camera HAL architecture (https://source.android.com/docs/core/camera/camera3); AOSP Camera HAL version history (https://source.android.com/docs/core/camera/versioning).


## Android 10 GNSS/location disposition — 2026-12-23

The existing AVG5 location audit and master matrix were checked first. The static audit already records the FusedLocation service, Samsung SLocation metadata and legacy `gps.xml` references to Broadcom UART/GPIO/LBS (`/dev/ttySAC1`, Samsung GPS power sysfs). This is not proof that a GNSS receiver exists on the Wi-Fi-only SM-T536 board or that the paths are valid for its selected DTB. No repeat extraction was performed.

Android 10's GNSS framework contract is HIDL `android.hardware.gnss@2.0` (with 1.1/1.0 inheritance); the AOSP Android 10 interface defines the callback/configuration/debug/measurement extensions. Fused network location is separate from satellite GNSS hardware. The target native GNSS module, raw API/dependencies, receiver/transport, firmware, power/permissions and runtime behavior remain unproven. Do not activate legacy Broadcom config or fabricate a provider without board proof.

Because GPS is not a user requirement, GNSS is now explicitly optional/deferred, not a blocker for the Android 10 base OS. No service, VINTF, init, firmware, permission or SELinux changes were made; no device test occurred. Reopen only if GPS becomes required or exact board evidence demonstrates an essential dependency.

References: Android 10 AOSP GNSS HIDL 2.0 interface (https://android.googlesource.com/platform/hardware/interfaces/+/refs/heads/android10-dev/gnss/2.0/IGnss.hal); AOSP HAL architecture (https://source.android.com/docs/core/architecture/hal).


## NFC / cellular telephony scope closure — 2026-12-23

The existing master matrix and retained SM-T536 inventory were checked first; no repeated hardware extraction was performed. No NFC controller, DT node, kernel driver, HAL provider or firmware is evidenced for this target. Although Android 10 supports an NFC framework/HAL architecture, it must not be included as a product capability without hardware evidence. NFC is marked not applicable for the current target.

SM-T536 is the Wi-Fi-only variant, so modem/SIM/RIL/IMS/carrier/cellular data stack is not a product requirement and is marked not applicable. Important exception: the previously audited audio HAL directly references RIL-named libraries (`libaudio-ril.so` and Samsung RIL client libraries). These names do not prove cellular functionality or dispensability; retain them in dependency closure until exact symbol/runtime evidence resolves their purpose. Do not delete or stub them as part of telephony exclusion.

No product packages, feature declarations, services, VINTF, init, firmware or SELinux policy were changed/activated. These are documented scope exclusions only; no build or device test is claimed.
