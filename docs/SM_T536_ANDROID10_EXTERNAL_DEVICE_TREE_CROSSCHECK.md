# SM-T536 Android 10 — External exact-codename device-tree cross-check

Date: 2026-12-22

## Reference located

A public repository was found for the exact codename and model:
- Repository: https://github.com/ancalina/android_device_samsung_matisse10wifikx
- Reviewed reference commit: `9c9a322075664b8ae03edec4c65c00374708f5a4`
- Its README identifies it as a LineageOS 22.1 device tree for SM-T536.
- This is a reference for later Android, **not** an Android 10 device tree and not a verified source of Android 10 settings.

## Useful evidence to investigate

Its BoardConfig declares:
- ARM64 primary userspace and ARM32 secondary userspace.
- Exynos 7870 SoC with `TARGET_BOARD_PLATFORM := exynos5`.
- A 3.18 kernel source/config integration.
- A Samsung-specific boot image recipe and DTB handling.
- Partition size values for boot, recovery, system, userdata and cache.

Its proprietary-files inventory names a 32-bit Samsung HAL set including audio, camera, sensors, gralloc, GPS and QCA WLAN components. It also references QCA firmware, WLAN configuration, Bluetooth and TrustZone files.

These findings expose an important architecture conflict: the exact AVG5 stock system/HAL audit shows 32-bit ARM userspace, but this newer exact-codename tree selects 64-bit primary + 32-bit secondary. Android 10 architecture therefore remains undecided pending complete AVG5 ELF/dependency and HAL service analysis.

## Why values are NOT copied into the Android 10 templates

1. The reference targets LineageOS 22.1, not LineageOS 17.1 / Android 10.
2. Its kernel source/config and vendor stack are not proven identical to the pinned AVG5 kernel and blobs.
3. Its BoardConfig partition sizes are reference declarations, not a parsed SM-T536 KOR PIT validation. They must not be used to size Android 10 images until independently checked against the exact `MATISSE10WIFI_KOR_OPEN.pit`.
4. Its fstab includes first-stage mount and alternative ext4/f2fs entries. These cannot be transplanted to Android 10 or treated as proof that encryption, formatting or FBE works on this kernel.
5. Its product configuration contains Android 15-era packages, HALs, Soong modules and compatibility declarations.
6. Its README says proprietary blobs are excluded; a file list alone does not supply or validate the required AVG5 payload.
7. Some repository paths/configuration require further audit for cross-device carry-over before any reuse.

## Reference-tree quality warnings

The source tree itself contains signs that some files are inherited or stale:
- It includes a separate `lineage_gtaxlwifi.mk` for SM-T580.
- Its `setup-makefiles.sh` sets `DEVICE=gtaxlwifi` and generates files under the T580 vendor path, despite the repository being named for T536.
- Its BoardConfig selects a 64-bit primary userspace, while the proprietary inventory lists several 32-bit Samsung HALs; this requires dependency and multilib validation.
- Its fstab contains parallel ext4/f2fs entries for the same CACHE and USERDATA partitions and uses Android 15-era first-stage mount flags.
- Its product config and package selection are specific to LineageOS 22.1 and include nonessential components outside this Android 10 target.

These are concrete reasons to treat the repository as a clue source, not as a trusted port recipe. Do not copy its vendor extraction script, fstab, package list or sepolicy.

## Deeper driver/HAL inventory from the reference tree

The repository README explicitly identifies the tree as LineageOS 22.1 and says proprietary blobs are excluded. Its `proprietary-files.txt` nevertheless provides a **129-path extraction checklist** (not the blob payload): 25 app/TEE files, 3 binaries, 33 etc/config/firmware files, 57 lib/module/OMX files and 11 vendor files.

### What the list tells us

- **Wi-Fi:** reference list includes `lib/modules/qca_cld/qca_cld_wlan.ko`, QCA firmware families (`rampatch_tlv*`, `nvm_tlv*`, `bdwlan*`, `qwlan*`, `otp30.bin`) and WCNSS/QCOM config files. The reference BoardConfig instead declares module `wlan` at `/vendor/lib/modules/wlan.ko`, and its Wi-Fi init fragment has the driver `insmod` lines commented out. This internal inconsistency means its WLAN setup is not a verified recipe. The retained AVG5 evidence for our project says the stock ramdisk loads `cnss_sdio.ko`, while the stock system audit records `qca_cld_wlan.ko` with SDIO alias `0271:0701` and kernel vermagic `3.18.14-11698733 ... aarch64`. Keep these as separate parts of a chain; do not rename modules or assume `wlan.ko` is equivalent.
- **Bluetooth:** reference tree enables QCOM Rome and uses QTI `libbt-vendor` / `hci_uart` sources. Its bdroid config even labels the local name “Samsung Galaxy Tab A”. These are reference-only hints, not proof of the SM-T536's exact controller, transport, firmware or UART initialization.
- **Audio:** the reference inventory includes `audio.primary.universal7870.so`, Samsung SoundAlive/post/pre-processing libraries, tinyalsa/tinycompress and audio route. Its Android 15 product config declares HIDL audio 5.0 services and XML policy/mixer configs. Do not infer that Android 10 can use the same HIDL version or configuration unchanged.
- **Sensors:** reference inventory includes `sensors.universal7870.so`; its tree also adds a passthrough HIDL 1.0 wrapper service. This does not prove the exact AVG5 HAL exports or Android 10 compatibility.
- **Graphics/media:** reference list includes 32-bit `gralloc.exynos5.so`, `libGLES_mali.so`, Exynos OMX modules and Mali/DRM components. The newer tree uses allocator 2.0, composer 2.1, mapper 2.1, and HWC1 adapter. Treat this as a candidate mapping only; Android 10 API compatibility and actual ELF dependencies remain untested.
- **TEE/security:** the list contains McClient/McRegistry and many `mcRegistry/*.tlbin` plus `.drbin` files. Our project already quarantines security/provisioning blobs until exact trust-chain, version and redistribution review. Do not copy these into a draft vendor tree.

### Product/boot configuration traps

- The reference product selects ARM64 primary + ARM32 secondary, while the preserved AVG5 stock system is zygote32 and known core HALs are ELF32. This is an unresolved ABI conflict, not a reason to switch our Android 10 target.
- The reference fstab declares first-stage SYSTEM mount but duplicates CACHE and USERDATA as ext4 and f2fs alternatives. It also sets `formattable`; none of these entries proves the exact SM-T536 PIT layout or Android 10 encryption behavior.
- Its BoardConfig includes partition sizes and offsets. These are not copied because the retained AVG5 PIT is missing.
- Its product file contains Android 15-era HIDL packages, modern Wi-Fi service, camera provider, keymaster, recovery and SELinux choices. These cannot be transplanted into LineageOS 17.1 without source-branch validation.

### Android 10 project decision

Use the 129-path list only as a **candidate checklist** to reconcile against the preserved AVG5 file/path/hash inventory. The immediate next useful work is not to import the Android 15 tree: it is to close the exact AVG5 WLAN module + firmware + board-data chain and verify each required HAL's ELF class, DT_NEEDED dependencies and Android 10 interface. No active product files or vendor payload were created from this reference.

## Android 10 decisions

- Keep the current Android 10 BoardConfig as a template only.
- Do not select ARM or ARM64 userspace yet.
- Do not copy partition sizes, fstab, init actions, HAL packages, sepolicy or WLAN module paths from this newer tree.
- Use this reference to guide targeted checks against the exact AVG5 firmware and the pinned kernel source.
- The next useful configuration gate is a file-by-file AVG5 vendor ELF inventory plus interface/dependency mapping, followed by Android 10 linker/HAL compatibility checks.

## Status

This cross-check improves the evidence base but does not complete Stage 2. No active product configuration was created and no device-side operation was performed.
