# SM-T536 Android 10 APEX / Mainline kernel compatibility review

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5
Status: static architecture review only. No kernel configuration changes, source patches, product changes, ROM build, device operation or flashing.

## Executive result

The pinned SM-T536 kernel baseline is Linux 3.18.14. Android 10 APEX documentation states that APEX Mainline modules are supported on kernel 4.4 or newer; devices launching with Android 10 or later require kernel 4.9 or newer for APEX support. The documented 4.4 support path is specifically for devices upgrading from Android 9 to Android 10 and is not a general exemption for an Android 6-era device moving directly to Android 10.

Therefore, the existing 3.18.14 kernel is outside the documented APEX support range. Do not claim that Android 10 APEX/Mainline modules are supported on this target.

This is an APEX integration blocker, not proof that every possible Android 10 system build or boot is impossible. Whether the target product can be built without APEX modules, or whether a substantial kernel upgrade/backport is feasible, requires further source/build analysis. No workaround is approved by this review.

## APEX role in Android 10

APEX was introduced in Android 10 to package lower-level system components that need to be available early in boot, including native libraries, executables and runtime/system components. The APEX manager (apexd) verifies packages and activates them at reboot. The payload is mounted through a loop device and protected using dm-verity.

This is distinct from ordinary APK installation and from the device's recovery-based OTA strategy. Do not assume that choosing a non-A/B recovery OTA design removes APEX's kernel requirements.

## Documented kernel requirements

AOSP's APEX documentation lists these requirements:

- Kernel version 4.4 or higher for supported APEX Mainline modules.
- Kernel 4.9 or higher for devices launching with Android 10 or later.
- Kernel 4.4 is documented only for devices upgrading from Android 9 to Android 10 and choosing to support APEX; that exception does not describe this Android 6.0.1 baseline.
- Loop device support: CONFIG_BLK_DEV_LOOP=y.
- At least 16 pre-created loop devices: CONFIG_BLK_DEV_LOOP_MIN_COUNT=16.
- CONFIG_DM_VERITY=y.
- CONFIG_CRYPTO_SHA1=y and CONFIG_CRYPTO_SHA256=y.
- CONFIG_AIO=y.
- Kernel command line must not set loop.max_loop; loop.max_part must be <= 8.
- The APEX documentation also lists required kernel patches for supported 4.4 and newer kernel lines.

## Target-specific evidence and gaps

Known project evidence:
- Stock baseline: Android 6.0.1 / AVG5.
- Pinned exact-device kernel source version: Linux 3.18.14.
- Kernel-only Image.gz build has succeeded, but this is not an Android 10 integrated kernel build.

Not yet proven in the retained evidence:
- Whether the pinned defconfig enables every APEX-related config option listed above.
- Whether the kernel command line sets either loop parameter.
- Whether the exact kernel source contains equivalent backports for any relevant loop/dm-verity behavior.
- Whether the chosen Android 10 product configuration can omit or replace the Android 10 APEX modules without breaking required platform components, linker/service startup or applicable compatibility requirements.

Even if every listed config option happened to be enabled, kernel 3.18.14 would still be below the documented supported version range. A config-only change cannot by itself establish supported APEX compatibility.

## Safe decision options (not yet selected)

1. Keep the 3.18.14 kernel and investigate whether the Android 10 product can be built and validated without APEX Mainline modules, while preserving required platform components in the conventional system image. This needs exact Android 10 source/build dependency analysis and compatibility review.
2. Evaluate a newer-kernel port only as a separate, high-risk engineering project. A newer kernel would require substantial Exynos7870 board, display, touch, audio, Wi-Fi, Bluetooth, storage, power and bootloader integration; it is not a simple version-number change.
3. Do not attempt to backport APEX support blindly into 3.18.14. The AOSP documented support paths start at 4.4 and the special 4.4 path is scoped to Android 9-to-10 upgrades.

## Required follow-up evidence

- Inspect the exact pinned defconfig for AIO, loop, loop count, crypto and dm-verity options.
- Inspect the exact boot command-line construction for loop parameters.
- Inspect the pinned kernel source for loop and dm-verity implementation/backport status.
- Inspect the exact LineageOS 17.1 / Android 10 product makefiles and module dependencies to determine which APEX packages are mandatory for the selected build.
- Only after these checks decide whether APEX is disabled at product level, replaced with non-APEX components where supported, or whether a newer kernel is necessary.

## Safety / non-actions

No kernel source was modified. No defconfig option was changed. No Android product package was removed. No APEX package was built, installed or disabled. No ADB commands, device tests, wipes, partition changes or flashing were performed.

## Public references

- AOSP APEX file format and kernel requirements: https://source.android.com/docs/core/ota/apex
- AOSP Android 10 Mainline modules: https://source.android.com/docs/core/ota/modular-system
- AOSP Android 10 compatibility definition: https://source.android.com/docs/compatibility/10/android-10-cdd


## Exact pinned kernel config audit and flattened APEX correction — 2026-12-22

The exact pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` was inspected read-only. Its tracked `arch/arm64/configs/matisse10wifi_00_defconfig` and root `.config` contain the same generated Linux/arm64 3.18.14 configuration. Relevant entries:

| Option | Exact config value | Meaning |
|---|---:|---|
| CONFIG_AIO | y | present |
| CONFIG_BLK_DEV_LOOP | y | present |
| CONFIG_BLK_DEV_LOOP_MIN_COUNT | 8 | below the 16-device requirement for non-flattened/updatable APEX |
| CONFIG_DM_VERITY | y | present |
| CONFIG_CRYPTO_SHA1 | y | present |
| CONFIG_CRYPTO_SHA256 | y | present |
| CONFIG_BLK_DEV_DM | y | present |
| CONFIG_CMDLINE | "" | no built-in kernel command line supplied by this config |

The absence of `loop.max_loop` and `loop.max_part` in the kernel config does not prove their absence from the bootloader-supplied runtime command line. That command line remains unknown.

Important correction: the earlier summary described kernel 3.18.14 as an APEX blocker too broadly. AOSP documents **flattened APEX** specifically for legacy kernels. Flattened APEX places files in the system partition and activates them by bind-mounting directories; it does not require loop devices for APEX activation. In the Android build system, flattened APEX is the default unless the product explicitly inherits `updatable_apex.mk` / opts into updatable APEX. Therefore:
- The 3.18.14 version and loop count of 8 block the documented **updatable/non-flattened APEX** path.
- They do not, by themselves, block a **flattened APEX** Android 10 build.
- The current SM-T536 device scaffold has no active product configuration, so whether the eventual LineageOS 17.1 product inherits `updatable_apex.mk` has not yet been established.
- Do not change loop count or product APEX flags now. The safer candidate to evaluate first is the default flattened APEX path, subject to checking the exact LineageOS 17.1 product inheritance and build outputs.

This narrows the issue from a general APEX blocker to a conditional updatable-APEX limitation. No kernel or product setting was changed.


## LineageOS 17.1 product inheritance audit — 2026-12-22

### Exact target scaffold status

The repository tree was checked at its current `main` branch. The SM-T536 product files are still explicitly named `.template`:
- `AndroidProducts.mk.template` is commented out and does not register a product.
- `lineage_matisse10wifikx.mk.template` contains only PRODUCT_NAME/DEVICE/BRAND/MODEL and no inherited product makefiles.
- `device.mk.template` is a placeholder.
There is no active SM-T536 product makefile from which to resolve the final inherited product graph. The scaffold README continues to say NOT BUILDABLE.

### LineageOS 17.1 reference chain reviewed

Read-only review of the LineageOS 17.1 branch in `android_vendor_lineage` and `android_build` found:
- `vendor/lineage/config/common_full_tablet_wifionly.mk` inherits `vendor/lineage/config/common_full.mk`.
- `common_full.mk` inherits `vendor/lineage/config/common_mobile.mk`, which inherits `vendor/lineage/config/common.mk`.
- Those common LineageOS makefiles do not themselves inherit `target/product/updatable_apex.mk` or `target/product/mainline_system.mk`.
- `target/product/updatable_apex.mk` explicitly sets `ro.apex.updatable=true` and `TARGET_FLATTEN_APEX := false` (unless `OVERRIDE_TARGET_FLATTEN_APEX=true`).
- `target/product/mainline_system.mk` explicitly inherits `updatable_apex.mk`.
- The separate `mainline_system_arm64.mk` product inherits `mainline_system.mk`; its presence in the build repository's generic product list does not mean an SM-T536 product inherits it.
- The ordinary generic no-telephony / full-base chain reviewed uses `handheld_system.mk` and `base_system.mk`; it does not directly inherit `mainline_system.mk`.

### Decision and remaining uncertainty

This reference chain supports **flattened APEX as the leading candidate** for a conventional LineageOS tablet product, and it does not show an automatic updatable-APEX opt-in from the common tablet Wi-Fi-only LineageOS makefile alone. However, the target product has not yet been activated and the exact eventual inheritance graph is therefore not proven. Device-specific makefiles, vendor additions, build variables or later product choices could still opt in.

Do not conclude that the target is definitively flattened until an active product graph/build configuration is available. Do not change `TARGET_FLATTEN_APEX`, `OVERRIDE_TARGET_FLATTEN_APEX`, kernel loop count or package lists now.

### Evidence references

- LineageOS 17.1 `vendor/lineage/config/common_full_tablet_wifionly.mk`
- LineageOS 17.1 `vendor/lineage/config/common_full.mk`, `common_mobile.mk`, `common.mk`
- LineageOS 17.1 `build/make/target/product/updatable_apex.mk`
- LineageOS 17.1 `build/make/target/product/mainline_system.mk`, `mainline_system_arm64.mk`, `generic_no_telephony.mk`, `full_base.mk`
- Current project templates: `device/samsung/matisse10wifikx/AndroidProducts.mk.template`, `lineage_matisse10wifikx.mk.template`, `README.md`

No product file was activated or modified. No build, device test, ADB command, wipe, partition change or flashing was performed.
