# AVG5 ramdisk and init/fstab review for Android 10

Date: 2026-12-21
Target: Samsung SM-T536 / matisse10wifikx / KOO AVG5

## Scope

This review consolidates the already completed inspection of the preserved stock AVG5 boot ramdisk. It does not re-extract the boot image and does not change any device files. The raw ramdisk archive is preserved as a research artifact; the GitHub source tree currently contains the analysis, not a checked-in copy of the proprietary ramdisk.

## Confirmed stock ramdisk facts

- Stock boot image ramdisk is gzip-compressed.
- Decompressed archive size: 5,467,648 bytes.
- Archive contains 53 filesystem entries, including directories and symlinks.
- Important files include:
  - `init`
  - `init.rc`
  - `init.samsungexynos7870.rc`
  - `init.wifi.rc`
  - `fstab.samsungexynos7870`
  - `default.prop`
  - `sepolicy`
  - `file_contexts`
  - `property_contexts`
  - `service_contexts`
  - `sbin/adbd`
- `init.zygote32.rc` and `ro.zygote=zygote32` establish a 32-bit zygote in the stock Android 6.0.1 userspace.
- The ramdisk contains `ansi_cprng.ko` and `cnss_sdio.ko`.
- Stock Wi-Fi initialization is in `init.wifi.rc`; this must be considered together with the system-side `qca_cld_wlan.ko`, firmware/board data and userspace components. Do not substitute another WLAN stack without proving the actual hardware path.

## Stock fstab facts and limitations

The stock fstab references named partitions under:

`/dev/block/platform/13540000.dwmmc0/by-name/`

Known partition labels:
- `SYSTEM`
- `CACHE`
- `USERDATA`
- `EFS`
- `HIDDEN`

It also contains removable SD and USB storage rules.

Observed stock options include:
- `verify` on SYSTEM
- `encryptable=footer` on USERDATA

Important limitations:
- These names and mount rules do not establish partition sizes, offsets, block-device geometry or image capacity.
- No PIT-derived partition map is currently verified.
- The stock `verify` and userdata encryption options must not be copied blindly into an Android 10 fstab. The Android 10 verified-boot/AVB and encryption design must be chosen deliberately.
- Do not invent a vendor partition or assume a Treble layout. The stock AVG5 image and properties must guide whether the initial port remains non-Treble/legacy.

## Security observations

- The stock ramdisk contains a prebuilt Android 6-era SELinux policy and context files.
- DTB command-line strings include `androidboot.selinux=disabled`.
- This insecure stock setting must not be blindly inherited by the Android 10 build.
- Android 10 policy must be built and validated against the retained kernel and existing vendor services. Do not claim enforcing compatibility until policy compilation and runtime validation are complete.
- Stock init service definitions and property triggers need an Android 10 compatibility review; merely copying the old init scripts is not sufficient.

## Android 10 system-first recommendations

1. Preserve the stock kernel, modules and hardware-specific init sequence wherever possible.
2. Start with a 32-bit userspace compatibility investigation because the stock zygote and system binaries are 32-bit. Do not decide 64-bit-primary or binder width from the SM-T585 reference device.
3. Translate only the necessary stock init service/module/property behavior into Android 10-compatible rc files. Preserve load ordering for existing modules and hardware initialization.
4. Draft a target-specific fstab only after exact block-device labels, filesystem types and Android 10 mount requirements are checked. Keep unverified values as TODOs.
5. Develop Android 10 SELinux policy deliberately; do not carry over `androidboot.selinux=disabled`.
6. Reconcile Wi-Fi module loading with the existing stock CNSS/QCA driver and firmware stack.
7. Keep camera support and shared dependencies intact until the dependency map is complete, even though camera use is not a project priority.

## Next checks before a real device configuration

- Re-open the preserved ramdisk artifact in the build environment to inspect exact init service stanzas and fstab line-by-line. The current repository analysis contains the inventory and summarized facts, not the full raw text.
- Compare stock init services with LineageOS 17.1 init service expectations.
- Verify exact PIT partition sizes and filesystem types before setting any image size or mount flags.
- Identify all required kernel modules and dependencies, including module load order and firmware paths.
- Design Android 10 SELinux policy and check retained-kernel support.
- Keep all device-specific settings marked unverified until they are supported by the exact SM-T536 artifacts.

## Status and safety

- This is a static review of preserved AVG5 evidence.
- No Android 10 init/fstab files have been activated.
- No ROM, boot image or recovery image has been built.
- No tablet partitions, bootloader, recovery or firmware have been modified.
- The project remains research-only and is not flashable.
