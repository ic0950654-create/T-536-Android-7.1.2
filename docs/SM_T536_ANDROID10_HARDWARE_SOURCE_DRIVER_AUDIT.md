# SM-T536 Android 10 hardware source and driver audit

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Kernel baseline: moooonje/matisse10wifikx_kernel, primary
Kernel commit: 0b788fd1dbe22efd0e6b72cceae503dae53cc92b
Scope: read-only source analysis; no device changes.

## 1. Sensor: K2HH accelerometer

The exact kernel source tree contains:
- `drivers/sensors/k2hh.c`
- `include/linux/sensor/k2hh.h`
- `include/config/sensors/k2hh.h`

The target `matisse10wifi_00_defconfig` enables `CONFIG_SENSORS_K2HH=y`.
The rev03 device tree `exynos7870-matisse10wifi_kor_open_03.dts` declares
an I2C device at address `0x1D`, compatible `k2hh-i2c`, on controller
`i2c@138D0000`. It supplies an interrupt GPIO, regulator and axis mapping.
The driver identifies its model as K2HH and exposes an input device.

This is strong source evidence for an accelerometer path. The stock system
image separately contains `sensors.universal7870.so` and the stock feature
declaration `android.hardware.sensor.accelerometer.xml`. Android 10 porting
must still map the legacy sensors HAL to the correct framework interface and
confirm the kernel input node name, permissions and runtime calibration.
Do not infer gyroscope, proximity or light sensors from the accelerometer
feature declaration.

## 2. Audio: RT5659 machine driver and codec evidence

The common Exynos7870 DTS defines the sound card compatible
`samsung,universal7870-rt5659`. The rev03 DTS declares:
- Realtek `rt5659@1b`, compatible `realtek,rt5659`, I2C address 0x1b.
- Samsung `cod3026x@04`, compatible `codec,cod3026x`, I2C address 0x04.
- Audio routing entries for headphone, receiver, speaker, headset mic and
  main mic.

The kernel source tree contains:
- `sound/soc/samsung/universal7870-rt5659.c`
- `sound/soc/codecs/rt5659.c`
- `sound/soc/codecs/cod3026x.c`

The target defconfig enables `CONFIG_SND_SOC_SAMSUNG_UNIVERSAL7870_RT5659=y`
and `CONFIG_SND_SOC_RT5659=y`; the SMDK/Universal COD3026X machine-driver
options are disabled. This makes the RT5659 machine path the best-supported
candidate in this kernel configuration. The presence of the COD3026X I2C
node and codec driver in the tree must not be mistaken for an enabled
COD3026X machine-card path.

The stock AVG5 image contains `audio.primary.universal7870.so`,
`audio_policy.default.so`, `audio_policy.conf`, `audio_effects.conf`,
`mixer_paths.xml` and `mixer_paths_rev03.xml`. The exact contents of the
mixer/policy files have not yet been audited. Do not choose a mixer file or
port routes until board revision and init/property selection are verified.

## 3. Bluetooth: unresolved QCA model mismatch

The rev03 DTS declares:
- `compatible = "qca,qca6174"`
- BT_EN, BT_WAKE and BT_HOST_WAKE GPIOs
- UART1 pin configuration for the Bluetooth transport.

However, the target kernel defconfig enables `CONFIG_BT_QCA9377=y`.
The stock system also contains `bluetooth.default.so`, `libbt-vendor.so`
and multiple NVM/rampatch TLV firmware candidates.

These are conflicting model clues: DTS says QCA6174 while defconfig selects
a QCA9377-related option. The stock firmware file variants do not resolve
the identity. Do not select a Bluetooth firmware pair, set a final model
property, or activate a vendor service until the board DTS, kernel driver
meaning, stock init, firmware request names and physical controller evidence
are reconciled.

## 4. Revision matching caveat

The preserved stock boot image has four DTBH entries; its rev03 FDT reports
`model_info-hw_rev = 3`. The source tree has a matching-named
`exynos7870-matisse10wifi_kor_open_03.dts`. This is a useful candidate
pairing, not proof that the tablet's physical PCB revision is 3 or that
Samsung bootloader selection always chooses that entry. Keep rev03-derived
settings provisional until the physical revision / stock runtime evidence
is known.

## 5. Android 10 port implications

- Accelerometer: preserve the K2HH kernel driver and map its input node into
  the selected Android 10 sensors HAL/service. Confirm the exact sensor list.
- Audio: base the first compatibility investigation on the RT5659 machine
  driver and its mixer routes; treat COD3026X as an additional declared codec
  node, not as the active machine driver.
- Bluetooth: block final configuration on the QCA6174/QCA9377 discrepancy.
- No active device-tree files, VINTF declarations, init services or SELinux
  rules were created from this audit.
- No proprietary binaries were copied. No Android 10 build was started.
- No tablet partition, bootloader, recovery, firmware or user data was changed.

## 6. Next evidence needed

1. Inspect stock init and property files for selection of
   `mixer_paths.xml` versus `mixer_paths_rev03.xml`.
2. Obtain the actual mixer/policy file contents from the preserved stock
   system extraction and compare controls to the RT5659 machine driver.
3. Match the sensors HAL's device-node access to K2HH driver's input node and
   confirm whether any other sensor drivers are enabled.
4. Resolve QCA6174 vs QCA9377 with exact module aliases, source driver
   implementation, firmware request mapping and stock controller evidence.
