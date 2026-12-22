# Direct Android 10 port plan — Samsung SM-T536

Last updated: 2026-12-21

## Decision

The project target is now **Android 10 directly**, not an Android 7.1.2 → 8.1 → 9 → 10 upgrade ladder.

- Device: Samsung Galaxy Tab 4 Advanced
- Exact model: `SM-T536`
- Codename: `matisse10wifikx`
- SoC: Samsung Exynos 7870
- Stock baseline: Android 6.0.1, `T536KXU1AVG5` / KOO
- Target platform: Android 10
- Candidate ROM base: LineageOS 17.1 (candidate only; exact-device compatibility is not established)

The repository name `T-536-Android-7.1.2` is retained for now to avoid changing repository identity without permission. Its active development target is Android 10.

## Stock ramdisk / init / fstab review

The preserved AVG5 ramdisk facts and Android 10 migration cautions are consolidated in `docs/AVG5_RAMDISK_ANDROID10_PORT_REVIEW.md`. Key points: stock uses `zygote32`; fstab names SYSTEM/CACHE/USERDATA/EFS/HIDDEN but does not prove partition geometry; stock SYSTEM `verify`, USERDATA `encryptable=footer`, and DTB `androidboot.selinux=disabled` must not be blindly inherited. The full init/fstab text still needs line-by-line review from the preserved artifact before drafting active files.

## Android 10 reference study

The first system-first compatibility study is recorded in `docs/ANDROID_10_SYSTEM_FIRST_COMPATIBILITY.md`. It examines a LineageOS 17.1 Exynos 7870 reference device (SM-T585) only for reusable architecture patterns. Its board values, boot parameters, partition sizes, init/fstab, Wi-Fi paths and vendor blobs are explicitly not transferable to SM-T536.

## User clarification: system-first Android 10 upgrade

The immediate implementation strategy is to bring up the Android 10 system first while preserving the existing SM-T536 kernel, device drivers, and hardware configuration wherever technically possible.

- Do not replace the kernel or drivers as a first step.
- First test whether the pinned stock-era 3.18.14 kernel can support the Android 10 userspace with configuration-only or minimal compatibility changes.
- Keep the existing device-specific drivers and bindings; do not remove or replace them during initial bring-up.
- Defer broader kernel replacement, driver modernization, and hardware optimization until after an Android 10 system is running and basic functions are assessed.
- If a specific incompatibility prevents Android 10 from booting, document the exact blocker and propose the smallest necessary change before making it.
- This is a development priority, not a claim that the stock kernel is already Android 10-compatible.

## User requirements

1. Investigate real source and binary evidence; do not declare the port impossible without checking.
2. Focus development work on Android 10 rather than first building 7.1.2, 8.1, or 9.
3. Do not repeat already completed device-baseline and source-identification questions.
4. Keep all work host-side where possible; do not make the user type long tablet commands.
5. Preserve the stock firmware and a verified restore route before any device test.
6. Do not flash until all safety and compatibility gates are satisfied.
7. Never substitute SM-T530, SM-T531, or SM-T535 ROMs or device trees as if they were SM-T536-compatible.

## User experience requirements (confirmed 2026-12-21)

The Android 10 port should be configured for the user's preferred tablet usage:
- Default orientation and launcher experience: portrait (vertical), phone-like layout.
- Navigation: use Android on-screen navigation (software buttons or supported gesture navigation); do not depend on physical navigation keys.
- Cameras: camera apps and camera features are not a priority for this build. Keep the hardware/kernel/vendor dependencies intact until the base ROM boots reliably; do not remove camera drivers or HALs prematurely because shared media/vendor dependencies may exist.
- Physical power and volume keys remain available for power, recovery and bootloader operations; this requirement does not mean removing those hardware keys.
- These are Android framework/product configuration goals, not evidence that the ROM currently builds or boots.

## Evidence already available

### Device and stock firmware

- Exact model/codename: SM-T536 / `matisse10wifikx`.
- Stock software: Android 6.0.1, build `T536KXU1AVG5`, KOO.
- SoC: Exynos 7870; Mali-T830 GPU.
- Exact AVG5 system-image audit confirms 32-bit ARM userspace ABI: `armeabi-v7a,armeabi`; final vendor configuration still requires full dependency and Android 10 interface checks.
- Stock kernel candidate is Linux 3.18.14.
- The AVG5 boot image has been preserved and structurally inspected. Its legacy boot header and Samsung DTBH/FDT arrangement are documented in `AVG5_BOOT_ANALYSIS.md`.
- Four exact-device DTBs for board revisions 00–03 were extracted and compared. The running device-tree property reported revision 3; this is selected-DTB evidence, not an independent physical PCB inspection.
- The rev03 DTS is the target candidate for continued investigation, but the physical board revision has not been independently inspected.

### Kernel and hardware

- Exact-device kernel source candidate: `moooonje/matisse10wifikx_kernel`
- Pinned source commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Source tree and defconfig have been reviewed; the pinned stock-era source and defconfig compiled successfully in baseline probe run `50786826572`. Android 10 kernel adaptation/build remains unverified.
- Candidate driver coverage includes STM FTS touchscreen, K2HH accelerometer, SM5703 power/charger/fuel-gauge, Exynos display/camera/audio, CNSS SDIO WLAN, and QCA Bluetooth configuration.
- STM FTS power binding was rechecked directly in the pinned kernel source: the driver explicitly supports the one-LDO `stm,regulator_en` property, selects `fts_power_ctrl_1ldo()` when it is present, and only requires `stm,regulator_dvdd` / `stm,regulator_avdd` as the fallback when `regulator_en` is absent. The common DTSI declares `stm,regulator_en = "tsp_en"`, so the previously recorded source/DTS mismatch is cleared at the source-binding level. The exact extracted rev03 FDT and physical regulator wiring still need confirmation.
- Stock AVG5 ramdisk contains `cnss_sdio.ko` and loads it via `init.wifi.rc`. QCA6174 firmware, board data, userspace WLAN stack/HAL and related proprietary dependencies are not yet fully inventoried.
- Previous device-side observations reported WLAN as `ar6k_wlan` (USB/SDIO ID `0271:0701`), Bluetooth Qualcomm Rome, and audio/touch hardware. These observations need reconciliation with the exact AVG5 kernel/DTB source before choosing Android 10 vendor components; do not assume the CNSS/QCA6174 path is the active radio path without that reconciliation.

### Existing public research

- Exact-device postmarketOS porting material exists, but it is not an Android 10 ROM and cannot be treated as one.
- Exynos7870 common/device/kernel repositories are useful references only. Phone-specific J7 or other Exynos7870 device trees are not drop-in SM-T536 support.
- A previously reviewed SM-T536 discussion did not identify a verified prebuilt Android 10 ROM. This is not proof that a source port cannot be developed.

## Android 10 architecture decision gates

Do not assume Treble/GSI support. Earlier inspection reported Treble properties empty. Re-check exact stock AVG5 properties and partition layout before choosing an architecture.

### Path A — non-Treble device-specific LineageOS 17.1 port

This is the initial working hypothesis if the stock device is non-Treble:
- Build a full Android 10 device tree/product configuration for `matisse10wifikx`.
- Determine whether the 3.18 kernel can be adapted to Android 10 requirements and required security/SELinux changes.
- Identify compatible Exynos7870 hardware repositories and adapt only components whose interfaces and hardware match SM-T536.
- Extract and map exact AVG5 proprietary vendor blobs, firmware, permissions, init services and HAL dependencies.
- Resolve legacy init/fstab/SELinux integration and Android 10 partition expectations.
- Verify 32-bit/64-bit userspace and vendor ABI compatibility.

### Path B — Treble/GSI route

Only consider this if concrete evidence establishes:
- Treble framework/vendor separation is present or can be safely implemented.
- Required vendor interfaces and HALs can support Android 10.
- Partition layout and system/vendor capacity support the intended image arrangement.
- Kernel and vendor compatibility are proven.

An empty set of Treble properties is a warning, not a complete architecture analysis. Do not label the tablet Treble-compatible or GSI-ready without evidence.

## Work plan — Android 10 only

1. **Recover prior Android 10 research**: reconcile earlier ADB observations (WLAN, Bluetooth, audio, touch, ABI, Treble properties) with the newly preserved AVG5 boot/DTB and exact kernel source.
2. **Complete exact AVG5 system/vendor inventory**: completed read-only workflow run `50779639178` and artifact `17429540845`; see `docs/AVG5_SYSTEM_IMAGE_AUDIT.md`. The exact system image is Android 6.0.1, 32-bit ARM userspace. Qualcomm CLD WLAN module, firmware/configuration candidates, legacy Bluetooth HAL/vendor library and firmware candidates are inventoried by path/hash only. Runtime chipset selection and Android 10 HAL compatibility remain unproven.
3. **Resolve hardware bindings**: compare extracted rev03 FDT against the pinned DTS and driver sources for FTS, K2HH, SM5703, WLAN, Bluetooth, display, camera, audio and sensors. Resolve mismatches with evidence.
4. **Preserve-first Android 10 kernel feasibility**: first attempt to retain the pinned stock-era 3.18.14 kernel and existing drivers. Identify only the minimum required Android 10 compatibility changes, configuration and SELinux requirements; do not plan a kernel replacement unless evidence shows it is necessary. Perform a reproducible host-side build before integration.
5. **Build device configuration**: create real Android 10 product, BoardConfig, device makefiles, init, fstab, sepolicy, overlays and proprietary-files manifest. Keep placeholders explicitly marked until verified.
6. **Build LineageOS 17.1 / Android 10**: pin source manifests and dependencies; run a reproducible build on a suitable host; preserve logs and checksums.
7. **Validate artifacts without flashing**: inspect boot image header, DTB placement, ramdisk, filesystem images, partition fit, AVB/vbmeta assumptions, SELinux state and package integrity.
8. **Restore and controlled test gate**: verify a complete stock restore path and recovery plan before any device-side test. Any flashing must be supervised by an experienced adult.

## Current blockers

| Area | Current evidence | Remaining blocker |
|---|---|---|
| Android 10 device tree | Templates and references only | No complete buildable SM-T536 Android 10 device tree |
| Vendor/HAL | AVG5 system image path/hash inventory completed; 32-bit ARM userspace; legacy Exynos HAL candidates identified | Runtime ABI/dependency inspection, Android 10 HIDL compatibility, complete vendor mapping and permitted local extraction |
| Kernel | Exact-device 3.18 source pinned; stock-era baseline build succeeded in run 50786826572 | Android 10 kernel adaptation/patches, module ABI and boot validation |
| Touch | STM FTS driver explicitly supports the DTS `stm,regulator_en` one-LDO binding | Confirm exact extracted rev03 FDT and physical `tsp_en` regulator wiring; validate runtime power sequence |
| WLAN/BT | AVG5 system image contains qca_cld_wlan.ko, Qualcomm WLAN firmware/config candidates, legacy Bluetooth HAL/vendor library and firmware candidates; boot ramdisk separately contains cnss_sdio.ko | Reconcile active radio path against prior ar6k_wlan observation; verify module ABI, firmware selection, board data, HAL and Android 10 compatibility |
| Camera/audio/GPU | Candidate kernel drivers/config present | Exact vendor HALs, firmware, tuning files and runtime compatibility |
| Treble/GSI | Prior properties reportedly empty | Confirm architecture; do not assume GSI |
| Partitions | Named stock fstab entries; no parsed PIT | Exact PIT, sizes, offsets, filesystem and image-fit proof |
| Recovery | Stock AVG5 boot artifact preserved | Full verified restore package and tested recovery procedure |
| ROM build | Not performed | Reproducible Android 10 build and artifact audit |

## Current release status

**Research / preparation only. Not flashable.**

- No Android 10 ROM ZIP has been built.
- No Android 10 recovery or boot image has been built.
- The pinned stock-era kernel source/defconfig baseline build is verified (run `50786826572`); no Android 10-adapted kernel or Android 10 ROM build has been verified.
- No tablet partition, bootloader, recovery or firmware has been modified.
- The device must not be flashed until the restore path, partition map, kernel/DTB, vendor compatibility and artifact integrity are verified.


## Exact AVG5 system image inventory completed — 2026-12-21

The read-only system audit workflow `50779639178` completed successfully and produced artifact `sm-t536-avg5-system-audit` (ID `17429540845`). The system image SHA-256 is `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`. The image reports Android 6.0.1 / SDK 23 and 32-bit ARM userspace (`armeabi-v7a,armeabi`).

Important new inventory:
- `/lib/modules/qca_cld/qca_cld_wlan.ko` exists in system.img, in addition to the boot ramdisk's `cnss_sdio.ko`.
- Qualcomm WLAN firmware/config candidates include `bdwlan30.bin`, `bdwlan32.bin`, `qwlan30.bin`, `otp30.bin`, `WCNSS_cfg.dat`, and `qcom_cfg.ini`.
- Legacy Bluetooth userspace candidates include `bluetooth.default.so`, `libbt-vendor.so`, and Qualcomm rampatch/NVM firmware candidates.
- Exynos HAL candidates include universal7870 audio, camera and sensors modules plus Exynos gralloc/HWC.
- Full paths, selected SHA-256 hashes, limitations and next gates are recorded in `docs/AVG5_SYSTEM_IMAGE_AUDIT.md`.

This inventory does not prove runtime driver selection or Android 10 compatibility. In particular, reconcile the CNSS + QCA CLD stack with the prior device-side `ar6k_wlan` observation before selecting a WLAN port path. No proprietary binaries were redistributed. No kernel build, ROM build, boot test or flash occurred; tablet remains unchanged.


## Kernel baseline build probe submitted — 2026-12-21

Added `.github/workflows/kernel-build-probe.yml` and `docs/KERNEL_BUILD_PROBE.md`. GitHub Actions run `50783524143` was accepted and queued to build the pinned exact-device kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` with `matisse10wifi_00_defconfig` and an AArch64 GCC 4.9 toolchain. This is a baseline source/toolchain feasibility test only, not an Android 10 kernel build. Its status must be checked before claiming success. No tablet-side operation is part of this workflow.


## Graphics dynamic-symbol audit completed — 2026-12-21

The read-only AVG5 graphics symbol audit completed successfully:
- Workflow run: `50790837385` (success; commit `1ddfe980e461f11c35a721aa96ac416fd1ce94db`).
- Artifact: `sm-t536-avg5-system-audit`, ID `17432653420`.
- Report: `report/graphics-symbols.txt` in the artifact. It contains symbol names only, not proprietary binaries.

Selected exact findings from the 32-bit ARM AVG5 libraries:
- `gralloc.exynos5.so`: 37 undefined and 27 defined dynamic symbols. It imports legacy ION calls including `ion_alloc_fd`, `ion_free`, `ion_import`, `ion_open`, and `ion_sync_fd`.
- `hwcomposer.exynos5.so`: 77 undefined and 39 defined dynamic symbols. Its exported callbacks use the legacy `hwc_composer_device_1` / `hwc_display_contents_1` interface (HWC1); it also depends on Exynos display classes and Android `String8` symbols.
- `libGLES_mali.so`: 286 undefined and 14,724 defined dynamic symbols. It imports Android `Region` symbols and ION calls including `ion_alloc_fd`, `ion_close`, and `ion_open`.
- `libion.so`: 19 undefined and 13 defined dynamic symbols; it exports the legacy ION entry points used by the graphics stack.

Interpretation: the stock display stack is a legacy HWC1 + ION implementation. Android 10 integration cannot be assumed by copying these blobs. The next compatibility work must compare the Android 10 framework's supported HWC interface/service configuration and memory allocator expectations, and inspect the exact 3.18 kernel's ION/display drivers and userspace ABI. This symbol inventory alone does not establish missing-symbol counts against Android 10, and it does not prove runtime compatibility.

The kernel baseline probe did complete successfully (run `50786826572`): this proves the pinned stock-era kernel source and defconfig can compile with the selected toolchain, not that an Android 10-adapted kernel is ready.

No Android 10 ROM or kernel was built in this graphics audit. No tablet partitions or firmware were modified. The project remains **not flashable**.


## Stock kernel graphics / ION source inspection — 2026-12-21

Inspected the pinned exact-device kernel repository `moooonje/matisse10wifikx_kernel`, branch `primary`, using `arch/arm64/configs/matisse10wifi_00_defconfig` and the Exynos7870 device-tree/source files.

### Confirmed in the device defconfig
- `CONFIG_ION=y`
- `CONFIG_ION_EXYNOS=y`
- `CONFIG_ION_EXYNOS_OF=y`
- `CONFIG_VIDEOBUF2_ION=y`
- `CONFIG_MALI_T83X=y` and `CONFIG_MALI_R7P0_T83X=y`
- `CONFIG_EXYNOS_MIPI_DSI=y`
- `CONFIG_EXYNOS_DECON_FB=y`
- `CONFIG_EXYNOS_DECON_LCD=y`
- `CONFIG_EXYNOS_DECON_7870=y`
- Device defconfig selects video mode: `CONFIG_EXYNOS7870_DISPLAY_VIDEO_MODE=y`.

### Source-level confirmation
- The kernel tree includes the legacy Android ION core and Exynos ION implementation: `drivers/staging/android/ion/ion.c`, `drivers/staging/android/ion/exynos/exynos_ion.c`, and `exynos_ion_v2.c`.
- The Exynos ION driver registers a platform driver and matches the DT compatible `samsung,exynos5430-ion`; the exact device common DTSI contains an `ion` node with this compatible.
- Exynos display source includes FIMD and MIPI-DSI DRM driver files; the selected defconfig additionally enables the Exynos7870 DECON framebuffer/display options.
- The source tree contains Mali T83x support, consistent with the stock Mali-T830 GPU family.

### Interpretation / remaining checks
This is encouraging: the exact-device kernel source and defconfig include the legacy ION + Exynos ION stack that the stock Android 6 graphics blobs expect, and include Exynos7870 display/DSI support. It is still only source/config evidence. The kernel baseline build success does not prove that the Android 10 userspace can use these interfaces, that the correct device-tree nodes probe successfully at runtime, or that the legacy proprietary gralloc/HWC/Mali binaries are compatible with Android 10. Keep the stock ION path for investigation; do not replace it with DMA-BUF heaps or remove it without a tested migration plan.

Next gate: inspect the exact Android 10 framework/vendor graphics interface and the kernel's exported ION ioctl/API expectations, then map those against the stock blob imports and Android 10 service configuration. No tablet-side commands are needed for this source inspection.

No ROM was built or flashed. No tablet partitions or firmware were modified.


## Android 10 HWC1 compatibility adapter inspection — 2026-12-21

Inspected the LineageOS 17.1 (lineage-17.1) graphics composer HAL sources:
- graphics/composer/2.1/default/Android.bp builds libhwc2on1adapter into the Composer 2.1 passthrough implementation.
- HWC2On1Adapter.cpp explicitly wraps an existing hwc_composer_device_1 and translates its callbacks/operations to the HWC2 device interface.
- HwcLoader.h opens the HWC module. If its major API version is not 2, it attempts the HWC1 adapter. The adapter rejects HWC 1.0 (minor < 1); HWC1.1+ may be adapted, but HWC1.0 is not supported by this path.
- The Composer 2.1 service uses this loader, so this is a real Android 10-era compatibility path.

Relevance to SM-T536:
- The AVG5 hwcomposer.exynos5.so symbol audit confirms HWC1-style exported interface names, but does not reveal the exact runtime common.version value. We have not established whether it is HWC1.1+ and eligible for this adapter.
- Even if the HWC1 version qualifies, the adapter does not solve gralloc buffer allocation/mapper compatibility, ION ABI compatibility, Exynos private display dependencies, Mali EGL/GLES compatibility, or runtime stability.
- Next safe check: determine the exact HWC version encoded in the stock module (from ELF data or an already available trustworthy read-only report), then inspect Android 10 gralloc/mapper requirements. Do not modify or replace stock graphics blobs based on this adapter alone.

Conclusion: a plausible Android 10 HWC bridge exists, subject to confirming HWC1.1+. This does not prove the SM-T536 graphics stack works on Android 10. No ROM was built; no tablet-side commands, partition changes, or flashing occurred.


## Newly discovered external SM-T536 reference project — 2026-12-21

A public repository was found that claims to provide a LineageOS 22.1 (Android 15) device tree for the same model, SM-T536 / `matisse10wifikx`:
- Device tree: `ancalina/android_device_samsung_matisse10wifikx`, main commit `9c9a322075664b8ae03edec4c65c00374708f5a4`.
- Companion source/patch manifest: `ancalina/android_manifest_matisse10wifikx`.
- Companion kernel repository: `ancalina/android_kernel_samsung_exynos7870`.
- Its README advertises a Google Drive ROM folder, but the GitHub repository has no GitHub Releases. The binary download, installation safety, actual boot status, and matching firmware baseline have not been independently verified.
- The device tree has a complete-looking Android 15 product/BoardConfig and lists a 32-bit proprietary blob set under `proprietary-files.txt`; its BoardConfig selects 64-bit primary userspace plus 32-bit secondary compatibility.
- The companion source manifest says its Android 15 build depends on a specific set of upstream LineageOS commits and extra patches. Its kernel lock points to a different Exynos7870 kernel base/branch (`lineage-19.1-gtaxl`) and a separate T536 defconfig overlay, not the pinned stock AVG5 kernel source already audited in this project.
- The external BoardConfig contains boot/recovery/system/userdata/cache partition-size values and a separate DTB/boot-image recipe. These values are third-party claims and have **not** been verified against this tablet's PIT or exact AVG5 boot layout. Do not copy them into this project or use them for flashing.

### Graphics and vendor details visible in that reference

The Android 15 device tree's product configuration explicitly includes:
- Composer HAL 2.1 service plus `libhwc2on1adapter`.
- Graphics allocator 2.0 and mapper 2.0/2.1 service/implementation packages.
- Legacy `libion`, and device-specific package names `t536_gralloc_exynos5` and `t536_libGLES_mali`.
- A 64-bit primary userspace with 32-bit secondary ABI support.
- A HIDL device manifest declaring composer 2.1, allocator 2.0 and mapper 2.1.

This strengthens the working hypothesis that the later device port bridged HWC1 to HWC2 and needed device-specific gralloc/Mali integration rather than simply copying stock blobs. However, those custom graphics package implementations are not included in the public device-tree source itself, and the project targets Android 15, not Android 10. Its Wi-Fi setup also references a `wlan.ko` module path while the exact AVG5 inventory has `qca_cld_wlan.ko` and the boot ramdisk has `cnss_sdio.ko`; this must be reconciled against the actual kernel source before any driver choice.

### How this reference changes the investigation

This is useful evidence that someone has assembled a more recent SM-T536 Android device configuration and attempted to carry the same legacy Exynos vendor stack into a much newer LineageOS framework. It gives us concrete reference points for package names, HAL service wiring, proprietary-file paths, HWC2-on-HWC1 integration, firmware placement, and recovery/DTB handling.

It does **not** establish that the advertised Android 15 ROM is safe, that it boots on this exact board revision, or that its files are compatible with Android 10. Android 15-specific framework/kernel patches must not be copied wholesale into LineageOS 17.1. We should compare individual device-specific decisions against our exact AVG5 system image, pinned kernel source, extracted DTBs, and Android 10 framework interfaces.

The user-selected target remains **Android 10 directly**. This external Android 15 project is a reference only; it does not change the target version or authorize installing a third-party ROM.


## HWC static-analysis follow-up — 2026-12-21

The new read-only audit run `50794678908` completed successfully and produced artifact `17435370929`. The report confirms the HWC module exports HWC1 callbacks and imports `hwcHasApiVersion`, but the host `objdump` invocation emitted only the ELF file-format header and no ARM instructions. Therefore this report does **not** resolve the HWC API minor version.

Corrected the workflow to install `binutils-arm-linux-gnueabi` and invoke `arm-linux-gnueabi-objdump -drC -m arm`. The corrected audit is running in GitHub Actions run `50795190821`; its result must be checked before interpreting the HWC version. Do not claim HWC1.1+ or HWC1.0 until the device-open code is actually resolved.

The first completed run is still useful as an ELF symbol inventory, but it is not a successful disassembly.


## ARM HWC disassembly audit completed — 2026-12-21

The corrected read-only AVG5 audit workflow completed successfully:
- GitHub Actions run: `50795721079` (success; workflow commit `6680bd9f93163f012ce4f487a0e9db5bc9cdd503`).
- Artifact: `sm-t536-avg5-system-audit`, ID `17436205057`.
- Report: `report/hwc-static-analysis.txt`.

New findings from the actual ARM disassembly:
- The HWC shared object is ELF32, little-endian, ARM, EABI5.
- The executable `.text` section is present (address `0x2100`, size `0x3374`) and was disassembled with ARM instructions; this corrects the earlier host-objdump limitation.
- The report includes the body of `exynos5_open(hw_module_t const*, char const*, hw_device_t**)` and the HWC1 callback implementation.
- The module data symbol `HMI` begins with the Android hardware module tag bytes. This is module metadata, not by itself the HWC composer-device API minor version.
- The disassembly confirms the device-open path constructs Exynos primary, external and virtual display objects and performs Exynos-specific display/ioctl setup. This reinforces that the blob is tightly coupled to the Exynos display stack.

Version conclusion: **the HWC device API minor version is still unresolved**. The static report does not yet establish the runtime `hwc_composer_device_1.common.version` value with enough certainty to decide whether Android 10's HWC2-on-HWC1 adapter will accept this device. Do not infer HWC1.1+ from the HWC1 symbols or from the module's HMI metadata. The next targeted analysis is to trace the device structure initialization and its `common.version` field (or obtain a trustworthy read-only runtime value if one already exists).

Next graphics gate: compare the exact Android 10 gralloc/mapper/allocator requirements with AVG5 `gralloc.exynos5.so`, `libion.so`, and `libGLES_mali.so`, while preserving the legacy ION path. The disassembly is static evidence only; no runtime compatibility or display stability is proven.

No Android 10 ROM was built or flashed. No tablet partitions, bootloader, recovery or firmware were modified.


## HWC common.version traced from ARM initialization — 2026-12-21

The targeted read-only audit completed successfully:
- GitHub Actions run: `50797850232` (success; commit `c2382dd3739e65bbdc98f9c3eb2e4d6c3ccadf40`).
- Artifact: `sm-t536-avg5-system-audit`, ID `17434954590`.
- Report: `report/hwc-static-analysis.txt`.

The ARM disassembly now exposes the device API version assignment inside `exynos5_open()`:
- At instruction `0x3240`, `strd r6, r2, [r4]` writes the first two 32-bit words of the allocated HWC device structure.
- The second word is `common.version` (offset 4 in `hw_device_t`).
- Register `r2` was loaded from the literal pool at `0x33a0`; its little-endian 32-bit value is `0x01050001`.
- Therefore the static device initialization assigns `common.version = 0x01050001`. Under the Android hardware device API version encoding this corresponds to HWC device API 1.5 (header/version field 1).

### Compatibility implication

This is above HWC 1.1, so it clears the **version-number gate** used by LineageOS 17.1's HWC2-on-HWC1 adapter, which rejects HWC 1.0. This materially improves the Android 10 graphics integration outlook: an existing HWC1-to-HWC2 bridge is a plausible path for the stock composer.

It does **not** prove that the adapter will run successfully on this tablet. The remaining graphics gates are still gralloc/mapper allocation and buffer-handle compatibility, legacy ION ioctl behavior, Exynos private display dependencies, Mali EGL/GLES compatibility, and runtime stability. Confirm the version interpretation against the matching Android hardware headers during device-tree integration.

This is static analysis of the exact AVG5 binary, not a runtime test. No ROM was built or flashed; no tablet partitions, bootloader, recovery or firmware were modified.


## Graphics ION ABI follow-up queued — 2026-12-21

Added a focused read-only audit workflow:
- Workflow: `.github/workflows/audit-graphics-ion-bridge.yml`
- Run: `50799942128` (queued at the time of this note)
- Commit: `b4017800e3f7db0df7c110ceb7e2c6567932a8f6`

The workflow re-downloads and verifies the exact KOO AVG5 AP archive, extracts and mounts the system image read-only, records ELF class/architecture/NEEDED/undefined-symbol data for the exact gralloc, libion, Mali and HWC binaries, and inspects ION ioctl definitions/dispatch and device-tree binding in the pinned exact-device kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`. Only text reports and hashes are uploaded; proprietary binaries are not redistributed.

This is a static compatibility investigation, not a runtime test or ROM build. The result must be checked before drawing conclusions. No tablet-side operation or flashing is part of this workflow.


## Android 10 template consistency cleanup — 2026-12-21

Updated the device-tree templates so their comments match the selected direct Android 10 target rather than the superseded Android 7.1.2 plan:
- `device/samsung/matisse10wifikx/BoardConfig.mk.template`: records the confirmed 32-bit ARM AVG5 system userspace, keeps final ABI settings gated on vendor/kernel/framework checks, and distinguishes the successful stock-era kernel baseline compile from the still-unverified Android 10 kernel adaptation.
- `device/samsung/matisse10wifikx/device.mk.template`: now refers to Android 10 framework/HAL interfaces and the exact SM-T536 AVG5 vendor baseline.

These remain templates, not active build files. No architecture flags, partition values, proprietary blobs or flash settings were guessed or enabled. No ROM was built or flashed.


## Graphics / ION static ABI audit completed — 2026-12-21

The exact AVG5 graphics ION audit completed successfully:
- Run `50799942128` (success).
- Artifact `sm-t536-graphics-ion-bridge-audit`, ID `17436823099`.
- Detailed findings: `docs/GRAPHICS_ION_ABI_AUDIT.md`.

Confirmed from the exact AVG5 image and pinned device kernel source:
- Stock gralloc, libion, Mali and HWC objects are ELF32 ARM EABI5.
- gralloc and Mali import legacy ION userspace calls; gralloc and Mali both depend on `libion.so`.
- The pinned ARM64 kernel defconfig enables `CONFIG_COMPAT=y`, `CONFIG_ION=y`, `CONFIG_ION_EXYNOS=y`, and `CONFIG_ION_EXYNOS_OF=y`.
- The kernel registers a 32-bit ION compat ioctl handler. It explicitly translates allocation/free/custom structures and passes share/map/import/sync through; its compat switch does not explicitly include partial sync or preload allocation.
- The Exynos ION device is created with a NULL custom-ioctl callback, so the generic ION custom ioctl path returns `-ENOTTY` for this device instance.
- The exact common DTSI contains the matching `samsung,exynos5430-ion` node. The first workflow report missed this because its grep searched the wrong subdirectory; direct source inspection confirmed the node.

Interpretation: this is positive static evidence that the stock 32-bit graphics stack has a plausible legacy ION kernel path on the ARM64 device kernel. It is not a runtime compatibility result. We still need to identify the actual ioctl commands used inside proprietary libion/gralloc/Mali, verify heap masks and reserved-memory definitions against the exact rev03 FDT, and prove Android 10 allocator/mapper and Mali/HWC integration.

The audit workflow was then corrected to search the complete DTS directory and to add text-only ARM disassembly around libion/gralloc ioctl call sites. The follow-up workflow run must be checked before claiming those command paths are resolved. No ROM was built or flashed; the tablet remains unchanged.


## Exact 32-bit ION compat follow-up completed — 2026-12-21

The second focused static audit completed successfully:
- Workflow run: `50800696713` (success).
- Artifact: `sm-t536-graphics-ion-bridge-audit`, ID `17437678004`.
- Detailed follow-up: `docs/GRAPHICS_ION_COMPAT_FOLLOWUP.md`.

Direct inspection of the pinned kernel's `drivers/staging/android/ion/compat_ion.c` confirms:
- Explicit 32-bit structure conversion exists for ION allocation, free, custom and preload allocation.
- Share, map, import and full-sync commands are forwarded to the native ION ioctl using `compat_ptr(arg)`.
- `ION_IOC_SYNC_PARTIAL` is not explicitly handled by the compat switch; unknown commands return `-ENOIOCTLCMD`. This is a potential blocker if a required stock userspace path calls it.
- The exact stock HWC object imports `ion_sync_fd_partial`, but a dynamic import alone does not prove the function is called on the normal display path. Its call graph still needs mapping.
- The Exynos ION device's custom ioctl callback remains a separate concern; the source inspection found a NULL callback, so do not assume device-specific custom commands work.

The audit also corrected an earlier summary: the pinned compat source does contain a `COMPAT_ION_IOC_PRELOAD_ALLOC` conversion and dispatch case.

Assessment: kernel-side 32-bit ION support is plausible for the stock graphics stack, but partial-sync use, exact call-site mapping, heap masks/reserved-memory layout, Android 10 allocator/mapper integration, and runtime behavior remain unresolved. This is not a runtime test and does not establish graphics compatibility.

No Android 10 ROM, boot image or recovery was built. No tablet-side operation or flashing occurred; the tablet remains unchanged.


## Exynos ION reserved-memory source/DTS audit — 2026-12-21

A further read-only source comparison found an unresolved binding inconsistency; details are in `docs/EXYNOS_ION_RESERVED_MEMORY_AUDIT.md`.

- The T536 defconfig selects `CONFIG_SOC_EXYNOS7870=y`, and the ION Makefile therefore selects `exynos_ion.o`, not `exynos_ion_v2.o`.
- The common DTSI declares `exynos5433-ion,mfc_fw` and `exynos5433-ion,mfc_nfw` reserved-memory nodes.
- The selected `exynos_ion.c` reserved-memory declarations match `exynos8890-ion,` region names and do not visibly register those `exynos5433-ion` nodes.
- The alternative `exynos_ion_v2.c` does declare `exynos5433-ion` handlers, but is not selected by the current Exynos7870 Makefile branch.

This is a source-level mismatch, not proof of a runtime fault. It may affect availability of contiguous/carveout ION heaps; the generic system heap may still be available. Before changing anything, compare the exact extracted AVG5 rev03 FDT and map stock graphics allocation heap masks/flags. Do not change reserved-memory compatible strings, heap IDs, or ION source selection without that evidence.

No kernel modification/build, tablet-side test, partition write, or flash occurred.



## Exynos ION reserved-memory binding discrepancy found — 2026-12-21

A further source-level comparison found a potentially important mismatch that must be resolved before using the legacy ION heap configuration:

- The exact-device defconfig sets `CONFIG_SOC_EXYNOS7870=y`, `CONFIG_ION_EXYNOS=y`, and `CONFIG_ION_EXYNOS_OF=y`.
- `drivers/staging/android/ion/exynos/Makefile` selects `exynos_ion.o` when `CONFIG_SOC_EXYNOS7870=y`.
- The selected `exynos_ion.c` registers reserved-memory handlers for compatibles beginning `exynos8890-ion,` (for example crypto/vfw/vnfw/video heaps).
- The exact common device DTSI instead declares `mfc_fw` and `mfc_nfw` reserved-memory nodes with compatibles `exynos5433-ion,mfc_fw` and `exynos5433-ion,mfc_nfw`.
- The alternative `exynos_ion_v2.c` does register `exynos5433-ion,` handlers, but the current Makefile condition does not select that file for Exynos7870.

This suggests the two MFC reserved-memory nodes may not be registered as Exynos ION heaps by the currently selected source file, unless another init path or configuration supplies the binding. It does not by itself prove graphics failure: the nodes may serve MFC/media paths rather than the gralloc/Mali heaps, and the actual booted FDT plus userspace heap requests still need checking.

Next safe checks: verify the exact preprocessed build selection and object list for the pinned defconfig; inspect the extracted AVG5 rev03 FDT's reserved-memory nodes and IDs; map stock libion/gralloc/Mali heap masks/flags; and determine whether MFC firmware heaps are needed for the Android 10 display path. Do not change the Makefile or reserved-memory compatibles based only on this discrepancy.

This is source/config evidence only. No kernel source was changed, no Android 10 build was attempted, and no tablet partition or firmware was modified.


### Exact AVG5 rev03 FDT ION heap refinement

The preserved boot artifact was parsed directly, including its fourth embedded FDT (rev03; 113,418 bytes; SHA-256 `ef9002289f84f88653be7ba25ecf2828013d97b9ceec18347bdf38832e836c50`). This refines the source/DTS issue above:
- Six reserved-memory nodes in rev03 use Exynos8890-compatible strings that match handlers in the selected `exynos_ion.c`: crypto, vfw, vnfw, vstream, vframe and vscaler.
- Two further nodes, `exynos5433-ion,mfc_fw` and `exynos5433-ion,mfc_nfw`, do not have matching handlers in the selected source file.
- The preserved AVG5 rev03 FDT comparison is already complete (FDT SHA-256 `ef9002289f84f88653be7ba25ecf2828013d97b9ceec18347bdf38832e836c50`); this is not a pending extraction task.
- Thus the mismatch is limited to those MFC heaps; it is not correct to say all Exynos reserved heaps are unmatched. Actual heap registration and whether stock graphics requests the MFC heaps remain unproven.

The detailed report `docs/EXYNOS_ION_RESERVED_MEMORY_AUDIT.md` was corrected to include this exact FDT evidence. No DTB, kernel, or device setting was changed.


### ION reserved-memory binding follow-up (source-level, not runtime proof)
- Rechecked the exact pinned kernel source at `moooonje/matisse10wifikx_kernel` branch `primary`.
- `matisse10wifi_00_defconfig` sets `CONFIG_SOC_EXYNOS7870=y`, `CONFIG_ION_EXYNOS=y`, and `CONFIG_ION_EXYNOS_OF=y`.
- The Exynos ION Makefile explicitly selects `exynos_ion.o` for `CONFIG_SOC_EXYNOS7870=y`; `exynos_ion_v2.o` is selected only by the final `else` branch.
- The common SM-T536 DTSI defines `mfc_fw` and `mfc_nfw` with `compatible = "exynos5433-ion,mfc_fw" / "exynos5433-ion,mfc_nfw"`.
- The selected `exynos_ion.c` registers only `exynos8890-ion,` reserved-memory compatibles (crypto/vfw/vnfw/vstream/vframe/vscaler/gpu_crc/gpu_buffer); it does not register the DTSI's `exynos5433-ion,mfc_fw/mfc_nfw` names.
- The unselected `exynos_ion_v2.c` does register `exynos5433-ion,` names including `mfc_fw` and `mfc_nfw`.
- Therefore the source/config combination contains a concrete ION reserved-memory binding mismatch candidate. The exact stock rev03 FDT has already been parsed and confirms the two unmatched MFC nodes; what remains unknown is whether stock/Android 10 userspace requests these heaps and whether probe/heap behavior creates a functional dependency.
- No kernel source/config was changed. Do not switch Makefile branches or alter DT compatibles until userspace heap masks/call paths and the relevant MFC dependencies are understood.


## ION reserved-memory core/probe semantics clarified — 2026-12-21

Read-only inspection of the pinned kernel's `drivers/of/of_reserved_mem.c` and `drivers/staging/android/ion/exynos/exynos_ion.c` clarified the existing rev03 result:
- Generic reserved-memory processing saves/reserves the FDT ranges independently of vendor-specific callbacks.
- Only matching `RESERVEDMEM_OF_DECLARE` callbacks populate Exynos ION heap metadata.
- The selected Exynos ION driver starts with one system heap; the six matching rev03 Exynos8890 nodes add six reserved heaps. The two unmatched MFC nodes remain generic reserved ranges but are not registered as ION heaps by this source path.
- The ION platform probe creates and populates the system + matching heaps, but successful runtime probe is not established by static source inspection.

This does not establish a display failure. Remaining work is to map actual stock/Android 10 allocation heap IDs/masks and determine whether MFC heaps are requested by required media or display paths. No source code or tablet setting was modified.


## Parallel compatibility follow-up — WLAN and graphics reference — 2026-12-21

- WLAN: pinned kernel defconfig enables QCOM Wi-Fi and CNSS SDIO module, while disabling the ATH card family. AVG5 inventory contains QCA CLD and CNSS module artifacts. The prior `ar6k_wlan` / `0271:0701` observation remains unresolved and must not be overwritten by inference. The later public Android 15 device tree uses `qcwcn` and `wlan.ko`, but its Wi-Fi insmod line is commented in its init script. Treat that tree as reference only.
- Graphics: the later public device tree explicitly wires HIDL allocator 2.0, composer 2.1, mapper 2.1, HWC2-on-HWC1 adapter, legacy Exynos gralloc v1 configuration, `libion`, and device-specific gralloc/Mali packages. This is a concrete architecture reference, not proof of Android 10 compatibility. Its custom gralloc/Mali implementations are not present in the public device-tree source.
- Immediate next gate: establish actual stock AVG5 WLAN device/module identity from already-preserved runtime evidence; then design Android 10 Wi-Fi HAL and module integration. In parallel, map the Android 10 graphics HIDL services against the stock HWC1/gralloc1 + ION interfaces and determine which adapter/shim pieces need source implementation.


## CNSS SDIO source binding resolved — 2026-12-21

The rev03 board DTS contains a `wlan` node compatible with `qcom,cnss_sdio`, with WLAN enable GPIO GPD3-6, host-wake GPIO GPA2-2, and fixed-regulator supply `cnss_dcdc_en` on GPA0-6. The in-tree CNSS SDIO driver registers this exact OF compatible. The defconfig enables `CONFIG_CNSS_SDIO=m` and `CONFIG_QCOM_WIFI=y`, while disabling `CONFIG_ATH_CARDS`.

The prior device-side `cnss_ar6k_wlan` / SDIO ID `0271:0701` observation is therefore consistent with the Qualcomm CNSS SDIO route and not the in-tree ath6kl driver (whose USB IDs are 0cf3:9375 and 0cf3:9374, and whose family is disabled in the defconfig). Public Linux configuration evidence associates 0271:0701 with QCA9377; treat that as chipset-family evidence, not a substitute for exact tablet silicon/runtime verification.

This resolves the DTS-to-CNSS source binding at source level. Remaining WLAN gates are the exact AVG5 module build/version relationship, runtime firmware selection, board data, QCA CLD userspace/HAL interface compatibility, and successful Android 10 Wi-Fi service operation. The rev03 DTS Bluetooth compatible label `qca,qca6174` and defconfig `CONFIG_BT_QCA9377=y` remain a separate naming/configuration question.

Historical task note: the Android 10 HIDL allocator/mapper/composer interface review has since been completed and is summarized in the checkpoint below. The stock gralloc module API 0.2 and HWC1 family are confirmed; exact composer device minor version and buffer-handle/runtime compatibility remain open. Do not copy the Android 15 proprietary graphics binaries blindly.


## Current checkpoint — 2026-12-21 (parallel research)

### Confirmed in this pass
- Rev03 WLAN DTS-to-driver binding is explicit: `qcom,cnss_sdio` node matches the in-tree CNSS SDIO platform driver; enable/host-wake GPIOs and regulator supply are identified. This closes the source-level board binding question.
- The in-tree kernel repository contains CNSS support but does not contain the proprietary QCA CLD WLAN implementation matching the stock `qca_cld_wlan.ko`. The exact stock module/kernel ABI and firmware-to-driver relationship still require verification. Do not treat the in-tree CNSS glue driver as a replacement for the stock WLAN core.
- Android 10 graphics HIDL contract audit completed: Composer 2.1 can wrap the stock HWC1-family composer through `libhwc2on1adapter`; allocator 2.0, mapper 2.0 and mapper 2.1 remain separate buffer-handle/descriptor integration gates. The exact opened `hw_device_t.version` is not conclusively decoded, so do not label the stock composer HWC1.5.
- Documentation updated in commit `ae5b79fe80d31601d5ae52ff06fd533e79117620` (`GRAPHICS_ION_COMPAT_FOLLOWUP.md`).

### Remaining gates (not yet completed)
1. Resolve stock QCA CLD module provenance, vermagic/symbol dependencies, firmware names and Wi-Fi HAL/userspace contract.
2. Verify gralloc0.2 native handle/private metadata, required allocator/mapper callbacks, buffer formats/usage/stride, ION behavior and HWC1-adapter runtime compatibility; the exact opened composer device API minor version also remains unresolved.
3. Complete Android 10 device tree, init/fstab, sepolicy, vendor integration and proprietary manifest.
4. Adapt kernel source/config and produce a reproducible Android 10 kernel build.
5. Produce a reproducible LineageOS 17.1 / Android 10 ROM build.
6. Validate images/partitions/boot chain and stock restore route before any controlled tablet test.

No Android 10 kernel or ROM has been built. No boot/recovery/installer has been created and no tablet partitions have been changed.


## WLAN exact-device identity resolved — 2026-12-21

Reinspection of the existing AVG5 ELF audit artifact (without re-extracting the system image) found that the exact stock `qca_cld_wlan.ko` is AArch64 and embeds SDIO alias `sdio:c*v0271d0701*`, an exact match for the previously observed `0271:0701` ID. Its vermagic is `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.

The pinned kernel source is Linux 3.18.14 and its defconfig enables `CONFIG_MODVERSIONS`, `CONFIG_QCOM_WIFI`, and `CONFIG_CNSS_SDIO=m`. This strongly reconciles the prior runtime `ar6k_wlan` / `cnss_ar6k_wlan` naming with the stock Qualcomm CLD stack: the exact modalias, not the driver's displayed name, identifies the matching SDIO device. The source base version matches, but exact release suffix and symbol CRC compatibility remain unproven.

Treat ramdisk `cnss_sdio.ko`, system `qca_cld_wlan.ko`, firmware/board data and Wi-Fi userspace as a coordinated stack. Do not enable ath6kl or replace the stock CLD driver based on the earlier name. Remaining WLAN gates are module symbol CRC/build identity, module load dependencies/order, runtime firmware/board-data selection, Android 10 Wi-Fi HAL/supplicant integration and SELinux/runtime testing.

This is a major source/artifact-level reconciliation, not proof that Wi-Fi works on Android 10. No kernel configuration, proprietary binaries, or tablet contents were changed.


## Android 10 Wi-Fi HAL contract review — 2026-12-21

Read-only review of LineageOS 17.1 `android_hardware_interfaces` HIDL definitions:

- Android 10's Wi-Fi HAL root interface is `android.hardware.wifi@1.0::IWifi`; it manages HAL start/stop, chip discovery and event callbacks. Its chip/STA interfaces define the operations the framework expects independently of the kernel module's name.
- The supplicant service exposes `android.hardware.wifi.supplicant@1.0::ISupplicant` and interface objects (for example STA interface `wlan0`). This is a separate contract from the vendor Wi-Fi HAL and from the kernel CNSS/QCA CLD driver.
- The stock AVG5 inventory contains `libwifi-service.so`, QCA CLD module and firmware candidates, but the inventory alone does not establish an Android 10-compatible `IWifi` HIDL service implementation or a valid supplicant integration.
- Therefore keep four layers distinct in the port plan: CNSS SDIO platform glue; proprietary QCA CLD WLAN core and firmware; vendor Wi-Fi HAL implementation/service; Android 10 supplicant HIDL service and framework configuration.
- The source-level driver/modalias match is strong evidence for hardware identity, but does not satisfy any of the Android 10 HIDL/service, SELinux, firmware-loading, or runtime gates.

No Wi-Fi service, init script, HAL package, or kernel setting was changed.


## Android 10 gralloc loader source check — 2026-12-21

A closer review of the exact LineageOS 17.1 allocator/mapper passthrough loaders resolves an important design detail:
- Allocator 2.0 loader accepts gralloc module major API version 0 or 1 and selects `Gralloc0Hal` or `Gralloc1Hal` respectively.
- Mapper 2.0 loader independently accepts major version 0 or 1 and selects the corresponding mapper HAL wrapper.
- Mapper 2.1 loader repeats the same major-version selection, using its 2.1 Gralloc0Hal/Gralloc1Hal wrappers.
- Therefore an Android 10 HIDL service declaration does not inherently require replacing the legacy gralloc0 module with a gralloc1 module. The passthrough HIDL loader has an explicit gralloc0 path.
- The separate Gralloc1On0Adapter is not the only or necessarily preferred route. For a stock gralloc0 module, the direct Gralloc0Hal route is a candidate; for a stock gralloc1 module, the Gralloc1Hal route is a candidate.

Device-specific gate remains open:
- The AVG5 graphics audit has confirmed `gralloc.exynos5.so` `module_api_version` 0.2. Required allocator/mapper callback behavior and runtime buffer-handle compatibility remain unvalidated.
- Its native buffer-handle/private metadata, import/free/lock semantics, Exynos stride/alignment, ION heap and sync behavior, and 32-bit ABI must still be checked.
- No conclusion is made yet that the stock binary will run on Android 10. No Android 10 build or tablet test has been performed.

Historical note: the metadata-inspection task above has since been completed; `module_api_version` 0.2 is confirmed. Remaining work is limited to callback/descriptor/buffer-handle compatibility analysis and, later, controlled runtime validation after all safety gates pass. No new system.img extraction or tablet operation is needed for the already-confirmed module version.


## Verified kernel bitness follow-up (2026-12-21)

The pinned exact-device defconfig
`arch/arm64/configs/matisse10wifi_00_defconfig` was fetched and inspected.
It is a 64-bit ARM kernel (`CONFIG_ARM64=y`, `CONFIG_64BIT=y`) with
`CONFIG_COMPAT=y`, `CONFIG_COMPAT_BINFMT_ELF=y`,
`CONFIG_ANDROID_BINDER_IPC=y`,
`CONFIG_ANDROID_BINDER_IPC_32BIT=y`, and `CONFIG_ASHMEM=y`.

Therefore the architecture investigation must distinguish:
- Android userspace: stock AVG5 is 32-bit ARM.
- Kernel: pinned source/config is 64-bit ARM with 32-bit compatibility and
  32-bit binder configuration enabled.

Do not convert the kernel to 32-bit. The conservative port direction remains
32-bit ARM userspace over the existing ARM64 kernel, subject to exact
LineageOS 17.1 product/build-system validation. No active product files have
been generated and no build configuration has been tested yet.


## LineageOS 17.1 build-system architecture inspection (2026-12-21)

The upstream LineageOS manifest branch was inspected directly:
`LineageOS/android/default.xml` on `lineage-17.1` declares the default
project revision as `refs/heads/lineage-17.1` and the AOSP remote baseline
as `android-10.0.0_r41`. This is a source reference, not a pinned,
reproducible checkout; resolved commit SHAs must be captured when syncing.

The same branch's build configuration requires `TARGET_ARCH` and handles
the optional secondary architecture separately. A different LineageOS 17.1
device tree (Wingtech WT88047) uses `FORCE_32_BIT := true`, confirming a
historical 32-bit-only product pattern. That device is not hardware-compatible
with SM-T536 and none of its board, kernel, partition or vendor settings may
be copied.

### SM-T536 candidate architecture (not activated)

- Android userspace candidate: 32-bit ARM, matching AVG5 ELF32 HALs.
- Kernel: preserve the existing 64-bit ARM kernel with 32-bit COMPAT,
  32-bit Binder and ashmem options already present in its defconfig.
- Candidate BoardConfig annotations are recorded in
  `device/samsung/matisse10wifikx/BoardConfig.mk.template` but remain
  commented and inactive.
- The exact 32-bit product mechanism, ARMv7/NEON CPU feature support,
  linker namespaces and binder integration still require validation against
  a synced LineageOS 17.1 tree.

No LineageOS source checkout was synced, no active device/product makefiles
were enabled, and no product configuration or Android build was run.


## Architecture decision reconciliation — 2026-12-22

Earlier notes in this document described 32-bit userspace as the conservative
candidate. Subsequent source comparison found that both the SM-T580
Exynos7870 LineageOS 17.1 product and the newer exact-device T536 product
use `core_64_bit.mk`; the T580 Android 10 BoardConfig specifies ARM64
primary ABI, ARM32 secondary ABI and 64-bit Binder. The T536 stock AVG5
system's Samsung HALs are 32-bit, and its stock init uses `zygote32`.

The current working hypothesis is therefore **64-bit Android system with
32-bit compatibility**, rather than a 32-bit-only product. This is not yet
a final decision: Android 10's exact build rules, 32-bit HAL service
packaging, binder transport, linker namespaces and vendor ELF dependencies
must be checked together. The ARM64 kernel and its 32-bit compatibility
support remain the baseline.

Until that validation is complete, architecture values in BoardConfig remain
commented. Do not interpret either earlier 32-bit-only notes or the newer
64-bit hypothesis as a tested build configuration.


## User interface preference — portrait and software navigation — 2026-12-22

- User confirms the preferred default experience is portrait/vertical, phone-like UI with a persistent on-screen three-button navigation bar: Back, Home and Recents.
- Do not rely on physical Back/Home/Recents keys for ordinary navigation. This is a UI preference; do not remove or remap physical keys until the complete input/keylayout behavior and recovery implications are understood. Keep Power and Volume keys available for power and recovery/boot functions.
- Android 10 AOSP PhoneWindowManager reads `config_showNavigationBar` from framework resources to determine whether the software navigation bar exists; the device framework resource overlay is the intended build-time configuration point. The emulator-only `qemu.hw.mainkeys` override is not the preferred product configuration.
- Keep gesture navigation optional/later; the requested baseline is visible three-button software navigation.
- Portrait is the default experience, not a hard lock: preserve normal app-requested orientation behavior unless a separate display/rotation audit shows a hardware limitation.
- GPS is explicitly low priority because the user does not use it. Defer GNSS/FLP/SLocation implementation unless a verified mandatory dependency appears; focus first on boot, display/touch, Wi-Fi, audio, charging/power and core Android framework compatibility.
- This is a product requirement/documentation update only. No product overlay, keylayout, source code, build or device setting was changed.
