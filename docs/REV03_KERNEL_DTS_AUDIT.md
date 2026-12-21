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


## AVG5 stock rev03 FDT binary comparison — 2026-12-21

The preserved AVG5 stock `boot.img` was parsed on the host. The DTBH rev03 allocation begins at boot-image offset 16,887,808 + 346,112; the embedded FDT has magic `0xd00dfeed` and declared totalsize 113,418 bytes. The extracted rev03 FDT contains 589 nodes and 4,044 properties in the parser used for this focused inspection.

The following high-value properties were compared directly with the pinned rev03 DTS and its includes:

| Item | Pinned rev03 source | AVG5 rev03 binary FDT | Result |
| --- | --- | --- | --- |
| Root model | MATISSE10 WIFI KOR rev03 / Exynos7870 | Same | Match |
| Root compatible | MATISSE10 WIFI KOR OPEN 03; samsung,exynos7870 | Same | Match |
| `model_info-hw_rev` | 3 | 3 | Match |
| `model_info-hw_rev_end` | 255 | 255 | Match |
| Touchscreen | `stm,fts_touch`, I²C 0x49 | Same at `/i2c@13840000/touchscreen@49` | Match |
| SM5703 MFD | `siliconmitus,sm5703mfd`, I²C 0x49 | Same at `/i2c@13870000/sm5703-mfd@49` | Match |
| Fuel gauge | `samsung,sm5703-fuelgauge`, I²C 0x71 | Same at `/i2c@13830000/sm5703-fuelgauge@71` | Match |
| K2HH accelerometer | `k2hh-i2c`, I²C 0x1d | Same | Match |
| Battery node | `samsung,sec-battery` | Same, status okay | Match |
| Accelerometer interrupt pinctrl | `gpa2-3`, property `samsung,pins-function = <0xf>` | Same | Match |

### Important correction: the unusual pinctrl property is present in stock

The rev03 source's `acc_int` node uses `samsung,pins-function` (plural) rather than `samsung,pin-function`. The AVG5 stock rev03 binary FDT contains that same plural property on the same node. Therefore this is **not evidence of a source typo**; it is a vendor-specific property preserved in the stock binary. Do not "fix" it to the singular spelling without tracing the exact Samsung pinctrl driver implementation. The earlier audit's wording that called it a possible typo is superseded by this binary comparison.

### Confirmed inherited boot argument

The stock rev03 FDT `/chosen/bootargs` includes `androidboot.selinux=disabled`, matching the common DTS. This is a stock Android 6.0.1 boot configuration only. It must not be copied blindly into the Android 7.1.2 port; SELinux policy and enforcing behavior need a deliberate porting plan.

### Limits of this comparison

This is a focused property comparison, not a full semantic comparison of every node/property and not a dtc source round-trip. The FDT was parsed with a small read-only structure parser; no FDT was modified. Some property encodings and vendor binding semantics still require driver-source review. No kernel build, boot test, or flashing was performed.


### Follow-up: exact Samsung pinctrl driver handling of the plural property

The pinned kernel source was searched, including `drivers/pinctrl/samsung/pinctrl-samsung.c`. The driver reads **`samsung,pin-function`** (singular) in:
- `samsung_dt_subnode_to_map()`
- `samsung_pinctrl_create_function()`
- the function-node counting logic.

No read of `samsung,pins-function` (plural) was found in the Samsung pinctrl driver source. The rev03 `acc_int` node in the source DTS and stock binary both use the plural spelling. Consequently, the property is present in stock but appears not to be consumed as the function selector by this pinned driver. The node's other properties (such as `samsung,pins`, `samsung,pin-pud`, and `samsung,pin-drv`) are separate and may still be parsed through the config path.

This is now classified as a **stock source/driver binding inconsistency requiring targeted investigation**, not as a confirmed harmless vendor-specific property and not as a confirmed typo. Before changing it, inspect the exact call path and boot-time pinctrl logs, then compare runtime behavior and the stock binary. A future Android 7.1.2 port should preserve the stock baseline until a controlled, source-supported correction is proven. Do not make an isolated DTS spelling change as part of this research stage.
