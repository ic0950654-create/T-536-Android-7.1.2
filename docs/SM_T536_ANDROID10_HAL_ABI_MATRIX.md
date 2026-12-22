# SM-T536 Android 10 HAL / ABI compatibility matrix

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5
Status: static evidence matrix; no runtime validation.

## ABI decision

**Working direction: investigate a 32-bit ARM primary userspace first.**

Evidence:
- Exact AVG5 system image reports `armeabi-v7a,armeabi`.
- Audited Exynos graphics objects (gralloc, HWC, Mali and supporting libraries)
  are ELF32 ARM.
- Stock zygote is `zygote32`.
- No 64-bit SM-T536 vendor blob set has been identified.

This is a compatibility-first working hypothesis, not a final build setting.
Before enabling `TARGET_ARCH := arm`, verify that the chosen Android 10 /
LineageOS 17.1 source manifest still supports a 32-bit-only product and that
the pinned kernel has the required 32-bit binder/ashmem and Android 10 features.
Do not choose arm64-primary + 32-bit-secondary merely because the SM-T585
reference uses that pattern: its vendor image and board are different.

## HAL and subsystem matrix

| Subsystem | Exact AVG5 evidence | Android 10 risk / work | Initial policy |
|---|---|---|---|
| Graphics allocator | ELF32 `gralloc.exynos5.so`; imports ION APIs | Android 10 allocator/mapper service, ION ioctl and private native_handle ABI | Retain candidate; validate loader and buffer allocation |
| Composer | ELF32 `hwcomposer.exynos5.so`; HWC1.5 interface | Needs HWC1-to-HWC2 adapter/service path; validate callbacks and private metadata | Investigate HWC2-on-HWC1, no direct-load assumption |
| EGL/GLES | ELF32 Mali userspace and Exynos display dependencies | Linker/private libc and framework ABI, kernel Mali driver compatibility | Preserve as a coupled stack; test EGL initialization |
| ION | Stock gralloc imports ION; kernel ION implementation audited | 32-bit compat ioctl coverage and partial sync behavior | Keep existing ION; test allocation/import/sync |
| Audio | Universal7870 audio HAL candidate in AVG5 | Android 10 audio HIDL interface and legacy routing/config | Inventory dependencies before selecting wrapper |
| Sensors | Universal7870 sensors HAL candidate | HIDL sensors interface, permissions, sensor node paths | Retain candidate; map device nodes and contexts |
| Power | Exact service/blob pairing not yet established | Android 10 power HIDL and sysfs node behavior | Do not add package until source/path evidence |
| Lights | Exact HAL binary/interface not yet established | Android 10 lights HIDL and LED/backlight nodes | Inspect before adding |
| Bluetooth | `bluetooth.default.so`, `libbt-vendor.so`, Qualcomm firmware candidates | Legacy Bluetooth HAL vs Android 10 HIDL service, controller/transport uncertainty | Keep firmware/blob candidates; identify actual controller path |
| Wi-Fi | ramdisk `cnss_sdio.ko`; system `qca_cld_wlan.ko`; firmware/config candidates | Module pairing, firmware/board data, supplicant/HAL generation; prior `ar6k_wlan` observation conflicts | Do not choose WLAN HAL until radio path is reconciled |
| USB | Stock USB init import and device-specific init rules | Android 10 USB HAL/configfs expectations | Port only verified required actions |
| Media/MFC | Exynos MFC driver; NFW heap registration mismatch noted | Playback/codec risk; not proven boot/display blocker | Defer unless core media test requires fix |
| Camera | Universal7870 camera candidate | Tuning blobs and HAL compatibility unknown | Low priority, but retain shared dependencies initially |
| DRM/Health | No complete exact-device HAL map yet | Android 10 service requirements and device support unknown | Inventory only; do not invent implementations |

## ABI / dependency validation gates

1. Produce an ELF inventory for every candidate blob: ELF class, machine,
   SONAME, NEEDED entries, undefined symbols and symbol versions.
2. Resolve every NEEDED library against exact AVG5 files and the Android 10
   linker namespace; flag private libc/framework imports separately.
3. Confirm the Android 10 build's supported primary/secondary ABI combination.
4. Confirm binder width and kernel support; do not mix 32-bit vendor HAL
   assumptions with an unverified 64-bit binder/service design.
5. Define one Android 10 service owner for each HAL (legacy wrapper or HIDL
   service) to avoid duplicate daemons.
6. Keep proprietary blobs local to the user's legally obtained firmware;
   this repository records paths/hashes only and does not redistribute them.

## Current conclusion

- 32-bit ARM primary is the conservative first architecture to investigate.
- Graphics is the best-inventoried subsystem, but still has substantial runtime
  ABI and HWC integration risks.
- WLAN path is unresolved and must not be hard-coded from the CNSS module alone.
- Audio, sensors, Bluetooth and graphics are candidate reuse areas, not proven
  Android 10 compatible.
- No HAL has been validated at runtime on Android 10.
- No ROM, boot image or recovery image has been built; nothing was flashed.

## Next implementation gate

Obtain the exact Android 10 source tree/manifest and run build-system checks
for 32-bit-only product support, then complete per-blob ELF dependency mapping.
Only after these checks should real product packages, service rc files and
vendor manifests be enabled.


## Kernel / userspace bitness clarification (verified 2026-12-21)

The exact pinned kernel defconfig was fetched directly from
`moooonje/matisse10wifikx_kernel` at the project baseline. It identifies
Linux/arm64 3.18.14 and contains:

- `CONFIG_ARM64=y` and `CONFIG_64BIT=y`: the kernel is 64-bit ARM.
- `CONFIG_COMPAT=y` and `CONFIG_COMPAT_BINFMT_ELF=y`: 32-bit userspace
  compatibility support is enabled in this defconfig.
- `CONFIG_ANDROID_BINDER_IPC=y` and
  `CONFIG_ANDROID_BINDER_IPC_32BIT=y`: Android binder IPC is enabled with
  the 32-bit binder configuration selected.
- `CONFIG_ASHMEM=y`: the legacy Android ashmem driver is enabled.

This corrects a possible ambiguity in the phrase “32-bit device”: the stock
Android userspace is 32-bit, but the pinned kernel is **64-bit ARM with
32-bit compatibility support**, not a 32-bit kernel.

### Architecture direction (still provisional)

- Keep investigating a 32-bit ARM Android 10 userspace to match the exact
  AVG5 proprietary ELF32 HALs and stock ABI.
- Keep the existing 64-bit ARM kernel architecture; do not rebuild it as
  32-bit.
- Preserve the currently enabled COMPAT, 32-bit binder and ashmem settings
  during initial bring-up unless Android 10 source integration proves a
  specific change is required.
- The LineageOS 17.1 reference device tree for Wingtech WT88047 uses
  `FORCE_32_BIT := true`, demonstrating that a 32-bit-only product
  configuration existed in the LineageOS 17.1 ecosystem. This is a reference
  pattern only, not proof that the SM-T536 product will compile unchanged.
- The exact Android 10 / LineageOS 17.1 manifest and build tree have not yet
  been synced or tested against this device. Therefore no final
  `TARGET_ARCH`, binder, or product makefile settings are declared.

### Build-tree gate still required

1. Pin the exact LineageOS 17.1 manifest revision and confirm the relevant
   build/make source.
2. Verify the 32-bit-only product mechanism (including whether
   `FORCE_32_BIT` is consumed by the selected branch).
3. Create a minimal product/BoardConfig pair with ARM userspace and ARM64
   kernel architecture kept distinct.
4. Run make configuration / product package resolution before attempting a
   full build.
5. Check that the generated system contains the required 32-bit linker,
   zygote, binder and vendor-HAL runtime paths.

The defconfig values are source-level evidence only; they do not establish
that the running tablet currently uses this exact kernel build or that
Android 10 boots with it.


## LineageOS 17.1 build-system source check (2026-12-21)

The following public LineageOS branch files were fetched directly for source
inspection:

- `LineageOS/android`, branch `lineage-17.1`, `default.xml` blob
  `9b7c9e24cd7de730302193856503bd020893a23d`: default project revision is
  `refs/heads/lineage-17.1`; AOSP remote baseline is
  `refs/tags/android-10.0.0_r41`.
- `LineageOS/android_build`, branch `lineage-17.1`, `core/board_config.mk`
  blob `333653cc52717f9f76aabab66446d7364b29abcf`: board configuration
  requires `TARGET_ARCH`; secondary architecture is separately optional.
- `LineageOS/android_build`, `core/combo/TARGET_linux-arm.mk` and
  `TARGET_linux-arm64.mk`: ARM and ARM64 userspace toolchain selections are
  separate build paths.
- `LineageOS/android_device_wingtech_wt88047`, branch `lineage-17.1`,
  `BoardConfig.mk` blob `dacaef071f04b59179496cb2335b56d0525a862e`
  contains `FORCE_32_BIT := true`. This confirms that a 32-bit-only device
  configuration pattern was used in a LineageOS 17.1 device tree.

Important limits:
- The WT88047 is a different Qualcomm device; its board values, partition
  sizes, kernel, blobs and inherited common makefiles are not transferable.
- This source inspection did not fully trace every consumer of
  `FORCE_32_BIT` through the Android 10 build tree. Treat it as a known
  reference pattern, not a confirmed SM-T536 setting.
- The manifest branch points at a moving branch name; a reproducible build
  still requires recording the resolved commit SHAs of all synced projects.
- No complete LineageOS source checkout was synced in this task, and no
  product configuration or make/ninja build was run.

### Candidate architecture split for SM-T536

Subject to build-tree validation, the candidate configuration is:

- Android userspace: ARM 32-bit (`TARGET_ARCH := arm`,
  `TARGET_ARCH_VARIANT := armv7-a-neon` if the CPU feature audit confirms
  NEON support).
- Secondary userspace ABI: initially omit a 64-bit secondary architecture;
  stock AVG5 vendor HAL evidence is ELF32 only.
- Kernel: retain the existing ARM64 kernel source/configuration with
  `CONFIG_COMPAT=y`, `CONFIG_COMPAT_BINFMT_ELF=y`,
  `CONFIG_ANDROID_BINDER_IPC_32BIT=y` and `CONFIG_ASHMEM=y`.
- Do not copy the WT88047's Qualcomm-specific BoardConfig or device packages.

These are candidate values for a future active BoardConfig, not enabled
settings. Confirm CPU features, the branch's 32-bit product mechanism,
vendor linker namespaces, binder device setup and kernel/userspace boot
compatibility before activation.


## CPU architecture evidence from exact-device kernel DTS (2026-12-21)

Fetched exact pinned kernel source:
`moooonje/matisse10wifikx_kernel`, file
`arch/arm64/boot/dts/exynos7870.dtsi`, blob
`c95e18209480aa990471854a4825ba322910a4f6`.

The CPU nodes identify eight logical CPU entries (cpu@0..cpu@3 and
cpu@100..cpu@103), each with compatible strings
`arm,cortex-a53` and `arm,armv8`. This is direct source evidence for
the Cortex-A53 / ARMv8 CPU family on the exact Exynos7870 kernel baseline.

Architecture implication:
- A 32-bit ARMv7-A + NEON userspace is a reasonable candidate for this
  ARMv8 Cortex-A53 CPU, while the kernel remains ARM64.
- This is still a candidate build setting, not runtime proof. Validate
  supported instruction features and toolchain flags in the selected
  LineageOS 17.1 build environment before activating
  `TARGET_ARCH_VARIANT := armv7-a-neon`.
- Do not set the kernel architecture to ARMv7; keep the existing ARM64
  kernel and its 32-bit compatibility support.

No active product makefiles were created or enabled as a result of this
CPU-source inspection.


## LineageOS 17.1 32-bit product configuration evidence (2026-12-21)

Inspected the exact `lineage-17.1` branch files:
- `core/board_config.mk`, blob
  `333653cc52717f9f76aabab66446d7364b29abcf`.
- `target/board/generic/BoardConfig.mk`, blob
  `8624ed72b318f4de68c665e097f16a6c0ca7fe6a`.
- `target/product/core_64_bit.mk`, blob
  `76e2a36a385818b52466f81c9cf967878d3e9778`.
- `target/product/core_64_bit_only.mk`, blob
  `72d30f52bb227c9b781d0cd13cb026a3851ad012`.

Findings:
1. `core/board_config.mk` requires `TARGET_ARCH`, selects the matching
   toolchain combo, and sets `TARGET_IS_64_BIT` when the primary arch ends
   in `64`. A primary `TARGET_ARCH := arm` therefore selects the 32-bit
   ARM target path, not an ARM64 target with a forced 32-bit userspace.
2. The same branch's generic ARM BoardConfig uses
   `TARGET_ARCH := arm`, `TARGET_ARCH_VARIANT := armv7-a-neon`,
   `TARGET_CPU_VARIANT := generic`, `TARGET_CPU_ABI := armeabi-v7a`,
   and `TARGET_CPU_ABI2 := armeabi`. This is a useful build-system
   reference, not a device tree to copy wholesale.
3. `core_64_bit.mk` explicitly enables both 32-bit and 64-bit apps and
   configures `zygote64_32`; that product fragment is not appropriate for
   the proposed 32-bit-only baseline.
4. The inspected core board-config and build files did not define or consume
   `FORCE_32_BIT`; do not rely on it for this target. The 32-bit primary
   architecture should be selected with `TARGET_ARCH := arm`.
5. No `TARGET_2ND_ARCH := arm64` should be introduced for the initial
   ELF32-only AVG5 vendor baseline.

Updated template candidates (still commented and non-buildable):
- `TARGET_ARCH := arm`
- `TARGET_ARCH_VARIANT := armv7-a-neon`
- `TARGET_CPU_VARIANT := generic`
- `TARGET_CPU_ABI := armeabi-v7a`
- `TARGET_CPU_ABI2 := armeabi`
- `TARGET_SUPPORTS_64_BIT_APPS := false`

These are not yet activated. A full synced LineageOS source tree, actual
product config resolution, and toolchain/build validation remain mandatory.


## LineageOS 17.1 architecture make-logic verification — 2026-12-22

A source-level check was made against the selected LineageOS 17.1 branch:
- `build/make/core/board_config.mk` requires `TARGET_ARCH` and optionally
  configures a second architecture only when `TARGET_2ND_ARCH` is set.
- The same file derives 32-bit/64-bit ABI lists from the primary and optional
  secondary architecture. If the primary architecture is 32-bit ARM, the
  primary ABI list is the 32-bit ABI list; no arm64 app ABI is added by
  default.
- `build/make/core/combo/TARGET_linux-arm.mk` supports the ARMv8 core
  family, including Cortex-A53, and the corresponding
  `core/combo/arch/arm/armv8-a.mk` selects AArch32 ARMv8-A/NEON features.
- The manifest's AOSP baseline is Android 10 tag
  `android-10.0.0_r41`, with the LineageOS projects on branch
  `lineage-17.1`.

### Important correction: do not rely on FORCE_32_BIT

The reference WT88047 device tree contains `FORCE_32_BIT := true`, but a
search of the LineageOS 17.1 `android_build` source and LineageOS vendor
configuration did not find a direct consumer for that variable. Its presence
in another device tree is therefore not proof that it selects the target ABI.
Do not use it as the SM-T536 architecture switch.

### Correct test design for SM-T536

The first minimal make-configuration test should use these conceptual
settings, only after the source tree is synced:
- Android userspace: `TARGET_ARCH := arm`
- AArch32 ABI: `armeabi-v7a` / `armeabi`
- Cortex-A53 32-bit code generation: `TARGET_ARCH_VARIANT := armv8-a`,
  `TARGET_CPU_VARIANT := cortex-a53`
- Do not define `TARGET_2ND_ARCH` for the first 32-bit-only test.
- Kernel build architecture remains separate:
  `TARGET_KERNEL_ARCH := arm64`, using the exact T536 kernel source and
  validated defconfig.
- Preserve kernel `CONFIG_COMPAT`, `CONFIG_COMPAT_BINFMT_ELF`,
  `CONFIG_ANDROID_BINDER_IPC_32BIT` and `CONFIG_ASHMEM` from the pinned
  defconfig during initial integration tests.

These are test inputs, not activated device configuration. A product
configuration parse, package resolution, kernel integration and image build
have not yet been run. The source-level make logic supports this split, but
does not guarantee the exact T536 product will compile or boot.
