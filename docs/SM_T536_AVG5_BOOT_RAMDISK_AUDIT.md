# SM-T536 AVG5 Stock Boot/Ramdisk Audit

## Scope

Static, host-side inspection of the preserved Samsung SM-T536 KOO AVG5 boot artifact. No tablet was connected, modified, flashed, or tested. This report records stock facts only; it is not an Android 10 boot configuration.

- Firmware identity: `T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`
- GitHub Actions artifact: `sm-t536-avg5-boot-preserved`
- Artifact ID: `17421315347`
- Workflow run: `50759806450`
- Artifact ZIP SHA-256: `964e3f46f569463e7127ef24f20e550d3d270ebd1d6e260e546aed23e4c412d3`
- Boot image SHA-256: `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`
- Stock kernel SHA-256: `a8d00fa35376827fd7341f1774e4d4858850ac88532e198233bc66c9b0d45b4d`
- Stock ramdisk SHA-256: `4e0f837a2d8a3dbf247fd8209e755103a7d5aabe9e7c780cf621fc8381f63488`

## Confirmed boot image facts

- Legacy Android boot image, v0-style header fields.
- Page size: 2048 bytes.
- Kernel size: 14,176,944 bytes; load address `0x10008000`.
- Ramdisk size: 2,706,141 bytes; load address `0x11000000`.
- Second stage size: 0.
- DT size header field: 460,800 bytes.
- Board name: `SRPOL30A000KU`.
- Ramdisk payload is gzip-compressed.
- Boot image has 288 trailing bytes after the parsed header sections. The trailing area includes the `SEANDROIDENFORCE` marker and opaque bytes; their meaning is not inferred here.
- The kernel binary is identified as an ARM64 Linux Image. Its embedded version string is `3.18.14-11698733`, built with GCC 4.9.x.

## Confirmed stock userspace / init facts

- Ramdisk `default.prop` sets `ro.zygote=zygote32`; it imports the 32-bit zygote init service.
- This confirms the stock boot ramdisk selects a 32-bit Android zygote despite the ARM64 kernel. It does not, by itself, establish every Android 10 userspace ABI choice; inspect the stock system libraries and target build configuration before finalizing ABI settings.
- Stock init creates `/vendor` as a symlink to `/system/vendor`, indicating no separate vendor mount in this stock ramdisk layout.
- The ramdisk contains `fstab.samsungexynos7870`, `init.samsungexynos7870.rc`, and kernel modules `ansi_cprng.ko` and `cnss_sdio.ko`.

## Confirmed stock fstab facts

The stock fstab uses the by-name path prefix:

```
/dev/block/platform/13540000.dwmmc0/by-name/
```

Entries found:

| Label | Mount | Filesystem | Relevant flags |
|---|---|---|---|
| SYSTEM | /system | ext4 | read-only, `wait,verify` |
| CACHE | /cache | ext4 | `wait,check` |
| USERDATA | /data | ext4 | `wait,check,encryptable=footer` |
| EFS | /efs | ext4 | `wait` |

The fstab also defines vold-managed preload, microSD, and USB storage entries.

## Android 10 porting implications

1. The ARM64 kernel + 32-bit zygote combination is a verified stock baseline. Do not assume a 64-bit Android userspace solely because the kernel is ARM64.
2. The stock fstab provides exact partition labels and a by-name path candidate, but it does not provide partition sizes, offsets, PIT geometry, or proof that Android 10 should use the same mount flags.
3. Stock `encryptable=footer` is legacy encryption metadata. Android 10 encryption and recovery compatibility must be designed and tested separately; do not copy this flag blindly.
4. Stock `verify` indicates verified-system behavior in this Android 6.0.1 setup. Android 10 AVB/dm-verity strategy remains unresolved.
5. The stock `/vendor -> /system/vendor` arrangement is useful evidence for the legacy layout, but the Android 10 system/vendor partition strategy must be selected deliberately.
6. The presence of `cnss_sdio.ko` confirms the stock ramdisk loads/provides the CNSS SDIO module payload; it does not prove that the Android 10 WLAN firmware, module dependencies, or userspace HAL closure is complete.
7. The 288-byte trailer must be preserved/understood by any future boot-image tooling. This audit does not establish whether a repacked image would pass Samsung S-Boot signature/authenticity checks.

## Still unresolved

- Exact AVG5 PIT and partition geometry/sizes.
- Full stock system/vendor proprietary dependency closure and ABI inventory.
- Android 10 fstab, encryption, verified-boot, first-stage init, and recovery design.
- Whether a modified/repacked boot image is accepted by the device boot chain.
- Runtime boot, display, touch, Wi-Fi, audio, suspend, charging, and thermal validation.

## Status

Useful stock boot and ramdisk facts have now been recovered and verified host-side. This is a research input only: no active Android 10 product configuration, repacked boot image, flashable ROM, or runtime-tested build was produced by this audit.

## Detailed init RC and GPS service inspection — 2026-12-22

The already-preserved exact AVG5 boot artifact was downloaded and its gzip ramdisk was unpacked read-only for text inspection. The boot artifact identity remains run 50759806450, artifact 17421315347; ramdisk SHA-256 4e0f837a2d8a3dbf247fd8209e755103a7d5aabe9e7c780cf621fc8381f63488. No new firmware download or duplicate boot extraction was needed.

Confirmed from the ramdisk CPIO:

- The archive contains init.rc, init.samsungexynos7870.rc, init.wifi.rc, init.baseband.rc, and init.zygote32.rc, among other RC files.
- init.rc imports /init.${ro.hardware}.rc and /init.${ro.zygote}.rc; init.samsungexynos7870.rc imports USB, baseband, Wi-Fi, factory and recovery-related RC files.
- The board RC declares one explicit GNSS daemon: service gpsd /system/bin/gpsd -c /system/etc/gps.xml, class main, user gps, groups system inet net_raw. It also sets ownership/mode for /dev/ttySAC1 and /sys/class/sec/gps/GPS_PWR_EN/value, and creates /data/system/gps.
- No init service named FLP, IZat, fused-location, or geofence was found in the extracted ramdisk RC service declarations. This does not mean those functions are absent: the FusedLocation APK independently declares its Android framework service, and native libraries may be loaded in-process rather than as init daemons.
- default.prop confirms ro.zygote=zygote32; init.zygote32.rc declares the zygote service.
- init.rc creates /vendor -> /system/vendor symlink, consistent with the legacy single-system-partition stock layout.
- The board RC imports init.fac.rc, but that filename was not present in the ramdisk CPIO listing. Record this as an unresolved stock-image import reference; do not invent its contents or infer whether it is required for normal boot.

Porting implication: preserve the distinction between the native gpsd init daemon, the Android com.android.location.fused.FusedLocationService package component, and Qualcomm FLP/IZat native library group. They are different layers. Android 10 service/HAL and linker integration remains unimplemented and unverified.

This was host-side static inspection only. No device, ADB, flash, wipe, partition, runtime test, repacked image or proprietary binary redistribution occurred.
## Follow-up: unresolved init.fac.rc import cross-check — 2026-12-22

- Re-extracted the already-preserved AVG5 ramdisk CPIO and enumerated all RC files and literal imports. `init.fac.rc` is referenced by `init.samsungexynos7870.rc` but is not present in the archive. This is a confirmed dangling import in the preserved ramdisk file set, not proof of a missing critical boot service.
- The same check found the board RC imports `init.samsungexynos7870.usb.rc`, `init.baseband.rc`, `init.wifi.rc`, and `init.remove_recovery.rc`; the first three exist in the archive, while `init.remove_recovery.rc` is also absent. `init.rc` has property-expanded imports plus `init.carrier.rc` and `init.sec_debug.rc` absent from the archive; property-expanded imports depend on runtime property values and were not treated as definite missing files.
- Cross-check of the public Helios_7870 reference repository's Cronos branch found `init.fac.rc` imports in its OneUI/Treble board RC files, but the recursive tree did not contain a file named `init.fac.rc`. This suggests a repeated inherited reference in related ramdisk material, not a verified source for the file's contents. The reference tree is not the SM-T536 stock image and is not a drop-in source.
- No contents for `init.fac.rc` were recovered. Do not create a guessed replacement or copy a different Exynos device's factory RC. Factory-mode behavior remains unresolved; normal GPS service findings remain independently supported by the stock board RC.
- This is static archive and public source-tree inspection only; no device operation.