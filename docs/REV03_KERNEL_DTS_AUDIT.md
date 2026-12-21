# SM-T536 rev03 kernel DTS audit

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / MATISSE10 WIFI KOR  
Source repository: `moooonje/matisse10wifikx_kernel`  
Pinned commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Scope

This is a source-level review of the rev03 board DTS and its directly included board files. It is not a device-tree compile, kernel build, stock-binary exhaustive comparison, or boot test.

## Current device evidence

The running tablet exposed `/proc/device-tree/model_info-hw_rev`. The property was four bytes, and `toybox od -An -t u4` returned `50331648`. On the little-endian ARM64 device this corresponds to raw device-tree bytes `00 00 00 03`, so the **currently selected DTB reports revision 3 (rev03)**.

This is strong evidence for selecting the rev03 DTB as the working candidate. It is not an independent physical PCB measurement; the selected DTB is reporting its own embedded property. Physical board revision remains to be independently cross-checked if possible.

## Exact rev03 DTS includes

The pinned source file `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_03.dts` declares:
- model: `Samsung MATISSE10 WIFI KOR rev03 board based on Exynos7870`
- `model_info-chip = <7870>`
- `model_info-hw_rev = <3>`
- `model_info-hw_rev_end = <255>`
- compatible strings for MATISSE10 WIFI KOR OPEN 03 and Exynos7870.

Notable include detail: this rev03 DTS includes **`exynos7870-matisse10wifi_kor_open_gpio_02.dtsi`** and **`exynos7870-matisse10wifi_kor_open_battery_00.dtsi`**, rather than files named gpio_03/battery_03. These are the exact includes declared by the pinned source and must not be replaced based on filename assumptions.

The GPIO include was confirmed to contain pin-state configuration and board signals including HW_REV0..HW_REV3, WLAN, Bluetooth, LCD, touch-enable and camera-related pins. It also includes the common GPIO configuration macros file. The battery include defines SM5703 fuel-gauge/battery parameters and charger-related configuration. Their use by the rev03 DTS is direct source evidence, not proof that every electrical value is correct for the physical tablet.

## Touchscreen and other device nodes

The rev03 DTS includes the common MATISSE10 WIFI DTSI. The previously inspected common DTSI defines the STM FTS touchscreen node used by rev01–03 at I²C address 0x49; rev00 instead selects Atmel maXTouch at 0x4a and disables the common STM FTS node.

The rev03 DTS also defines or enables board-level configuration for:
- SM5703 MFD / charger-related devices and regulators;
- sensor I²C configuration and K2HH accelerometer node;
- S2MPU05 PMIC and regulator rails;
- Realtek RT5659 audio codec and Samsung audio routing;
- QCA CNSS SDIO WLAN and QCA6174 Bluetooth;
- fixed touch-enable regulator and GPS node.

These nodes identify required driver and firmware audit targets. They do not establish that Android 7.1.2 userspace HALs or firmware blobs are available or compatible.

## Issues requiring follow-up

1. **Inherited model string:** the common DTSI sets `model = "Samsung J7XELTE board based on Exynos7870"`, while the rev03 board DTS overrides the root model. Confirm the final compiled DTB has the intended rev03 root model and compatible strings.
2. **SELinux bootargs:** the common DTSI includes `androidboot.selinux=disabled`. Do not carry this into an Android 7.1.2 port. A device-specific enforcing policy is required.
3. **GPIO include naming:** rev03 deliberately includes the gpio_02 file in this source snapshot. Verify this against the extracted AVG5 rev03 FDT and do not rename or substitute it without binary/source comparison.
4. **Battery include naming:** rev03 includes battery_00. Validate the battery calibration and SM5703 configuration against stock behavior before reuse.
5. **Driver/config dependencies:** map every compatible string and node to a driver enabled in the defconfig, then identify firmware and userspace HAL dependencies.
6. **DTS source typo candidate:** the rev03 DTS contains an `acc_int` pinctrl property written as `samsung,pins-function` rather than the commonly used `samsung,pin-function`. Treat this as a source anomaly to compare against the stock rev03 FDT and pinctrl binding/driver before editing; do not silently correct it.
7. **Full validation absent:** no dtc compile/decompile round-trip, exhaustive source-to-stock-FDT comparison, kernel compile, or boot test has been completed.

## Decision

- Working DTB candidate: **AVG5 rev03**.
- Source board file: **Korean MATISSE10 WIFI rev03 DTS** at the pinned commit above.
- Its GPIO include is gpio_02 and battery include is battery_00 in this source revision.
- Status: source-reviewed only; no build or boot validation.
- No boot image, recovery image, ROM ZIP, or other flashable artifact has been created or installed.

## Safe next engineering step

Perform a host-side, read-only comparison of the extracted AVG5 rev03 FDT against the pinned rev03 DTS and its included GPIO/battery/common files. Then build a compatible device-tree compiler environment and validate syntax/bindings. Do not write to the tablet or flash a candidate DTB.
