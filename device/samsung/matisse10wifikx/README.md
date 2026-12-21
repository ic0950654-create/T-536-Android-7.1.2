# SM-T536 Android 10 device-tree scaffold

Target: Samsung Galaxy Tab 4 Advanced, SM-T536
Device codename: `matisse10wifikx`
SoC: Samsung Exynos 7870
Stock baseline: Android 6.0.1, firmware `T536KXU1AVG5` (KOO)
Target platform: Android 10 (LineageOS 17.1 is an investigation candidate only)

## Status: NOT BUILDABLE — RESEARCH SCAFFOLD ONLY

This directory is a preparation scaffold. It is not a complete Android 10 device tree and must not be used to build or flash an image.

The active project target is Android 10 directly. Do not create intermediate Android 7.1.2, 8.1, or 9 builds as a prerequisite.

## Verified baseline evidence

- Exact device identity and stock firmware are recorded in `docs/ANDROID_10_DIRECT_PORT_PLAN.md`.
- Stock userspace is 32-bit ARM (`armeabi-v7a,armeabi`).
- The preserved stock boot image uses a legacy boot header and Samsung DTBH/FDT container with four candidate board-revision DTBs.
- The exact AVG5 ramdisk archive has now been opened; stock fstab mount definitions, zygote32 setting, Wi-Fi init module load and device-specific init categories are documented in `docs/SM_T536_ANDROID10_DEVICE_TREE_DRAFT_STATUS.md`.
- The pinned exact-device Linux 3.18.14 source and stock-era defconfig completed a baseline kernel build. This is not an Android 10-adapted kernel.
- Stock graphics uses a legacy HWC1 + ION stack. Android 10 has an HWC1.1+ adapter path, but the stock HWC minor version is not yet confirmed and gralloc/ION/Mali compatibility remains unresolved.
- No complete Android 10 ROM, recovery, or boot image has been built.

## Required gates before enabling builds

1. Resolve the exact stock HWC API minor version and Android 10 gralloc/mapper/ION compatibility.
2. Reconcile WLAN module/firmware selection with prior device observations; verify Bluetooth transport and firmware.
3. Resolve the STM FTS touchscreen regulator-property mismatch against the extracted stock DTB and hardware wiring.
4. Complete exact AVG5 vendor/HAL dependency mapping, including Android 10 interface compatibility.
5. Adapt and reproducibly build the exact-device kernel for Android 10; verify SELinux enforcing and required kernel facilities.
6. Confirm the physical board revision and match the correct DTB/DTS.
7. Parse the exact PIT and verify partition sizes, offsets, filesystem types, boot/recovery layout, and image-fit constraints.
8. Create a complete Android 10 product/device configuration, init, fstab, sepolicy, overlays, and proprietary-files manifest.
9. Verify a complete stock restore route before any device-side test.

## Additional Android 10 preparation templates

- `init.matisse10wifikx.rc.template`: init migration TODOs; no active services.
- `fstab.samsungexynos7870.template`: verified partition-label inventory and unresolved mount TODOs; no active block paths.
- `sepolicy/README.md`: SELinux policy requirements; no permissive policy or guessed allow rules.
- `overlay/README.md`: resource overlay requirements; no guessed display values.
- See `docs/SM_T536_ANDROID10_DEVICE_TREE_DRAFT_STATUS.md` for verified values, unresolved items and build gates.

## Files in this scaffold

- `BoardConfig.mk.template`: intentionally incomplete board settings.
- `device.mk.template`: placeholder product package configuration.
- `lineage_matisse10wifikx.mk.template`: placeholder product definition.
- `AndroidProducts.mk.template`: product registration template.
- `proprietary-files.txt.template`: inventory template; contains no proprietary binaries.

Do not rename templates to active build filenames or invent unknown board/partition values. Do not copy device trees or blobs from SM-T530, SM-T531, or SM-T535 as if they were SM-T536-compatible.

## Safety

No tablet partitions, bootloader, recovery, or firmware have been modified. The project is not flashable. Do not flash until every compatibility, partition, artifact-integrity, and stock-restore gate is satisfied.
