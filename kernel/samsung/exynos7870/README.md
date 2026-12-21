# SM-T536 kernel source candidate

This directory tracks the upstream source reference; it does not contain a copied kernel tree yet.

## Pinned source

- Repository: https://github.com/moooonje/matisse10wifikx_kernel
- Branch at audit: `primary`
- Commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Commit message: `T536KXU1AQF1`
- Commit date: 2022-04-26
- Kernel version from Makefile: Linux 3.18.14
- Device defconfig: `arch/arm64/configs/matisse10wifi_00_defconfig`
- Korea board DTS candidate: `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`

## Status

Candidate only. No kernel has been built by this project. No boot image is produced here.

## Required validation before use

1. Compare board revision and DTB from the exact SM-T536 stock firmware.
2. Confirm this source corresponds to the device's current bootloader and stock kernel baseline.
3. Select a reproducible Android-compatible cross toolchain; remove the upstream developer's absolute local toolchain path from build instructions by overriding it explicitly.
4. Build in a clean host environment and record toolchain versions, config, logs, and output hashes.
5. Verify modules, firmware dependencies, SELinux interactions, and boot image layout.
6. Keep a verified stock restore image and plan.

Do not flash a kernel built from this candidate until all checks pass and an experienced adult supervises device testing.


## Review status

The source candidate is external and is not copied into this repository. Its audited commit is not built or validated against the exact SM-T536 stock boot image. The candidate Makefile reports Linux 3.18.14; the target-looking config is `arch/arm64/configs/matisse10wifi_00_defconfig`, and the Korean board DTS is `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`.

Do not copy the root `.config`: it contains a hard-coded developer toolchain path. Verify the target defconfig and every included DTS file first. The common DTSI contains inherited J7XELTE naming that requires review. Preserve the upstream GPL license and copyright notices if the source is later integrated.

Status: candidate only; not built, not boot-tested, and not approved for flashing. See `docs/KERNEL_AUDIT.md`.