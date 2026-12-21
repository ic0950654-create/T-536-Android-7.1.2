# SM-T536 Android 10 stock init fragment port audit

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Reference firmware: T536KXU1AVG5, Android 6.0.1
Status: preliminary dependency inventory; not an approved port list.

## 1. Verified stock ramdisk import relationships

Previously inspected stock AVG5 ramdisk evidence records that
`init.samsungexynos7870.rc` imports:
- `init.samsungexynos7870.usb.rc`
- `init.baseband.rc`
- `init.wifi.rc`
- `init.fac.rc`
- `init.remove_recovery.rc`

This list establishes import relationships only. The complete contents and
all action/service dependencies of every imported file have not been
revalidated in this pass. Do not infer exact USB, modem, factory or recovery
behavior from filenames.

## 2. Wi-Fi fragment: known dependencies and unresolved identity

Previously inspected `init.wifi.rc` behavior:
- Creates Wi-Fi-related paths during post-fs-data.
- Loads `/lib/modules/cnss_sdio.ko` during boot.
- Sets `wifi.interface wlan0`.
- Defines supplicant/P2P services using nl80211.
- Includes DHCP, hostapd and macloader service definitions.

Previously inventoried stock artifacts:
- Ramdisk module: `/lib/modules/cnss_sdio.ko`.
- System module: `/lib/modules/qca_cld/qca_cld_wlan.ko`.
- Firmware/config candidates include bdwlan30.bin, bdwlan32.bin,
  qwlan30.bin, otp30.bin, WCNSS_cfg.dat and qcom_cfg.ini.
- Kernel defconfig has `CONFIG_QCOM_WIFI=y`, `CONFIG_CNSS_SDIO=m` and
  `CONFIG_WCNSS_MEM_PRE_ALLOC=y`; source DTS contains CNSS SDIO-related
  WLAN power controls.
- The earlier device-side observation reported `ar6k_wlan` and ID
  `0271:0701`; this remains unreconciled with the CNSS/CLD source path.
- Correction: `CONFIG_BT_QCA9377=y` is a separate Bluetooth RFKILL/power
  control option, not evidence about the Wi-Fi chipset. Its driver matches
  `qca,qca6174` in the Bluetooth DTS node. The actual Bluetooth HCI
  transport and firmware mapping remain unresolved.

The actual active Wi-Fi chipset/driver/firmware path is not conclusively
reconciled. Therefore the stock Wi-Fi rc fragment must not be copied or
activated unchanged. Before porting it, verify the exact driver expected by
the selected kernel, module load path, firmware names, sysfs controls,
SELinux domains and Android 10 Wi-Fi HAL/service integration.

## 3. Preliminary fragment disposition

| Fragment | Known role from evidence | Android 10 disposition |
|---|---|---|
| init.samsungexynos7870.usb.rc | Imported by main Samsung init; detailed contents not confirmed here | Inspect full actions and gadget config; port only required USB functions using Android 10 USB framework/configuration |
| init.baseband.rc | Imported by main Samsung init; exact actions not confirmed | Hold; confirm whether target has cellular/baseband hardware and whether any actions are relevant |
| init.wifi.rc | Wi-Fi paths, CNSS module insertion and Wi-Fi service definitions observed | Do not copy unchanged; reconcile active WLAN driver and Android 10 service/HAL ownership first |
| init.fac.rc | Factory-related filename and import confirmed; exact actions not confirmed | Exclude from normal user build unless a required production function is demonstrated |
| init.remove_recovery.rc | Recovery-related filename and import confirmed; exact actions not confirmed | Do not port blindly; inspect for stock recovery assumptions and ensure it cannot disrupt Android 10 boot |
| init.samsungexynos7870.rc | Main Samsung device init and import hub | Rebuild selectively; do not bulk-copy stock triggers, services, properties or permissions |

The dispositions above are conservative review decisions, not claims that
these functions are unnecessary on the device.

## 4. Android 10 porting rules

- Keep the original AVG5 ramdisk immutable as a reference.
- Do not bulk-copy stock init rc files into the Android 10 ramdisk.
- For each candidate action, record trigger, command, property, service,
  executable, device node, sysfs path, module, firmware and SELinux domain.
- Verify that referenced binaries and modules exist in the Android 10 build.
- Verify init language compatibility and service class/disabled/oneshot
  behavior against Android 10 init.
- Do not load a kernel module unless its exact kernel ABI/vermagic and
  hardware match are established.
- Move hardware services into the correct Android 10 vendor/device init
  location only after the vendor split and mount strategy are decided.
- Keep factory-only and recovery-only behavior out of normal boot unless
  explicitly required and reviewed.
- Do not remove camera, radio, USB or other hardware support based only on
  user-facing feature preferences; preserve dependencies until proven safe.

## 5. Evidence gaps / next safe investigation

The complete text of the stock USB, baseband, factory and recovery rc files
and their transitive imports/actions needs a fresh review from the preserved
AVG5 ramdisk artifact. The current working container does not contain the
previous extraction path, so this document records only facts already
preserved in the project handoff and does not pretend to have re-read those
files.

Next review should obtain the preserved artifact again, extract the ramdisk
to a new working directory, and produce a line-by-line action inventory.
This is host-side inspection only; no ADB, flash or device changes are needed.

## 6. Safety / current state

No stock init fragment has been activated in the Android 10 device tree.
No Android 10 ramdisk or boot image has been generated. No tablet partition,
bootloader, recovery, firmware or user data has been changed.


## Superseding note (2026-12-21)

The evidence-gap statement in section 5 is now superseded: the preserved AVG5
ramdisk was successfully downloaded and freshly inspected. See
`docs/SM_T536_ANDROID10_AVG5_INIT_LINE_AUDIT.md` for the line-by-line results,
including the unresolved missing factory/recovery imports and the
baseband/Wi-Fi/USB port decisions.


## 6. Bluetooth and sensor path cross-check from preserved ramdisk

The preserved AVG5 ramdisk was re-extracted read-only for a focused check:
- Bluetooth: main Samsung init gives the Bluetooth user/group access to
  `/dev/ttySAC0`, `/sys/class/rfkill/rfkill0/state` and
  `/sys/class/rfkill/rfkill0/device/extldo`; it sets
  `ro.bt.bdaddr_path=/efs/bluetooth/bt_addr`.
- Bluetooth HCI helper: when `wc_transport.start_hci=true`, init starts
  `/system/bin/wcnss_filter`; when false, it stops the helper. The system
  inventory confirms `bin/wcnss_filter` and `libbt-vendor.so`.
- This strongly indicates a userspace UART/rfkill transport path. It does
  not prove the exact TLV firmware variant or physical controller identity.
  The HCI setup sequence and firmware request mapping still need tracing.
- Accelerometer: init sets ownership on
  `/sys/class/sensors/accelerometer_sensor/*`; file_contexts labels
  `/dev/accelerometer_sensor` as `sensor_device`, but the K2HH source
  confirms a sensors-class sysfs device and input event device, not that
  exact /dev path. Treat that file-context entry as a legacy label until
  runtime evidence confirms the node. These Android 6 ownership and SELinux rules must be
  re-evaluated for Android 10 rather than copied unchanged.

This corrects any reading of `CONFIG_BT_HCIUART=n` as proof that the stock
Bluetooth path cannot use UART: the stock helper/vendor stack may perform
transport setup in userspace. The exact implementation remains unverified.


## Android 10 init/fstab reference comparison — 2026-12-21

Compared the exact-device public LineageOS 22.1 tree
(`ancalina/android_device_samsung_matisse10wifikx`) with the
Exynos7870 SM-T580 LineageOS 17.1 tree
(`Valera1978/android_device_samsung_gtaxlwifi`). These are reference
implementations only; neither is an Android 10 SM-T536 port.

### Exact-device SM-T536 newer-tree observations

The newer exact-codename tree's `ramdisk/init.samsungexynos7870.rc`:
- imports vendor USB, RIL-common, Wi-Fi and Samsung init fragments;
- retains a large set of Samsung sysfs ownership/permission actions;
- calls `mount_all /vendor/etc/fstab.samsungexynos7870` on `on fs`;
- adds an explicit early Bluetooth HIDL start to avoid a startup timeout;
- uses a zram setup path that differs from the older stock sswap assumptions.

Its `ramdisk/init.wifi.rc`:
- creates both legacy `/data/misc/wifi` and newer `/data/vendor/wifi`
  directories;
- copies the vendor supplicant config into the vendor data path;
- sets `wifi.interface wlan0`;
- leaves direct QCA CLD module insertion commented out;
- sets permissions on `/sys/module/wlan/parameters/fwpath`;
- runs a vendor `macloader` service.

This is useful evidence that the old stock `insmod /lib/modules/cnss_sdio.ko`
and legacy supplicant service declarations should not be copied blindly.
However, the newer tree's driver arrangement and vendor blobs are not
proven compatible with the Android 10 target kernel.

Its newer fstab marks SYSTEM with `first_stage_mount`, has ext4/f2fs
alternatives for CACHE and USERDATA, removes the stock `encryptable=footer`
flag, and adds a zram entry. This demonstrates a later Android generation's
first-stage/fstab design, not an approved Android 10 configuration for
AVG5. In particular, its filesystem alternatives and encryption choices
must not be transplanted without validating the target partition, kernel,
recovery and Android 10 fs_mgr behavior.

### Android 10 Exynos7870 SM-T580 reference observations

The LineageOS 17.1 SM-T580 init fragment imports:
- `init.samsungexynos7870.usb.rc`
- `init.rilcommon.rc`
- `init.wifi.rc`
- `init.samsung.rc`

It mounts `/vendor/etc/fstab.samsungexynos7870` using a legacy
`on fs / mount_all` action. Its fstab contains separate ext4/f2fs
alternatives for CACHE and USERDATA and uses `encryptable=footer` with
a negative footer length for USERDATA. Those flags and partition names
are T580-specific reference data; do not copy them to T536.

The T580 init also contains many device-specific sysfs paths, including
GPS, audio I2C, Mali, devfreq, CPU governor, Bluetooth UART/rfkill,
Samsung USB gadget and panel controls. This confirms that a same-SoC
init fragment can still contain board-specific nodes and actions. It is
not safe to copy wholesale to the T536.

### Current SM-T536 Android 10 port decisions

| Area | Evidence-based decision | State |
|---|---|---|
| Main init imports | Keep Android 10 import set minimal; import only fragments actually built and required | Draft |
| USB | Replace legacy `android_usb` actions with the Android 10 USB/configfs path only after confirming kernel configfs/function support and framework ownership | Blocked |
| Wi-Fi | Do not use stock direct module insertion or legacy supplicant services; reconcile CNSS SDIO, QCA CLD module, firmware and Android 10 Wi-Fi HAL first | Blocked |
| Bluetooth | Preserve UART/rfkill investigation; determine correct service/HIDL ownership and startup ordering from exact vendor stack | Blocked |
| Mounting | Do not select first-stage or second-stage mount mode until boot header, ramdisk, system layout and AVB strategy are decided | Blocked |
| zram/swap | Run7 config enables required cgroup controllers, but zram device, compression algorithm and memory sizing still need exact kernel/runtime validation | Draft |
| sysfs permissions | Port only nodes found in pinned T536 kernel source/DTS and required by a verified HAL; write matching SELinux labels | Blocked |
| factory/baseband/recovery | Keep excluded from normal boot until their exact hardware/partition dependencies are proven | Hold |

### Android 10 device-tree scaffold impact

No active init fragment or fstab was created. The existing
`init.matisse10wifikx.rc.template` remains a research-only placeholder.
The exact-device newer tree is now a useful source for identifying which
Samsung actions survived in later development, while the T580 LOS17.1 tree
is used only to understand Android 10-era init/fstab conventions.

No partition sizes, offsets, filesystem choices, encryption flags, service
ownership, USB gadget mode or Wi-Fi module path were promoted to verified
SM-T536 Android 10 settings. No device-side operation was performed.
