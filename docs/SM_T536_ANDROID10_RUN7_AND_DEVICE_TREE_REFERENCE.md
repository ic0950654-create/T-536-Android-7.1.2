# SM-T536 Android 10 bring-up update — run 7 and exact-device reference

Date: 2026-12-21

## Run 7 cgroup compatibility kernel probe

- GitHub Actions run: 50819696740 (run #7)
- Commit: 0081aff29fa927b4801e8ad9250a80123eb4552f
- Result: build job completed successfully; kernel artifact uploaded.
- Artifact: sm-t536-kernel-build-probe-run7.zip (artifact ID 17444893501)
- ZIP SHA-256: fc9f798a1b4598268037cbe1e4c5b16bc2888488bbe2f81e66914161377feb70
- Pinned kernel source: 0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Generated config SHA-256: 2fd66d70b478350b99e713eb0d7528887e687bb280d1c66ecb94f8e977e555a6
- Image.gz SHA-256: 407e4aad63edd2ae86038de558e92ee986adc30220b135da1957cbb68a7a4c5c
- Uncompressed kernel Image size: 13,601,616 bytes.
- Verified generated options: CONFIG_CPUSETS=y, CONFIG_MEMCG=y, CONFIG_BLK_CGROUP=y.
- No compiler error/fatal error/undefined reference/warning matches in captured build log.
- This is a kernel compile probe only. It is not an Android 10 ROM, boot image, or runtime validation.

## Newly located exact-device reference tree

Repository: ancalina/android_device_samsung_matisse10wifikx
Branch: main
README identifies it as a LineageOS 22.1 device tree for Samsung SM-T536 (matisse10wifikx).

Useful reference files inspected:
- BoardConfig.mk
- device.mk
- AndroidProducts.mk
- lineage_matisse10wifikx.mk
- manifest.xml
- compatibility_matrix.xml
- proprietary-files.txt
- samsung_bootimg.mk
- ramdisk/fstab.samsungexynos7870

This is an exact-model reference but targets Android 15/LineageOS 22.1. Do NOT copy its values wholesale into Android 10. It provides a structural reference and a candidate checklist only.

Confirmed useful structural details:
- Exact device identity/product naming: matisse10wifikx / SM-T536.
- Exynos7870 platform and 64-bit kernel with 32-bit secondary ABI.
- Legacy boot image packaging with 2048-byte pages, separated DT image and custom dtbhtoolExynos.
- Device-specific proprietary blob extraction manifest exists.
- HIDL manifest lists hardware services including audio, bluetooth, camera, sensors, DRM, graphics-related interfaces.
- Device.mk shows a broad inventory of vendor packages/configs (graphics, audio, Wi-Fi, Bluetooth, sensors, power, GNSS).
- Its fstab uses by-name BOOT, RECOVERY, SYSTEM, CACHE, USERDATA, EFS, HIDDEN and microSD paths.
- BoardConfig partition sizes and fstab mount flags are from a newer ROM project and are NOT verified against this project's AVG5 PIT/bootloader. Do not use them for image-size assertions or flashing until independently verified.
- The newer tree has its own kernel source/defconfig and newer vendor HAL arrangements; Android 10 compatibility remains unproven.

## Remaining blockers / next actions

1. Create an Android 10-specific device tree using LineageOS 17.1 build conventions, adapting only verified device facts and exact Android10 APIs.
2. Resolve proprietary vendor blob inventory and licensing/provenance against matching AVG5 stock firmware. The previously collected system audit is metadata inventory, not a full blob extraction.
3. Resolve Wi-Fi driver: stock qca_cld_wlan.ko vermagic does not match baseline kernel build; pinned kernel tree lacks qcacld source. Obtain matching licensed source or a verified alternate driver path.
4. Obtain/verify AVG5 PIT and exact partition geometry before defining final image sizes or packaging.
5. Build and validate Android 10 ROM; no boot/runtime validation yet.

## Safety / scope

No tablet-side modifications were performed. No ADB commands, flashing, partition changes, bootloader unlock, recovery replacement, or factory reset were performed.
