# SM-T536 AVG5 graphics / ION ABI audit

Date: 2026-12-21  
Workflow: `audit-graphics-ion-bridge.yml`  
Run: `50799942128` (success)  
Artifact: `sm-t536-graphics-ion-bridge-audit`, ID `17436823099`  
Artifact SHA-256: `917fb983f1533f8c50fc7162417eaeb81b4cd845e93dcfa933295ad7d9e43cea`  
Kernel source: `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Exact AVG5 userspace findings

The workflow downloaded and verified the exact KOO `T536KXU1AVG5` AP firmware, extracted the system image, mounted it read-only and confirmed its SHA-256:

```
ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0
```

The four inspected graphics components are all ELF32, little-endian, ARM EABI5 shared objects:

- `/lib/hw/gralloc.exynos5.so`
- `/lib/libion.so`
- `/vendor/lib/egl/libGLES_mali.so`
- `/lib/hw/hwcomposer.exynos5.so`

Direct ION-related undefined imports recorded in the report:

| Component | ION imports |
|---|---|
| gralloc.exynos5.so | `ion_alloc_fd`, `ion_free`, `ion_import`, `ion_open`, `ion_sync_fd` |
| libGLES_mali.so | `ion_alloc_fd`, `ion_close`, `ion_open` |
| libion.so | no unresolved ION imports in its own dynamic-symbol list; it provides the userspace ION wrapper |
| hwcomposer.exynos5.so | no direct ION imports found in its undefined-symbol list |

The gralloc object directly needs `libion.so`. Mali also directly needs `libion.so` and imports Android `Region` APIs. HWC depends on a substantial Exynos-private library set, including `libexynosv4l2`, `libexynosutils`, `libhwcutils`, `libdisplay`, `libmpp`, `libexynosgscaler`, `libExynosHWCService`, and `libvirtualdisplay`.

This confirms that the graphics stack is a legacy 32-bit ARM Exynos + ION stack. It does not establish that these Android 6.0.1 blobs are loadable or stable on Android 10.

## Exact kernel ION ABI findings

The pinned target defconfig contains:

- `CONFIG_ARM64=y`
- `CONFIG_COMPAT=y`
- `CONFIG_COMPAT_BINFMT_ELF=y`
- `CONFIG_ION=y`
- `CONFIG_ION_EXYNOS=y`
- `CONFIG_ION_EXYNOS_OF=y`

The kernel has an explicit 32-bit ION compat ioctl handler at `drivers/staging/android/ion/compat_ion.c`, and the ION file operations register it as `.compat_ioctl = compat_ion_ioctl`.

The compat handler:
- Translates 32-bit `ION_IOC_ALLOC` data into the native kernel structure.
- Translates `ION_IOC_FREE` data.
- Translates the 32-bit custom-ioctl wrapper structure.
- Passes `ION_IOC_SHARE`, `ION_IOC_MAP`, `ION_IOC_IMPORT`, and `ION_IOC_SYNC` through to the native handler using the compat pointer.
- Returns `-ENOIOCTLCMD` for other commands in this compat switch; notably, the visible compat switch does not list `ION_IOC_SYNC_PARTIAL` or `ION_IOC_PRELOAD_ALLOC`.

The generic ION ioctl implementation includes allocation, free, map/share/import, sync, partial sync, custom ioctl and preload-allocation cases. The Exynos ION probe creates the ION device with `ion_device_create(NULL)`; the generic handler returns `-ENOTTY` for `ION_IOC_CUSTOM` when no custom callback is installed.

The exact device common DTSI was separately inspected at `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi`: it contains an `ion` node with `compatible = "samsung,exynos5430-ion"`. The Exynos ION platform driver matches that compatible. The first workflow report's DT binding subsection was empty because its grep searched only under `arch/arm64/boot/dts/exynos`, while this source file is directly under `arch/arm64/boot/dts`; the binding is confirmed by the separate direct source inspection, not by that empty report subsection.

## Interpretation

**Positive compatibility evidence:** the exact-device stock-era ARM64 kernel source has the legacy ION core, Exynos ION driver, 32-bit ELF compatibility, and an explicit 32-bit ION ioctl translation layer. This is a credible foundation for attempting to preserve the AVG5 32-bit graphics stack.

**Important unresolved ABI risk:** the compat ioctl switch does not explicitly support every native ION command. We have not yet proven which ioctl command numbers and structures the proprietary `libion.so`, gralloc and Mali blobs actually issue. In particular, determine whether they use `ION_IOC_CUSTOM`, `ION_IOC_SYNC_PARTIAL`, or `ION_IOC_PRELOAD_ALLOC`; the Exynos ION device has no custom callback in this source path, and the compat switch does not list partial-sync or preload operations.

Also unresolved:
- Exact heap masks/flags and reserved-memory heap definitions used by the device.
- Whether all required Exynos-specific ION heaps are present and correctly described in the selected rev03 stock FDT.
- Android 10 allocator/mapper buffer-handle compatibility.
- Exynos HWC private-library dependencies and Mali EGL/GLES framework compatibility.
- Runtime allocation, cache synchronization, composition and suspend/resume stability.

## Next safe work

1. Add text-only ARM disassembly / ioctl-call inspection of the exact AVG5 `libion.so` and graphics blobs to identify the actual ION command paths without redistributing proprietary binaries.
2. Compare the rev03 stock FDT ION node and all reserved-memory children with the pinned kernel driver expectations.
3. Map the required allocator/mapper service implementation for LineageOS 17.1.
4. Keep the legacy ION path intact during early integration; do not replace it with DMA-BUF heaps without a tested migration.

## Safety status

This is static analysis only. No ROM, Android 10 kernel, recovery or boot image was built by this audit. No tablet partition, bootloader, recovery or firmware was modified. The project remains **not flashable**.


## Follow-up command-path audit queued

After the first audit, workflow coverage was improved in commit `3b808d0603a90d59d6e3e14bf705c3d03f6a6ef7`:
- Search the full `arch/arm64/boot/dts` tree (the first report's narrower `.../dts/exynos` path missed the common DTSI).
- Include defined dynamic symbols and ARM disassembly around `ioctl` call sites in the exact AVG5 `libion.so` and `gralloc.exynos5.so`.

Follow-up run: `50800696713` completed successfully. Its artifact was reviewed and is documented in `docs/GRAPHICS_ION_COMPAT_FOLLOWUP.md`. Exact proprietary call paths are still not fully mapped, so actual command use must not be inferred from imports alone.
