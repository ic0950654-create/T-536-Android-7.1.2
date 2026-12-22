# SM-T536 Android 10 device-tree draft status

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5

## Draft created

Research-only templates under `device/samsung/matisse10wifikx/`:
- `init.matisse10wifikx.rc.template`
- `fstab.samsungexynos7870.template`
- `sepolicy/README.md`
- `overlay/README.md`

The BoardConfig, product and proprietary-file templates remain conservative.
Nothing in this directory is an active build configuration.

## Verified device facts

- Product/device: SM-T536 / matisse10wifikx; SoC family Exynos 7870.
- Stock userspace is 32-bit ARM and stock zygote is zygote32.
- Stock kernel baseline: Linux 3.18.14.
- Preserved boot image is legacy Android boot format with Samsung DTBH and
  four candidate FDT entries.
- Exact stock block namespace:
  `/dev/block/platform/13540000.dwmmc0/by-name/`.
- Exact stock fstab labels/mounts: SYSTEM->/system, CACHE->/cache,
  USERDATA->/data, EFS->/efs, HIDDEN->/preload.
- Stock Wi-Fi init loads `/lib/modules/cnss_sdio.ko` and sets wlan0.

## Exact AVG5 ramdisk inspection

The preserved GitHub Actions artifact `sm-t536-avg5-boot-preserved` (ID
`17421315347`) was downloaded and inspected; no firmware re-extraction was
needed. `stock-ramdisk.img` is gzip-compressed (2,706,141 bytes), expands to
5,467,648 bytes and contains a newc CPIO archive.

### Fstab

The exact stock entries and flags are recorded, commented, in
`fstab.samsungexynos7870.template`. Stock flags include:
- SYSTEM: ext4, ro, errors=panic; wait,verify
- CACHE: ext4; wait,check
- USERDATA: ext4; wait,check,encryptable=footer
- EFS: ext4, defaults,rw; wait
- HIDDEN: ext4, voldmanaged=preload:auto
- SD and USB removable-storage device paths are also recorded there.

These are Android 6.0.1 stock definitions only. They do not prove PIT sizes,
offsets, Android 10 first-stage mount suitability, AVB design or Android 10
encryption compatibility.

### Init

- `init.samsungexynos7870.rc` imports USB, baseband and Wi-Fi init files.
- `init.wifi.rc` creates Wi-Fi data directories, loads
  `/lib/modules/cnss_sdio.ko` on boot and sets `wifi.interface=wlan0`.
- Stock wpa_supplicant and P2P supplicant are disabled oneshot services using
  nl80211; Android 10 service ownership must be reconciled.
- Device init has extensive Exynos devfreq/CPU sysfs permissions, Bluetooth
  UART/rfkill permissions, sensor/IIO permissions and EFS actions.
  Revalidate individually with Android 10 kernel nodes and SELinux.
- Do not copy the full Android 6 init.rc into Android 10.

## Still unknown / not verified

- PIT partition sizes, offsets, image capacity and full boot/recovery layout.
- Android 10 first-stage mount and verified-boot/AVB strategy.
- Android 10 userdata encryption and recovery compatibility.
- Android 10 primary/secondary ABI and binder architecture.
- Final kernel command line and boot image build recipe.
- Exact WLAN module/vendor HAL runtime pairing and all firmware dependencies.
- HWC/gralloc/Mali runtime compatibility.
- SELinux policy and enforcing readiness.
- Physical PCB revision and correct DTB selection.

## Build status

NOT BUILDABLE. These files are research templates only. No flashable image
exists; no tablet partition, bootloader, recovery or firmware was modified.

## Next work gates

1. Parse exact PIT and establish partition geometry/image limits.
2. Establish Android 10 first-stage mount and boot/AVB strategy.
3. Verify Android 10 32-bit build architecture and vendor/HAL ABI.
4. Port necessary init actions and build enforcing SELinux policy.
5. Complete vendor/HAL compatibility, then attempt a clean host build.


## PIT evidence availability check (2026-12-21)

The repository's currently retained GitHub Actions artifact inventory was
checked (27 artifacts). It contains the preserved boot/ramdisk, system audits,
graphics/ION audits, kernel build probes and reference-source collections, but
no PIT file or complete stock AP firmware package. Therefore partition sizes,
PIT identifiers/offsets and boot/recovery capacity cannot be derived from the
available preserved artifacts. Do not infer them from fstab labels or from
another Galaxy Tab model. A matching SM-T536 stock firmware/PIT source is still
required before finalizing BoardConfig partition-size variables or image-fit
checks.


## Android 10 product architecture preparation update (2026-12-21)

Additional exact-source checks completed:
- LineageOS 17.1 manifest default branch and AOSP baseline inspected.
- LineageOS 17.1 build core inspected for primary/secondary architecture handling.
- A 32-bit-only product reference (`FORCE_32_BIT := true`) found in a
  separate WT88047 device tree; its applicability to SM-T536 is not proven.
- Exact Exynos7870 DTS identifies Cortex-A53 / ARMv8 CPU nodes.
- Exact kernel defconfig is ARM64 with 32-bit ELF COMPAT, Android Binder
  32-bit configuration, and ashmem enabled.

Current candidate only:
- 32-bit ARM Android userspace, likely ARMv7-A NEON.
- Existing ARM64 kernel retained with existing 32-bit compatibility.
- No 64-bit secondary userspace ABI planned initially because the preserved
  AVG5 proprietary HAL baseline is ELF32.

Still blocked from declaring a buildable product:
- The complete LineageOS 17.1 source tree has not been synced and pinned to
  resolved project SHAs.
- The selected branch's actual consumer/semantics of `FORCE_32_BIT` have
  not been fully traced.
- CPU feature/toolchain validation and product configuration resolution
  have not been run.
- No active `BoardConfig.mk`, `device.mk`, `AndroidProducts.mk`, or
  product makefile has been created; only research templates exist.
- Vendor/HAL, graphics, Wi-Fi, PIT/partition, init/fstab and SELinux gates
  remain open.

No Android 10 build was started, no flashable image exists, and the tablet
has not been modified.


## 32-bit primary architecture selection clarified (2026-12-21)

The LineageOS 17.1 `core/board_config.mk` confirms that the primary
`TARGET_ARCH` selects the architecture/toolchain combo and that a primary
architecture ending in `64` sets `TARGET_IS_64_BIT`. The generic ARM
BoardConfig in this branch provides a reference combination:
`arm`, `armv7-a-neon`, `generic`, `armeabi-v7a`, `armeabi`.

The inspected core build files did not establish `FORCE_32_BIT` as a
supported mechanism. The SM-T536 template was corrected to remove that
candidate and instead record the explicit 32-bit ARM primary architecture
and ABI candidates. No secondary ARM64 userspace is proposed for the initial
ELF32-only vendor baseline.

Still not build-ready: template values remain commented; no synced/pinned
full source tree, resolved product config, lunch target, or actual build
validation exists. No device changes or flashable outputs.


## Partition-layout gate documented (2026-12-21)

Created `docs/SM_T536_ANDROID10_PARTITION_LAYOUT_CHECKLIST.md`.
The stock AVG5 ramdisk establishes the by-name block-device namespace and
stock names SYSTEM, CACHE, USERDATA, EFS and HIDDEN, but does not establish
their sizes or offsets. The retained artifact inventory has no PIT file or
complete stock AP firmware package. No VENDOR, PRODUCT, ODM or SUPER
partition is assumed.

The LineageOS 17.1 core board-config source confirms image-size and
filesystem variables for boot, recovery, system, cache, userdata, vendor,
product and ODM, as well as dynamic-partition variables. These remain unset
until exact SM-T536 partition evidence is obtained.

Android 10 fstab remains a research draft: first-stage mount, system-as-root,
AVB, userdata encryption and recovery design are not yet established.
No active fstab or partition-size settings were added.


## Android 10 boot-flow analysis added (2026-12-21)

Created `docs/SM_T536_ANDROID10_BOOT_FLOW_PORT_PLAN.md` after inspecting
LineageOS 17.1 init sources (`init/README.md`, `first_stage_init.cpp`,
`first_stage_mount.cpp`, and `init.cpp`).

The Android 10 init flow has first-stage init, SELinux setup and second-stage
init. The first stage may mount early partitions and switch root; the exact
path depends on system-as-root/ramdisk/fstab configuration. The init source
also documents a legacy path, but its existence alone does not prove this
SM-T536 layout can boot Android 10 without adaptation.

Port policy: retain AVG5 boot/ramdisk as immutable evidence, create a separate
Android 10 ramdisk design, and port only verified Samsung hardware actions.
System-as-root, first-stage fstab source, vendor split, AVB, encryption,
bootloader header compatibility, and SELinux remain unresolved. No boot image
or ROM was built and no device was modified.


## Stock Samsung init-fragment port audit (2026-12-21)

Created `docs/SM_T536_ANDROID10_STOCK_INIT_PORT_AUDIT.md`.

The preserved handoff confirms the main Samsung init imports USB, baseband,
Wi-Fi, factory and recovery-related fragments. The Wi-Fi fragment is known
to create Wi-Fi paths, insert `cnss_sdio.ko`, and define wlan0/supplicant/P2P,
DHCP, hostapd and macloader behavior. However, the active WLAN driver path
is still unresolved because the stock CNSS/QCA evidence must be reconciled
with an earlier `ar6k_wlan` / `0271:0701` observation.

No stock fragment is approved for direct copying. USB, baseband, factory and
recovery fragment contents need a fresh line-by-line review from the
preserved AVG5 artifact; the old extraction directory was not present in the
current working container, so this pass records only verified handoff facts.
No Android 10 ramdisk/boot image was generated and no device was modified.


## Fresh AVG5 init line audit completed (2026-12-21)

Re-downloaded preserved artifact `17421315347`, decompressed
`stock-ramdisk.img`, and inspected the CPIO archive and device init fragments.
Detailed report: `docs/SM_T536_ANDROID10_AVG5_INIT_LINE_AUDIT.md`.

New findings:
- Main device init imports USB, baseband, Wi-Fi, factory and recovery-related
  rc files; the factory and remove-recovery filenames are not present in the
  54-entry ramdisk archive and remain unresolved.
- Baseband rc references a RADIO partition and `/sbin/cbd`; hold until PIT/AP
  evidence confirms hardware/partition on this Wi-Fi model.
- Wi-Fi rc inserts `cnss_sdio.ko` and defines legacy supplicant/DHCP/test
  services, but earlier `ar6k_wlan` / `0271:0701` evidence remains unresolved.
- USB rc uses legacy `/sys/class/android_usb/android0` gadget controls;
  redesign for Android 10 after checking kernel configfs/function support.
- Main Samsung rc contains fixed sensor IIO paths, panel/touch/GPS/camera
  sysfs permissions, legacy partition mounts and Samsung services. Port
  selectively only after kernel, partition and SELinux validation.

The earlier preliminary audit's statement that a fresh extraction was still
needed is superseded by this new line audit. No init fragment was activated,
no boot image was generated, and the tablet was not modified.


## Wi-Fi driver identity source audit (2026-12-21)

Created `docs/SM_T536_ANDROID10_WIFI_DRIVER_IDENTITY_AUDIT.md`.

The exact target kernel defconfig `matisse10wifi_00_defconfig` sets
`CONFIG_QCOM_WIFI=y`, `CONFIG_CNSS_SDIO=m`, and
`CONFIG_WCNSS_MEM_PRE_ALLOC=y`, while disabling `CONFIG_ATH_CARDS` and
the listed Broadcom WLAN families. Kernel source registers CNSS as a
Qualcomm SDIO platform driver using DT compatible `qcom,cnss_sdio` and
power/regulator/GPIO resources. This makes Qualcomm CNSS/CLD the leading
source-backed candidate for the intended kernel.

However, this does not resolve the earlier `ar6k_wlan` / `0271:0701`
device-side observation. Do not dismiss that evidence or activate Wi-Fi
until actual module/SDIO binding, matching firmware and board DTS wiring
are reconciled. No module, init fragment or firmware was changed.


## CNSS board GPIO/regulator cross-check (2026-12-21)

Created `docs/SM_T536_ANDROID10_CNSS_BOARD_POWER_AUDIT.md`.

The four Matisse10 Wi-Fi KOR board DTS variants (rev00–rev03) each define
`compatible = "qcom,cnss_sdio"`, `wlan-en-gpio = <&gpd3 6 0x1>`,
`wlan-host-wake = <&gpa2 2 0>`, and
`vdd-wlan-supply = <&cnss_dcdc_en>`. Their fixed regulator
`cnss_dcdc_en` is active-high on `gpa0 6`. The shared DTSI defines
matching WLAN_EN and host-wake pinctrl states. These property names and
consumer supply match the CNSS driver source exactly.

This makes the Qualcomm CNSS SDIO path strongly supported by both the
target defconfig and board DTS. It is still not runtime proof: exact DTB
selection, SDIO binding, the previous `ar6k_wlan` / `0271:0701`
observation, and the matching CLD module/firmware set remain open.
No DTS, driver, module, firmware or init file was changed.


## WLAN and init-fragment follow-up (2026-12-21)

Created docs/SM_T536_ANDROID10_WIFI_AND_INIT_FOLLOWUP.md.

Public examples associate SDIO ID 0271:0701 and ar6k_wlan with Qualcomm Atheros/QCA9377-related systems, but those examples are from unrelated products and do not identify the SM-T536 hardware. The target's exact defconfig, DTS, stock init.wifi.rc and preserved system module evidence continue to make Qualcomm CNSS/CLD the leading intended software path. Runtime module binding, physical chip identity, module aliases/dependencies and firmware pairing remain unresolved.

The preserved AVG5 ramdisk CPIO lacks init.fac.rc and init.remove_recovery.rc even though the main init imports those names. A log from another Exynos7870 device also shows an unresolved init.fac.rc import, but that cannot establish the SM-T536 system-image contents. Search the exact AVG5 system image evidence before deciding whether either import is needed.

No ADB command was run, no device files or partitions were changed, and no Android 10 ROM or boot image was built.

## Preserved AVG5 system inventory cross-check (2026-12-21)

Re-downloaded audit artifact 17429540845 and inspected its system file inventory. Exact stock paths include lib/modules/qca_cld/qca_cld_wlan.ko, bdwlan30.bin, bdwlan32.bin, qwlan30.bin, WCNSS_cfg.dat and qcom_cfg.ini. This corroborates a Qualcomm CLD/WLAN software payload in the stock system, alongside the ramdisk's cnss_sdio.ko insertion and the target DTS CNSS node. Exact runtime module binding and firmware requests remain unverified.

The indexed /system path list did not contain init.fac.rc or init.remove_recovery.rc. These files remain unresolved because the audit artifact is a path inventory, not a complete search of every partition or boot-time source. No raw module/firmware binaries were present in this artifact.

No device commands or changes were made; no Android 10 build or flashable image exists.

## Exact-codename external device-package cross-check (2026-12-21)

Inspected the public postmarketOS package for exact codename
`samsung-matisse10wifikx`:
`Roynas-Android-Playground/pmaports-matisse10wifikx`,
`device/testing/device-samsung-matisse10wifikx/deviceinfo`.

Useful independent cross-checks:
- Device package identifies Samsung Galaxy Tab Advanced 4, codename
  `samsung-matisse10wifikx`, ARM64, tablet, and 1280x800 display.
- It names an Exynos7870 device tree path
  `exynos/exynos7870-matisse10wifikx`.
- Its comments explicitly warn that the stock Samsung boot image requires
  preserving the four-entry DTBH revision table; its generic single-DTB
  packaging route is disabled and it relies on a device-specific external
  packager.
- Its declared boot offsets/page size align with the preserved stock
  boot-image header values already audited, but these are postmarketOS
  deployment settings, not an Android 10/LineageOS boot recipe.

Important limitations:
- This package builds postmarketOS with a separate close-to-mainline Linux
  6.15 kernel and its own initramfs. It is not an Android device tree, Android
  vendor configuration, or a ready-made LineageOS 17.1 port.
- Its deviceinfo flash method and USERDATA rootfs target must not be copied
  into Android flashing instructions.
- The package's existence does not validate a safe Android 10 boot image or
  resolve PIT partition sizes, Android first-stage mount, AVB, or recovery.

Conclusion: retain this repository only as an exact-codename hardware/boot
metadata cross-reference. Android 10 configuration must still be authored
for LineageOS 17.1 and validated against the SM-T536 AVG5 bootloader and
partition map. No Android build, boot image, or device modification occurred.


## Hardware-source and kernel-build evidence update — 2026-12-21

Additional read-only source audit:
- K2HH accelerometer: exact rev03 I2C node and driver match confirmed;
  input name is `accelerometer_sensor`; calibration file is
  `/efs/FactoryApp/accel_calibration_data`.
- Audio: common DTS sound card is Universal7870 RT5659. Its codec phandle
  array references RT5659 and dummy entries, not the separate COD3026X node.
  Target defconfig enables the RT5659 machine driver/codec. Stock mixer and
  policy file contents remain unavailable in the path/hash-only audit.
- Bluetooth: the QCA RFKILL/power driver accepts `qca,qca6174`; the
  `CONFIG_BT_QCA9377` symbol name is not proof of a QCA9377 radio. The
  generic HCI UART driver is disabled, so HCI transport and firmware mapping
  remain open.
- Target defconfig enables K2HH but disables the other optical/proximity/
  grip/magnetic/heart-rate sensor options in the same sensor-driver family.

Kernel-only baseline compile:
- The pinned kernel source and target defconfig successfully produced
  `Image.gz` in CI (artifact 17430943867).
- SHA-256:
  `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.
- This is not an Android 10 integrated kernel, DTB-packaging test or device
  boot test. The artifact contains the build log and summary, not the image.

Current status remains NOT BUILDABLE as an Android 10 product. The research-only
device-tree scaffold and templates exist, but no active BoardConfig/product
configuration or integrated Android 10 device tree has been finalized. A full
vendor set, verified PIT, first-stage init/AVB/encryption design, enforcing
SELinux policy and ROM ZIP are still absent. No tablet modification or
flashing occurred.


## Run 7 cgroup kernel build probe and exact-device reference tree (2026-12-21)

### Run 7 result — successful compile probe

- GitHub Actions run #7: 50819696740; final conclusion: success.
- Commit: 0081aff29fa927b4801e8ad9250a80123eb4552f.
- Artifact ID: 17444893501; name: `sm-t536-kernel-build-probe`.
- Artifact ZIP SHA-256: `fc9f798a1b4598268037cbe1e4c5b16bc2888488bbe2f81e66914161377feb70`.
- Generated `.config` SHA-256: `2fd66d70b478350b99e713eb0d7528887e687bb280d1c66ecb94f8e977e555a6`.
- `Image.gz` SHA-256: `407e4aad63edd2ae86038de558e92ee986adc30220b135da1957cbb68a7a4c5c`.
- Uncompressed kernel Image: 13,601,616 bytes.
- Verified in the generated config: `CONFIG_CPUSETS=y`, `CONFIG_MEMCG=y`, `CONFIG_BLK_CGROUP=y`.
- The build job and artifact upload both completed successfully.

This proves that the pinned Linux 3.18.14 kernel source can compile with these three Android 10 cgroup controllers enabled in the generated CI config. It does not prove that all Android 10 kernel requirements are met, that the kernel boots, or that an Android 10 ROM builds. The source defconfig/upstream kernel tree were not changed; CI-only config overrides were used for this probe.

### Exact-device LineageOS 22.1 tree located as a structural reference

Repository: `ancalina/android_device_samsung_matisse10wifikx`, branch `main`.

Inspected files: `BoardConfig.mk`, `device.mk`, `lineage_matisse10wifikx.mk`, `manifest.xml`, `compatibility_matrix.xml`, `proprietary-files.txt`, `samsung_bootimg.mk`, and `ramdisk/fstab.samsungexynos7870`.

Useful exact-model structural evidence:
- Product identity is `matisse10wifikx` / `SM-T536`.
- The tree uses Samsung Exynos 7870 and a 64-bit kernel with 32-bit compatibility.
- It contains a custom Samsung boot-image makefile and a separated-DT build path using `dtbhtoolExynos`.
- It has device-specific init, fstab, HIDL manifest/matrix and proprietary-file extraction structure.
- It records the device's vendor/HAL service families and firmware package inventory.

Strict limitations:
- This is a LineageOS 22.1 / Android 15 tree, not an Android 10 tree.
- Its ABI, product inheritance, HAL versions, partition sizes, filesystem settings, boot arguments, and vendor package choices must not be copied wholesale.
- Its fstab and BoardConfig partition sizes are not verified against this project's AVG5 PIT and bootloader.
- The existence of a newer exact-device tree does not establish Android 10 compatibility or bootability.

### Updated status

The Android 10 device-tree directory remains research templates only. No active `BoardConfig.mk`, `device.mk`, product makefile, or active fstab was enabled. No full Android 10 ROM or flashable image exists. No tablet-side changes were made.
