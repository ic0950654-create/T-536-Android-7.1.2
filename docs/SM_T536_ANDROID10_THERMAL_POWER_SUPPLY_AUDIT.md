# SM-T536 Android 10 Thermal and Power-Supply Static Audit

Date: 2026-12-22

Scope: static inspection only of the public kernel source at `moooonje/matisse10wifikx_kernel`, branch `primary`, source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`. No tablet commands, runtime probing, flashing, or configuration changes were performed.

## Confirmed source evidence

### SoC thermal framework

The preserved kernel `.config` enables:
- `CONFIG_THERMAL=y`
- `CONFIG_THERMAL_OF=y`
- `CONFIG_CPU_THERMAL=y`
- `CONFIG_GPU_THERMAL=y`
- `CONFIG_EXYNOS_THERMAL=y`
- `CONFIG_EXYNOS_THERMAL_CORE=y`
- step-wise thermal governor and thermal hwmon.

The common Exynos7870 DTSI declares three nodes using `compatible = "samsung,exynos7870-tmu"`: CPUCL0, CPUCL1, and G3D. They contain thermal trigger thresholds at 76, 81, 86, 91, 96, 101, 111, and 115 (degrees Celsius by the source's thermal convention), with the final trigger configured as `HW_TRIP`. CPU/GPU frequency clipping tables and cooling levels are also declared. CPUCL1 additionally contains hotplug threshold properties.

The kernel includes Samsung Exynos TMU driver sources (`drivers/thermal/samsung/exynos_tmu.c`, `exynos_tmu_data.c`) and the Exynos thermal Kconfig options are enabled in the preserved config.

Important caveat: the three DTS nodes show the same register base `0x10130000` and interrupt number 435. Do not assume they represent three independent physical sensors or that all three can safely be registered simultaneously without checking the Exynos7870 driver’s node enumeration and runtime behavior. This source-level audit does not establish actual sensor readings or thermal throttling at runtime.

### Battery, charger, and temperature path

The board battery DTSI declares:
- SM5703 fuel gauge at I2C address 0x71, compatible `samsung,sm5703-fuelgauge`.
- SM5703 charger compatible `siliconmitus,sm5703-charger`.
- Samsung SEC battery framework, with `battery,thermal_source = <2>` and `battery,temp_adc_type = <1>` (source comments identify the thermal source as ADC).
- Battery temperature ADC lookup table and high/low temperature protection thresholds, including swelling-protection settings.

The preserved kernel config enables `CONFIG_BATTERY_SAMSUNG=y`, `CONFIG_FUELGAUGE_SM5703=y`, `CONFIG_CHARGER_SM5703=y`, `CONFIG_MFD_SM5703=y`, and `CONFIG_REGULATOR_SM5703=y`. Driver sources for SM5703 fuel gauge and charger are present.

The fuel-gauge driver advertises power-supply properties including voltage, current, capacity, and temperature. The charger driver advertises status, health, online, and current properties.

## Android 10 integration implications

1. The earlier conclusion that no thermal hardware path was found must be refined: the kernel source does contain an Exynos7870 TMU path and board thermal nodes. What remains missing is an Android 10-compatible userspace Thermal HAL/provider and proof that the target kernel exports the expected thermal-zone/sysfs data.
2. The earlier conclusion that no health/battery path was found must also be refined: kernel-side SM5703 fuel-gauge/charger and Samsung battery framework support exist. This does not provide an Android 10 Health HAL by itself.
3. A future Thermal HAL must be based on verified runtime thermal-zone names, units, trip points, cooling devices, and CPU/GPU control behavior. These cannot be inferred solely from DTS labels.
4. A future Health HAL must be based on verified power_supply class names and properties, battery presence/status/capacity/temperature semantics, charger state, and charging control behavior. Do not guess sysfs paths or write controls.
5. The stock Samsung battery framework is vendor-kernel-specific. Its presence does not prove compatibility with AOSP/LineageOS 17.1 Health HAL without an adapter or replacement implementation.
6. Thermal safety is a hard integration gate. Do not disable the kernel TMU, thermal framework, battery temperature checks, or charger protections to make Android boot.

## Still unresolved

- Actual thermal-zone and cooling-device sysfs names and runtime values.
- Whether the three Exynos7870 TMU DTS nodes are correctly enumerated by this kernel driver.
- Exact mapping of CPUCL0/CPUCL1/G3D thermal zones to Android Thermal HAL sensors and cooling devices.
- Actual battery/power_supply class names and the precise units/scaling exposed by the SM5703 and Samsung battery drivers.
- Whether Android 10 Health HAL can consume the legacy power_supply interface directly or needs a device-specific adapter.
- Whether the target kernel configuration used for a future Android 10 build will retain all these thermal and battery options.

## Safety and status

This is documentation and static source analysis only. No active device configuration, VINTF manifest, init service, SELinux rule, HAL implementation, kernel change, ROM build, or flash was created. No runtime compatibility is claimed.
