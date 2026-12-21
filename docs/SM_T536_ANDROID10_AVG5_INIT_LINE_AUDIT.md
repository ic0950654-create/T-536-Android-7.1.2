# AVG5 ramdisk init line audit for SM-T536 Android 10 port

Date: 2026-12-21
Source: preserved GitHub Actions artifact 17421315347, file stock-ramdisk.img
Target: SM-T536 / matisse10wifikx / Exynos7870
Scope: host-side static inspection only.

## Archive verification

The preserved archive was downloaded again. stock-ramdisk.img was gzip
decompressed and its newc CPIO file table parsed. The archive contains 54
entries. Relevant files include init.rc, init.samsungexynos7870.rc,
init.samsungexynos7870.usb.rc, init.baseband.rc, init.wifi.rc,
init.usb.rc, init.usb.configfs.rc, init.zygote32.rc and
fstab.samsungexynos7870.

## Import chain

init.rc imports /init.${ro.hardware}.rc. The device-specific
init.samsungexynos7870.rc imports, at lines 1-5:
1. init.samsungexynos7870.usb.rc
2. init.baseband.rc
3. init.wifi.rc
4. init.fac.rc
5. init.remove_recovery.rc

Important: init.fac.rc and init.remove_recovery.rc are not present in this
ramdisk's 54-entry CPIO archive. They may be elsewhere or stale imports.
Their contents and origin remain unknown; do not invent or port them.

## Main device rc: init.samsungexynos7870.rc

The file is 826 lines. It includes extensive actions and permission rules for:
- CPU hotplug, devfreq, cpuidle, interactive governor and debugfs.
- IIO sensor devices with fixed iio:device1 and iio:device2 paths.
- Panel/backlight, touchscreen, touchkey and input-booster sysfs.
- Camera, flash and OIS sysfs; /data/camera.
- GPS/GNSS device nodes and GPIO.
- Legacy USB gadget path /sys/class/android_usb/android0.
- EFS, CPEFS, PERSDATA, SYSTEM, HIDDEN and other by-name assumptions.
- Charger-mode SYSTEM/EFS mounts and HIDDEN mounted at /preload.
- Services including argosd, wcnss_filter, rpmbd, vcd, sdcard/FUSE,
  GPS and secure_storage.

Port decision: selective rewrite only. Fixed IIO indices, sysfs nodes,
permissions, executable paths, partitions, services and SELinux labels
must be matched to the target kernel and Android 10 build. Do not bulk-copy.
Camera preference is not a reason to remove camera kernel/HAL dependencies
before dependency analysis.

## init.baseband.rc

Observed:
- Creates /efs with radio ownership.
- Symlinks by-name RADIO to /dev/mbin0.
- Defines wifi-daemon using /sbin/cbd and the RADIO partition.

The target is the Wi-Fi model matisse10wifikx, and the previously observed
stock fstab did not list RADIO as a mounted filesystem. Fstab is not a full
PIT map, so this does not prove RADIO is absent. Hold this fragment until
PIT/AP evidence confirms the partition and required hardware.

## init.wifi.rc

Observed:
- Creates Wi-Fi, DHCP and hostapd data paths and sets ownership/modes.
- Inserts /lib/modules/cnss_sdio.ko on boot.
- Sets wifi.interface=wlan0.
- Writes RX RPS and TCP window tuning.
- Defines supplicant/P2P, dhcpcd, iprenew, mfgloader, wlandutservice,
  macloader, olsrd and hostapd services.

This proves the stock init's CNSS insertion path, but does not resolve the
earlier ar6k_wlan / 0271:0701 observation. Active driver/firmware identity
must be established. Do not port stock services as-is; Android 10 Wi-Fi
HAL/service integration must be designed first.

## init.samsungexynos7870.usb.rc

The 259-line file configures legacy Android gadget sysfs under
/sys/class/android_usb/android0, Samsung VID/PID values, MTP/PTP/MIDI/NCM/
RNDIS/mass-storage/diagnostic combinations, and product/serial strings.

Port decision: do not copy these old property triggers or sysfs paths
blindly. Determine Android 10 gadget implementation and kernel configfs/
function support. Keep only ordinary supported USB functions; factory and
diagnostic modes require separate justification.

## Final disposition

- Main Samsung device rc: selective rewrite, no wholesale copy.
- USB rc: redesign for the Android 10 gadget path after kernel capability check.
- Baseband rc: hold until RADIO partition and cellular hardware are proven.
- Wi-Fi rc: hold until driver/firmware conflict and Android 10 HAL/service
  ownership are resolved.
- fac/recovery imports: unknown because referenced files are absent from
  this ramdisk archive; locate their source before deciding.
- Camera sysfs: preserve dependencies until nodes, drivers, HAL and SELinux
  requirements are understood.

## Safety

No init files were activated. No Android 10 ramdisk, boot image or ROM was
generated. No tablet partition, bootloader, recovery, firmware or user data
was changed.
