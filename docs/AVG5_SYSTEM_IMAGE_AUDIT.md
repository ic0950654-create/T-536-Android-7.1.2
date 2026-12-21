# AVG5 system image audit — SM-T536 Android 10 port

Checked: 2026-12-21
Workflow: `audit-avg5-system.yml`, run `50779639178` (success)
Artifact: `sm-t536-avg5-system-audit`, ID `17429540845`
Artifact SHA-256: `141a61c217c975e6589f426879be31629b55a74ac16b0cfb99258c2e73ba9d7d`

## Firmware identity and scope

- Device: Samsung SM-T536 / `matisse10wifikx`
- Firmware: `T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`
- Android: 6.0.1 / SDK 23
- System image: Android sparse image, mounted read-only by the audit workflow
- System image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`
- Userspace ABI: `armeabi-v7a`; abilist `armeabi-v7a,armeabi`
- Build fingerprint: `samsung/matisse10wifikx/matisse10wifikx:6.0.1/MMB29K/T536KXU1AVG5:user/release-keys`

The artifact contains paths and hashes, not redistributed proprietary binaries. The system image was inspected read-only.

## WLAN findings

The exact AVG5 system image contains a Qualcomm CLD WLAN module:
- `/lib/modules/qca_cld/qca_cld_wlan.ko`
- SHA-256: `894111f805fbefbe3e231da676eed7652cdb9810a2f192ecbd6fca131c186a02`

It also contains Qualcomm WLAN firmware/configuration candidates:
- `/etc/firmware/bdwlan30.bin`, `bdwlan32.bin`
- `qwlan30.bin`, `qwlan30_ibss.bin`, `otp30.bin`
- `WCNSS_cfg.dat`, `qcom_cfg.ini`
- `wpa_supplicant.conf`, `wpa_supplicant_overlay.conf`
- `/lib/libwifi-service.so`

Hashes confirmed by the report:
- `WCNSS_cfg.dat`: `809289312e2ae46740eb73216355cb04475991a7a0f544a5400fd04bf0709a57`
- `qcom_cfg.ini`: `f057aaf9c362d94b703aa9186cc81c80ea582df4a0b8369d902923f939244197`
- `libwifi-service.so`: `e1303baa93397de07858bfd62ecf565253868760a9a76271dadb72270c3d5e37`

This is stronger evidence of the userspace WLAN stack than the boot ramdisk alone. It does **not** yet prove which firmware variant is selected at runtime, whether the previous device-side `ar6k_wlan` observation corresponds to this exact AVG5 installation, or whether these Android 6.0.1 binaries can run with an Android 10 framework. Reconcile chipset/driver identity, module vermagic, firmware loader paths, board data and HAL interfaces before integration.

## Bluetooth findings

The system image includes:
- `/lib/hw/bluetooth.default.so`
- `/lib/libbt-vendor.so`
- `/etc/bluetooth/` configuration files
- Bluetooth firmware candidates `rampatch_tlv.img`, `rampatch_tlv_*.tlv`, `nvm_tlv*.bin`

Hashes confirmed:
- `bluetooth.default.so`: `a8e5362cdb137904fb931e9a6a92ede85441cf0a21873f15e35d2c4269b09d40`
- `libbt-vendor.so`: `df47c3038434206fae37a4bc6239f396f3c1b9462039d2a0936cee4e531529c4`

These files establish candidate legacy Bluetooth userspace and firmware assets, not Android 10 compatibility. The earlier Qualcomm Rome observation still needs matching to the exact AVG5 controller/transport and firmware selection.

## Other relevant userspace findings

- Exynos audio HAL candidate: `/lib/hw/audio.primary.universal7870.so`
- Exynos camera HAL candidate: `/lib/hw/camera.universal7870.so`
- Exynos sensors HAL candidate: `/lib/hw/sensors.universal7870.so`
- Display candidates: `/lib/hw/gralloc.exynos5.so`, `/lib/hw/hwcomposer.exynos5.so`
- These are Android 6.0.1-era 32-bit HAL candidates. Keep camera dependencies intact during initial bring-up even though camera features are low priority.

## Next technical gates

1. Inspect ELF class, architecture, NEEDED libraries, exported symbols and kernel vermagic for WLAN/BT modules and HAL candidates.
2. Reconcile the system-image QCA CLD stack with the stock boot ramdisk CNSS SDIO module and prior `ar6k_wlan` device observation. Do not assume these names refer to a single proven runtime path.
3. Identify firmware selection logic and the exact board/NVRAM files loaded at runtime.
4. Compare Android 6.0.1 HAL interfaces with Android 10 HIDL expectations; determine whether a compatibility shim or replacement HAL is required.
5. The pinned stock-era kernel baseline build has since succeeded (run `50786826572`); perform a separate Android 10 kernel adaptation/build and validation before integrating it into a ROM.
6. Resolve the known rev03 STM FTS regulator binding mismatch and SELinux enforcing policy before boot tests.

## Safety / status

This is an inventory report only. No proprietary binaries are included. No kernel or ROM was built, no tablet was flashed, and no device partitions or firmware were changed. The project remains **not flashable**.

## ELF and display dependency audit — 2026-12-21

A follow-up read-only audit was added to workflow `audit-avg5-system.yml`.
- Run: `50790145215` — completed successfully.
- Artifact: `sm-t536-avg5-system-audit`, ID `17432863978`.
- Artifact SHA-256: `9785cb1fb0836e0204d51a2d4e13cacbafad8cb63d6e0c2a4b08004c2d60d7ce`.
- The report records ELF headers, dynamic NEEDED entries and SONAMEs for candidate shared objects; for kernel modules it also records available vermagic and aliases. Proprietary binaries remain excluded.

### Display stack confirmed by ELF metadata

The following AVG5 components are 32-bit ARM ELF shared objects:
- `/lib/hw/gralloc.exynos5.so` — depends on `liblog`, `libcutils`, `libion`, `libutils`, `libc++`, `libdl`, `libc`, and `libm`.
- `/lib/hw/hwcomposer.exynos5.so` — depends on EGL/GLES, Android hardware and sync libraries, and Exynos-specific libraries: `libexynosv4l2`, `libexynosutils`, `libhwcutils`, `libdisplay`, `libhdmi`, `libmpp`, `libexynosgscaler`, `libExynosHWCService`, and `libvirtualdisplay`, among others.
- `/vendor/lib/egl/libGLES_mali.so` — 32-bit ARM; depends on Android hardware/UI/binder libraries and `libion`.
- `/lib/libEGL.so`, `/lib/libGLESv1_CM.so`, and `/lib/libGLESv2.so` are also 32-bit ARM.

This shows the display path is not just two HAL files: HWC relies on a group of Exynos-specific userspace libraries, while gralloc and Mali depend on the legacy Android memory-allocation stack (including ION). These dependencies must be mapped as a set.

### Android 10 compatibility assessment

- The inspected display HALs and graphics libraries are Android 6.0.1-era 32-bit ARM binaries.
- ELF class and NEEDED entries establish architecture and direct shared-library dependencies only. They do not prove that Android 10 can load the HALs, that required symbols/structure layouts remain compatible, or that the kernel exposes the expected Exynos/ION interfaces.
- Android 10's graphics HAL integration expects newer HAL interface arrangements than this Android 6-era inventory establishes. A compatibility path or replacement/adaptation may be required; this audit does not determine which.
- Do not copy these files into an Android 10 vendor image yet. Next inspect exported/undefined symbols, the exact Android 10 graphics HAL interface and service configuration, and matching kernel ION/display interfaces. Preserve the full Exynos dependency set while investigating.

### Status correction

The kernel baseline probe `50786826572` subsequently completed successfully for the pinned stock-era kernel source and defconfig. That confirms a baseline kernel compilation only; it is **not** an Android 10-adapted kernel build and does not validate graphics runtime compatibility.


## WLAN source/config cross-check — 2026-12-21

Read-only comparison against the pinned Exynos7870 kernel defconfig and the later public SM-T536 device tree:

- The stock AVG5 system image has `qca_cld_wlan.ko` and Qualcomm firmware/config candidates; the stock ramdisk separately has `cnss_sdio.ko`.
- The pinned kernel defconfig enables `CONFIG_QCOM_WIFI=y` and `CONFIG_CNSS_SDIO=m`; `CONFIG_ATH_CARDS` is disabled. This is consistent with a Qualcomm CNSS/QCA CLD software path in the source configuration, but does not alone identify the physical chip or prove that this exact build matches the user's earlier `ar6k_wlan` runtime observation.
- The later public Android 15 device tree selects `BOARD_WLAN_DEVICE := qcwcn`, module path `/vendor/lib/modules/wlan.ko`, and QCOM private supplicant/hostapd commands. Its `init.wifi.rc` has the QCA CLD insmod line commented out. It packages WCNSS config/firmware candidates.
- The earlier device-side observation `ar6k_wlan` and ID `0271:0701` still conflicts with a simple assumption that the active WLAN device is the QCA CNSS/QCA CLD device. The exact source config, stock blob names, and later Android 15 tree are not sufficient to resolve whether the observation came from a different kernel/OS session, a separate interface, or different hardware revision.
- Do not select/copy `wlan.ko`, `qca_cld_wlan.ko`, `cnss_sdio.ko`, firmware, or board data based on naming alone. Need the exact AVG5 runtime module list/device bus enumeration and matching module vermagic/device IDs before choosing the Android 10 WLAN path.

No device commands were repeated and no tablet-side changes were made.


## Exact-device CNSS SDIO binding cross-check — 2026-12-21

The rev03 board DTS now resolves the earlier missing-node question:

- `exynos7870-matisse10wifi_kor_open_03.dts` declares a `wlan` node with `compatible = "qcom,cnss_sdio"`, `wlan-en-gpio = <&gpd3 6 0x1>`, `wlan-host-wake = <&gpa2 2 0>`, and `vdd-wlan-supply = <&cnss_dcdc_en>`.
- The same rev03 DTS defines `cnss_dcdc_en` as a fixed regulator on `gpa0 6`; the common DTSI supplies the `cnss_wlanen` pinctrl state on `gpd3-6`.
- The kernel's `drivers/net/wireless/cnss/cnss_sdio.c` registers the exact `qcom,cnss_sdio` OF compatible. This establishes a direct DTS-to-CNSS-driver binding in source.
- The defconfig enables `CONFIG_CNSS_SDIO=m` and `CONFIG_QCOM_WIFI=y`; it disables `CONFIG_ATH_CARDS`. The in-tree ath6kl USB table contains IDs 0cf3:9375 and 0cf3:9374, not the observed 0271:0701; its SDIO implementation is also not selected by the defconfig.
- The previous device-side observation `DRIVER=cnss_ar6k_wlan`, `SDIO_ID=0271:0701` is therefore consistent with a Qualcomm CNSS SDIO radio path and not the in-tree ath6kl driver. Public Linux device configuration evidence associates SDIO 0271:0701 with QCA9377, but this is not by itself proof of the exact silicon marking on this tablet.
- AVG5 still separately contains `qca_cld_wlan.ko` and ramdisk `cnss_sdio.ko`. The source-level CNSS node/driver match strongly supports this family of integration, but exact module name/version, runtime binding, firmware selection, and QCA CLD userspace/HAL compatibility remain to be verified.
- Rev03 DTS also labels its Bluetooth node `compatible = "qca,qca6174"` while the kernel defconfig has `CONFIG_BT_QCA9377=y`; preserve this as an unresolved naming/configuration detail rather than assuming the WLAN and Bluetooth parts share a single exact model identifier.

No kernel config, DTS, module, or tablet contents were changed.


## WLAN identity reconciliation — exact module alias evidence — 2026-12-21

Reinspection of the existing AVG5 ELF metadata artifact (no system-image re-extraction) resolves the earlier apparent mismatch:

- Exact AVG5 `/lib/modules/qca_cld/qca_cld_wlan.ko` is ELF64 AArch64.
- Embedded vermagic: `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.
- Its SDIO modalias list explicitly includes `sdio:c*v0271d0701*`, an exact match for the previously observed SDIO ID `0271:0701`. It also lists adjacent Qualcomm IDs `0271:0700` through `0271:070F`.
- The previous `ar6k_wlan` / `cnss_ar6k_wlan` runtime naming is therefore compatible with the AVG5 QCA CLD stack; the exact modalias is stronger evidence than the displayed driver name.
- The pinned kernel source is Linux 3.18.14 and its defconfig enables `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, `CONFIG_QCOM_WIFI=y`, and `CONFIG_CNSS_SDIO=m`. This is a version/config-family match, not proof that its symbol CRCs and build release suffix `-11698733` exactly match the proprietary module.
- CNSS SDIO platform glue and QCA CLD WLAN core are distinct components. Treat ramdisk `cnss_sdio.ko`, system `qca_cld_wlan.ko`, firmware/board data and Wi-Fi userspace as one coordinated stack.
- Remaining checks: exact stock kernel build identity and symbol CRC compatibility; module dependencies/load order; selected firmware/board-data filenames; Android 10 Wi-Fi HAL/supplicant integration; SELinux and runtime bring-up.

Do not enable ath6kl or substitute a generic upstream driver based on the earlier runtime name. No proprietary module was copied, no kernel config was changed, and no tablet contents were modified.

## Secure-world, Keymaster, Gatekeeper and secure-storage follow-up — 2026-12-21

The full AVG5 audit artifact path inventory and ELF metadata were rechecked. The exact AVG5 system image contains:
- Trustonic/MobiCore payloads: `app/FFFFFFFF000000000000000000000001.drbin`, many `app/mcRegistry/*.tlbin`, `bin/mcDriverDaemon`, `etc/srm.bin`.
- MobiCore libraries `lib/libMcClient.so` and `lib/libMcRegistry.so`.
- Legacy key management: `lib/hw/keystore.exynos7870.so`, `lib/libkeymaster1.so`, `lib/libkeymaster_messages.so`, `lib/libtlc_tz_keystore.so`, and `lib/libtlc_comm.so`.
- Gatekeeper: `bin/gatekeeperd`, `lib/hw/gatekeeper.exynos7870.so`, and `lib/libgatekeeper.so`.
- Samsung secure storage: `bin/secure_storage_daemon`, `bin/secure_storage_pm`, `lib/libsecure_storage.so`, `lib/libsecure_storage_jni.so`, and `etc/secure_storage/**/ss_id` metadata.

ELF metadata reports the inspected hardware keystore, Gatekeeper, MobiCore client and Trustonic bridge libraries as 32-bit ARM/EABI5. The Exynos keystore and Gatekeeper HALs both directly need `libMcClient.so`; `libtlc_tz_keystore.so` needs `libtlc_comm.so`, which itself needs `libMcClient.so`. This maps a concrete userspace dependency chain, but does not reveal the secure-world protocol or validate runtime operation.

See the stage 4/5 build-gate report for exact SHA-256 values and preserved AVG5 ramdisk init service wiring. Never import `ss_id` contents, provisioning secrets, certificates or proprietary TEE payloads without verified provenance and explicit compatibility review. Android 10 Keymaster HIDL 3.0/Gatekeeper and FDE/FBE support remain unproven.