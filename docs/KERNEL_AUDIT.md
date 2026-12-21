# SM-T536 kernel source audit

Checked: 2026-12-21

## Candidate source

- Repository: https://github.com/moooonje/matisse10wifikx_kernel
- Branch: `primary`
- Audited commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Commit message: `T536KXU1AQF1`
- Commit date: 2022-04-26
- Kernel Makefile reports Linux `3.18.14`.

## Positive evidence

The repository contains files specifically named for the target family:
- `arch/arm64/configs/matisse10wifi_00_defconfig`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi`
- GPIO and battery device-tree include files for the Korean open variant.

The target defconfig enables ARM64, Exynos 7870, Bluetooth/QCA9377, Wi-Fi framework, Samsung audio jack, Mali T83x, Exynos display, USB gadget/MTP, and EXT4. This is useful evidence that the source is related to an Exynos 7870 Samsung tablet/phone platform, but it does not prove that it builds or boots on SM-T536.

The Korean board DTS explicitly describes a “MATISSE10 WIFI KOR” Exynos7870 board. This is a stronger device-family match than generic Exynos7870 source.

## Important warnings

1. The root `.config` is not a trustworthy target configuration. It contains a hard-coded developer toolchain path and generic ARM64 settings. Use the named target defconfig as a research reference, not the root `.config`.
2. The common DTSI has a model string saying “Samsung J7XELTE” even though it is included by the MATISSE10 WIFI board DTS. This inherited label must be investigated; do not assume every common board property is tablet-correct.
3. The Korean board DTS includes battery and GPIO files whose exact hardware revision must be checked against the actual SM-T536.
4. The commit message identifies a firmware build AQF1. It is not proof of compatibility with the previously recorded AVG5 stock firmware or the APF4 stock dump.
5. The kernel is Linux 3.18.14, while the device's actual running kernel and boot image should be read from the exact tablet before selecting a base.
6. The presence of a defconfig and DTS does not establish a working Android 7.1.2 kernel. Android-specific drivers, modules, ramdisk integration, SELinux, boot image format, and toolchain compatibility remain untested.

## Decision

Status: candidate source only; not build-verified, not boot-verified, and not safe to flash.

Do not copy the repository's root `.config` into a build. Do not flash a kernel image built from this source. First compare the board DTS, battery/GPIO includes, kernel config, and kernel version against the exact SM-T536 stock firmware and device information.

## Next checks

- Identify the exact kernel version and build fingerprint on the tablet's stock system.
- Compare stock boot image kernel and DTB/DTBO layout.
- Inspect the complete target defconfig and all MATISSE10 WIFI DTS includes.
- Check the source license and any Samsung proprietary dependencies.
- Only then create an Android 7.1.2-specific kernel build configuration and test build in a host environment.
