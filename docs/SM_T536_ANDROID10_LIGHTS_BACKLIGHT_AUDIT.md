# SM-T536 Android 10 — Lights and Display Backlight Source Audit

Date: 2026-12-22  
Target: SM-T536 / matisse10wifikx / Exynos7870  
Kernel source: `moooonje/matisse10wifikx_kernel`, pinned commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Result

**CLOSED (hardware/source research for display backlight path). Android 10 Lights HAL implementation remains NOT STARTED. Notification/status LED hardware is not established.**

## Exact-device DTS evidence

The shared exact-device DTSI `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi` declares:
- Exynos DECON framebuffer at 1280x800.
- DSIM panel `ili101al06`.
- Panel PWM pinctrl on GPC0-1.
- `pwm0` node with `backlihgt_led_driver = "ktd3156b"`, enabled status, PWM id 0, 500000 ns period, and duty bounds.
- The panel node references `pwm0`.

The four Korean board DTS files share this panel/backlight definition through the common DTSI. This is source evidence for a PWM-controlled display backlight path and identifies KTD3156B as the declared backlight LED driver.

## Pinned kernel defconfig evidence

The exact-device defconfig enables:
- `CONFIG_EXYNOS_LCD_PWM_BACKLIGHT=y`
- `CONFIG_BACKLIGHT_LCD_SUPPORT=y`
- `CONFIG_LCD_CLASS_DEVICE=y`
- `CONFIG_BACKLIGHT_CLASS_DEVICE=y`
- `CONFIG_BACKLIGHT_GENERIC=y`
- `CONFIG_PWM=y`
- `CONFIG_PWM_SYSFS=y`
- `CONFIG_PWM_SAMSUNG=y`
- `CONFIG_LEDS_CLASS=y`

It disables generic `CONFIG_BACKLIGHT_PWM` and the listed unrelated standalone LED controller drivers. This means the product-specific Exynos LCD PWM backlight path is the supported source candidate; do not enable a generic PWM or unrelated I2C LED driver by assumption.

## Android 10 integration implications

- The previous conclusion that no target-specific light-related kernel path was identified was too broad. The display backlight PWM path is present in the exact-device DTS and defconfig.
- Android 10 still needs a target Lights HAL/provider (or a verified compatible legacy-HAL wrapper) that controls the actual kernel backlight interface and exposes only capabilities that exist.
- Do not use `lights.goldfish.so` as a real-device provider.
- No notification LED node/controller was found in the reviewed four board DTS files and common DTSI. This is not proof that no indicator exists elsewhere in the complete stock image or hardware; no notification LED should be promised or configured without further evidence.
- The exact runtime sysfs path, permissions/SELinux labels, brightness scale, minimum/maximum behavior, and display blank/unblank sequencing have not been validated. These require complete stock payload evidence and later controlled runtime validation.

## Scope and safety

No kernel config, DTS, device tree, HAL, init, VINTF, SELinux or product file was changed. No build, flash or device test was performed. This is a source-level research closure only.

## Source files inspected

- `arch/arm64/boot/dts/exynos7870-matisse10wifi_common.dtsi`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_01.dts`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_02.dts`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_03.dts`
- `arch/arm64/configs/matisse10wifi_00_defconfig`
- `drivers/video/fbdev/exynos/decon_7870/` panel/DECON source directory inventory
