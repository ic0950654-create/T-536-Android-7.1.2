# SM-T536 Android 10 graphics ION compat follow-up

Date: 2026-12-21

## Scope and provenance

- Stock image: KOO T536KXU1AVG5 system.img
- SHA-256: ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0
- Device kernel source: moooonje/matisse10wifikx_kernel
- Pinned kernel commit: 0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Workflow run: 50800696713 (success)
- Artifact: sm-t536-graphics-ion-bridge-audit, ID 17437678004
- Artifact SHA-256: 5c3f87c5e8e40d602653f3bb0016e27b0615ae91a0bb363697c65444c493f384

This is static source and binary inspection only. No runtime ioctl test, Android 10 build, ROM image, boot image, recovery image, or tablet-side operation was performed.

## Exact 32-bit compat handler behavior

The pinned kernel's drivers/staging/android/ion/compat_ion.c defines 32-bit layouts and explicit translations for:
- ION_IOC_ALLOC: converts compat allocation data to native structure and copies the resulting handle back.
- ION_IOC_FREE: converts the compat handle structure.
- ION_IOC_CUSTOM: converts the compat custom structure, including the 32-bit argument pointer.
- ION_IOC_PRELOAD_ALLOC: has a compat conversion implementation and explicit dispatch case.

The handler passes these commands to the native ION ioctl using compat_ptr(arg):
- ION_IOC_SHARE
- ION_IOC_MAP
- ION_IOC_IMPORT
- ION_IOC_SYNC

The compat switch does not include ION_IOC_SYNC_PARTIAL. Unknown commands return -ENOIOCTLCMD. Therefore partial-sync compatibility is not established by this handler and must be treated as a potential blocker if any required userspace path invokes it.

Important nuance: the prior audit summary omitted PRELOAD_ALLOC from its list of supported conversions. Direct inspection of the pinned source confirms that a compat structure and dispatch case do exist. The generic ION Exynos device still needs its device-specific custom ioctl callback checked separately; the current source inspection found the Exynos ION device registered with a NULL custom callback, so custom device commands may return -ENOTTY for this device.

## Userspace evidence and limitations

The exact AVG5 gralloc, HWC, Mali and libion objects are ELF32 ARM EABI5. The gralloc and Mali objects import legacy ION helper functions. The HWC object imports ion_sync_fd_partial; this proves a dynamic dependency exists, but not that the function is actually called on the normal display path.

The disassembly report includes ARM ioctl call sites in gralloc and libion, but the present report does not yet map every call site to a named ION command and every helper to its caller. Do not infer that partial sync is definitely used merely from the imported symbol, nor infer it is unused because call sites are not yet mapped.

The generic kernel ION ABI defines the usual allocation/free/map/share/import/sync commands and a separate partial-sync command. The compat implementation explicitly translates or forwards the supported commands listed above, including PRELOAD_ALLOC, but not partial sync.

## Current assessment

Positive:
- The exact-device ARM64 kernel enables CONFIG_COMPAT and the legacy ION core/Exynos ION driver.
- The 32-bit compat handler has working source paths for allocation/free and forwarding paths for share/map/import/full-sync.
- The exact device DTS contains the samsung,exynos5430-ion binding expected by the Exynos ION driver.
- This is a plausible kernel-side path for preserving the stock 32-bit ION graphics stack.

Open:
1. Map the exact call graph and command values in stock libion/gralloc/Mali/HWC, especially whether ion_sync_fd_partial is called on any required path.
2. Check the Exynos ION heap definitions and reserved-memory regions against the extracted rev03 FDT, including heap masks and alignment assumptions.
3. Inspect the Android 10 allocator/mapper service and native-handle expectations against the stock gralloc private_handle layout.
4. Verify Mali EGL/GLES and Exynos private display dependencies at Android 10 integration time.
5. Only after a complete build exists, run safe host-side artifact checks; device runtime validation remains behind the stock-restore and supervised test gate.

## Safety status

No proprietary binaries were redistributed; only text reports and hashes are retained. No tablet partition, bootloader, recovery, or firmware was modified. The project remains research/preparation only and is not flashable.


## Heap-mask / ioctl call-site review — 2026-12-21

The saved text-only follow-up artifact was re-opened rather than repeating the stock image extraction. Its ARM disassembly around the gralloc ioctl PLT shows two calls inside `init_fb()` with request constants `0x4602` and `0x4600`. These are framebuffer/display ioctls in this function, not evidence of ION allocation commands. The disassembly excerpt does not expose the call graph or arguments for `ion_alloc_fd` / `ion_sync_fd` wrappers.

The HWC object imports `ion_sync_fd_partial`, but that dynamic import alone still does not prove invocation. The current text report does not establish the heap_id_mask or allocation flags passed by gralloc/Mali, nor whether the two unmatched MFC reserved-memory heaps are requested by any display-critical path.

Conclusion: exact rev03 FDT comparison is already complete; heap-mask and proprietary allocation call-path mapping remain open. No kernel or device change was made.


## Reserved-memory callback semantics and selected Exynos ION driver — 2026-12-21

Pinned kernel source: `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

The exact Makefile branch for `CONFIG_SOC_EXYNOS7870=y` selects `exynos_ion.o`, not `exynos_ion_v2.o`.

The generic device-tree reserved-memory path was inspected in `drivers/of/fdt.c` and `drivers/of/of_reserved_mem.c`:
- For a reserved-memory child with a fixed `reg` property, `__fdt_scan_reserved_mem()` calls `__reserved_mem_reserve_reg()`, which calls the architecture memory-reservation routine for the specified base/size and saves the node.
- Later, `fdt_init_reserved_mem()` attempts a compatible-specific `RESERVEDMEM_OF_DECLARE` initializer. If no compatible callback matches, the node-specific initializer returns `-ENOENT`; this does not undo the earlier fixed-`reg` reservation.
- Therefore, an unmatched `exynos5433-ion,mfc_fw` / `mfc_nfw` child can still have its physical range reserved by the generic fixed-`reg` path, while failing to be registered as an Exynos ION heap by the selected driver.

The selected `exynos_ion.c` registers its reserved-region callbacks only for `exynos8890-ion,` names (crypto, vfw, vnfw, vstream, vframe, vscaler, gpu_crc, gpu_buffer). It does not register the `exynos5433-ion,mfc_fw` or `exynos5433-ion,mfc_nfw` compatibles declared in the common DTSI.

The ION platform driver itself matches `samsung,exynos5430-ion`, which is present in the exact device DTS source. Its probe calls `ion_device_create(NULL)` and then `exynos_ion_populate_heaps()`. That function initializes and creates the default `ion_noncontig_heap` system heap (heap ID 0) even when no reserved-region callback has populated any additional heap. Thus this mismatch does not by itself prove that the entire ION device or basic system heap fails to initialize. It does mean the MFC reserved regions are not exposed as those Exynos ION heaps by this selected driver.

Important qualification: generic reservation behavior is confirmed from the pinned kernel source, and driver registration behavior is confirmed from the pinned source/config. This is not runtime proof of the exact booted kernel's memblock state or ION heap list. Nor does it prove that Android graphics requests either MFC heap. The stock userspace heap masks/flags and MFC/media consumer paths remain untraced.

### Updated interpretation

- Generic fixed-`reg` physical reservation: expected to occur independently of an ION callback.
- Default ION system heap: created by the selected `exynos_ion.c` probe path.
- MFC ION heap registration: absent for the two `exynos5433-ion` nodes under the selected Exynos7870 Makefile branch.
- Whether this is a graphics blocker: unknown; MFC heaps may be media-specific. Do not change compatible strings or Makefile without tracing actual consumers and validating the intended platform binding.
