# SM-T536 Android 10 Candidate Device-Tree Audit

Date: 2026-12-21
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Project target: Android 10 (LineageOS 17.1-compatible port)
Status: research only; NOT approved for integration or flashing.

## Discovery

A public repository was found:
- Device tree: https://github.com/ancalina/android_device_samsung_matisse10wifikx
- Companion manifest/patches: https://github.com/ancalina/android_manifest_matisse10wifikx
- TWRP customization: https://github.com/ancalina/twrp_device_samsung_matisse10wifikx

The device-tree README explicitly describes the tree as LineageOS 22.1 for SM-T536, not LineageOS 17.1 / Android 10. Its companion manifest also instructs a LineageOS 22.1 checkout. Therefore it is not a drop-in Android 10 device tree. It may contain useful device-specific research, but each component must be audited and backported separately.

## Positive evidence

- The tree identifies the exact model SM-T536 and codename matisse10wifikx.
- It contains active product files (BoardConfig.mk, device.mk, AndroidProducts.mk and lineage_matisse10wifikx.mk), unlike the project's previous template-only state.
- It has a proprietary-files.txt inventory and extract-files.sh.
- It names the Exynos 7870 platform and an ARM64 primary / ARM32 secondary ABI configuration.
- The manifest provides pinned source commits for its LineageOS 22.1 build environment.

## Blocking discrepancies and risks

1. Android branch mismatch: this is a LineageOS 22.1 tree, while this project targets Android 10 / LineageOS 17.1. Build flags, HAL interfaces, framework patches, sepolicy, and vendor interfaces cannot be assumed compatible.
2. Partition geometry is not accepted: BoardConfig.mk hard-codes boot 32 MiB, recovery 38 MiB, system 3,145,728,000 bytes, userdata 27,585,937,408 bytes and cache 200 MiB. Our verified stock evidence does not yet include the PIT / exact partition map. These values are unverified and must not be copied into this project.
3. Extraction-script mismatch: extract-files.sh currently sets DEVICE=gtaxlwifi and uses vendor/samsung/gtaxlwifi, which is not the SM-T536 codename. Do not run this script as-is; it could extract into the wrong vendor directory.
4. Kernel mismatch: SOURCES.lock points to FlominatorGD/android_kernel_samsung_exynos7870 at branch lineage-19.1-gtaxl, while our known kernel baseline is moooonje/matisse10wifikx_kernel at commit 0b788fd1dbe22efd0e6b72cceae503dae53cc92b. Compatibility and device-specific changes are unverified.
5. Proprietary binaries are explicitly excluded from the public device-tree repository. A proprietary-files list is only an inventory, not the actual vendor blobs.
6. TWRP repository README says it is a repack workflow based on the T580 device and kernel, not a clean source-built T536 recovery tree.

## Decision

- Do not import this tree wholesale.
- Do not run its extraction script.
- Do not copy its partition sizes or recovery settings.
- Keep the existing SM-T536 AVG5 evidence and known kernel baseline as the project's reference until independently reconciled.
- Next safe work: compare device-specific init, fstab, sepolicy, HAL, overlay and proprietary-file mappings against the SM-T536 AVG5 stock dump; separately inspect whether any portions can be backported to Android 10.

## Build status

This discovery does not constitute an Android 10 build. No ROM ZIP, boot image, or recovery image was generated. No tablet-side operation was performed.


## Additional file-level audit

Inspected the candidate's ramdisk fstab, TWRP fstab, and SELinux file_contexts.

- Android fstab uses the same by-name base path already seen in the AVG5 audit and lists BOOT, RECOVERY, SYSTEM, CACHE, USERDATA, EFS and HIDDEN. This is useful corroboration for naming/path conventions only; it does not establish partition sizes or prove the Android 10 first-stage-mount setup.
- Candidate TWRP fstab additionally references RADIO, CDMA-RADIO, CPEFS and m9kefs1/2/3. Those entries are not in the verified stock fstab evidence. Treat them as unverified until checked against the exact SM-T536 PIT and stock block-device map; do not use them for backup/restore or flashing.
- Candidate SELinux file_contexts contains paths and labels that can inform a future comparison, but it is written in a newer tree context and is not a validated Android 10 policy.
- The candidate's fstab uses both ext4 and f2fs alternatives for CACHE and USERDATA. The stock AVG5 evidence currently supports ext4; f2fs must not be enabled without proof of actual filesystem support and a tested format/mount plan.

These findings are research inputs only. They do not clear any of the integration blockers above.


## Android 10-specific source search (2026-12-21)

Searched GitHub code for exact-device Android 10 / LineageOS 17.1 device-tree references and matching fstab paths. No independently indexed LineageOS 17.1 / Android 10 device tree for matisse10wifikx was found in these searches. The only concrete device-tree candidate remains the LineageOS 22.1 tree above.

Interpretation:
- We currently have no verified Android 10 branch/device-tree baseline to adopt.
- Do not treat the newer tree's BoardConfig.mk as an Android 10 config.
- The safe route is to use the newer tree only as a reference and construct/backport a separate Android 10 device tree after pinning the correct Android 10 common/vendor/kernel branches and resolving the stock partition map and proprietary blobs.
