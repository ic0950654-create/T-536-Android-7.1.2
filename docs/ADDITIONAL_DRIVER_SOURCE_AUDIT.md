# Additional device-driver source audit — SM-T536 rev03

Date: 2026-12-21

## Scope

This audit follows the pinned exact-device kernel candidate:

- Repository: `moooonje/matisse10wifikx_kernel`
- Commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Target: Samsung SM-T536 / `matisse10wifikx`
- Current selected-DTB evidence: the running device tree property reports revision 3 (rev03). This is not an independent physical PCB inspection.

This is source inspection only. No kernel compilation, Android build, boot test, or flashing was performed.

## Verified source matches

### STM FTS touchscreen

Source: `drivers/input/touchscreen/stm/fts_ts.c`

- The driver reads the firmware filename from device-tree property `stm,firmware_name` (source line 1697).
- Its OF match table includes `stm,fts_touch` (source line 2772).
- This matches the rev01–rev03 DTB touchscreen compatible recorded in the earlier DTB comparison.
- The source driver therefore has an OF binding consistent with the selected rev03 DTB.
- The common DTSI node at I²C address 0x49 contains `stm,irq_gpio`, `stm,irq_type`, `stm,num_lines`, `stm,max_coords`, `stm,regulator_en`, `stm,project_name`, and `stm,num_touchkey`.
- **Important source/DTS mismatch to resolve:** the FTS driver treats `stm,regulator_dvdd` and `stm,regulator_avdd` as mandatory (it returns `-EINVAL` if either is absent), but the inspected common DTSI node does not declare either property; it declares `stm,regulator_en` instead. This may prevent driver probe unless another overlay/source change supplies the properties. Do not guess the correct rail names or edit the DTS until the stock rev03 FDT and regulator definitions are compared.
- `stm,firmware_name` is optional in this driver and is not present in the inspected common node. Firmware filename and actual firmware file availability in the exact AVG5 system image remain unresolved.
- This is now a concrete high-priority compatibility issue, not merely an unverified firmware question.

### K2HH accelerometer

Source: `drivers/sensors/k2hh.c`

- OF compatible: `k2hh-i2c` (source line 1541).
- Interrupt GPIO property: `k2hh,irq_gpio` (source line 1213).
- The driver requests this GPIO and converts it to an IRQ.
- This identifies the required device-tree binding names. The rev03 DTS directly confirms the driver binding: node `k2hh-i2c@1D`, compatible `k2hh-i2c`, address `0x1D`, and `k2hh,irq_gpio = <&gpa2 3 0>`. The driver reads the same `k2hh,irq_gpio` property. The DTS also supplies `k2hh,vio-supply` and axis/polling properties. This is a positive source-level binding match, but not a sensor runtime test.

### SM5703 power / charger / fuel gauge

Sources:
- `drivers/mfd/sm5703_core.c`
- `drivers/battery/sm5703_charger.c`
- `drivers/battery/sm5703_fuelgauge.c`

Verified:
- The MFD core has OF compatible `siliconmitus,sm5703mfd` (source line 605).
- The core registers charger child compatible `siliconmitus,sm5703-charger` (source line 69).
- The charger and fuel-gauge driver sources are present in the pinned kernel tree.
- The selected defconfig enables `CONFIG_MFD_SM5703=y`, `CONFIG_REGULATOR_SM5703=y`, `CONFIG_BATTERY_SAMSUNG=y`, `CONFIG_FUELGAUGE_SM5703=y`, and `CONFIG_CHARGER_SM5703=y`.

The rev03 DTS directly declares the matching MFD node at I²C address 0x49 with compatible `siliconmitus,sm5703mfd`, IRQ GPIO `gpa2 7`, and reset GPIO `gpc7 4`; its child regulator nodes use the expected SM5703 compatible family. This is a positive source-level binding match. It is not proof that Android 7.1.2 power-supply integration, battery calibration, charging limits, thermal behavior, or suspend charging will work.

### QCA WLAN CNSS SDIO

Source: `drivers/net/wireless/cnss/cnss_sdio.c`

Verified:
- The wireless Makefile builds `cnss/cnss_sdio.o` when `CONFIG_CNSS_SDIO` is enabled.
- The selected defconfig sets `CONFIG_CNSS_SDIO=m`; therefore the module must be built and packaged as a kernel module, not assumed built into the kernel.
- Driver source requests regulator resources named `vdd-wlan`, `vdd-wlan-io`, `vdd-wlan-xtal`, and `vdd-wlan-sp2t`.
- It expects GPIO properties including `wlan-en-gpio` and `wlan-host-wake`.
- The preserved AVG5 stock ramdisk contains `lib/modules/cnss_sdio.ko` and `init.wifi.rc` loads it.
- The stock module vermagic is `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.

Remaining WLAN blockers:
- The preserved boot artifact does not contain the full stock `system.img`.
- QCA6174 CLD WLAN driver/userspace, firmware, board/NVRAM data, Bluetooth firmware, Wi-Fi HAL, supplicant integration, and proprietary dependencies have not been fully inventoried.
- Do not reuse the stock `.ko` with a different kernel unless ABI/vermagic/symbol compatibility is proven.
- A matching CNSS source driver alone does not prove Wi-Fi or Bluetooth functionality.

## Defconfig confirmation

The pinned `arch/arm64/configs/matisse10wifi_00_defconfig` enables:
- `CONFIG_TOUCHSCREEN_FTS7=y`
- `CONFIG_SENSORS_K2HH=y`
- `CONFIG_MFD_SM5703=y`
- `CONFIG_REGULATOR_SM5703=y`
- `CONFIG_BATTERY_SAMSUNG=y`
- `CONFIG_FUELGAUGE_SM5703=y`
- `CONFIG_CHARGER_SM5703=y`
- `CONFIG_CNSS_SDIO=m`
- `CONFIG_BT_QCA9377=y`

These are configuration/source-presence facts only. They do not establish that the drivers compile with the intended Android 7.1.2 toolchain or that every required userspace component exists.

## Still blocked

1. Full exact AVG5 `system.img` extraction and proprietary blob/firmware inventory.
2. Read-only extraction and parsing of the exact KOO PIT; partition offsets and capacities remain unknown.
3. Full rev03 DTS-to-driver binding check for FTS, K2HH, SM5703 and CNSS, including GPIO/pinctrl/regulator values.
4. Complete Android 7.1.2 device tree, product makefiles, BoardConfig, init, fstab, sepolicy and vendor mapping.
5. Kernel build with a pinned compatible toolchain, followed by module ABI and boot-image validation.
6. A verified stock restore path before any device test.

## Safety / release status

- No flashable ROM ZIP, recovery image, or boot image has been built.
- No tablet partitions, bootloader, recovery, or firmware have been modified.
- Do not flash another Galaxy Tab 4 model's files.
- Do not flash until the partition map, boot format, board revision, kernel, vendor assets, integrity, and stock restore route are independently validated.
- Any physical flashing/test must be supervised by an experienced adult.
