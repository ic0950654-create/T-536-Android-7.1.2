# SM-T536 Exynos ION reserved-memory binding audit

Date: 2026-12-21

## Evidence inspected

- Kernel repository: moooonje/matisse10wifikx_kernel
- Branch: primary
- Commit pinned by this project: 0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Defconfig: arch/arm64/configs/matisse10wifi_00_defconfig
- DTS: arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi

## Confirmed source selection

The device defconfig sets:
- CONFIG_SOC_EXYNOS7870=y
- CONFIG_ION=y
- CONFIG_ION_EXYNOS=y
- CONFIG_ION_EXYNOS_OF=y

The ION Exynos Makefile selects exynos_ion.o when CONFIG_SOC_EXYNOS7870=y. It selects exynos_ion_v2.o only in the other SoC branch.

## Binding mismatch requiring investigation

The common DTSI declares reserved-memory children:
- mfc_fw: compatible = "exynos5433-ion,mfc_fw"; secure; id = <8>
- mfc_nfw: compatible = "exynos5433-ion,mfc_nfw"; id = <12>

However, the selected exynos_ion.c source registers reserved-memory match handlers using the prefix "exynos8890-ion," for crypto, vfw, vnfw, vstream, vframe, vscaler, gpu_crc and gpu_buffer. It does not declare exynos5433-ion,mfc_fw or exynos5433-ion,mfc_nfw handlers.

The alternative exynos_ion_v2.c contains exynos5433-ion handlers for common, mfc_sh, g2d_wfd, video, video_ext, sectbl, mfc_fw, mfc_nfw and secdma, but the Makefile does not select this v2 file for CONFIG_SOC_EXYNOS7870=y.

This means the two reserved-memory nodes in the common DTSI are not visibly matched by the reserved-memory setup declarations in the selected exynos_ion.c path. Do not assume those ION carveout heaps are registered merely because the DTS nodes exist. The generic/system heap may still be available; the precise runtime heap inventory is not proven by this source comparison.

## Implications and next checks

1. Compare the exact extracted AVG5 rev03 FDT, not only the source DTS, to confirm the active reserved-memory nodes and compatible strings.
2. Inspect any downstream patches or generated build configuration that might alter the selected ION source or reserved-memory handlers.
3. Trace the stock libion/gralloc/Mali/HWC heap masks and allocation flags to determine whether the display stack requests only the system heap or requires a contiguous/carveout heap.
4. Do not simply change DTS compatible strings or switch to exynos_ion_v2.c: the reserved-memory layout, heap IDs, secure semantics, and other Exynos7870 users must be validated first.
5. Keep this as an Android 10 kernel/device-tree blocker until the exact heap mapping is reconciled.

## Safety and limits

This is a source-level comparison. No device was booted, no reserved-memory addresses were changed, no kernel was rebuilt with modifications, and no tablet partition or firmware was touched. It does not establish a runtime failure; it identifies an unresolved source/DTS binding inconsistency.
