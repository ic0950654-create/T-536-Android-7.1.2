# SM-T536 Android 10 graphics compatibility audit

## Android 10 graphics stack cross-reference — 2026-12-21

### 1. Pinned SM-T536 kernel capabilities

The exact pinned kernel source `moooonje/matisse10wifikx_kernel:primary`, defconfig `arch/arm64/configs/matisse10wifi_00_defconfig`, enables:

- Mali Midgard/T83x GPU family: `CONFIG_MALI_T83X=y`, `CONFIG_MALI_R7P0_T83X=y`, platform name `7870`.
- Exynos DECON framebuffer path: `CONFIG_EXYNOS_DECON_FB=y`, `CONFIG_EXYNOS_DECON_LCD=y`, `CONFIG_EXYNOS_DECON_7870=y`.
- `CONFIG_FB=y`, `CONFIG_FB_SIMPLE=y`.
- `CONFIG_ION=y`, `CONFIG_ION_EXYNOS=y`, `CONFIG_DMA_SHARED_BUFFER=y`, `CONFIG_DMA_CMA=y`, `CONFIG_EXYNOS_IOMMU=y`.
- `CONFIG_DRM` is explicitly disabled.

This is a Samsung legacy Exynos framebuffer/DECON + Mali + ION stack, not a DRM/KMS kernel. The kernel feature set makes an Exynos legacy gralloc/HWC path plausible, but does not prove Android 10 SurfaceFlinger, buffer allocation/import, fences, or display composition work.

### 2. Related SM-T580 LineageOS 17.1 reference

The related Exynos7870 SM-T580 Android 10 tree uses:
- `USE_OPENGL_RENDERER := true`
- `BOARD_USES_EXYNOS5_COMMON_GRALLOC := true`
- `BOARD_USES_DECON_64BIT_ADDRESS := true`
- `BOARD_USE_DMA_BUF := true`
- `BOARD_USES_HWC_SERVICES := true`
- Exynos FIMG2D integration flags.
- Allocator 2.0 implementation/service, Composer 2.1 implementation, Mapper 2.0 implementation with 2.1 compatibility package.

Its manifest declares Composer 2.1 and allocator/mapper interfaces. This provides a useful Android 10-era Exynos7870 reference architecture. It is not an SM-T536 configuration: display panel, DECON wiring, buffer formats, reserved memory, GPU firmware and vendor blobs may differ. Do not copy T580 BoardConfig values or package list without proving the corresponding T536 dependency.

### 3. Exact-device SM-T536 newer tree: useful but cautionary evidence

The exact SM-T536 newer LineageOS tree confirms Exynos common gralloc / DECON / DMA-BUF concepts, HIDL Composer 2.1 and Allocator 2.0 declarations, Mapper 2.1 passthrough declaration, and device-specific packages named `t536_gralloc_exynos5`, `t536_libGLES_mali`, plus `libhwc2on1adapter`.

However, its `system.prop` explicitly sets `debug.hwc.force_gpu=1` and disables SurfaceFlinger shader-cache priming because the Exynos 7870 gralloc cannot import one shader-cache warmup texture format. This is cautionary evidence: the newer tree appears to work around at least one graphics-buffer compatibility issue. It does not establish that hardware composition is fully functional or that the same workaround is correct for Android 10.

The exact T536 newer manifest declares graphics allocator 2.0, composer 2.1 and mapper 2.1. The T580 Android 10 manifest uses a different allocator/mapper declaration. Treat these as separate framework/vendor ABI configurations rather than interchangeable XML.

### 4. Proprietary graphics blob evidence and limitations

The exact T536 newer tree's extraction manifest includes:
- `lib/hw/gralloc.exynos5.so`
- `vendor/lib/egl/libGLES_mali.so`
- `lib/egl/egl.cfg`
- `lib/libvulkan.so`

The stock AVG5 audit and extraction manifest therefore identify a legacy Samsung Mali/Exynos graphics vendor stack. The available audit is static file inventory and ELF metadata; it does not include a complete Android 10-compatible binary set or runtime tests. The presence of a blob name is not proof of its ABI compatibility with Android 10.

### 5. Android 10 bring-up decision

Do not introduce DRM/KMS, Mesa, a generic framebuffer HAL, or T580 partition/display constants as substitutes. Preserve the existing legacy DECON/ION/Mali architecture as the investigation baseline.

Before activating graphics product packages, establish:
1. Mali userspace ELF architecture, dependencies, exported symbols, EGL/GLES version and kernel UAPI compatibility.
2. Whether gralloc supports the exact buffer metadata, pixel formats, stride/alignment and ION/DMA-BUF heaps used by Android 10.
3. Composer 2.1 adapter/service ownership and exact HIDL manifest transport/version combination.
4. Fence synchronization and DECON display path behavior.
5. SurfaceFlinger boot and basic UI rendering without relying on unverified workarounds.

User acceptance priority: portrait UI and stable touch/display are important; camera functionality is not a required acceptance item. Camera HAL packages can remain low priority, but do not remove shared media/display dependencies.

No kernel source, defconfig, active device configuration, or tablet partition was changed. This audit does not constitute a ROM build or graphics runtime validation.
