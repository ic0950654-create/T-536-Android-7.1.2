# SM-T536 Wi-Fi driver identity audit

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Kernel source: moooonje/matisse10wifikx_kernel, branch primary
Baseline kernel commit: 0b788fd1dbe22efd0e6b72cceae503dae53cc92b
Status: source evidence narrows the likely path; active hardware path not yet proven.

## 1. Exact kernel defconfig evidence

File: `arch/arm64/configs/matisse10wifi_00_defconfig`
Blob SHA: `072ddda4289b0c700a6be78a3bbf2e20d9a5af31`

Relevant settings:
- `CONFIG_WLAN=y`
- `CONFIG_QCOM_WIFI=y`
- `CONFIG_CNSS_SDIO=m`
- `CONFIG_WCNSS_MEM_PRE_ALLOC=y`
- `# CONFIG_ATH_CARDS is not set`
- `# CONFIG_BCM4330/4343/4334/4335/4339/4354/43241/43455/4334W/43454 is not set`

This is strong source-level evidence that the intended kernel WLAN platform is
Qualcomm CNSS over SDIO, not the Atheros ath6kl family or Broadcom bcmdhd.
It is a defconfig, not proof of the exact running kernel configuration or
the physical module currently bound on a particular tablet.

## 2. CNSS platform source evidence

Files in the same kernel branch:
- `drivers/net/wireless/Kconfig`, blob
  `aa9353781716c7fade5cb6416a719412e2d814df`
- `drivers/net/wireless/Makefile`, blob
  `af6df6a4482145697f0f56d2b3adc6d5286f3e6e`
- `drivers/net/wireless/cnss/cnss_sdio.c`, blob
  `30313a11ecd62b5af4362a37f952505e3eb77c11`
- `drivers/net/wireless/ath/ath6kl/Kconfig`, blob
  `9c125ff083f73de2c766bd5ccd6f3dc16aad7ae2`
- `drivers/net/wireless/ath/ath6kl/Makefile`, blob
  `dc2b3b46781e190a59558b41d8cbd87b3e409df6`

Findings:
- Wireless Kconfig describes CNSS as a Qualcomm WLAN platform driver used
  by the CLD driver for SDIO APIs.
- Wireless Makefile builds `cnss/cnss_sdio.o` when
  `CONFIG_CNSS_SDIO` is enabled.
- `cnss_sdio.c` registers a platform driver with DT compatible
  `qcom,cnss_sdio`; it obtains WLAN regulator/GPIO resources, powers the
  WLAN device, and enumerates the SDIO device.
- ath6kl Kconfig describes support for Atheros AR6003/AR6004 and its SDIO
  transport; however the target defconfig disables `CONFIG_ATH_CARDS`.
- The target defconfig also disables the listed Broadcom WLAN families.

## 3. Reconciling the earlier ar6k_wlan / 0271:0701 observation

An earlier device-side observation in the project reported a module/driver
name `ar6k_wlan` and SDIO ID `0271:0701`. That observation conflicts with
the target kernel's Qualcomm CNSS/CLD-oriented defconfig and the disabled
Atheros driver family.

Possible explanations include:
- the observation came from a different kernel/build or a different device;
- `ar6k_wlan` was a userspace/log label or vendor-specific wrapper rather
  than the actual bound kernel module;
- the preserved stock system/boot artifacts and the kernel repository do
  not all correspond to the same exact software state;
- the SDIO ID was transcribed or interpreted incorrectly.

These are hypotheses only. Do not choose one without device/module evidence.
The ID by itself is not sufficient to identify the active driver stack.

## 4. Android 10 port decision

For the initial device-tree design, treat Qualcomm CNSS SDIO + Qualcomm CLD
as the leading source-backed candidate because the exact target kernel
defconfig and CNSS source support it. Keep this provisional:
- do not declare the Wi-Fi stack complete;
- do not discard the `ar6k_wlan` observation;
- do not copy stock `init.wifi.rc` service definitions unchanged;
- do not replace kernel modules or firmware;
- preserve the stock CNSS module and firmware artifacts for reference;
- require matching kernel module vermagic/ABI, SDIO device ID, firmware,
  board data, power GPIO/regulator wiring, and Android 10 Wi-Fi HAL/service
  integration before activation.

## 5. Evidence still required

1. Confirm the exact physical tablet model and software build that produced
   the earlier `ar6k_wlan` / `0271:0701` observation.
2. If available later, inspect the actual running kernel's module list,
   bound SDIO driver and sysfs modalias; do not repeat prior device commands
   unless the earlier record is ambiguous.
3. Match the SDIO ID against the actual driver ID table in the selected
   kernel source.
4. Locate the exact board DTS fragment containing the `qcom,cnss_sdio`
   node and verify its GPIO/regulator properties against the hardware.
5. Identify the exact CLD WLAN module source/version and firmware filenames
   paired with the stock `cnss_sdio.ko`.
6. Verify the Android 10 Wi-Fi HAL and supplicant integration for the chosen
   driver.

## 6. Safety / current state

This audit is source-level only. No kernel or module was rebuilt, no
Android 10 init fragment was activated, no boot image or ROM was generated,
and no tablet partition, bootloader, recovery, firmware or user data changed.


## Exact-device WLAN device-tree wiring cross-check — 2026-12-22

Pinned kernel source: `moooonje/matisse10wifikx_kernel` at `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

- Inspected the exact SM-T536 Exynos7870 board DTS variants `exynos7870-matisse10wifi_kor_open_00.dts` through `_03.dts`. All four contain the same enabled `qcom,cnss_sdio` WLAN node.
- The node maps WLAN_EN to `gpd3 6`, WLAN_HOST_WAKE to `gpa2 2`, and `vdd-wlan-supply` to the board's `cnss_dcdc_en` regulator; it selects `cnss_wlanen` and `cfg_wlanhostwake` pinctrl states.
- The shared DTSI configures `gpa2-2` for host-wake input/pull-up and `gpd3-6` for WLAN_EN output with pin drive/power-down settings. This corroborates the source-level power/IRQ wiring expected by the CNSS SDIO platform driver.
- This is source/DTS evidence, not proof which DTB is present on a particular tablet or which board revision is physically fitted. Do not pick rev00–rev03 based on this shared WLAN node; other board properties and actual DTB provenance still govern revision selection.
- It does not resolve the major WLAN blocker: the pinned kernel source has CNSS transport but not the proprietary QCA CLD driver source. Exact AVG5 `qca_cld_wlan.ko` vermagic/symbol compatibility, firmware/NVRAM requests, and Android 10 Wi-Fi HAL/supplicant integration remain open.
- No DTS, defconfig, kernel source, product config, module or firmware was modified; no build or device operation occurred.
