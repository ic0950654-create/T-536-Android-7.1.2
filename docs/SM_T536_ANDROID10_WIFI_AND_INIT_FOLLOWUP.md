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