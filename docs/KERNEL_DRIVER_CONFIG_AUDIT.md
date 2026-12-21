# SM-T536 Android 7.1.2 kernel driver/config audit

Checked: 2026-12-21

## Scope and source pin

This is a read-only review of the exact-device kernel candidate:

- Repository: `moooonje/matisse10wifikx_kernel`
- Commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Kernel: Linux 3.18.14
- Config reviewed: `arch/arm64/configs/matisse10wifi_00_defconfig`
- Device target: Samsung SM-T536 / `matisse10wifikx`
- Revision evidence: the tablet's currently selected device tree reports `model_info-hw_rev = 3`; this is not an independent physical PCB measurement.

No kernel source was modified, no configuration was changed, and no build or flash was performed.

## Positive configuration evidence

The target defconfig contains the following relevant selections:

| Area | Enabled settings | Interpretation / remaining check |
| --- | --- | --- |
| SoC / CPU | `CONFIG_ARCH_EXYNOS=y`, `CONFIG_SOC_EXYNOS7870=y`, `CONFIG_ARM64_4K_PAGES=y` | Correct SoC family and 4 KiB kernel page configuration are present. Still requires a successful build and boot-layout validation. |
| Android compatibility | `CONFIG_COMPAT=y`, Binder IPC, 32-bit Binder, Android logger, low-memory killer | Supports legacy Android kernel interfaces; exact Android 7.1.2 userspace integration remains untested. |
| Touch | `CONFIG_TOUCHSCREEN_FTS7=y`, `CONFIG_TOUCHSCREEN_ATMEL_MXT1664=y` | Both driver families are enabled. The currently selected rev03 DTB uses the STM FTS controller at I2C 0x49; Atmel maXTouch is associated with the rev00 DT. Confirm driver match tables, firmware files and input behavior before deciding whether both are needed. |
| Wi-Fi / Bluetooth | `CONFIG_WLAN=y`, `CONFIG_QCOM_WIFI=y`, `CONFIG_CNSS_SDIO=m`, `CONFIG_WCNSS_MEM_PRE_ALLOC=y`, `CONFIG_BT_QCA9377=y` | QCA SDIO Wi-Fi support is selected and CNSS is a loadable module. Bluetooth QCA9377 support is selected. The correct firmware/NVRAM, module dependency order, permissions and vendor HAL must still be supplied and tested. |
| Charging / fuel gauge | `CONFIG_MFD_SM5703=y`, `CONFIG_REGULATOR_SM5703=y`, `CONFIG_BATTERY_SAMSUNG=y`, `CONFIG_FUELGAUGE_SM5703=y`, `CONFIG_CHARGER_SM5703=y` | Matches the SM5703 battery/charger family described by the rev03 board DTS. Battery calibration, thermal limits, charging policy and sysfs integration remain unvalidated. |
| Sensors | `CONFIG_SENSORS_K2HH=y` | K2HH sensor driver is selected; verify all other DTB sensor compatibles against actual driver registrations and Android sensor HAL. |
| Camera / media | Exynos video, scaler, MFC, FIMC-IS2, `CAMERA_MATISSE10`, SR544 and SR259 CIS objects | Device-family camera selections exist. This does not prove the physical sensor modules, camera firmware, ISP tuning data or Android camera HAL are compatible. |
| Display / GPU | Exynos DECON 7870, Mali T83x / R7P0 options | Relevant display and GPU kernel options are present. Matching userspace EGL/GLES blobs, panel configuration, memory allocator and display HAL are still required. |
| Audio | Samsung Exynos audio path with RT5659 codec | The selected codec family matches the common DTS clues. Mixer paths, firmware and audio HAL still need validation. |
| Storage | MMC, DesignWare MMC and Exynos host support; EXT4 enabled | Core eMMC and EXT4 support is selected. Exact partition map, encryption, filesystem flags and fstab compatibility remain unknown. |
| USB | Android gadget, Samsung composite/MTP, DWC3 Exynos support | USB gadget/MTP support is selected. USB role/OTG and host behavior need exact board and runtime validation. |
| Security | SELinux enabled and default security is SELinux | Good starting point at kernel-config level, but the board DTS bootargs include `androidboot.selinux=disabled`. That bootarg must not be carried into the Android 7.1.2 port. Enforcing policy and labels must be built and tested. |

## Important findings and risks

1. **This is a vendor Samsung defconfig, not a ready-made LineageOS 14.1 configuration.** It is a useful hardware-driver baseline only. Android 7.1.2 compatibility, kernel API expectations and vendor interfaces are not proven.
2. **Wi-Fi requires a module package.** `CONFIG_CNSS_SDIO=m` means the module must be built for the exact kernel, included in the correct ramdisk/system location, and loaded with its dependencies. The stock ramdisk inventory previously showed `cnss_sdio.ko`, but that alone does not prove this candidate module is ABI-compatible with the stock vendor firmware.
3. **Touchscreen config includes two driver families.** For the selected rev03 device tree, STM FTS7 is the relevant candidate. The Atmel driver is also enabled, likely for another board revision. Do not remove it until the source's revision strategy and all board variants are settled.
4. **SELinux sources conflict unless reconciled.** The config selects SELinux, while the board DTS bootargs explicitly disable it. The port must use enforcing SELinux and a device-specific policy; do not solve denials by globally disabling SELinux.
5. **Camera and GPU are especially dependent on matching proprietary userspace.** Kernel options alone do not provide the camera tuning, ISP firmware, Mali userspace libraries or Android HALs.
6. **The config is ARM64 with 4 KiB pages.** The previously inspected stock ramdisk uses a 32-bit zygote. ARM64 kernel plus 32-bit userspace is possible, but the final userspace ABI and vendor ELF classes must be confirmed.
7. **A selected Kconfig symbol is not proof of a working driver.** Driver source, Kconfig dependencies, module outputs, firmware assets, device-tree bindings, boot logs and runtime tests still need review.
8. **Do not use the upstream root `.config`.** Continue to treat the named target defconfig as the starting reference; the upstream Makefile also has a non-portable developer toolchain path.

## Readiness result

- Exact-device driver coverage in the defconfig: **promising candidate evidence**.
- Kernel configuration ready for Android 7.1.2: **not yet**.
- Kernel compile verified: **no**.
- Kernel boot verified on SM-T536: **no**.
- Flashable kernel or ROM produced: **no**.
- Safe to flash: **no**.

## Next host-side checks

1. Audit Kconfig dependencies and actual source files for the rev03-critical drivers: STM FTS7, CNSS SDIO/QCA9377, SM5703 fuel gauge/charger, K2HH, RT5659, Exynos DECON and Mali.
2. Compare the kernel's module list and firmware requests with the exact AVG5 stock ramdisk/system assets.
3. Build a controlled config delta for Android 7.1.2 without changing the upstream baseline; document each added/removed symbol and its reason.
4. Validate the pinned source with a reproducible toolchain in a clean CI environment, then inspect build outputs. A successful compile is not a boot test.
5. Keep all tablet-side testing and any eventual flashing behind the remaining boot image, partition, restore and adult-supervision gates.

## References

- Exact-device source: https://github.com/moooonje/matisse10wifikx_kernel/tree/0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Defconfig: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/configs/matisse10wifi_00_defconfig
- Previous kernel source audit: [KERNEL_AUDIT.md](KERNEL_AUDIT.md)
- Build gates: [BUILD_READINESS.md](BUILD_READINESS.md)
