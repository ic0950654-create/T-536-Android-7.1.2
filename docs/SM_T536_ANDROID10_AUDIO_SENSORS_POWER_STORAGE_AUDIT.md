# SM-T536 Android 10 Audio, Sensors, Power and Storage Audit

Date: 2026-12-21
Scope: source-only compatibility review for SM-T536 / matisse10wifikx. No tablet operations or runtime tests were performed.

## 1. Audio

Exact-device reference: `ancalina/android_device_samsung_matisse10wifikx`, branch `main`.

- Device manifest declares HIDL `android.hardware.audio@5.0` and `audio.effect@5.0`.
- Product package list includes Samsung audio HAL variants and 5.0 audio/effect interfaces, plus audio USB and remote-submix defaults.
- Audio policy XML declares primary HAL version 3.0, stereo 48 kHz output, built-in microphone input, wired headset/headphone paths, A2DP and remote-submix includes.
- Mixer paths contain RT5659-style controls and Samsung Exynos audio mixer routes. This must match the exact kernel codec/DAI driver and control names.
- Earlier pinned kernel audit confirmed Samsung Universal7870 RT5659 ASoC support is enabled in the source defconfig and corresponding source files exist.
- Stock AVG5 audit found 32-bit `audio.primary.universal7870.so`; this newer tree uses a different HAL packaging arrangement. Do not assume the stock Android 6 HAL can directly satisfy Android 10 Audio HIDL 5.0.

Status: hardware path is plausible, but HAL ABI, mixer control names, audio routing, playback/capture, headset detection and suspend/resume are not runtime-verified. Keep audio HAL porting as an integration task, not complete.

## 2. Sensors

Exact-device manifest declares `android.hardware.sensors@1.0` HIDL. Product packages include `android.hardware.sensors@1.0-impl` and a T536-specific sensors package. The product advertises accelerometer, light and proximity permissions.

The pinned kernel audit confirmed K2HH sensor driver source/configuration. The newer tree is a reference for expected HAL packaging only; exact sensor-to-input/sysfs mapping, calibration data, batching, wake-up behavior and Android 10 service compatibility remain untested.

Status: basic sensor path is identified; runtime validation remains open.

## 3. Power and thermal/performance

Exact-device manifest includes Android Power HIDL 1.0 and a Lineage power extension. Its power init fragment writes interactive governor tunables for CPU clusters and Mali-T830 sysfs nodes.

These values are tied to specific sysfs paths and frequency tables. They must not be copied into an Android 10 target until each path/value is verified against the pinned T536 kernel source and generated configuration. Missing nodes or changed governors can cause boot-time init errors or ineffective power control.

Status: candidate control surface identified; battery charging, suspend/resume, thermal throttling, CPU hotplug, GPU frequency and idle drain remain unverified.

## 4. Storage, encryption and fstab

The exact-device newer tree fstab shows BOOT/RECOVERY/SYSTEM/CACHE/USERDATA/EFS/HIDDEN and removable SD/USB paths. It uses first-stage SYSTEM mount, ext4/f2fs alternatives for CACHE and USERDATA, and a zram swap entry. It omits the stock-style `encryptable=footer` flag.

Critical caution: this is a newer Android 15 reference tree, not proof of the correct Android 10 fstab or the stock AVG5 partition layout. The project's exact SM-T536 PIT binary and parsed partition sizes are still unavailable. No partition sizes, offsets, filesystem choice, first-stage mount strategy, metadata encryption, footer location, or recovery behavior may be inferred from this fstab.

Before selecting Android 10 storage/encryption settings, obtain and parse the exact SM-T536 KOO PIT and cross-check it with the AVG5 images and bootloader behavior. Separately audit Android 10 fs_mgr and vold support against the pinned kernel's dm-crypt, device-mapper, crypto and filesystem configuration. Do not format, repartition, or test encryption on the tablet during this research phase.

Status: unresolved blocker. Preserve user data and avoid any destructive test.

## 5. Current decisions

- Audio: retain exact T536 codec/DAI path as the candidate; reconcile Android 10 Audio HIDL service and 32-bit stock HAL dependencies.
- Sensors: retain the T536-specific sensor HAL path as a candidate; do not claim operation before testing.
- Power: only port sysfs controls that exist in the pinned kernel and have verified semantics.
- Storage: no fstab or encryption settings finalized until PIT/partition and Android 10 fs_mgr evidence is available.
- Camera remains low priority per project requirements; no camera work is required to resolve the above blockers.

## Remaining work

1. Compare exact T536 stock audio HAL ELF dependencies/symbols with Android 10 HIDL adapters and verify codec mixer controls.
2. Trace T536 sensors HAL requirements to K2HH driver interfaces and calibration/config files.
3. Map every power init sysfs write to the pinned kernel source and remove unsupported controls from any eventual port.
4. Obtain and parse exact model PIT offline; reconcile filesystem and encryption design with AVG5.
5. Run a full Android 10 build only after active device configuration and required vendor dependencies are resolved; then perform controlled runtime tests with adult supervision.

This audit is research evidence only. It does not establish a bootable Android 10 ROM or working hardware.
