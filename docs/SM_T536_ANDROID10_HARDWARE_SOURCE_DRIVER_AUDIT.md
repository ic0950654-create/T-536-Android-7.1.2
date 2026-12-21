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
`i2c@138D0000`. It supplies an interrupt GPIO, regulator and axis mapping;
X/Y/Z are mapped 0/1/2 and all three axes are negated. The driver identifies
itself as vendor STM, model K2HH, and uses the legacy calibration file
`/efs/FactoryApp/accel_calibration_data` (20 samples for calibration).
The driver identifies itself as vendor STM / model K2HH. Its input-device
name is `accelerometer_sensor`, with `EV_REL` axes `REL_X`, `REL_Y`
and `REL_Z`; it also creates a factory/sysfs interface. This is a concrete
candidate node name for mapping the legacy Android sensors HAL, but the
actual runtime `/dev/input/eventN` number and permissions still require
runtime confirmation.

This is strong source evidence for an accelerometer path. The stock system
image separately contains `sensors.universal7870.so` and the stock feature
declaration `android.hardware.sensor.accelerometer.xml`. Android 10 porting
must still map the legacy sensors HAL to the correct framework interface and
confirm the kernel input node name, permissions and runtime calibration.
Do not infer gyroscope, proximity or light sensors from the accelerometer
feature declaration.

## 2. Audio: RT5659 machine driver and codec evidence

The common Exynos7870 DTS defines the sound card compatible
`samsung,universal7870-rt5659`. Its `samsung,audio-codec` phandle array
points to `&audio_codec` (the RT5659 node) and dummy codec entries; it does
not reference `&audio_codec_cod3026x`. The rev03 DTS declares:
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

## 3. Bluetooth: power-control path clarified; HCI transport unresolved

The rev03 DTS declares:
- `compatible = "qca,qca6174"`
- BT_EN, BT_WAKE and BT_HOST_WAKE GPIOs
- Bluetooth power-control GPIOs and pinctrl state.

The earlier apparent QCA6174/QCA9377 mismatch is **not evidence of two
different controller identities**. The defconfig symbol
`CONFIG_BT_QCA9377=y` builds `drivers/bluetooth/bluetooth-power.c`;
its Kconfig help describes this as a QCA9377 RFKILL/power driver, while
the driver's OF match table explicitly accepts both `qca,ar3002` and
`qca,qca6174`. Thus the option name is a misleading legacy label for
the power-control component, and the DTS compatible is accepted by that
driver.

Important remaining gap: `CONFIG_BT_HCIUART` is disabled in the target
defconfig, and the generic `hci_uart` object is therefore not built by
`drivers/bluetooth/Makefile`. The current source audit has not yet found
the complete HCI transport/controller driver path. The stock system contains
`bluetooth.default.so`, `libbt-vendor.so` and multiple NVM/rampatch TLV
firmware candidates, but filenames alone do not establish the exact radio
variant, firmware pairing or request mapping.

Do not select a Bluetooth firmware pair or activate a vendor service until
the HCI transport, stock init, firmware request names and physical controller
evidence are reconciled.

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
- Bluetooth: the RFKILL power driver accepts the DTS QCA6174 compatible;
  the HCI transport and firmware mapping remain unresolved.
- No active device-tree files, VINTF declarations, init services or SELinux
  rules were created from this audit.
- No proprietary binaries were copied. No Android 10 build was started.
- No tablet partition, bootloader, recovery, firmware or user data was changed.

## 6. Kernel-only build probe

A separate preserved CI artifact `sm-t536-kernel-build-probe`
(artifact ID `17430943867`) successfully compiled the pinned kernel source
commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` with
`matisse10wifi_00_defconfig` to `Image.gz`. Recorded output SHA-256:
`9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.
The captured log ended normally after the Image and gzip steps, with no
warning/error/fatal/undefined-reference matches. The artifact contains the
log and summary, not the kernel binary itself. This is proof of a successful
kernel-only baseline build, not an Android 10 ROM build or a boot test.
See `docs/SM_T536_ANDROID10_KERNEL_BUILD_BASELINE_STATUS.md`.

## 7. Next evidence needed

1. Inspect stock init and property files for selection of
   `mixer_paths.xml` versus `mixer_paths_rev03.xml`; current AVG5 artifact
   is a path/hash/ELF inventory and does not contain configuration contents.
2. Obtain the actual mixer/policy file contents from a complete stock system
   extraction and compare controls to the RT5659 machine driver.
3. Match the sensors HAL's device-node access to K2HH's input node and
   calibration sysfs interface; the full runtime node name is not proven
   from the current source snippets.
4. Trace the Bluetooth HCI transport and firmware requests; do not treat
   `CONFIG_BT_QCA9377` as proof that the radio is QCA9377.


## 8. Stock ramdisk cross-check: sensor node and Bluetooth transport clues

The preserved AVG5 boot artifact was re-extracted read-only for this
cross-check. This is static init/SELinux evidence, not a live device trace.

### Accelerometer
- `init.samsungexynos7870.rc` sets ownership on
  `/sys/class/sensors/accelerometer_sensor/{raw_data,calibration,
  reactive_alert,vendor,name,selftest,lowpassfilter}`.
- The same file grants access to the accelerometer sysfs class and also
  chowns `/efs/calibration_data`. This is a different path from the K2HH
  driver's `/efs/FactoryApp/accel_calibration_data`; do not assume they are
  interchangeable without tracing the HAL and both calibration consumers.
- The K2HH driver registers a sensors-class device named
  `/sys/class/sensors/accelerometer_sensor` and creates a sysfs link under
  the `sensor_event` class using the input-device name. The input subsystem
  also creates an event node, but its runtime `/dev/input/eventN` number
  has not been established.
- Stock `file_contexts` contains a label for `/dev/accelerometer_sensor`
  (`sensor_device`), but the inspected K2HH source does not prove that this
  exact /dev path is created. Treat it as a legacy label until runtime
  evidence confirms it.
- The init file also grants permissions to `/dev/iio:device0..2` and many
  `iio:device1` attributes, including accel and angular-velocity names.
  These generic IIO permission entries do not prove a gyroscope is populated
  or that the K2HH input driver uses IIO. The stock system feature XML still
  specifically confirms the accelerometer feature.

This gives a concrete legacy sysfs path for the sensors HAL:
`/sys/class/sensors/accelerometer_sensor/*`, plus an input-event path whose
runtime event number must be discovered. The separate `/dev/accelerometer_sensor`
SELinux label is not proof of a real device node. The Android 10 port must
map the actual input/sysfs interface and SELinux policy; do not copy the
Android 6 ownership rules unchanged.

### Bluetooth
- Stock init sets `ro.bt.bdaddr_path=/efs/bluetooth/bt_addr` and grants
  the Bluetooth user access to `/dev/ttySAC0`.
- It sets ownership/mode for `/sys/class/rfkill/rfkill0/state` and
  `/sys/class/rfkill/rfkill0/device/extldo`.
- It starts `/system/bin/wcnss_filter` when
  `wc_transport.start_hci=true`, and stops it when false.
- The stock system inventory contains `bin/wcnss_filter`,
  `lib/libbt-vendor.so`, `lib/hw/bluetooth.default.so`, and several
  `nvm_tlv*` / `rampatch_tlv*` firmware candidates.

Together these clues strongly indicate a stock userspace-controlled
Bluetooth UART/rfkill path involving `ttySAC0`, `wcnss_filter` and the
vendor Bluetooth library. They do not identify the exact TLV firmware
variant or prove which controller silicon is populated. The generic kernel
`CONFIG_BT_HCIUART` being disabled does not by itself disprove this stock
userspace transport design. The HCI setup sequence and firmware request
mapping still need to be traced from the vendor configuration/library or
a complete stock runtime log.

### Audio configuration selection
The preserved boot ramdisk contains no textual reference to
`mixer_paths.xml` or `mixer_paths_rev03.xml` in the inspected init files.
The current AVG5 system artifact contains only paths and hashes, not the
contents of those XML files or the audio HAL binary. Therefore no selection
property or board-revision-based mixer choice has been proven. Keep both
mixer variants unselected until the exact XML contents and vendor HAL
selection behavior are available.
