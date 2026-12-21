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


## MFC consumer trace: MFC firmware allocation depends on the missing NFW heap — 2026-12-21

Pinned source remains `moooonje/matisse10wifikx_kernel` commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`. This investigation used the existing source checkout and did not repeat stock DTB extraction.

New exact-source findings:
- `matisse10wifi_00_defconfig` enables `CONFIG_VIDEO_EXYNOS_MFC=y`, `CONFIG_EXYNOS_MFC_V10=y`, `CONFIG_VIDEOBUF2_ION=y`, `CONFIG_ION_EXYNOS=y`, `CONFIG_ION_EXYNOS_OF=y`, and `CONFIG_EXYNOS_CONTENT_PATH_PROTECTION=y`.
- `drivers/media/platform/exynos/mfc/s5p_mfc.c` creates the normal MFC firmware allocation context with `VB2ION_CTX_DRM_MFCNFW | VB2ION_CTX_IOMMU`. The context is created during MFC probe and is checked for an error.
- `include/media/videobuf2-ion.h` defines `VB2ION_CTX_DRM_MFCNFW` as the Exynos contiguous-heap mask plus `ION_EXYNOS_MFC_NFW_MASK`. `include/linux/exynos_ion.h` identifies this as MFC NFW region ID 12.
- `s5p_mfc_mem.c` uses `vb2_ion_memops`; `videobuf2-ion.c`'s `vb2_ion_private_alloc()` calls `ion_alloc()` using the heap mask and flags carried by that context.
- The exact common device DTSI (already extracted/analyzed for rev03) declares `mfc_nfw` compatible `exynos5433-ion,mfc_nfw`, fixed `reg = <0x0 0xAE600000 0x200000>`, ID 12; `mfc_fw` similarly has ID 8.
- However, the selected Exynos7870 Makefile branch builds `exynos_ion.o`, whose reserved-memory callbacks only match `exynos8890-ion,*`; the alternate `exynos_ion_v2.c` is the one that registers `exynos5433-ion,mfc_nfw` and `mfc_fw`.
- In `exynos_ion.c`, `nr_heaps` begins at 1 for the system heap, and its platform heap lookup / heap-mask translation only sees additional heaps populated by matching reserved-memory callbacks.

### Assessment

This is now a **direct kernel-internal consumer dependency**, not merely a speculative graphics/MFC adjacency: the configured MFC driver creates a firmware allocator context explicitly requesting MFC NFW heap ID 12, and the selected ION implementation does not register the matching DTS compatible. The exact `ion_alloc()` failure behavior for that missing heap must still be checked in the allocator path before calling it a proven MFC probe/open failure. The MFC driver also allocates normal firmware through this context when opening the first MFC instance, so this is a high-priority video decode/encode functionality risk if the allocation cannot fall back.

The secure MFC FW heap ID 8 is used in the content-protection/DRM firmware path for older MFC variants; the defconfig enables content-path protection. The ordinary firmware allocation context is explicitly MFC NFW ID 12. The two missing heaps therefore are not safe to dismiss as irrelevant media-only reservations. They are **not shown to be display/gralloc/Mali heap dependencies**; keep graphics and MFC assessments separate.

Do not change the Makefile, DTS compatible strings, or heap definitions yet. Next inspect the exact ION allocator heap-mask resolution and allocation error path, and compare the MFC device's runtime variant / firmware-loading conditions. No kernel source or config was changed; no ROM or device image was built or flashed.


## ION heap-mask failure path confirmed; Android 15 graphics reference cross-check — 2026-12-21

### MFC NFW allocation failure path

Pinned kernel source: `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

The exact allocator path now confirms the missing-heap risk:
- `exynos_ion.c` initializes `nr_heaps = 1`, with index 0 reserved for the default system heap. Its heap-population loop creates only entries `0 .. nr_heaps-1`; with no matching reserved-memory callbacks, only the system heap is added.
- MFC's context flags include `EXYNOS_ION_HEAP_EXYNOS_CONTIG_MASK` plus `ION_EXYNOS_MFC_NFW_MASK` (region ID 12).
- `ion_alloc()` calls `ion_parse_heap_id()`. In the selected `exynos_ion.c`, that function searches `plat_heaps[1 .. nr_heaps-1]` for ID 12. With `nr_heaps == 1`, it finds no entry and returns `-EINVAL`.
- The caller stores that return value in an **unsigned** `heap_id_mask`, then iterates registered heaps and tests `((1 << heap->id) & heap_id_mask)`. The only registered heap is ID 0; the converted `-EINVAL` mask has bit 0 clear, so the system heap is skipped. No buffer is selected and `ion_alloc()` returns `ERR_PTR(-ENODEV)`.
- `videobuf2-ion.c`'s private allocation wrapper maps an `ion_alloc()` error to `-ENOMEM`.

This proves the selected source configuration cannot satisfy the MFC NFW contiguous-heap allocation request through the registered ION heaps. It does **not** prove that MFC device probe itself fails: the private firmware buffer is allocated later in the MFC operation path, so the expected impact is on the firmware/open/use path that requests this buffer. Runtime behavior on the tablet has not been tested.

### Android 15 device-tree graphics reference (not an Android 10 port recipe)

A read-only review of `ancalina/android_device_samsung_matisse10wifikx` main branch shows a later Android 15 device configuration that declares:
- graphics allocator HIDL 2.0,
- graphics composer HIDL 2.1,
- graphics mapper HIDL 2.1 (passthrough),
- `libhwc2on1adapter`,
- device-specific `t536_gralloc_exynos5` and `t536_libGLES_mali`,
- legacy Exynos gralloc version 1 settings and `libion`.

This is useful as a **later-generation architectural reference only**. It does not establish Android 10 compatibility or supply the missing implementation source for the custom gralloc/Mali libraries. Its BoardConfig also declares 64-bit primary plus 32-bit secondary userspace, unlike the AVG5 stock system audit which found 32-bit ARM userspace only. Do not copy its kernel, partition, ABI, proprietary blob, or graphics settings into the Android 10 target without independent validation.

No kernel source/configuration was changed, no ROM was built, and no tablet partition or boot image was modified.


## Android 10 (LineageOS 17.1) graphics HIDL contract audit — 2026-12-21

Read-only review of the LineageOS 17.1 `android_hardware_interfaces` branch:

- Composer 2.1 passthrough implementation links `libhwc2on1adapter` and mapper 2.0/3.0 libraries. The Android 10 Composer 2.1 service is a separate HIDL service binary.
- The adapter itself is a vendor shared library that uses Android's `libhardware` HWC interface; it is not a replacement for the underlying HWC1 device implementation.
- Allocator 2.0 passthrough implementation is a separate library/service path. Mapper 2.0 passthrough is also separate; Mapper 2.1 implementation wraps the 2.0 interface while exposing the 2.1 extension.
- Mapper 2.0 descriptors carry width, height, layer count, pixel format and usage. Allocator receives descriptors and allocates native buffer handles. Mapper 2.1 adds buffer-size validation and uses the newer common 1.1 format/usage definitions. Therefore service names alone do not guarantee that legacy gralloc buffers, metadata, stride, format, usage flags, locking, and fences match Android 10 framework expectations.
- Stock AVG5 audit established a legacy Exynos gralloc1/HWC1.5 stack and legacy ION userspace calls. The HWC1.5 version is above the adapter's HWC1.1 minimum in principle, but no runtime test has established that this particular HWC exports all required function pointers/semantics or that Exynos private display controls work through the adapter.
- The Android 15 device tree's declared allocator/mapper/composer packages are therefore useful wiring references only. Its custom `t536_gralloc_exynos5` and Mali implementation sources are absent from that public device-tree repository; no safe binary-copy or source-port conclusion follows.
- Android 10 implementation decision: preserve the stock gralloc/Mali/HWC binaries initially; bring up the HWC1.5-to-HWC2 adapter as a candidate only after checking the actual stock gralloc module's HAL version and buffer-handle ABI. Keep allocator/mapper integration as a separate gate; do not assume the generic passthrough services automatically translate Samsung's private gralloc1 contract.
- Required next checks: exact stock `gralloc.exynos5.so` HAL module version and function table; native_handle layout/private metadata; buffer format/usage/stride alignment; ION allocation/import/sync semantics; HWC validate/present and fence behavior; composer service registration; then SurfaceFlinger smoke tests. None of these runtime checks has yet been performed.

No source code, kernel configuration, proprietary binaries, or tablet contents were changed by this audit.


## Android 10 LineageOS 17.1 graphics HIDL bridge review — 2026-12-21

Reference source: `LineageOS/android_hardware_interfaces`, branch `lineage-17.1`.

Confirmed from the Android 10-era HIDL source:
- `IAllocator@2.0` allocates buffers from a mapper-created descriptor and returns raw buffer handles.
- `IMapper@2.0` owns descriptor creation, raw-handle import/free, and CPU lock/unlock operations. `IMapper@2.1` extends 2.0 and adds 1.1 pixel-format/usage descriptor support plus validation/transport-size methods.
- The stock HIDL allocator and mapper `passthrough.cpp` entry points call `GrallocLoader::load()`; they are loader bridges, not a device-specific implementation by themselves.
- LineageOS 17.1 includes a `Gralloc1On0Adapter` implementation in the allocator utility tree. This is evidence that the Android 10 framework can adapt a legacy gralloc0 module to the gralloc1 interface used by the HIDL allocator loader, where the module/API prerequisites are met.
- The SM-T536 AVG5 audit identifies a legacy Exynos gralloc module and HWC1.5 implementation. This makes an adapter-based integration route worth testing rather than assuming a new allocator implementation must be written from scratch.

Limits / blockers:
- The current audit has not yet established the exact gralloc module API version reported by the AVG5 binary at runtime, nor whether its required function set satisfies the LineageOS 17.1 loader/adapter.
- The mapper path is separate from allocator adaptation. HIDL mapper import/free/lock/validate operations still require compatible mapper implementation behavior and correct native-handle/private-handle layout; a matching service declaration is not proof.
- Existing Exynos private buffer metadata, stride/alignment, ION allocation flags/heaps, sync-fence handling, and 32-bit userspace ABI remain unverified.
- HWC1.5 plus the HWC2-on-HWC1 adapter remains only a plausible composition path; no Android 10 runtime test has been run.

Updated assessment: Android 10 provides compatibility bridge components that may reduce the amount of new HAL code needed, but they do not make the AVG5 graphics stack automatically compatible. Next exact checks are the stock gralloc module's reported API version and function pointers, the HIDL mapper passthrough loader's accepted module/mapper interface, and private-handle/ION semantics. No kernel, ROM, or tablet changes were made.


## Exact LineageOS 17.1 gralloc loader compatibility review — 2026-12-21

Reviewed source files in `LineageOS/android_hardware_interfaces`, branch `lineage-17.1`:
- `graphics/allocator/2.0/utils/passthrough/.../GrallocLoader.h`
- `graphics/mapper/2.0/utils/passthrough/.../GrallocLoader.h`
- `graphics/mapper/2.1/utils/passthrough/.../GrallocLoader.h`
- `graphics/allocator/2.0/utils/gralloc1-adapter/Gralloc1On0Adapter.cpp`

Verified behavior:
- Allocator 2.0 and Mapper 2.0 passthrough loaders call `hw_get_module(GRALLOC_HARDWARE_MODULE_ID)`, then inspect `module_api_version` major version.
- Both loaders explicitly support major version 1 through `Gralloc1Hal` and major version 0 through `Gralloc0Hal`; other major versions are rejected.
- Mapper 2.1 repeats the same major-version selection and has its own Gralloc0Hal/Gralloc1Hal wrappers.
- Therefore the Android 10 HIDL passthrough loader itself does not require a gralloc1-only module. A gralloc0 module can be wrapped by its Gralloc0Hal path.
- The separate `Gralloc1On0Adapter` is a different compatibility component. It opens a gralloc0 module/device and exposes gralloc1 function descriptors, but several gralloc1 functions are explicitly unsupported by this adapter (including validate-buffer-size, transport-size and import-buffer). Its presence alone does not prove that every mapper 2.1 expectation is satisfied.
- The mapper passthrough loader also maintains imported native-handle tracking; handle import/free and process-local handle lifetime remain critical.

SM-T536 implications:
- Existing AVG5 `gralloc.exynos5.so` may be usable through the gralloc0 HIDL wrapper if its module API major version is 0 and its gralloc0 callbacks behave as expected.
- This is a stronger, source-backed integration candidate than the earlier generic statement that a Gralloc1 adapter might bridge it.
- However, the actual AVG5 module_api_version value, required gralloc0 callbacks, mapper handle semantics, Exynos private metadata, buffer stride/alignment, ION allocation and fence behavior have not yet been confirmed against Android 10 requirements.
- Do not assume the standalone Gralloc1On0Adapter is the selected route; the direct HIDL Gralloc0Hal route may be the simpler candidate if the binary reports major version 0.
- No Android 10 build or device runtime test was performed. No kernel, ROM, or tablet changes were made.

Next gate: extract/verify the exact module_api_version and callback table from the preserved AVG5 gralloc binary (using the existing system audit artifact; do not re-extract system.img), then compare Gralloc0Hal's required callbacks and native-handle assumptions. Continue to keep ION/private-buffer and HWC checks separate.


## Existing AVG5 gralloc artifact reinspection — exact API version not yet present (2026-12-21)

Re-opened the preserved text-only system audit artifact from workflow run `50790837385` (artifact `17432653420`; no system.img re-extraction):
- Confirms `/lib/hw/gralloc.exynos5.so` is ELF32, little-endian ARM EABI5, stripped, with SONAME `gralloc.exynos5.so`.
- Direct dependencies include `liblog`, `libcutils`, `libion`, `libutils`, `libc++`, `libdl`, `libc`, and `libm`.
- Dynamic symbol report includes exported `HMI`, `gralloc_register_buffer`, and `gralloc_unregister_buffer`.
- The preserved audit did not record the contents of the `HMI` data symbol, the `hw_module_t.module_api_version` field, or the gralloc device callback table. Therefore the exact module API major version cannot be inferred from the existing text artifact.
- No proprietary binary was recovered or redistributed; the preserved artifact contains metadata and symbol names only.

Next gate: add a narrowly scoped CI-side static inspection of the exact AVG5 gralloc ELF that records only HMI symbol address/size/section, the module API version bytes and relevant callback/function-pointer metadata as text. Do not infer gralloc0 vs gralloc1 from the filename, SONAME, or presence of HMI. Do not modify the tablet or copy proprietary binaries into the repository.


## Targeted gralloc metadata workflow status — 2026-12-21

A focused CI step was added to emit only text metadata for the existing AVG5 gralloc module: the `HMI` symbol entry, ELF section layout, dynamic relocations, data-section bytes, and dynamic symbols. The workflow source was corrected after the first edit was malformed.

The two push-triggered workflow runs associated with the attempted change ended in failure before any job was created (GitHub Actions jobs endpoint returned `total_count: 0`). Consequently, this attempt produced no new gralloc metadata and does not establish the module API version. This is a CI/workflow execution issue, not evidence of a tablet or gralloc failure.

The prior preserved artifact remains the only verified source for this binary's ELF class, dependencies, and dynamic symbol names. The module API version and callback table remain unresolved. No system image was re-extracted, no proprietary binary was committed, and the tablet was not modified.


## CI failure diagnosis correction — 2026-12-21

The raw workflow file was re-read through the GitHub Contents API. Its final lines end cleanly at `compression-level: 9`; there is no trailing `|| true` in the actual file. An earlier combined tool display made unrelated text appear appended, so the prior suspicion of a stray trailing token was incorrect.

The two workflow runs associated with the targeted audit edits report failure with zero jobs/check runs. This indicates failure before a job was created, but the available GitHub run/job endpoints do not expose a diagnostic message. The exact cause is therefore undetermined; do not attribute it to the workflow's final line or claim the YAML has been validated. The workflow is marked active. Next step is to validate the complete workflow syntax and trigger configuration independently before another full system-image download.
