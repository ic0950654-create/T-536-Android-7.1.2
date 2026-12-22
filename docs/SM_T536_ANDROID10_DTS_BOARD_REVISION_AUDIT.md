# SM-T536 Korean board DTS and hardware-revision audit

Date: 2026-12-22
Source: `moooonje/matisse10wifikx_kernel`, branch `primary`,
commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
Target: SM-T536 / matisse10wifikx / Exynos7870
Status: read-only source audit; not a validated replacement for AVG5 DTBs.

## Board revision mapping

The four Korean board DTS files explicitly define Samsung DTBH selector metadata:

| DTS | model_info-hw_rev | model_info-hw_rev_end | GPIO include | Battery include |
|---|---:|---:|---|---|
| `...kor_open_00.dts` | 0 | 0 | `...gpio_00.dtsi` | `...battery_00.dtsi` |
| `...kor_open_01.dts` | 1 | 1 | `...gpio_01.dtsi` | `...battery_00.dtsi` |
| `...kor_open_02.dts` | 2 | 2 | `...gpio_02.dtsi` | `...battery_00.dtsi` |
| `...kor_open_03.dts` | 3 | 255 | `...gpio_02.dtsi` | `...battery_00.dtsi` |

All four include the common Exynos7870 DTSI and `modem-ss315ap-pdata.dtsi`.
The revision-03 DTS deliberately covers revision values 3 through 255.
This agrees with the four-entry selector ranges observed in the preserved
AVG5 DTBH container at the metadata level. It does not prove the candidate
AQF1-source DTS blobs are byte-identical to the AVG5 FDT payloads.

### GPIO differences are material

A text comparison of the three GPIO include files shows board-revision
differences, not just different filenames:
- rev00 uses the rev00 pinctrl include and differs from rev01 in the initial
  pin states and the TSP reset pin handling.
- rev01 and rev02 differ in selected initial GPIO states.
- Most importantly, rev01 and rev02 exchange the labels/functions associated
  with GPIOs `gpd1-5` and `gpd4-2` (TSP vendor signal versus eMMC reset).
- rev03 reuses the rev02 GPIO include.

Therefore the build must preserve all four DTB candidates and their selector
ranges. Do not select rev00 or rev02 merely because it is the first source
file or the most convenient one. The physical tablet's hardware revision is
not confirmed by this source audit.

## Hardware clues in the common DTSI

The common source declares:
- Display: Exynos DECON framebuffer and DSIM, 1280x800 boot framebuffer,
  panel reference `ili101al06`, plus TC358764 bridge configuration.
- Touchscreen: STM FTS controller at I2C address 0x49, IRQ on GPA1-5,
  maximum coordinates 1280x800 and two touchkeys.
- Accelerometer: K2HH I2C device at address 0x1D.
- WLAN platform signals: host-wake pin GPA2-2 and WLAN_EN pin GPD3-6.
- Korean rev00 top-level DTS defines a fixed `cnss_dcdc_en` regulator
  controlled by GPA0-6.
- Power/battery: SM5703 PMIC/fuel-gauge/charger nodes and a dedicated
  battery profile include.
- Camera: rear SR544 and front SR259 sensor definitions (camera remains
  low priority, but its shared dependencies are not removed).

These are source-tree clues and must be cross-checked against the preserved
AVG5 DTB and stock init/module loading sequence before they are used in a
new Android 10 DTB. In particular, the battery/charger current and thermal
tables must never be copied or edited without exact board/battery evidence.

## Inherited source hazards

1. The common DTSI root model string says `Samsung J7XELTE board based on
   Exynos7870`, even though the Korean top-level DTS identifies
   `MATISSE10 WIFI KOR`. The final board DT must explicitly resolve this
   inherited model/compatible metadata.
2. The common DTSI bootargs include `androidboot.selinux=disabled`. This
   must not be carried into Android 10. The Android 10 port must use an
   enforcing SELinux design and solve policy denials.
3. Every Korean top-level DTS includes `modem-ss315ap-pdata.dtsi`, whose
   nodes describe an SS315AP cellular modem interface and RIL-oriented
   devices. The target is the Wi-Fi model; do not enable cellular/RIL
   services just because the source includes this shared platform data.
   Determine whether these nodes are inert, required by shared drivers, or
   should be omitted only after comparing the stock DTB and kernel drivers.
4. The common DTSI includes 2000MB reserved-memory and Exynos MFC regions.
   Keep the kernel memory map and media heap layout internally consistent;
   do not transplant unrelated partition or memory constants from another
   Exynos7870 tablet.

## Android 10 integration decisions

- Keep the Samsung DTBH v2 container with all four revision candidates as
  the baseline packaging requirement until a T536 bootloader-compatible
  alternative is demonstrated.
- Retain the target-specific touchscreen, sensor, WLAN enable/hostwake,
  display and PMIC descriptions only after comparing each node/property with
  the preserved AVG5 FDT payloads.
- Treat WLAN power sequencing as a dependency chain: CNSS SDIO platform
  driver, WLAN_EN, host-wake, fixed regulator, QCA CLD driver, firmware and
  Android Wi-Fi HAL must be validated together.
- Keep SELinux enforcing; never inherit the source DTS disabled bootarg.
- Keep cellular/RIL and camera services out of the initial required bring-up
  set unless exact SM-T536 Wi-Fi model evidence shows they are required.
- Do not activate a single DTB or remove the other revision entries until
  the physical board revision and S-Boot selection behavior are independently
  established.

## Completion and remaining evidence

Completed:
- All four Korean DTS selector ranges and include relationships inspected.
- GPIO include differences between rev00/rev01/rev02 identified.
- Common touchscreen, sensor, display, WLAN, PMIC/battery and camera clues
  recorded.
- Inherited J7 model label, disabled SELinux bootarg and modem-data include
  flagged for Android 10 review.

Still open:
- Compare every relevant node/property with the actual AVG5 DTBH FDT blobs.
- Confirm the physical board revision and S-Boot's selection behavior.
- Validate GPIO/regulator timing and device-node behavior against stock
  init and kernel drivers.
- Decide whether the shared modem data can be omitted from the Wi-Fi build.
- Build and validate the Android 10 DTB/DTBH package on the host only.

No DTB was rebuilt or selected, no boot image was generated, and no tablet
partition or setting was changed.
