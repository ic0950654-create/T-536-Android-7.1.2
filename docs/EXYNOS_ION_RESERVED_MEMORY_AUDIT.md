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

## Exact rev03 FDT comparison and remaining mismatch

The preserved AVG5 boot image was re-opened and the fourth embedded FDT (revision 03) was parsed directly:
- FDT offset in boot.img: 17,233,920
- FDT size: 113,418 bytes
- FDT SHA-256: ef9002289f84f88653be7ba25ecf2828013d97b9ceec18347bdf38832e836c50

The exact rev03 FDT contains six reserved-memory nodes whose compatible strings match declarations in the selected exynos_ion.c source:
- crypto: exynos8890-ion,crypto (id 1)
- video_fw: exynos8890-ion,vfw (id 2)
- video_nfw: exynos8890-ion,vnfw (id 7)
- video_stream: exynos8890-ion,vstream (id 3)
- video_frame: exynos8890-ion,vframe (id 5)
- video_scaler: exynos8890-ion,vscaler (id 6)

This corrects the earlier impression that the Exynos8890-prefixed handlers were wholly unrelated to the T536 FDT: the six nodes above do match and are recognized at the source-binding level.

Two additional nodes in the exact rev03 FDT remain unmatched by the selected exynos_ion.c reserved-memory declarations:
- mfc_fw: exynos5433-ion,mfc_fw; secure; id 8
- mfc_nfw: exynos5433-ion,mfc_nfw; id 12

The alternative exynos_ion_v2.c contains exynos5433-ion handlers for MFC and other regions, but the Makefile does not select this v2 file for CONFIG_SOC_EXYNOS7870=y.

Therefore the precise finding is limited: the six Exynos8890-compatible carveout nodes have matching handlers, while the two MFC nodes do not have matching declarations in the selected ION source. Do not assume the MFC ION heaps are registered merely because the FDT nodes exist. The generic/system heap and six matching reserved heaps may be available, but actual registration/probe success and userspace heap requests are not runtime-proven.

## Implications and next checks

1. The exact AVG5 rev03 FDT comparison is already complete (offset, size, SHA-256 and all eight reserved-memory nodes are recorded above); do not repeat the extraction.
2. Inspect any downstream patches or generated build configuration that might alter the selected ION source or reserved-memory handlers.
3. Trace the stock libion/gralloc/Mali/HWC allocation call graph, heap masks and allocation flags to determine whether the display stack requests only the system heap or requires a contiguous/carveout heap. Existing stripped-binary disassembly exposes only limited ioctl call sites and does not yet resolve these arguments.
4. Do not simply change DTS compatible strings or switch to exynos_ion_v2.c: the reserved-memory layout, heap IDs, secure semantics, and other Exynos7870 users must be validated first.
5. Keep the two unmatched MFC nodes as a scoped source-level issue; do not treat them as a proven display blocker until userspace heap requests and runtime dependencies are known.

## Safety and limits

This is a source-level comparison. No device was booted, no reserved-memory addresses were changed, no kernel was rebuilt with modifications, and no tablet partition or firmware was touched. It does not establish a runtime failure; it identifies an unresolved source/DTS binding inconsistency.


## Generic reserved-memory core and Exynos ION probe behavior — source verified

The pinned kernel's `drivers/of/of_reserved_mem.c` performs two separate operations:
- It saves and reserves the memory ranges described by the reserved-memory nodes from the FDT.
- It then scans the `RESERVEDMEM_OF_DECLARE` table and invokes a region-specific setup callback only when a node's `compatible` matches a registered entry.

For a node with no matching callback, the generic FDT reserved-memory processing does not create an Exynos ION heap. The reserved range can still be reserved by the generic core; the missing callback means the Exynos-specific heap metadata/ION registration step is skipped. The unmatched MFC ranges therefore should not be described as ordinary unreserved RAM, nor as registered ION heaps.

The selected `exynos_ion.c` initializes `nr_heaps = 1`, with index 0 reserved for the non-contiguous system heap. Each matching Exynos reserved-memory callback validates the node's `id`, fills the carveout/CMA heap metadata, and increments `nr_heaps`. During platform probe, `exynos_ion_probe()` creates the ION device and `exynos_ion_populate_heaps()` creates/adds each heap from index 0 through `nr_heaps - 1`.

Consequently, at source level the expected configured set is the system heap plus the six matching reserved heaps (IDs 1, 2, 7, 3, 5 and 6); the two unmatched MFC nodes (IDs 8 and 12) do not get added by these callbacks. This describes the source's registration path, not proof that the platform probe succeeds at runtime or that every heap is usable.

The generic ION device is still created with `ion_device_create(NULL)`; there is no device-specific custom ioctl callback in this path. This is consistent with the earlier custom-ioctl concern.

## Updated conclusion

The MFC mismatch is now better scoped: generic reserved-memory reservation and Exynos ION heap registration are distinct. The MFC ranges are present in the rev03 FDT and handled by the generic reserved-memory framework, but the selected Exynos ION source has no matching MFC registration callback. The system heap and six other Exynos carveout heaps have matching source declarations. Whether any Android 10-critical userspace component needs MFC heap IDs 8 or 12 remains unknown.
