# SM-T536 Android 10 HAL / ABI compatibility matrix

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5
Status: static evidence matrix; no runtime validation.

## ABI decision

**Working direction: investigate a 32-bit ARM primary userspace first.**

Evidence:
- Exact AVG5 system image reports `armeabi-v7a,armeabi`.
- Audited Exynos graphics objects (gralloc, HWC, Mali and supporting libraries)
  are ELF32 ARM.
- Stock zygote is `zygote32`.
- No 64-bit SM-T536 vendor blob set has been identified.

This is a compatibility-first working hypothesis, not a final build setting.
Before enabling `TARGET_ARCH := arm`, verify that the chosen Android 10 /
LineageOS 17.1 source manifest still supports a 32-bit-only product and that
the pinned kernel has the required 32-bit binder/ashmem and Android 10 features.
Do not choose arm64-primary + 32-bit-secondary merely because the SM-T585
reference uses that pattern: its vendor image and board are different.

## HAL and subsystem matrix

| Subsystem | Exact AVG5 evidence | Android 10 risk / work | Initial policy |
|---|---|---|---|
| Graphics allocator | ELF32 `gralloc.exynos5.so`; imports ION APIs | Android 10 allocator/mapper service, ION ioctl and private native_handle ABI | Retain candidate; validate loader and buffer allocation |
| Composer | ELF32 `hwcomposer.exynos5.so`; HWC1.5 interface | Needs HWC1-to-HWC2 adapter/service path; validate callbacks and private metadata | Investigate HWC2-on-HWC1, no direct-load assumption |
| EGL/GLES | ELF32 Mali userspace and Exynos display dependencies | Linker/private libc and framework ABI, kernel Mali driver compatibility | Preserve as a coupled stack; test EGL initialization |
| ION | Stock gralloc imports ION; kernel ION implementation audited | 32-bit compat ioctl coverage and partial sync behavior | Keep existing ION; test allocation/import/sync |
| Audio | Universal7870 audio HAL candidate in AVG5 | Android 10 audio HIDL interface and legacy routing/config | Inventory dependencies before selecting wrapper |
| Sensors | Universal7870 sensors HAL candidate | HIDL sensors interface, permissions, sensor node paths | Retain candidate; map device nodes and contexts |
| Power | Exact service/blob pairing not yet established | Android 10 power HIDL and sysfs node behavior | Do not add package until source/path evidence |
| Lights | Exact HAL binary/interface not yet established | Android 10 lights HIDL and LED/backlight nodes | Inspect before adding |
| Bluetooth | `bluetooth.default.so`, `libbt-vendor.so`, Qualcomm firmware candidates | Legacy Bluetooth HAL vs Android 10 HIDL service, controller/transport uncertainty | Keep firmware/blob candidates; identify actual controller path |
| Wi-Fi | ramdisk `cnss_sdio.ko`; system `qca_cld_wlan.ko`; firmware/config candidates | Module pairing, firmware/board data, supplicant/HAL generation; prior `ar6k_wlan` observation conflicts | Do not choose WLAN HAL until radio path is reconciled |
| USB | Stock USB init import and device-specific init rules | Android 10 USB HAL/configfs expectations | Port only verified required actions |
| Media/MFC | Exynos MFC driver; NFW heap registration mismatch noted | Playback/codec risk; not proven boot/display blocker | Defer unless core media test requires fix |
| Camera | Universal7870 camera candidate | Tuning blobs and HAL compatibility unknown | Low priority, but retain shared dependencies initially |
| DRM/Health | No complete exact-device HAL map yet | Android 10 service requirements and device support unknown | Inventory only; do not invent implementations |

## ABI / dependency validation gates

1. Produce an ELF inventory for every candidate blob: ELF class, machine,
   SONAME, NEEDED entries, undefined symbols and symbol versions.
2. Resolve every NEEDED library against exact AVG5 files and the Android 10
   linker namespace; flag private libc/framework imports separately.
3. Confirm the Android 10 build's supported primary/secondary ABI combination.
4. Confirm binder width and kernel support; do not mix 32-bit vendor HAL
   assumptions with an unverified 64-bit binder/service design.
5. Define one Android 10 service owner for each HAL (legacy wrapper or HIDL
   service) to avoid duplicate daemons.
6. Keep proprietary blobs local to the user's legally obtained firmware;
   this repository records paths/hashes only and does not redistribute them.

## Current conclusion

- 32-bit ARM primary is the conservative first architecture to investigate.
- Graphics is the best-inventoried subsystem, but still has substantial runtime
  ABI and HWC integration risks.
- WLAN path is unresolved and must not be hard-coded from the CNSS module alone.
- Audio, sensors, Bluetooth and graphics are candidate reuse areas, not proven
  Android 10 compatible.
- No HAL has been validated at runtime on Android 10.
- No ROM, boot image or recovery image has been built; nothing was flashed.

## Next implementation gate

Obtain the exact Android 10 source tree/manifest and run build-system checks
for 32-bit-only product support, then complete per-blob ELF dependency mapping.
Only after these checks should real product packages, service rc files and
vendor manifests be enabled.
