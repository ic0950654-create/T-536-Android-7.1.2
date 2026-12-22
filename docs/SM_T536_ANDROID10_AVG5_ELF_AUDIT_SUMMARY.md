# AVG5 ELF audit summary

Source: retained CI artifact `sm-t536-avg5-system-audit`, ID `17438534170`.
The text-only audit was re-opened on 2026-12-22 and summarized with
`tools/summarize_avg5_elf_audit.py`.

## ELF architecture inventory

The audit contains **543 candidate ELF/module objects**:
- 541 ELF32 / ARM
- 2 ELF64 / AArch64

The two ELF64 entries are:
- `lib/modules/qca_cld/qca_cld_wlan.ko` — kernel module
- `lib64/libSecMMCodec.so` — secure media codec library

The same SONAME also exists as a 32-bit `lib/libSecMMCodec.so`. No audited ELF object has a direct `DT_NEEDED` reference to either copy, and the exact AVG5 `build.prop` advertises only `armeabi-v7a,armeabi`. The 64-bit copy may be unused residue or dynamically loaded by a non-core path; it does not by itself justify 64-bit primary userspace. ARM32 primary remains the strongest first Android 10 test direction, pending a caller/dlopen check and complete service inventory.

## Candidate dependency closure gaps

Seven DT_NEEDED basenames were not found in the retained SYSTEM path list:
- `libgps.utils.so` — 4 references
- `libloc_core.so` — 4 references
- `liblbs_core.so` — 3 references
- `libGLESv3.so` — 1 reference
- `libfrsdk.so` — 1 reference
- `libloc_api_v02.so` — 1 reference
- `libseckeyprov.so` — 1 reference

These are not confirmed loader failures. Location/FLP references may be
irrelevant to the Wi-Fi-only target; SmartManager and face/vision libraries
may be optional. The graphics reference needs separate scrutiny. Map each
referring library to an enabled service/package and check the complete
matching firmware set before adding any file to the vendor manifest.

## Core HAL dependency facts

- Audio primary HAL is ELF32 ARM; its direct dependency set includes tinyalsa,
  tinycompress, audioroute, Samsung audio post/pre-processing and NXP
  preprocessing libraries, plus legacy Samsung RIL-named libraries.
- Camera HAL is ELF32 ARM and depends on Exynos camera/V4L2/scaler/JPEG and
  ION libraries.
- Gralloc is ELF32 ARM and depends on libion.
- HWC is ELF32 ARM and depends on Exynos V4L2/utils, HWC/display/MPP/GSCALER
  libraries and EGL/GLES.
- Sensors HAL is ELF32 ARM with a comparatively small direct dependency set.
- QCA CLD module is ELF64 AArch64, vermagic
  `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`, with SDIO
  alias `0271:0701`.

## Reproduction

After downloading and extracting artifact 17438534170, run:

```sh
python3 tools/summarize_avg5_elf_audit.py \
  report/elf-metadata.txt \
  report/all-system-files.txt \
  avg5-elf-summary.md
```

The report summarizes text metadata only. It does not include or redistribute
the proprietary binary files and does not prove Android 10 runtime
compatibility.
