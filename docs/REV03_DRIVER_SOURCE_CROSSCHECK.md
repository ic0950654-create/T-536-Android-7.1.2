# SM-T536 rev03 driver source and Kconfig cross-check

Checked: 2026-12-21
Kernel source pin: `moooonje/matisse10wifikx_kernel` @ `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Results

This pass checks that selected configuration symbols have corresponding source/Kconfig definitions and that a few rev03-critical driver sources exist. It is not a full build or runtime validation.

### Touchscreen — positive source evidence

- `drivers/input/touchscreen/stm/fts7/Kconfig` defines `TOUCHSCREEN_FTS7` and requires I2C.
- `drivers/input/touchscreen/stm/fts7/Makefile` builds `fts_ts.o` and `fts_fwu.o` when enabled.
- The defconfig sets `CONFIG_TOUCHSCREEN_FTS7=y`.
- The source file `drivers/input/touchscreen/stm/fts7/fts_ts.c` exists.
- The rev03 DTB/source audit identifies the STM FTS controller at I2C address 0x49.
- The defconfig also enables Atmel maXTouch, but that driver is associated with the rev00 board DTS. Keep both until multi-revision support is deliberately narrowed.

Remaining: inspect the driver's OF/I2C match table and firmware request names, and verify required touchscreen firmware is present in the stock assets or a properly licensed source.

### Wi-Fi — configuration is only partial evidence

- `drivers/net/wireless/Kconfig` defines `QCOM_WIFI` as a boolean selector depending on WLAN.
- It defines `CNSS_SDIO` as a tristate depending on MMC_DW and MMC_DW_EXYNOS.
- It defines `WCNSS_MEM_PRE_ALLOC` for preallocated Wi-Fi memory.
- The defconfig enables `QCOM_WIFI=y`, `CNSS_SDIO=m`, and `WCNSS_MEM_PRE_ALLOC=y`.
- This confirms the platform glue options are selected, but does not yet identify/validate the actual QCA6174 CLD WLAN driver source, firmware/NVRAM, module ABI, or Android Wi-Fi HAL.

Remaining: map CNSS and CLD driver source paths, Kconfig/Makefile linkage, firmware requests, and module dependencies. Do not treat `QCOM_WIFI=y` as proof Wi-Fi will work.

### Accelerometer — source exists

- `drivers/sensors/Kconfig` defines `SENSORS_K2HH`, dependent on I2C.
- `drivers/sensors/k2hh.c` exists and identifies the driver as an ST K2HH accelerometer.
- The defconfig enables `CONFIG_SENSORS_K2HH=y`.
- This is consistent with the K2HH sensor clue in the board DTS audit.

Remaining: verify the exact I2C compatible/device ID match, GPIO interrupt property spelling, sensor HAL expectations, and any other sensors in the DTB.

### Exynos multimedia and display — Kconfig linkage exists

- Exynos multimedia Kconfig sources the FIMC-IS2 subtree when `VIDEO_EXYNOS` is enabled.
- FIMC-IS2 Kconfig selects Exynos media/CSI and related camera pipeline pieces and sources sensor, ischain, vendor, and hardware Kconfig files.
- Exynos DECON 7870 Kconfig defines the board-family display options and sources panel configuration.
- Defconfig selects the relevant Exynos video, FIMC-IS2, DECON 7870 and Mali T83x options.

Remaining: confirm the actual panel driver and panel timing match the SM-T536 display, camera sensor modules/tuning assets match the physical tablet, and userspace EGL/GLES/camera HAL binaries are compatible.

### Audio

- The codec Kconfig includes `SND_SOC_RT5659`; the defconfig selects the Samsung Exynos7870 RT5659 machine driver and RT5659 codec.
- This is promising source/config evidence only. Mixer routing, codec firmware (if any), and Android audio HAL configuration remain to be checked.

## Corrections to the earlier readiness interpretation

- A Kconfig symbol being enabled does not prove that its driver is built, loaded, matched to the DTB, or usable by Android.
- `QCOM_WIFI` is a configuration selector; it is not itself proof that the QCA6174 driver and firmware package are complete.
- `CNSS_SDIO=m` specifically means a separately built module is expected. Its build output and dependency chain must be packaged correctly.
- Driver source presence is not proof of Android 7.1.2 compatibility.

## Status

- FTS7 source/Kconfig/Makefile presence: confirmed.
- K2HH source/Kconfig presence: confirmed.
- QCOM Wi-Fi platform Kconfig options: confirmed; complete QCA6174 driver path and firmware mapping still pending.
- Exynos FIMC-IS2 and DECON Kconfig linkage: confirmed.
- Full driver-to-DTB compatible audit: not complete.
- Firmware and proprietary userspace mapping: not complete.
- Kernel compile / boot / ROM build: not performed.
- Tablet unchanged; nothing flashed.

## Next steps

1. Resolve the CNSS/CLD driver source and firmware/module dependency chain.
2. Inspect FTS7 OF match table and firmware request path.
3. Finish DTB compatible-to-driver registration mapping, especially sensors and SM5703.
4. Compare required firmware requests with extracted AVG5 system/ramdisk assets.
5. Only then create a documented Android 7.1.2 kernel config delta and run a reproducible CI kernel build.
