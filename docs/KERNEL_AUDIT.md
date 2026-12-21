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


## 7. Defconfig and device-tree inspection — 2026-12-21

Files inspected from `moooonje/matisse10wifikx_kernel` branch `primary`:
- `arch/arm64/configs/matisse10wifi_00_defconfig`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi`
- top-level `Makefile`

### Confirmed source facts
- Defconfig explicitly sets `CONFIG_ARM64=y`, `CONFIG_64BIT=y`, `CONFIG_ARCH_EXYNOS=y`, and `CONFIG_SOC_EXYNOS7870=y`.
- Korean board DTS describes a Samsung MATISSE10 WIFI KOR rev00 board based on Exynos7870.
- The board DTS sets `model_info-hw_rev = <0>` and `model_info-hw_rev_end = <0>`; this must be checked against the actual tablet revision.
- The common DTSI touchscreen node labels the project `matisse`, `T536` and declares maximum coordinates 1280x800. This is a useful exact-device clue, not proof every touch-panel revision is identical.
- The common DTSI top-level model string says `Samsung J7XELTE board based on Exynos7870`, which is inconsistent with the tablet-specific Korean board DTS. The final DT should resolve the inherited model/compatible metadata explicitly after comparing stock DTB data.
- The common DTSI bootargs contain `androidboot.selinux=disabled`. Do not carry this into an Android 7.1.2 port. SELinux should remain enforcing; required policy issues must be fixed rather than disabling the security layer.
- The top-level Makefile hardcodes a developer-local cross compiler path under `/home/sunny/`. This is not portable and must be overridden or patched in a reproducible build environment.
- The device DTS includes additional GPIO and battery DTSI files; those and all transitive includes still need full validation.

### Architecture interpretation
The kernel defconfig is 64-bit ARM64. The previously reviewed stock dump README lists 32-bit userspace ABIs (`armeabi-v7a,armeabi`). These facts can coexist: ARM64 kernels can support 32-bit userspace. Do not switch the Android userspace to 64-bit just because the kernel is ARM64. Confirm the exact stock framework/vendor ELF classes and boot image first.

### Engineering decision
The kernel is a stronger device-specific source candidate, but still unbuilt and unverified. Do not turn this defconfig or DTS into a flashable image. Remaining blockers include hardware revision confirmation, full DTS include audit, stock DTB/boot image comparison, compiler/toolchain validation, and a reproducible host build.


## Additional exact-source inspection (2026-12-21)

Pinned source: `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

The Korean board DTS was read directly from the pinned source. It includes:
- `exynos7870-matisse10wifi_common.dtsi`
- `modem-ss315ap-pdata.dtsi`
- `exynos7870-matisse10wifi_kor_open_gpio_00.dtsi`
- `exynos7870-matisse10wifi_kor_open_battery_00.dtsi`

The common DTSI further includes the Exynos7870 SoC and 2000MB reserved-memory definitions. The collection workflow must preserve the entire source tree and all transitive DTSI files, not only the top-level board DTS.

Newly confirmed source details:
- Top-level Korean DTS says `Samsung MATISSE10 WIFI KOR rev00 board based on Exynos7870`, hardware revision range 0..0.
- It also has an old header comment referring to a UNIVERSAL8890 board; that comment is inconsistent and must not be treated as the actual SoC identity.
- Common DTSI model string says `Samsung J7XELTE board based on Exynos7870`, despite being included by the T536-specific Korean DTS.
- Common DTSI bootargs explicitly contain `androidboot.selinux=disabled`. This is unsafe to carry forward; future Android 7 work must use enforcing SELinux and build policy for this device.
- Common DTSI defines a 1280x800 touchscreen node and project strings `matisse`, `T536`, which are useful T536 clues but still need confirmation against the actual tablet.
- Top-level DTS refers to modem platform data and separate GPIO/battery DTSI files; all those files and their referenced drivers must be audited before a kernel build.

The J7 2017 CM-14.1 reference BoardConfig was also read directly. It reports ARM 32-bit userspace with an ARM64 kernel, 2 KiB boot page size, separate DTB, J7-specific partition sizes and permissive SELinux. These are **J7-only reference values** and must not be copied to T536. The permissive SELinux setting must not be adopted.

No boot header, partition geometry, exact device revision, or flashable image is validated by this source inspection.


## Defconfig feature inventory from downloaded exact-device source (2026-12-21)

The pinned `matisse10wifi_00_defconfig` was inspected from the downloaded source archive (not inferred from a different Exynos device). Confirmed settings include:

- ARM64 kernel, 4 KiB page configuration (`CONFIG_ARM64_4K_PAGES=y`).
- Android Binder IPC with 32-bit Binder compatibility enabled.
- SELinux enabled and selected as the default security module in this defconfig (`CONFIG_DEFAULT_SECURITY_SELINUX=y`). This does not override the separate DTS bootarg that explicitly disables SELinux; both sources must be reconciled before building.
- QCA9377 Bluetooth support enabled.
- FTS7 and Atmel mXT1664 touchscreen drivers enabled.
- Matisse10 camera platform selection enabled; SR544 and SR259 camera CIS objects selected.
- Mali T83x / R7P0 GPU driver options enabled.
- Exynos7870 display, media, MFC, camera, and DECON-related options are present.

These are kernel configuration selections, not proof that the corresponding physical components on every T536 revision match. Camera sensor IDs, touch controller, Wi-Fi chipset, Bluetooth firmware, display panel, GPU userspace blobs, and vendor HAL compatibility still require exact stock firmware / device confirmation.

The defconfig is a Samsung vendor kernel configuration. It is not yet a LineageOS 14.1-ready kernel configuration. A port will need a controlled config diff, toolchain compatibility check, SELinux bootarg correction, and successful compile/boot validation.


## Built Image.gz inspection and stock CLD module vermagic comparison (2026-12-21)

The successful kernel build artifact (GitHub Actions artifact ID `17430943867`) was downloaded and inspected. Unlike the small summary-only artifact from an earlier run, this 5.82 MB artifact contains the actual `out/arch/arm64/boot/Image.gz` (5,826,543 bytes), build log and summary. The image SHA-256 is `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.

Embedded kernel strings identify the built kernel as:
```
Linux version 3.18.14-g0b788fd1-dirty ... #1 SMP PREEMPT Mon Dec 21 11:12:05 UTC 2026
3.18.14-g0b788fd1-dirty SMP preempt mod_unload modversions aarch64
```

The exact stock AVG5 `qca_cld_wlan.ko` metadata reports vermagic:
```
3.18.14-11698733 SMP preempt mod_unload modversions aarch64
```

**Result: the stock CLD module is not directly load-compatible with this baseline kernel build as-is.** The release strings differ (`-11698733` vs `-g0b788fd1-dirty`). Both advertise AArch64 and modversions, but matching architecture/config flags do not erase the vermagic release mismatch. The stock module must not be copied and assumed loadable. A matching CLD source/module rebuild or a deliberately validated kernel release/config compatibility route is required. The current build artifact contains Image.gz only; it does not contain the rebuilt `qca_cld_wlan.ko`, a complete modules tree, or an Android 10 boot image.

This is a useful negative compatibility result, not a boot test. No module was loaded and no tablet was modified.
