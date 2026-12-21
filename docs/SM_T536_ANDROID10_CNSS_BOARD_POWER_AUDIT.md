# SM-T536 Android 10 CNSS board-power audit

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Kernel source baseline: moooonje/matisse10wifikx_kernel @
0b788fd1dbe22efd0e6b72cceae503dae53cc92b
Status: board DTS and CNSS driver resource names match at source level;
runtime behavior and Android 10 port remain unverified.

## 1. Exact target board DTS evidence

The kernel repository contains the following target board files:
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts`
  blob `d71c3193718e158b6a50f4f80eb2d16f78498a9f`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_01.dts`
  blob `8098bffd728d9a883c4a9de224f8bf41e01af03f`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_02.dts`
  blob `30cb5d09b8bec574f62a18e24ce76ef19ba741fa`
- `arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_03.dts`
  blob `be2e3e0b0ca32cc8fd65134f54f568eb938c72b9`
- shared `exynos7870-matisse10wifi_common.dtsi`
  blob `28e47de3d7b2049e5c0db5fc4708759231b0575f`

All four board revisions contain a node with:
- `compatible = "qcom,cnss_sdio"`
- `wlan-en-gpio = <&gpd3 6 0x1>` (WLAN_EN)
- `wlan-host-wake = <&gpa2 2 0>` (WLAN_HOST_WAKE)
- `vdd-wlan-supply = <&cnss_dcdc_en>`
- `pinctrl-0 = <&cnss_wlanen &cfg_wlanhostwake>`

The board root node sets model_info-hw_rev to its corresponding revision
(00, 1, 2 or 3). The preserved boot DTB previously inspected includes a
rev03 table entry with model_info-hw_rev 3; that does not prove the tablet's
physical PCB revision, but rev03 is a directly relevant candidate DTS.

## 2. Regulator and GPIO definitions

Each board revision defines a fixed regulator:
- label: `cnss_dcdc_en`
- compatible: `regulator-fixed`
- regulator-name: `cnss_dcdc_en`
- startup-delay-us: `4000`
- enable-active-high
- GPIO: `<&gpa0 6 0>`

The shared DTSI defines:
- `cnss_wlanen` as pin `gpd3-6`, output function, pull-down configuration
  and low pin value in the pinctrl node;
- `cfg_wlanhostwake` as `gpa2-2`, input function and pull configuration.

## 3. Match against CNSS driver source

Kernel file:
`drivers/net/wireless/cnss/cnss_sdio.c`
blob `30313a11ecd62b5af4362a37f952505e3eb77c11`

The driver:
- registers platform compatible `qcom,cnss_sdio`;
- requests regulator consumer `vdd-wlan`, matching DTS property
  `vdd-wlan-supply`;
- looks for GPIO properties `wlan-en-gpio` and `wlan-host-wake`,
  matching the board DTS property names;
- initializes the WLAN enable GPIO as output and host-wake as input;
- uses the CNSS SDIO platform driver to enumerate the WLAN SDIO device.

This resolves the earlier concern that the CNSS driver resource property
names might not match the Matisse board DTS: the names and references match
in the source files inspected.

## 4. Important caveats

- The board DTS and CNSS driver match statically; this is not proof that
  CNSS successfully probes or that the physical device is bound to the
  expected WLAN driver at runtime.
- The exact selected DTB for this tablet/PCB must still be confirmed.
- The earlier `ar6k_wlan` / `0271:0701` observation remains unresolved.
- The stock `cnss_sdio.ko`, CLD WLAN module, board data and firmware must
  be verified as a compatible set.
- The driver source contains legacy APIs and direct GPIO/regulator handling;
  Android 10 compatibility, SELinux, module loading and power sequencing
  still need a separate port review.
- Do not copy regulator voltages, GPIO numbers or pinctrl values into a new
  device tree from a different revision without verifying the selected DTB.

## 5. Android 10 port decision

The source-backed Qualcomm CNSS SDIO path is now substantially better
supported:
- target defconfig enables `CONFIG_QCOM_WIFI` and `CONFIG_CNSS_SDIO=m`;
- board DTS nodes match the CNSS driver's compatible and resource property
  names;
- WLAN enable, host-wake and DCDC enable wiring are defined in the board
  source.

Treat this as the leading implementation path, not a runtime-confirmed
working Wi-Fi stack. Keep the previous conflicting driver observation open
until evidence identifies the exact module bound to the physical tablet.

## 6. Safety / current state

Source review only. No kernel build, module replacement, DTB modification,
Android 10 init activation, boot image or ROM build occurred. No tablet
partition, bootloader, recovery, firmware or user data changed.
