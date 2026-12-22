# SM-T536 Android 10 — LineageOS 17.1 Build-System Template Compatibility Matrix

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Android 10 / LineageOS 17.1 candidate.

## Scope and source pin caveat

Reviewed the existing T536 scaffold review and the exact LineageOS 17.1 manifest snapshot already recorded in the project. The pinned root manifest lists `build/make` as project `LineageOS/android_build` without an immutable revision attribute, so its revision is inherited from the moving LineageOS branch. The GitHub branch API currently resolves that branch to:
- Repository: `LineageOS/android_build`
- Branch: `lineage-17.1`
- Observed commit: `71a47798ac090b81c6b7db0b5c470f1fa3e604cd`
- Commit date: `2023-02-11T15:24:37Z`
- Subject: `Bump Security String to 2023-02-05`

This is an observed branch tip, **not yet a revision pinned by the 2026 root manifest snapshot**, and no source sync/resolved manifest was performed. Therefore this audit confirms the inspected branch's make semantics, but does not claim a fully reproducible source snapshot. Before an actual build, preserve the resolved project SHA from the synced checkout.

## Compatibility matrix

| T536 template item / variable | LineageOS 17.1 build-system finding | T536 decision |
|---|---|---|
| `AndroidProducts.mk.template` / `PRODUCT_MAKEFILES` | `core/product.mk` documents that product makefiles are discovered through `AndroidProducts.mk`; it collects `PRODUCT_MAKEFILES` from those files. | The template's intended registration mechanism is valid. Keep commented until all product inputs are complete. |
| `lineage_matisse10wifikx.mk.template` / `PRODUCT_NAME` | Product validation requires `PRODUCT_NAME`, `PRODUCT_DEVICE`, and `PRODUCT_BRAND`. `PRODUCT_MANUFACTURER` defaults to `unknown` if omitted, but should be set to Samsung once product metadata is finalized. | Existing product identity values are syntactically plausible; manufacturer and inheritance are not finalized. |
| `BoardConfig.mk.template` / `TARGET_ARCH` | `core/board_config.mk` errors if `TARGET_ARCH` is not defined by the board config. | Must be decided before any real product build. Keep unset until exact AVG5 vendor ELF/service/HAL closure confirms 32-bit primary vs mixed ABI. |
| `TARGET_2ND_ARCH` | Build logic conditionally configures a secondary architecture when set; it is not mandatory merely because the kernel is ARM64. | Leave unset until vendor/HAL and linker closure justifies a secondary userspace. |
| `TARGET_BOARD_PLATFORM`, `TARGET_BOOTLOADER_BOARD_NAME`, `TARGET_SOC` | These names appear in build metadata/output paths, but this inspection does not establish a T536-correct value. | Do not copy values from T580 or the Android 15 T536 tree. Exact-device evidence/build-tree comparison still needed. |
| `TARGET_COPY_OUT_VENDOR` | Build logic accepts only `vendor` or `system/vendor`; vendor-image builds require the `vendor` location. | Keep unset until the actual partition map, vendor strategy and system-as-root layout are selected. |
| `BOARD_KERNEL_BASE`, `BOARD_KERNEL_PAGESIZE` | Android 10 `core/Makefile` passes these values into boot/recovery image arguments when defined. | The 2048-byte stock page-size observation makes 2048 a candidate, not permission to activate it; Samsung DTBH/footer packager remains unresolved. Base/offsets remain unknown. |
| `BOARD_BOOTIMAGE_PARTITION_SIZE` and other partition sizes | Build logic uses partition-size variables for image-size checks and AVB footer sizing. | Do not set any size until a trusted, exact AVG5 PIT/partition map is parsed. |
| `fstab.samsungexynos7870.template` | The make source reviewed here does not validate the target-specific fstab content or first-stage mount semantics. | Keep commented. Must be validated against Android 10 fs_mgr/first-stage init and exact partition map. |
| `init.matisse10wifikx.rc.template` | The make source reviewed here does not validate init action/service correctness or SELinux labels. | Keep comment-only; no stock Android 6 actions are activated. |
| `device.mk.template` | Product make semantics do not prove any target package or blob is compatible. | Keep empty until the Android 10 HAL/VINTF and exact AVG5 blob closure are complete. |
| `proprietary-files.txt.template` | Not a build/make core variable; this file is consumed by device-specific extraction tooling, not by generic product validation itself. | Keep empty until actual verified payload files and extraction provenance exist. |
| `sepolicy/` and `overlay/` | These are not made valid merely by directory presence; policy/resource names must be integrated and compiled against the target source tree. | Preparation docs only; no active policy or overlay. |

## Confirmed source semantics

Inspected:
- `core/board_config.mk`: requires `TARGET_ARCH`; validates `TARGET_COPY_OUT_VENDOR` as `vendor` or `system/vendor`.
- `core/product.mk`: product discovery through `AndroidProducts.mk`; validates `PRODUCT_NAME`, `PRODUCT_DEVICE`, `PRODUCT_BRAND`; manufacturer may default to `unknown`.
- `core/Makefile`: uses `BOARD_KERNEL_BASE` and `BOARD_KERNEL_PAGESIZE` when present in boot/recovery packaging arguments.

This is a source-code syntax/semantics check only. It does not validate boot packaging for Samsung DTBH v2, the kernel image format, the product ABI, fstab, HALs, VINTF, SELinux, or any hardware runtime behavior.

## Corrections / no-op decisions

- No template was renamed to an active makefile.
- No architecture, vendor path, board platform, boot offset, partition size, fstab, init action, package, overlay or SELinux rule was activated.
- No guessed T580 or Android 15 values were copied.
- No full LineageOS source sync, lunch configuration, build, or tablet-side operation was run.

## Next proof gate

The next safe step is to pin the exact `LineageOS/android_build` project revision as part of a fully resolved manifest, then compare the rest of the relevant Android 10 source contracts (kernel build integration, first-stage fstab/init, VINTF/HAL, SELinux and boot image tooling). Actual product activation remains blocked until the exact AVG5 PIT, complete vendor payload, ABI/HAL closure and Samsung boot packaging are proven.

**Status: TEMPLATE SEMANTICS PARTIALLY VERIFIED; DEVICE TREE NOT BUILDABLE / NOT FLASHABLE.**

## Source links
- Root manifest snapshot: https://github.com/LineageOS/android/blob/c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56/default.xml
- Observed build/make branch commit: https://github.com/LineageOS/android_build/commit/71a47798ac090b81c6b7db0b5c470f1fa3e604cd
- Board config implementation: https://github.com/LineageOS/android_build/blob/71a47798ac090b81c6b7db0b5c470f1fa3e604cd/core/board_config.mk
- Product validation/discovery: https://github.com/LineageOS/android_build/blob/71a47798ac090b81c6b7db0b5c470f1fa3e604cd/core/product.mk
- Boot/recovery image arguments: https://github.com/LineageOS/android_build/blob/71a47798ac090b81c6b7db0b5c470f1fa3e604cd/core/Makefile
