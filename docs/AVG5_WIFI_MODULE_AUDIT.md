# AVG5 stock module and Wi-Fi boot integration audit

Checked: 2026-12-21

## Source artifact and scope

Re-opened the preserved AVG5 boot artifact from workflow run `50759806450`, artifact ID `17421315347`.

Firmware identity recorded in the artifact:
`T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`

Important scope limitation:
- The artifact contains `boot.img`, extracted kernel, and stock ramdisk.
- It does **not** contain the actual `system.img`, `recovery.img`, or `modem.bin`; those names appear in the AP package contents inventory only.
- Therefore this pass can confirm ramdisk modules and init integration, but cannot inventory all system firmware/NVRAM blobs or Android Wi-Fi HAL binaries.

## Confirmed stock ramdisk contents

The ramdisk was decompressed and its CPIO archive inspected.

Present kernel modules:
- `/lib/modules/cnss_sdio.ko` — 38,504 bytes
- `/lib/modules/ansi_cprng.ko` — 9,160 bytes

Stock CNSS module observations:
- ELF kernel module strings include `vermagic=3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.
- Module dependency string is empty.
- OF alias includes `of:N*T*Cqcom,cnss_sdio*`.
- Exports/references include CNSS SDIO platform functions, board-data caching/updating, GPIO/regulator control, and WLAN OOB IRQ handling.
- SHA-256 of stock `cnss_sdio.ko`: `ddeadf64cdeafbd9ef8b69cb3f74f0f7733d68162cbbefbf8f365da91ace3cc2`.
- SHA-256 of stock `ansi_cprng.ko`: `180dd9fb7f765e30854d2d7e4b992c48fd460b7b7bae81bff6b74a00242ef182`.

This is strong evidence that the stock boot image packages a dedicated CNSS SDIO platform module. It does not establish that the candidate source can produce a binary-compatible replacement without a matching toolchain/configuration.

## Stock init integration

The stock `init.wifi.rc` contains:
- `on boot` → `insmod /lib/modules/cnss_sdio.ko`
- `setprop wifi.interface wlan0`
- RPS/TCP tuning for the WLAN interface
- WPA supplicant and P2P supplicant service definitions
- Wi-Fi data-directory and EFS MAC-address permissions

The init file also creates/manages Wi-Fi-related data files such as `/data/.psm.info`, `/data/.ant.info`, `/data/.wifiver.info`, and `/efs/wifi/.mac.info`.

This documents the stock boot-time integration points that an Android 7.1.2 port must deliberately review. Do not copy the entire old init script blindly; service names, SELinux labels, permissions and Android init syntax need version-specific validation.

## Candidate source relationship

Pinned candidate source:
`moooonje/matisse10wifikx_kernel` @ `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

- `drivers/net/wireless/cnss/cnss_sdio.c` exists.
- The source includes firmware API headers and defines WLAN regulator/GPIO resource names such as `vdd-wlan`, `vdd-wlan-io`, `vdd-wlan-xtal`, `vdd-wlan-sp2t`, `wlan-en-gpio`, and `wlan-host-wake`.
- The defconfig selects `CONFIG_CNSS_SDIO=m`.
- Kconfig defines `CNSS_SDIO` as a tristate dependent on `MMC_DW` and `MMC_DW_EXYNOS`.

This matches the broad stock design: CNSS SDIO is a separate loadable module. Exact source-to-stock binary equivalence is not established; the stock module vermagic is tied to a specific build string.

## Critical unresolved Wi-Fi dependency

The AP package inventory lists `system.img`, but the preserved boot artifact does not include it. The actual QCA6174 WLAN firmware, board/NVRAM data, CLD WLAN driver, supplicant binaries, vendor HAL and related permissions are therefore not yet inventoried from AVG5 system.img.

Do not infer that the CNSS module alone is the complete Wi-Fi driver stack. CNSS is platform glue; the device's WLAN chipset driver and firmware/data files are separate dependencies that still need identification.

## Readiness status

- Stock AVG5 ramdisk contains `cnss_sdio.ko`: confirmed.
- Stock init loads CNSS module from `/lib/modules`: confirmed.
- Stock CNSS vermagic: observed as `3.18.14-11698733 ... aarch64`.
- Exact-device source has CNSS SDIO implementation and matching Kconfig option: confirmed.
- Candidate kernel can build a compatible module: not yet tested.
- QCA6174 CLD driver and firmware/NVRAM from AVG5 system image: not yet inventoried.
- Android 7.1.2 Wi-Fi HAL integration: not yet validated.
- No kernel build, ROM build, boot test, or flash performed. Tablet unchanged.

## Next steps

1. Obtain and checksum the exact AVG5 AP archive/system image through the existing firmware-preservation workflow, then extract read-only.
2. Inventory QCA6174 firmware, board/NVRAM data, CLD driver libraries/modules and Wi-Fi HAL dependencies.
3. Compare stock module vermagic/symbol requirements with a reproducible build of the pinned candidate kernel.
4. Draft a minimal Android 7.1.2 Wi-Fi init/module/firmware integration plan; do not transplant old init files without SELinux and init-version review.
