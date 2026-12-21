# SM-T536 Android 10 — Combined stages 1–3 audit

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx / Exynos 7870  
Target OS: Android 10 / LineageOS 17.1-compatible port  
Scope: combined host-side review of hardware/stock research, Android 10 device configuration, and kernel/boot/hardware integration.

## Executive result

Stages 1, 2 and 3 were reviewed together using the preserved T536 AVG5 stock evidence, the pinned T536 kernel source, the existing project audits, and a related SM-T580 Android 10 reference.

**This is a consolidated research milestone, not completion of all three engineering stages.** The evidence is sufficient to define several device-specific candidates and to preserve a known-good kernel-only compile baseline. It is not sufficient to create a safe active Android 10 product configuration or an Android 10 boot image.

No tablet-side command was run. No bootloader, partition, recovery, firmware or user data was changed. Nothing was flashed.

## Stage 1 — Hardware and stock-firmware research

### Confirmed

- Exact target: SM-T536 / matisse10wifikx / Exynos 7870.
- Reference stock firmware: T536KXU1AVG5, KOO, Android 6.0.1.
- Stock userspace evidence: 32-bit ARM (armeabi-v7a / armeabi); zygote32.
- Stock kernel baseline: Linux 3.18.14; source pin `moooonje/matisse10wifikx_kernel` commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Preserved stock boot image: legacy v0-style header, 2048-byte page, gzip ramdisk and Samsung DTBH v2 with four candidate DTBs.
- Stock by-name namespace: `/dev/block/platform/13540000.dwmmc0/by-name/`.
- Stock fstab evidence: SYSTEM, CACHE, USERDATA, EFS and HIDDEN; ext4 definitions recorded in the AVG5 ramdisk audit.
- Source-level driver candidates:
  - STM FTS7 touchscreen driver; rev03 DTS I2C address 0x49.
  - K2HH accelerometer; I2C address 0x1D; driver input name `accelerometer_sensor`.
  - Universal7870 RT5659 sound-card path; RT5659 machine driver enabled in target defconfig.
  - Qualcomm CNSS SDIO WLAN path is present in stock init and kernel config, but conflicts with an earlier `ar6k_wlan` / `0271:0701` observation.
  - Bluetooth DTS uses `qca,qca6174`; RFKILL power-control match is understood, but HCI transport and firmware pairing are not.
- Related SM-T580 / gtaxlwifi Android 10 and LineageOS 17.1 sources provide comparison material for common Exynos 7870 platform components only.

### Still missing

- Exact SM-T536 PIT and partition geometry (names, order, block counts, sizes and offsets).
- A complete, verified AVG5 stock firmware/system extraction and approved proprietary binary set.
- Physical PCB revision and proof of the bootloader-selected DTB.
- Complete exact-device WLAN and Bluetooth controller/module/firmware mapping.
- Full stock audio mixer/policy contents and runtime route confirmation.
- Complete panel/touch firmware and userspace dependency closure.

## Stage 2 — Android 10 device configuration

### Prepared

- Research-only templates exist under `device/samsung/matisse10wifikx/` for device init, fstab, SELinux and overlays.
- Android 10 / LineageOS 17.1 init source flow has been reviewed.
- The stock Android 6 init import chain and major actions have been audited. Main device init, USB, baseband and Wi-Fi fragments require selective redesign; they must not be copied wholesale.
- Candidate initial userspace architecture is 32-bit ARM, based on stock ELF32 HALs and zygote32. This remains a candidate pending full vendor ABI closure.
- A related T580 Android 10 tree was inspected as a common-platform reference. Its device-specific board files, partition sizes, DTB, vendor blobs and peripherals are explicitly not reusable without T536 proof.

### Not safe to finalize

- No active `BoardConfig.mk`, `device.mk`, `AndroidProducts.mk` or product makefile is approved.
- Partition-size variables cannot be populated without the exact PIT.
- First-stage mount, system-as-root, vendor split, AVB and userdata encryption strategy remain unresolved.
- No final Android 10 fstab, VINTF manifest, SELinux policy or service ownership map is validated.
- No proprietary-file extraction manifest is approved; inventory metadata is not the binary files.

**Decision:** keep templates as templates. Do not fill unknown values from the T580 or newer T536 LineageOS 22.1 tree.

## Stage 3 — Kernel, boot and hardware integration

### Confirmed

- The pinned T536 kernel source and `matisse10wifi_00_defconfig` successfully compiled to ARM64 `Image.gz` in a kernel-only CI probe.
- Recorded output SHA-256: `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.
- The preserved artifact contains the build log and summary, not the Image.gz binary itself.
- Driver source/Kconfig linkage was confirmed for FTS7, K2HH, Exynos DECON/FIMC-IS2 and RT5659.
- Stock boot header/DTBH and Android 10 init flow have been analyzed at source level.

### Still missing

- Android 10 kernel feature/config compatibility review (Binder, ashmem, namespaces, seccomp, cgroups and related requirements).
- Correct board-revision DTB selection and Android 10 DTB packaging.
- CNSS/CLD module build, ABI/vermagic, firmware and WLAN HAL pairing.
- Bluetooth HCI transport and firmware request mapping.
- Audio mixer route selection and HAL compatibility.
- Display/gralloc/HWC/Mali/ION runtime compatibility.
- Android 10 ramdisk, first-stage fstab, init services and enforcing SELinux integration.
- Exact boot-image repacking recipe and partition-fit checks against PIT capacities.
- Retained reproducible kernel binary artifact and full integration build.

**Decision:** the kernel-only compile is a successful source-build checkpoint, not a bootable Android 10 kernel package. Do not flash it.

## Required evidence to close stages 1–3

1. Obtain the exact SM-T536 KOO AVG5 AP/CSC/PIT from a trusted source; verify hashes and parse PIT read-only.
2. Preserve a complete exact-device stock extraction; record proprietary file hashes, ELF metadata and dependency closure without redistributing binaries.
3. Resolve the WLAN CNSS/CLD versus earlier ar6k observation, and prove Bluetooth HCI/firmware pairing.
4. Confirm physical board revision/DTB and inspect touchscreen firmware, audio mixer/policy and sensor runtime mappings.
5. Pin the LineageOS 17.1 source manifest and required common Exynos 7870 components to immutable commits.
6. Only then turn research templates into active T536 product/device configuration, integrate the kernel/DTB/ramdisk, and run configuration and build checks.

## Safety and release rule

Do not create a placeholder ROM ZIP or label the project build-ready. Do not unlock, repartition, wipe, flash, or replace recovery. Before any future device-side test, preserve a verified exact-stock restore package and have an experienced adult supervise the procedure.

## Current stage status

| Stage | Result |
|---|---|
| 1. Hardware/stock research | Substantially researched; PIT, full stock blobs and several hardware mappings remain open |
| 2. Android 10 device configuration | Research templates only; active configuration blocked |
| 3. Kernel/boot/hardware integration | Kernel-only compile passed; Android 10 integration and boot packaging blocked |
| 4. Full Android 10 ROM build | Not started |
| 5. ROM validation/test preparation | Blocked; no ROM exists |

This report consolidates the current evidence without upgrading any unverified assumption into a device setting.


## Additional public firmware/PIT source check (2026-12-21)

- Samsung's official update history confirms SM-T536 / T536KXU1AVG5 / Android 6.0.1 / KOO release metadata.
- A third-party firmware index lists the matching AP, BL and CSC archive names and a package MD5, but this is listing metadata; the archive bytes have not been downloaded and independently verified in this pass.
- Public PIT indexes list the model-specific filename `MATISSE10WIFI_KOR_OPEN.pit`. The actual PIT binary has not been obtained, parsed or hash-verified. A filename listing is not partition geometry evidence.
- Therefore this search does not close the PIT gate. Continue to require the exact PIT binary from a trusted matching firmware source and parse it read-only before assigning any partition-size variables.


## Further exact-device public-source audit (2026-12-21)

### Exact SM-T536 postmarketOS device package found

A public postmarketOS device package exists for the exact codename `matisse10wifikx`:
- Repository: `Roynas-Android-Playground/pmaports-matisse10wifikx`.
- Device package identifies Samsung Galaxy Tab Advanced 4, ARM64, 1280x800, external storage, and the DTB name `exynos/exynos7870-matisse10wifikx`.
- It explicitly sets generic boot-image generation to false and warns that SM-T536 requires preserving the stock four-entry DTBH revision table; its note says a generic single-DTB `dtbTool-exynos` output cannot preserve that table. A device-specific external packager is required.
- The package records 2048-byte flash page size and legacy boot offsets. These are useful corroborating boot-layout clues, not a replacement for exact stock bootloader validation or PIT partition geometry.
- The package depends on a mainline Exynos7870 Linux kernel and simple DRM/Mesa path. It is a postmarketOS/Linux device package, not an Android 10 ROM or proof that the same kernel can run Android 10 vendor HALs.

### Exynos7870 mainline kernel source packaging found

A related public postmarketOS kernel package pins Linux 6.11.6 and an Exynos7870 mainline patch set, including externally supplied device-tree sources. This proves that newer mainline-kernel work exists for the SoC family, but does not establish Android 10 compatibility for SM-T536. The existing T536 Linux 3.18.14 Android kernel remains the only exact-device Android kernel baseline in this project; do not replace it with the mainline kernel for the Android ROM.

### Exact PIT package source lead

A public archive listing for the earlier exact Korean SM-T536 firmware T536KXU1APD1 names the archive contents as AP, BL, CSC and `MATISSE10WIFI_KOR_OPEN.pit`. Separate PIT indexes also list that exact PIT filename for SM-T536. This is a concrete acquisition lead, but the PIT binary has not been downloaded, hash-verified or parsed. It does not yet authorize partition-size values. The later AVG5 firmware listing confirms the matching model/CSC/build metadata and package MD5, but likewise the firmware bytes were not extracted in this audit.

### Android ROM availability warning

A recent community discussion for the Tab 4 family reports that the Korean SM-T536 has no known unofficial Android 10/11 ROM and warns against flashing ROMs for the other Tab 4 variants because their hardware differs. This is community testimony, not a definitive proof that no private build exists. It reinforces the need to treat SM-T536 as an independent bring-up rather than reusing T530/T580 images.

## Updated engineering decision

- Stage 1 gains better exact-device evidence for display dimensions, ARM64 kernel architecture, DTB identity and the unusual four-entry DTBH boot packaging requirement. PIT geometry and full stock binary extraction remain open.
- Stage 2 remains blocked: no validated Android 10 T536 product configuration, vendor split or HAL compatibility result has been produced.
- Stage 3 gains an independently documented boot-packaging constraint. The known 3.18.14 kernel-only compile remains the Android-kernel baseline; the 6.11.6 mainline package is reference-only and must not be substituted into the Android 10 build without a separate Android-kernel port and HAL validation.
- No flashable ROM, boot image or recovery was generated; no device was modified.


## Final deep-dive pass — firmware, PIT, Android product tree and boot integration (2026-12-21)

### Firmware source cross-check

- Samsung's official SM-T536 update history confirms KOO build T536KXU1AVG5, Android 6.0.1, release date 2022-07-18, security patch 2017-06-01, and prior KOO builds AVG1/AQF1/APK1.
- SamFW's firmware page independently lists AP T536KXU1AVG5, CSC T536KOO1AVG5, binary revision 1, package MD5 `002ed3d2cb766483ba0105ae48ab2717`, and the split AP/BL/CSC archive names. The page's displayed split package listing does not include a PIT file. No package archive was downloaded or independently hash-verified in this pass.
- Independent PIT indexes list the exact model mapping SM-T536 -> `MATISSE10WIFI_KOR_OPEN.pit`. This confirms the expected filename, not the binary contents, PIT version, partition geometry or suitability for the AVG5 package. No partition size or offset is approved from filename-only evidence.

### Exact-device Android tree reinspection

The public `ancalina/android_device_samsung_matisse10wifikx` repository is explicitly a **LineageOS 22.1 / Android 15** tree, not an Android 10 tree. Its current files provide useful later-generation porting references:
- `BoardConfig.mk` identifies Exynos7870/universal7870, ARM64 primary plus ARM32 secondary ABI, Linux 3.18 kernel family, 2048-byte boot page, kernel offset 0x8000, ramdisk offset 0x01000000, tags offset 0x100, separated DTB and custom Samsung boot-image packaging.
- It explicitly selects `dtbhtoolExynos` and a custom boot-image makefile. This corroborates that generic single-DTB packaging is not the correct assumption for this device family; preserve and validate the four-entry stock DTBH structure.
- The same file contains hard-coded boot/recovery/system/cache/userdata partition sizes. These are **not accepted** into this Android 10 project because the PIT binary and partition layout have not been independently verified and the values may reflect a later tree's assumptions.
- Its `device.mk` and product makefile include Android 15-specific product choices, services, overlays and HAL declarations. They are not a valid Android 10 configuration and must not be copied wholesale.
- Its proprietary file manifest is an extraction list, not the proprietary binaries. The repository README explicitly says the proprietary blobs are excluded and must be extracted from matching stock firmware.
- The tree's stated kernel source is a separate Exynos7870 kernel repository/config. It is not evidence that the project's pinned T536 kernel build output is already integrated into a complete Android 10 boot image.

### Boot-layout cross-check

The exact-device postmarketOS package independently records 2048-byte page size, kernel offset 0x8000, ramdisk offset 0x01000000, tags offset 0x100, and a device-specific DTB name. It explicitly disables generic boot image generation because the SM-T536 stock boot image contains a four-entry DTBH revision table and requires a device-specific external packager. This agrees with the preserved AVG5 boot-image analysis. These offsets are corroborating metadata; they do not replace a complete bootloader/boot-image compatibility test.

### Stage closure decision

**Stage 1 — Hardware/stock research:** source-level identification and firmware metadata are substantially complete. Exact PIT bytes/geometry, full verified stock extraction, physical board revision/selected DTB, and unresolved WLAN/Bluetooth/runtime hardware mappings remain external evidence gates. They cannot be solved by more source-code reading alone.

**Stage 2 — Android 10 device configuration:** not complete. No validated Android 10 product/device files, final fstab, VINTF, SELinux, vendor partition model or approved proprietary blob manifest exists. The Android 15 T536 tree is a reference only. Do not manufacture an active BoardConfig using unverified partition values.

**Stage 3 — Kernel/boot/hardware integration:** kernel-only Linux 3.18.14 compile remains passed. The four-entry DTBH/custom boot packager requirement is now corroborated by an independent exact-device package and a later T536 tree. Android 10 kernel feature closure, exact WLAN/Bluetooth integration, graphics/audio/sensors HAL runtime, Android 10 init/SELinux, and image-fit validation remain untested. No integrated kernel/DTB/ramdisk artifact exists.

### Explicit stop conditions / handoff

The remaining blockers require artifacts or physical runtime observations, not additional web research:
1. The actual `MATISSE10WIFI_KOR_OPEN.pit` binary (not a filename listing), parsed read-only and matched against the device's actual partition table.
2. Complete T536KXU1AVG5 AP/BL/CSC firmware archives, verified by published hash and locally computed hash, then extracted into a private audit workspace.
3. Actual matching vendor binaries and dependency closure; do not commit proprietary blobs to the public repository.
4. Device-side read-only confirmation of board revision, selected DTB, active WLAN driver/chip, Bluetooth HCI transport, display/touch, audio and sensor nodes. Any physical testing must be supervised by an experienced adult.
5. A pinned LineageOS 17.1 source manifest and reproducible build host/environment.

Until those inputs exist, stages 1–3 cannot honestly be marked complete and stage 4 cannot start. No tablet-side command was run and no device state was changed during this audit.


## Retrieved AVG5 system-audit artifact and local verification (2026-12-21)

The previously recorded GitHub Actions artifact `sm-t536-avg5-system-audit` (artifact ID `17438534170`) was downloaded and its ZIP contents inspected locally during this pass.

Verified from the artifact:
- Firmware identity: `T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`.
- The audited system image is Android sparse format; the report records it as mounted read-only.
- Recorded system image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`.
- The extracted inventory contains 2,358 path entries, with ELF metadata, candidate dependency paths and hashes, graphics/HWC static-analysis reports, and gralloc metadata.
- The artifact explicitly contains paths and hashes only; proprietary binary files are not included. This does not provide a usable vendor-blob directory or prove Android 10 HAL compatibility.

This improves the reproducible stock inventory evidence for Stage 1 and the dependency map for Stages 2–3, but does not close the remaining gates. In particular, the artifact contains no PIT binary, no partition geometry, and no complete proprietary binary set. No active product configuration or Android 10 boot image is approved by this inspection.


## Additional ABI and hardware-module evidence from the extracted stock inventory (2026-12-21)

A focused second pass over the downloaded inventory/ELF metadata adds these verified observations:

- Stock Android build properties identify Android 6.0.1 / SDK 23, fingerprint `samsung/matisse10wifikx/matisse10wifikx:6.0.1/MMB29K/T536KXU1AVG5:user/release-keys`, and userspace ABI list `armeabi-v7a,armeabi`.
- The device-specific stock HAL candidates are present in the inventory: `audio.primary.universal7870.so`, `sensors.universal7870.so`, `gralloc.exynos5.so`, and `hwcomposer.exynos5.so`. Their ELF metadata identifies them as 32-bit ARM shared objects. This is strong evidence for the stock 32-bit HAL/userspace path, but not proof that these Android 6 HALs can run unchanged on Android 10.
- Stock Bluetooth vendor candidate `libbt-vendor.so` is also a 32-bit ARM shared object.
- The inventory contains `lib/modules/qca_cld/qca_cld_wlan.ko`; ELF metadata identifies it as an AArch64 relocatable kernel module. This confirms a stock CLD WLAN module candidate exists in the system image, but does not by itself prove it is the active module on the physical device or resolve the previously observed WLAN source/ID discrepancy.
- The firmware AP component manifest lists `boot.img`, `recovery.img`, `system.img`, and `modem.bin`; the downloaded audit artifact contains the system-image inventory and metadata only, not the complete AP/BL/CSC binaries or proprietary blob payloads.

Engineering impact: retain the stock 32-bit HAL candidate set for Android 10 compatibility analysis; do not infer that Android 10 must use 32-bit-only userspace solely from Android 6 stock. Keep kernel/module architecture separate from userspace ABI decisions. Stage 2 still needs an explicit Android 10 ABI strategy and verified blob dependency closure. Stage 3 still needs module-to-kernel compatibility and runtime WLAN confirmation.


## Focused second-pass ELF dependency and WLAN reconciliation (2026-12-21)

The downloaded AVG5 system-audit artifact was inspected beyond its file inventory. Exact ELF metadata now records direct dependencies for the stock audio, gralloc, HWC, sensors and Bluetooth modules. Important findings:
- `audio.primary.universal7870.so` is ELF32 ARM and depends on tinyalsa/tinycompress, audioroute, Samsung post/pre-processing libraries, NXP preprocessing and Samsung RIL-related libraries, among others.
- `gralloc.exynos5.so` is ELF32 ARM and directly depends on `libion.so`.
- `hwcomposer.exynos5.so` is ELF32 ARM and depends on the Exynos display/HWC/MPP/GSCALER library family.
- `sensors.universal7870.so` and `libbt-vendor.so` are ELF32 ARM.
- The stock `qca_cld_wlan.ko` is ELF64 AArch64, reports vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`, and its SDIO alias table explicitly includes `sdio:c*v0271d0701*`. This resolves the source-level mismatch between the earlier 0271:0701 observation and the presence of the CLD module: the module declares support for that ID. It does not prove runtime loading or Android 10 kernel compatibility.

Stage impact:
- Stage 1: WLAN source evidence improved; physical loaded-driver and firmware-request confirmation remain open.
- Stage 2: direct HAL dependency chains are more concrete, but the audio and graphics closure is larger than the individual HAL modules. Android 10 ABI/linker/VNDK/service compatibility remains untested; no active product configuration is safe yet.
- Stage 3: the stock CLD module's exact vermagic is now known. Compare it against the exact rebuilt kernel release/config and resolve firmware/board data before module integration.

No active BoardConfig, device.mk, product registration, fstab or service configuration was created. No Android 10 build or device-side operation was run. The stage status remains unchanged: research improved, but Stages 1–3 are not yet fully complete.


## Actual kernel artifact and module vermagic compatibility result (2026-12-21)

A second-pass download of Actions artifact `17430943867` corrected an earlier artifact inventory assumption: this 5.82 MB artifact does include the actual baseline `Image.gz` (SHA-256 `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`), plus build log and summary. The image's embedded release is `3.18.14-g0b788fd1-dirty`; its vermagic string is `3.18.14-g0b788fd1-dirty SMP preempt mod_unload modversions aarch64`.

The stock AVG5 CLD WLAN module's vermagic is `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`. These strings differ, so the stock binary module is **not directly compatible as-is** with this kernel build, despite both being AArch64 and advertising the same listed module flags. The artifact does not include a rebuilt CLD module or full modules tree. A matching module source/build or validated compatibility route is a required Stage 3 task. This is static artifact analysis only; no module load or tablet-side test occurred.


## QCA CLD source availability check in the pinned device kernel (2026-12-21)

The pinned kernel repository `moooonje/matisse10wifikx_kernel` at commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` was inspected at its actual `drivers/net/wireless` directory and exact device defconfig.

Findings:
- The wireless directory contains `cnss/cnss_sdio.c` and `cnss_prealloc.c`, and the defconfig enables `CONFIG_CNSS_SDIO=m` and `CONFIG_WCNSS_MEM_PRE_ALLOC=y`.
- The defconfig also sets `CONFIG_BT_QCA9377=y`, but this is a Bluetooth-side setting and must not be mistaken for a built Qualcomm WLAN CLD host driver.
- The pinned kernel tree does **not** contain a `qcacld` / `qca_cld_wlan` driver source directory. The `cnss_sdio.c` component is the CNSS platform/SDIO support layer; by itself it is not the full CLD WLAN host driver.
- The wireless directory has a Broadcom `bcmdhd` source tree, which is not a substitute for the Qualcomm CLD driver.

Engineering decision: there is currently no in-tree source in this pinned kernel repository from which to rebuild the exact stock `qca_cld_wlan.ko`. The earlier vermagic mismatch therefore cannot be solved merely by changing a version string. A correctly licensed, matching QCA CLD source package (or a different verified WLAN driver path for the actual hardware) is a missing Stage 3 input. Do not attempt to load the stock module against the current kernel, and do not fabricate a replacement module. Qualcomm source/firmware licensing must also be respected.

This inspection is static repository/config analysis. It did not change the tablet, load a driver, or validate Wi-Fi at runtime.


## Core hardware-driver coverage audit from the pinned kernel defconfig and source tree (2026-12-21)

Inspected `arch/arm64/configs/matisse10wifi_00_defconfig`, the matching DTS directory, and relevant driver source directories in `moooonje/matisse10wifikx_kernel` at commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

Confirmed enabled kernel-side support:
- Touch: `CONFIG_TOUCHSCREEN_FTS7=y`; source tree contains the FTS7 driver family. Runtime input events and Android Input HAL behavior remain untested.
- Accelerometer: `CONFIG_SENSORS_K2HH=y`; `drivers/sensors/k2hh.c` exists. Other sensor devices/HAL mapping are not certified by this flag alone.
- Audio: `CONFIG_SND_SOC_SAMSUNG_UNIVERSAL7870_RT5659=y` and `CONFIG_SND_SOC_RT5659=y`; Samsung ASoC and codec support exist. Android 10 audio HAL, mixer paths, routing, mic and speaker operation remain untested.
- Display: Exynos DECON/DECON7870, MIPI DSI and framebuffer support are enabled; `CONFIG_DRM` is explicitly disabled. This is a legacy Samsung framebuffer/DECON path, not evidence of a working Android 10 Composer/HWC stack. Stock 32-bit graphics HAL compatibility needs separate validation.
- Storage: Exynos DesignWare MMC/eMMC support is enabled. This does not resolve PIT partition geometry or prove Android 10 fstab/encryption compatibility.
- ION and Exynos IOMMU support are enabled; Android 10 allocator/graphics userspace integration is not validated.

Important caveats:
- `CONFIG_BT_QCA9377=y` does not establish the Wi-Fi host driver; QCA CLD source absence and the stock-module vermagic mismatch remain blockers.
- Camera-related Exynos media/FIMC options are enabled, but camera functionality remains low priority and is not a required acceptance item.
- These are static kernel source/configuration findings only. No Android 10 HAL was built, no runtime test was performed, and no tablet was modified.

Assessment: the pinned kernel contains device-specific touch, accelerometer, RT5659 audio, Exynos display, storage and ION/IOMMU support. Main integration risks are (1) WLAN CLD source/module compatibility, (2) Android 10 userspace HAL and graphics/allocator compatibility, (3) partition/boot packaging evidence, and (4) runtime validation. This advances the kernel evidence audit but does not complete Stage 3.



## Android 10 kernel feature baseline audit (2026-12-21)

Inspected the exact target defconfig `arch/arm64/configs/matisse10wifi_00_defconfig` at pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

### Enabled in the source defconfig

- Android core: `CONFIG_ANDROID=y`, `CONFIG_ANDROID_BINDER_IPC=y`, `CONFIG_ANDROID_BINDER_IPC_32BIT=y`, `CONFIG_ASHMEM=y`.
- Security: `CONFIG_SECCOMP=y`, `CONFIG_SECCOMP_FILTER=y`, `CONFIG_AUDIT=y`, `CONFIG_SECURITY_SELINUX=y`, default security is SELinux.
- Namespaces: `CONFIG_NAMESPACES=y`, UTS, IPC, PID and NET namespaces enabled.
- Core filesystem/mount support: EXT4, FUSE, TMPFS, CONFIGFS, DEVTMPFS and loop block device enabled.
- Device encryption / verified block support: device-mapper crypt and verity are enabled; crypto core and AES/SHA support are present.
- USB: Samsung Android gadget support is enabled (`CONFIG_USB_G_ANDROID=y`), with Samsung composite and MTP functions.

### Missing or disabled in the source defconfig

- `CONFIG_CGROUP_DEVICE` disabled.
- `CONFIG_CPUSETS` disabled.
- `CONFIG_MEMCG` disabled.
- `CONFIG_BLK_CGROUP` disabled.
- `CONFIG_USER_NS` disabled.
- `CONFIG_OVERLAY_FS` disabled.
- `CONFIG_F2FS_FS` disabled.
- `CONFIG_USB_CONFIGFS` and `CONFIG_USB_FUNCTIONFS` disabled.
- `CONFIG_PSTORE` disabled.
- `CONFIG_CRYPTO_XTS` disabled.

### Interpretation

The baseline already has the Android Binder/ashmem, seccomp, SELinux, core namespaces, EXT4/FUSE/TMPFS and Android USB gadget foundations. However, the cgroup gaps (especially device, cpuset and memory cgroups) are important Android 10 bring-up questions and must be checked against the exact LineageOS 17.1 init/service and resource-control expectations before deciding the required config changes. The missing USER_NS, overlayfs, F2FS, configfs USB functions, pstore and XTS options are not automatically fatal for every Android 10 device configuration; their necessity depends on the selected build, filesystem, recovery and debugging design. Do not enable options blindly.

### Evidence limitation

This is a source-defconfig audit, not a complete proof of the compiled kernel configuration. The previous kernel CI artifact contains `Image.gz`, build log and summary, but the hidden `out/.config` was excluded from the uploaded artifact because hidden files were not included. Therefore the actual generated `.config` has not yet been independently inspected. The kernel-only build did complete successfully, but this report records the feature matrix as **defconfig intent** until a visible config artifact is captured and compared.

### Stage impact

- Stage 3 gains a concrete Android kernel feature gap list and an explicit config-artifact evidence limitation.
- No kernel config was changed and no new kernel image was built in this audit.
- Stages 1–3 remain open; the missing cgroup options and WLAN source/module mismatch are among the major Stage 3 integration blockers.



## Follow-up: tracked kernel `.config` provenance check (2026-12-21)

A follow-up check found a root-level `.config` file in the pinned kernel repository. Its Git blob SHA is exactly the same as the device defconfig file's Git blob SHA: `072ddda4289b0c700a6be78a3bbf2e20d9a5af31`. The contents and size also match. Therefore this tracked `.config` is a copy of the source defconfig, not independent evidence of the post-`make defconfig` generated build configuration.

This does not change the feature matrix above. The real build output's `out/.config` remains unverified because it was not included in the previous Actions artifact. To close this evidence gap, a future kernel CI run must explicitly copy the generated file to a non-hidden artifact path (for example `kernel-config.txt`) before artifact upload, and then compare it against the source defconfig. No kernel setting has been changed in this follow-up.


## CI artifact correction committed (2026-12-21)

Updated `.github/workflows/kernel-build-probe.yml` so the kernel build job copies the generated `out/.config` to the visible filename `kernel-config.txt`, records its SHA-256 in the build summary, and includes it in the uploaded artifact. The workflow does not change the kernel configuration; it only preserves the generated configuration as an artifact.

- Workflow change commit: `d774b3ef0dd5e95bc904dda7efdfcafc77ad00a0`.
- GitHub Actions run: `50817864078`.
- At the time of this report update, the run had started and was still in progress; no success/failure or artifact result is claimed yet.
- The previous generated-config evidence gap remains open until this run completes and the artifact is inspected.
