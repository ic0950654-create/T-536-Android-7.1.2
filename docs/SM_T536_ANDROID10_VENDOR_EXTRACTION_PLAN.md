# SM-T536 Android 10 vendor extraction plan

Date: 2026-12-22
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Baseline: T536KXU1AVG5 (Android 6.0.1)
Target OS: Android 10 / LineageOS 17.1

## Result of this investigation

An exact-codename public device-tree reference exists at
`ancalina/android_device_samsung_matisse10wifikx`. Its
`proprietary-files.txt` is a useful inventory/reference for the device's
vendor dependencies, but it is not a verified AVG5 extraction payload and
must not be treated as an Android 10-ready vendor tree.

The reference includes, among other items:
- Exynos7870 audio, camera, GPS, gralloc and sensor HAL libraries.
- Mali GLES implementation and Exynos OMX libraries.
- Qualcomm CLD WLAN module and QCA firmware/configuration.
- Trustonic/MobiCore secure-world binaries and registry payloads.
- Bluetooth, RIL, DRM and Samsung multimedia libraries.

The public reference's `extract-files.sh` is NOT safe to run as-is:
- It hardcodes `DEVICE=gtaxlwifi`, not `matisse10wifikx`.
- It starts by running `rm -rf $BASE/*`, which can erase an existing
  proprietary directory.
- Its ADB mode reads from a live connected device; its stock-ROM mode assumes
  an already extracted filesystem tree.
Therefore it was inspected only and was not executed or copied.

## Safe source and extraction requirements

1. Obtain the exact official SM-T536 KOO AVG5 firmware package from a
   trustworthy source and verify its published checksum before extraction.
2. Extract the AP/system and boot/recovery ramdisks offline. Do not connect
   the user's tablet or run ADB extraction for this project.
3. Compare every candidate blob against the exact AVG5 inventory, recording
   source path, SHA-256, ELF architecture, dependencies and license status.
4. Separate ordinary HAL/firmware files from device-unique provisioning
   material. Do not copy EFS contents, Wi-Fi MAC/calibration data, secure
   storage IDs, certificates, Keymaster secrets or per-device TEE state.
5. Validate every selected blob against Android 10 linker namespaces,
   service/HIDL interfaces, SELinux policy, kernel ABI and firmware loading
   paths before generating vendor makefiles.
6. Keep 32-bit-only AVG5 libraries distinct from the 64-bit kernel. Do not
   assume that newer Android15 device-tree architecture settings are valid
   for the Android10 target.

## Specific high-risk dependencies

- WLAN: stock module vermagic is
  `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`; it does
  not match the current kernel build identity. A matching source/ABI path is
  still required. Do not force-load or rewrite vermagic.
- Graphics: legacy Exynos gralloc/HWC/Mali userspace requires Android10
  compatibility work and runtime validation.
- Security: MobiCore/Keymaster/Gatekeeper payloads are version- and
  provisioning-sensitive. Do not transplant APF4 or Android15 secure-world
  startup rules into AVG5 Android10 without matching evidence.
- Audio/sensors: stock HAL binaries are 32-bit and need Android10 service,
  linker and SELinux integration.
- Partition/boot: PIT geometry and final boot/recovery packaging remain
  unresolved; vendor extraction alone cannot make a flashable ROM.

## What was changed

No proprietary binary was downloaded, copied, modified or committed.
No active device configuration was enabled.
No tablet operation, ADB operation, flashing or partition modification was
performed.

## Remaining vendor gate

The repository still has no populated
`vendor/samsung/matisse10wifikx/proprietary/` payload. A public manifest
is not the same as actual verified binary files. The vendor gate remains
blocked until exact AVG5 files are safely extracted and audited.
