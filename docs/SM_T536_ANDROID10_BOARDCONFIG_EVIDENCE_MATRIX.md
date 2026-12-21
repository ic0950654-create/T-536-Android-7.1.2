# SM-T536 Android 10 BoardConfig evidence matrix

Date: 2026-12-21
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Candidate base: LineageOS 17.1 / Android 10
Status: research worksheet only; not an active BoardConfig.mk

## Purpose

Separate values supported by exact SM-T536 evidence from values that only
appear in other Exynos7870 device trees. This prevents accidental copying of
phone/tablet partition sizes, boot offsets, or architecture settings.

## Exact-device evidence

| Setting / fact | Evidence | BoardConfig treatment |
|---|---|---|
| Device codename | Exact SM-T536 project and stock firmware records | Keep product identity matisse10wifikx |
| SoC | Exynos 7870 | TARGET_SOC may be exynos7870 after confirming LOS build-system use |
| Kernel architecture | ARM64 kernel; defconfig enables ARM64 and 32-bit COMPAT/Binder | TARGET_KERNEL_ARCH arm64 is a candidate |
| Stock userspace | AVG5 is 32-bit ARM (armeabi-v7a, armeabi); stock zygote is zygote32 | Preserve 32-bit vendor/HAL compatibility; product ABI still needs full audit |
| CPU | Eight Cortex-A53 cores in exact-device DTS | Hardware supports Cortex-A53; ABI/variant needs build validation |
| Boot page size | Preserved stock boot image page size 2048 | BOARD_KERNEL_PAGESIZE 2048 is a candidate; full mkbootimg args unverified |
| Boot format | Legacy v0-style header with Samsung DTBH v2 and four FDT entries | Requires Samsung DTBH-aware packager; generic separated-DT settings not proven equivalent |
| Kernel placement | Kernel load address 0x10008000; ramdisk address 0x11000000 | Do not infer BOARD_KERNEL_BASE or offsets from load addresses alone |
| Display | 1280x800 | UI metadata only; does not determine density or partition settings |
| Partitions | Stock fstab names SYSTEM/CACHE/USERDATA/EFS/HIDDEN | Do not set image sizes or assume VENDOR/PRODUCT/SUPER |

## Reference-only findings (not transferable)

A public Exynos7870 common BoardConfig uses TARGET_BOARD_PLATFORM exynos5,
TARGET_SOC exynos7870, ARM64 primary plus ARM32 secondary architecture,
Samsung custom boot-image tooling and dtbhtoolExynos. Its boot offsets,
partition sizes, board name, filesystem types and vendor partition settings
belong to other devices and must not be copied without exact SM-T536 proof.

A separate LineageOS 17.1 32-bit product example uses FORCE_32_BIT true,
but it is an unrelated Qualcomm device. This proves a 32-bit-only product
pattern existed, not that it is correct for SM-T536.

## Android 10 32-bit userspace assessment (2026-12-21)

The exact AVG5 system audit identifies the shipped Android userspace and
proprietary graphics modules as 32-bit ARM. The stock init configuration
uses zygote32. The kernel is ARM64 and its defconfig already contains 32-bit
compatibility/Binder support. These facts are compatible: a 64-bit kernel
can run a 32-bit Android userspace.

The inspected LineageOS 17.1 kernel integration makefile contains an explicit
case for KERNEL_ARCH=arm64 with TARGET_ARCH=arm: it adds
CONFIG_ANDROID_BINDER_IPC_32BIT=y to the kernel config. This provides a
specific framework-supported path for a 32-bit userspace on a 64-bit kernel.
It is not proof that the exact SM-T536 kernel build will take this path
unchanged; the actual build integration and resulting .config must be tested.

Two architecture strategies remain distinct:

1. 32-bit primary userspace (TARGET_ARCH=arm) with the ARM64 kernel. This
   most closely matches the stock zygote and known 32-bit vendor blobs.
   LOS 17.1 kernel integration has an explicit 32-bit Binder path. It may
   limit 64-bit-only Android apps and requires validation of the complete
   Android 10 product configuration and every required vendor executable.
2. ARM64 primary plus ARM32 secondary userspace. This can support both app
   ABIs, but does not automatically make 32-bit-only vendor services,
   graphics HALs, or proprietary dependencies compatible. Binder mode,
   service bitness and every required library/executable must be reconciled.

Provisional engineering preference: test strategy 1 first because the
verified stock proprietary baseline and zygote are 32-bit. Do not activate
it yet. Do not add FORCE_32_BIT or final ABI variables until the full
proprietary ELF inventory, Android 10 build-system behavior, and Binder
configuration are checked together. The CPU's Cortex-A53 capability alone
does not decide the Android userspace ABI.

## Vendor binary inventory completeness

Confirmed examples include ELF32 ARM gralloc and HWC-related stock graphics
components. The retained system audit also records module/firmware paths,
but it is not a complete executable-by-executable inventory of every
proprietary vendor binary, service, ELF dependency, and Android 10 HAL
interface. In particular, the available summary does not prove that every
required vendor executable is 32-bit or that all dependencies are present.
Therefore the 32-bit primary strategy remains a provisional test direction,
not a finalized ABI decision.

## Candidate settings: deliberately unresolved

Keep these unset/commented until proven:
- TARGET_ARCH, TARGET_ARCH_VARIANT, TARGET_CPU_ABI, TARGET_CPU_ABI2
- TARGET_2ND_ARCH and all secondary ABI variables
- TARGET_BOARD_PLATFORM, TARGET_BOOTLOADER_BOARD_NAME, TARGET_BOARD_SUFFIX
- TARGET_USES_64_BIT_BINDER
- BOARD_KERNEL_BASE, kernel/ramdisk/tags offsets, cmdline
- BOARD_CUSTOM_BOOTIMG, BOARD_CUSTOM_BOOTIMG_MK, TARGET_CUSTOM_DTBTOOL
- BOARD_KERNEL_SEPARATED_DT, BOARD_KERNEL_SEPARATED_DTBO
- all boot/recovery/system/cache/userdata/vendor partition sizes
- TARGET_COPY_OUT_VENDOR, VNDK and vendor image settings
- filesystem, AVB, system-as-root and first-stage mount variables

The ARM64 kernel does not require 64-bit Android userspace. Stock userspace
is 32-bit; 32-bit-only and mixed-architecture products have different
linker, Binder, vendor and HAL implications. Choose only after the full
AVG5 ELF/HAL inventory and exact LineageOS 17.1 build-system validation.

## Recommended next verification steps

1. Inspect the exact LineageOS 17.1 build tree and resolve architecture variables.
2. Finish exact AVG5 vendor ELF inventory: ELF class, ABI, dependencies, services and HAL interfaces.
3. Compare the stock boot header and Samsung DTBH structure with a Samsung Exynos packager; test preservation of all four DTB entries using host-side data only.
4. Obtain exact SM-T536 PIT/partition geometry before setting image sizes.
5. Only then create active BoardConfig.mk; keep the existing .template unchanged until then.

## Current result

No active BoardConfig was created. This step produced an evidence matrix
and unresolved-setting list only. No Android build was run and no tablet
partition, bootloader, recovery or firmware was changed.


## New exact AVG5 ELF/module evidence (2026-12-21)

The downloaded stock audit's ELF metadata now supplies direct dependency lists for the primary audio, graphics, sensors and Bluetooth modules. In particular, the 32-bit ARM audio HAL depends on tinyalsa/tinycompress, audioroute, Samsung post/pre-processing, NXP preprocessing and Samsung RIL-related libraries; gralloc depends on libion; HWC depends on the Exynos display/MPP/HWC library family. These dependencies make a single-file blob copy insufficient and reinforce the need for a complete dependency-closure review.

The stock 64-bit `qca_cld_wlan.ko` reports vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64` and contains SDIO alias `sdio:c*v0271d0701*`. Thus the previously recorded `0271:0701` observation matches an alias explicitly supported by the stock CLD module. This narrows the source-level WLAN discrepancy but does not prove which driver is active on the physical tablet or that the module matches the Android 10 kernel build.

ABI decision remains unchanged: 32-bit primary Android userspace is the first strategy worth testing, not a final selection. The exact stock ELF dependency closure and Android 10 linker/VNDK/HAL compatibility still need to be tested against a pinned LineageOS 17.1 source tree. Do not activate architecture or vendor variables yet.


## Android 10 reference-tree comparison update — 2026-12-21

Inspected the LineageOS 17.1 SM-T580 (gtaxlwifi) BoardConfig/product files as a same-SoC Android 10-era comparison. The source is useful for platform conventions but not a drop-in target.

### Transferable platform patterns (comparison only)

- Exynos7870 platform is named `exynos5` in that tree, with `TARGET_SOC := exynos7870` and `universal7870` bootloader board name. Keep the SM-T536 target's existing verified exact-device naming under review; don't copy product identity fields.
- It uses ARM64 primary userspace plus ARM32 secondary userspace, with 64-bit Binder. That differs from the SM-T536 AVG5 stock evidence, which shows 32-bit-only userspace HAL binaries. Our current candidate remains ARM32 primary, no secondary ABI until the full Android 10 product/vendor dependency graph proves otherwise.
- It uses a legacy Samsung boot flow with 2048-byte pages, separated DT and `dtbhtoolExynos`. This corroborates the family-level DTBH tooling direction, but SM-T536 boot offsets/base and packaging must come from its own preserved boot image and bootloader evidence.
- It uses legacy HWC1-era Samsung graphics and Samsung audio/HAL packaging patterns. The package names and HIDL versions are not automatically portable to SM-T536 AVG5.
- It has a large proprietary inventory (129 non-comment entries in the inspected manifest). This reinforces that copying a few HAL .so files is insufficient; the exact T536 blob closure must be extracted and hashed from its own stock firmware.

### Explicitly rejected as SM-T536 values

Do NOT copy the T580 partition sizes (boot 32 MiB, recovery ~38 MiB, system ~3.07 GB, userdata 10 GiB, cache 200 MiB), filesystem support, Wi-Fi module path/name, Bluetooth Qualcomm settings, HIDL package list, vendor copy-out arrangement, or product fingerprint. They are specific to the T580 tree and are not verified for the T536.

### PIT lead found — not yet verified

Public file indexes list a model-specific PIT filename for SM-T536:
`MATISSE10WIFI_KOR_OPEN.pit`.
This is a search lead only. No binary was downloaded, parsed, or authenticated in this step. It must not be treated as a verified PIT or used to set partition sizes until the file's PIT header/device identity, partition table, source provenance, and consistency with the exact AVG5 stock firmware are independently checked. Do not use a PIT from SM-T530/T535 or another region/model as a substitute.

### Outcome

The Android 10 comparison matrix is now clearer, but no active BoardConfig or product file has been enabled. The Android 10 device tree remains a non-buildable research scaffold.


### Stronger PIT provenance lead — exact Korean SM-T536 package identified

A public archive listing for the Korean SM-T536 KOO firmware package
`T536KXU1APD1_KOO1APD1` explicitly lists
`MATISSE10WIFI_KOR_OPEN.pit` inside the archive, alongside AP/BL/CSC
packages. The archive is dated 2016-05-03 and is access-controlled; the
PIT bytes were not obtained or parsed. This is a stronger provenance lead
than a generic model-index listing because it ties the PIT filename to a
Korean SM-T536 KOO stock firmware package.

The target stock baseline is the later official Samsung KOO build
T536KXU1AVG5 (Android 6.0.1, published 2022-07-18). The older APD1 PIT
must still be checked against AVG5 and the device's actual partition
layout before using any sizes. It is not yet verified and must not be used
for repartitioning or image-size settings.

Sources:
- Service GSM archive inventory: `T536KXU1APD1_KOO1APD1.zip` lists AP,
  BL, CSC and `MATISSE10WIFI_KOR_OPEN.pit`; access requires paid membership.
- Samsung's official SM-T536 KOO update page confirms AVG5 as Android 6.0.1
  and gives its release date as 2022-07-18.

Next safe action is to obtain the PIT bytes from a trusted copy of the
matching Korean stock package and parse them offline, then compare every
partition identifier and capacity with the preserved AVG5 images and
by-name block map. No download or device operation was performed here.
