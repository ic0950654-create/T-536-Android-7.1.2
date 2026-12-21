# SM-T536 Android 10 WLAN identity and init-fragment follow-up

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5

## Purpose

Follow up the unresolved stock Wi-Fi identity discrepancy and two imported init-fragment names. This is source research only.

## WLAN identity: what the new public evidence says

A public device database associates SDIO vendor/device ID 0271:0701 with a Qualcomm Atheros QCA9377 module in at least one unrelated SDIO product. Separate Linux media examples show the modalias sdio:c00v0271d0701 and a runtime driver label ar6k_wlan on unrelated Amlogic TV boxes.

These examples demonstrate that the ID and driver label can occur in a QCA9377-related ecosystem, but they are not evidence that the SM-T536 uses the same module or driver. They must not be used as a substitute for target-device evidence.

The target SM-T536 kernel evidence remains:
- Defconfig enables CONFIG_QCOM_WIFI=y, CONFIG_CNSS_SDIO=m, and CONFIG_WCNSS_MEM_PRE_ALLOC=y.
- Target board DTS variants declare compatible = qcom,cnss_sdio, WLAN enable/host-wake GPIOs, and the cnss_dcdc_en supply.
- Preserved stock ramdisk init.wifi.rc inserts /lib/modules/cnss_sdio.ko.
- Preserved stock system audit previously found qca_cld/qca_cld_wlan.ko and Qualcomm firmware/config candidates.

This is strong evidence that the intended Samsung stock software stack uses a Qualcomm CNSS/CLD path. It does not prove the exact physical WLAN chip, the exact module binding, or whether the earlier ar6k_wlan observation was from this exact tablet and boot session.

### Required before enabling Wi-Fi in Android 10

1. Verify the origin and exact device/session of the ar6k_wlan / 0271:0701 observation from existing records; do not ask the user to rerun commands already performed.
2. Compare the preserved cnss_sdio.ko and qca_cld_wlan.ko module metadata, aliases, vermagic and dependencies against the target kernel build.
3. Identify firmware/config filenames actually requested by the selected CLD driver source and match them to preserved AVG5 files.
4. Confirm the selected DTB variant and its CNSS node/power resources.
5. Keep Wi-Fi marked unresolved until these checks agree. Do not copy an unrelated Amlogic ar6k_wlan driver or firmware package into this Samsung device tree.

## Init fragment names

The preserved AVG5 ramdisk CPIO did not contain init.fac.rc or init.remove_recovery.rc, although the main device init imports those names. Public logs from other Samsung Exynos7870 devices also show an unresolved init.fac.rc import in at least one boot environment. This corroborates that the import can be stale or optional in another device/software build; it does not establish the SM-T536 files global absence or contents.

No verified copy of either file has yet been located in the preserved SM-T536 system image evidence. Their contents and necessity remain unknown. Do not invent replacement behavior or copy similarly named files from another model. Search the exact preserved AVG5 system image/file inventory before deciding whether to omit or port these imports.

## Evidence boundaries

- The 0271:0701 and ar6k_wlan public examples are from unrelated products.
- The Samsung Exynos7870 init-log example is from another device/build.
- Neither external example overrides exact SM-T536 kernel, DTS, ramdisk or system-image evidence.
- No ADB command was run and no tablet was changed.
- No Android 10 ROM, boot image or flashable package was built.

## Current decision

Keep Qualcomm CNSS/CLD as the leading intended SM-T536 WLAN path, but leave runtime driver identity and firmware pairing unresolved. Keep the factory and remove-recovery init fragments unresolved until exact AVG5 system-image evidence is searched.


## Preserved AVG5 system-image inventory cross-check (2026-12-21)

Re-downloaded and inspected the preserved system audit artifact 17429540845. The archive contains a complete text inventory of system paths and a candidate dependency path list (not the original raw system image). The inventory confirms these exact paths:
- lib/modules/qca_cld/qca_cld_wlan.ko
- etc/firmware/bdwlan30.bin
- etc/firmware/bdwlan32.bin
- etc/firmware/qwlan30.bin
- etc/firmware/wlan/WCNSS_cfg.dat
- etc/firmware/wlan/qcom_cfg.ini

This strengthens the evidence that the stock system carries a Qualcomm CLD WLAN module and associated Qualcomm WLAN firmware/configuration assets. The inventory alone does not prove which firmware filenames the module requests at runtime, whether all candidates are used, or that the module binds to the observed 0271:0701 device. Keep the exact runtime pairing unresolved.

The complete indexed system path list does not contain init.fac.rc or init.remove_recovery.rc. This means they were not found in the indexed /system file inventory either; it still does not prove that no such file existed in another ramdisk/vendor/firmware partition or in an unindexed location. Their behavior remains unknown.

No raw module binaries or firmware binaries were included in this text-inventory artifact, so no new module alias/dependency or firmware hash analysis was possible in this pass.

## Kernel source firmware-name trace (2026-12-21)

Inspected the exact target kernel source at baseline commit 0b788fd1dbe22efd0e6b72cceae503dae53cc92b. The CNSS transport source is drivers/net/wireless/cnss/cnss_sdio.c (blob 30313a11ecd62b5af4362a37f952505e3eb77c11). It implements platform power/GPIO/regulator handling and CNSS board-data caching/update APIs, but the source contains no request_firmware() call and no literal bdwlan/qwlan/WCNSS firmware filename. Therefore the CNSS transport module itself does not tell us which firmware file the vendor CLD WLAN module requests.

The same kernel tree contains the generic upstream ath6kl source directory, but its mere presence does not show it is selected for this product. The target defconfig has CONFIG_ATH_CARDS disabled and enables CONFIG_QCOM_WIFI=y plus CONFIG_CNSS_SDIO=m. This remains consistent with the Qualcomm CNSS platform transport, not proof of a runtime ath6kl binding.

The likely firmware-name consumer is the proprietary qca_cld_wlan.ko found in the stock system image. The preserved audit artifact is a text inventory only and does not contain the module binary, so its embedded firmware strings, module aliases and dependencies cannot be extracted in this pass. Do not guess firmware names or create symlinks until that binary or exact matching vendor source is available.

Conclusion: firmware assets are present, but exact runtime request mapping is unresolved. Next evidence needed is the raw AVG5 qca_cld_wlan.ko binary (or matching source/build metadata) and exact module load log/metadata already preserved, if any. No new device command is requested.

## USB gadget and Wi-Fi Android 10 integration cross-check — 2026-12-21

### USB gadget: kernel evidence is decisive for the current baseline

The pinned SM-T536 kernel defconfig
(`moooonje/matisse10wifikx_kernel:primary`,
`arch/arm64/configs/matisse10wifi_00_defconfig`) contains:

- `CONFIG_USB_GADGET=y`
- `CONFIG_USB_ANDROID_SAMSUNG_COMPOSITE=y`
- `CONFIG_USB_ANDROID_SAMSUNG_MTP=y`
- `# CONFIG_USB_CONFIGFS is not set`
- `# CONFIG_USB_FUNCTIONFS is not set`

The kernel's `drivers/usb/gadget/Kconfig` has both the configfs and
Samsung legacy composite options, so this is not merely a naming guess:
the checked defconfig selects the Samsung legacy gadget stack and
explicitly disables configfs and FunctionFS.

Both the exact-device SM-T536 LineageOS 22.1 tree and the related
SM-T580 LineageOS 17.1 reference set
`TARGET_USES_LEGACY_ADB_INTERFACE := true`. The T580 reference also
uses the old `/sys/class/android_usb/android0` control interface in
its USB init fragment. This is consistent with the current kernel
configuration, but it does not by itself prove all Android 10 USB
functions work on the T536.

**Decision:** Do not switch the current kernel to configfs or import the
default configfs-based Android 10 USB init flow. Keep the legacy Samsung
gadget path as the working hypothesis. Before enabling it, map each
required Android 10 function (ADB, MTP, PTP and optional tethering) to
the Samsung composite driver's actually compiled functions and the
matching init/property interface. The kernel config currently shows MTP
support, but the full function list and runtime behavior still need
source-level and build validation.

### Wi-Fi: exact-device newer-tree interface evidence

The exact-device SM-T536 newer tree's BoardConfig declares:

- `BOARD_WLAN_DEVICE := qcwcn`
- NL80211 for hostapd and wpa_supplicant
- `lib_driver_cmd_qcwcn` private libraries
- `WIFI_DRIVER_MODULE_NAME := wlan`
- `WIFI_DRIVER_MODULE_PATH := /vendor/lib/modules/wlan.ko`
- `WPA_SUPPLICANT_VERSION := VER_0_8_X`
- unified supplicant HIDL service entry enabled

Its device package list includes wpa_supplicant and its configuration
overlays. The related SM-T580 LOS17.1 tree uses the same broad qcwcn /
NL80211 / private command-library arrangement and declares a vendor
`wlan.ko` module path. Its init fragment creates
`/data/vendor/wifi` paths, copies the supplicant configuration there,
declares a HIDL wpa_supplicant service and starts a `macloader` helper.

These findings establish an Android 10-era Qualcomm WLAN userspace
integration pattern, not that its kernel module or blobs are compatible
with SM-T536.

### Cross-check against the stock AVG5 evidence and pinned kernel

The stock AVG5 system audit found a 32-bit ARM
`libbt-vendor.so` and a 64-bit AArch64
`lib/modules/qca_cld/qca_cld_wlan.ko`. The module vermagic was
`3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.

The pinned T536 kernel defconfig has `CONFIG_CNSS_SDIO=m` and
`CONFIG_WCNSS_MEM_PRE_ALLOC=y`; its source contains the CNSS SDIO
transport code. However, the pinned source tree does not contain the
Qualcomm CLD WLAN driver source needed to rebuild the stock module.
The generated kernel image's release string also differs from the stock
module vermagic. Therefore, the stock module cannot be assumed loadable
with the current kernel build.

**Decision:** Keep the Android 10 WLAN service and module packaging
unresolved. Do not assume that the newer-tree `wlan.ko` is the same
binary as the stock `qca_cld_wlan.ko`; do not rename one to the other;
do not hard-code an `insmod` action. The next acceptance evidence must
identify the exact module ELF, source/build provenance, firmware/config
files, kernel vermagic and HAL/private-library ABI as one consistent set.

### Updated blockers

1. **USB:** legacy Samsung composite is selected; configfs is disabled.
   Legacy USB integration is the candidate, but Android 10 function
   mapping and runtime validation remain open.
2. **Wi-Fi:** qcwcn/NL80211 Android 10 userspace pattern is identified,
   but the matching T536 kernel WLAN module and vendor dependency set
   are not yet proven.
3. **Bluetooth:** separate from WLAN; QCA Bluetooth UART/rfkill and
   service ownership still require their own verified mapping.

No kernel source or tracked defconfig was changed. No active device-tree
configuration was enabled. No ROM image was built and no tablet-side
operation was performed.
