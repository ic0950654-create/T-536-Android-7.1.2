# SM-T536 graphics symbol inventory: Android 10 comparison preparation

Date: 2026-12-21  
Stock source: SM-T536 KOO AVG5 Android 6.0.1 system image  
Workflow run: 50790837385  
Source report: `report/graphics-symbols.txt` in artifact `sm-t536-avg5-system-audit`

## Scope and limitation

This report summarizes the stock graphics libraries' ELF dynamic-symbol inventory and identifies the exact groups that must be checked against the selected Android 10 build. It is **not** an Android 10 symbol comparison: an exact Android 10 target build/exported-symbol set is not yet present in this repository. A name-only comparison would also be insufficient for C++ ABI, structure layout, service protocol, and kernel ioctl compatibility.

## Inventory

All 12 inspected objects are 32-bit ARM ELF files. The report contains 905 undefined dynamic-symbol entries across these objects (counts are per-object imports, so a symbol used by multiple objects is counted more than once).

| Object | Undefined imports | `LIBC_PRIVATE` imports | Android C++ imports | ION imports | HWC1-related imports |
|---|---:|---:|---:|---:|---:|
| `lib/hw/gralloc.exynos5.so` | 37 | 3 | 0 | 5 | 0 |
| `lib/hw/hwcomposer.exynos5.so` | 77 | 3 | 6 | 0 | 6 |
| `vendor/lib/egl/libGLES_mali.so` | 286 | 5 | 7 | 3 | 0 |
| `lib/libEGL.so` | 148 | 4 | 57 | 0 | 0 |
| `lib/libGLESv2.so` | 52 | 4 | 28 | 0 | 0 |
| `lib/libion.so` | 19 | 3 | 0 | 0 | 0 |
| `lib/libexynosv4l2.so` | 39 | 3 | 0 | 0 | 0 |
| `lib/libexynosutils.so` | 25 | 3 | 0 | 0 | 0 |
| `lib/libhwcutils.so` | 62 | 3 | 18 | 0 | 0 |
| `lib/libdisplay.so` | 91 | 3 | 18 | 0 | 9 |
| `lib/libmpp.so` | 15 | 3 | 0 | 0 | 0 |
| `lib/libexynosgscaler.so` | 54 | 3 | 0 | 0 | 0 |

The Android C++ column counts undefined mangled imports that demangle to `android::` names. HWC1-related counts identify imports whose mangled names mention `hwc_composer_device_1` or `hwc_layer_1`. ION counts identify imports with `ion_` in the symbol name. These are triage indicators, not pass/fail compatibility results.

## High-priority comparison groups

1. **Private libc imports:** `@LIBC_PRIVATE` symbols are present in every inspected object. Their availability/versioning must be checked against the exact Android 10 linker/libc export map. Do not assume private symbols are stable.
2. **Android framework C++ imports:** especially concentrated in `libEGL.so`, `libGLESv2.so`, `libhwcutils.so`, and `libdisplay.so`. Compare exact mangled names and symbol versions, then verify ABI/layout compatibility; matching names alone are not proof.
3. **HWC1 imports:** `hwcomposer.exynos5.so` and `libdisplay.so` reference HWC1 structures/functions. Determine the Android 10 composer service path and whether a supported HWC1 adapter exists in the selected build. Otherwise this likely needs a new HWC2-facing implementation or substantial adaptation.
4. **ION imports:** gralloc and Mali reference legacy ION allocation/import/sync calls. Check the Android 10 allocator path and the target kernel's ION device/ioctl behavior.
5. **Exynos private library links:** HWC/display/MPP/GSCaler symbols must be checked as a complete matched set. Copying only one or two libraries is not a valid integration strategy.

## Next required inputs and tests

- Select/pin the exact Android 10 source manifest and device/vendor target configuration.
- Generate Android 10 linker/libc/framework exported-symbol inventories for the target ARM32 userspace.
- Compare undefined imports against those exports and classify each as resolved, missing, private/unstable, or ABI-sensitive.
- Inspect Android 10 composer HAL service declarations and compatibility adapters.
- Compare kernel ION, V4L2, MPP, framebuffer/DRM, and Exynos display interfaces before attempting runtime loading.

## Status

- Stock AVG5 symbol inventory: complete.
- Android 10 exact export comparison: not yet performed.
- Android 10 runtime graphics test: not performed.
- No Android 10 ROM/boot/recovery/flashable package built.
- No tablet partition or firmware modified.
