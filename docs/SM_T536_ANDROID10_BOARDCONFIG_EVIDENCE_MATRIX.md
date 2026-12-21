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
| Stock userspace | AVG5 is 32-bit ARM (armeabi-v7a, armeabi) | Product must support 32-bit vendor/HAL; primary/secondary architecture not locked |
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

## Candidate settings: deliberately unresolved

Keep these unset/commented until proven:
- TARGET_ARCH, TARGET_ARCH_VARIANT, TARGET_CPU_ABI, TARGET_CPU_ABI2, FORCE_32_BIT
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