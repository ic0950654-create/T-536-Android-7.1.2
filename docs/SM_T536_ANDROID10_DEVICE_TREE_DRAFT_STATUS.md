# SM-T536 Android 10 device-tree draft status

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5

## Draft created

The following research-only templates have been added under
`device/samsung/matisse10wifikx/`:

- `init.matisse10wifikx.rc.template`
- `fstab.samsungexynos7870.template`
- `sepolicy/README.md`
- `overlay/README.md`

Existing BoardConfig, product and proprietary-file templates remain unchanged
in their conservative state.

## Verified values safe to identify

- Product/device identity: SM-T536 / matisse10wifikx.
- Platform family: Exynos 7870.
- Stock userspace: 32-bit ARM; stock zygote is zygote32.
- Stock fstab partition labels: SYSTEM, CACHE, USERDATA, EFS, HIDDEN under
  /dev/block/platform/13540000.dwmmc0/by-name/.
- Existing stock-era kernel baseline: Linux 3.18.14.
- Preserved boot image uses legacy Android boot header and Samsung DTBH with
  four candidate FDT entries.

## Deliberately not guessed

- Boot/recovery partition sizes, PIT offsets and image capacities.
- Active fstab block-device paths, filesystem types and mount flags.
- AVB/vbmeta and userdata encryption configuration.
- Primary/secondary ABI and binder width.
- Kernel command line and boot image build recipe.
- Exact module load order, firmware paths and Wi-Fi HAL implementation.
- HWC/gralloc/Mali service configuration.
- SELinux policy rules and enforcing readiness.
- Physical board revision selection and DTB matching.

## Build status

NOT BUILDABLE. These files are documentation/templates only. They must not be
renamed into active Android build files or included in a flashable package.

## Next gates

1. Read exact AVG5 init/fstab contents from the preserved artifact.
2. Parse PIT and establish partition geometry.
3. Complete vendor/HAL and ELF ABI dependency mapping.
4. Decide 32-bit Android 10 build architecture from actual framework and kernel
   support.
5. Implement verified init/fstab/sepolicy and product configuration.
6. Run a clean LineageOS 17.1 host build and validate images before any device
   test.

No tablet partition, bootloader, recovery or firmware has been modified.


## Exact AVG5 ramdisk review completed (2026-12-21)

The preserved Actions artifact `sm-t536-avg5-boot-preserved` (artifact ID
`17421315347`) was downloaded and inspected; no firmware re-extraction was
needed. Its `stock-ramdisk.img` is gzip-compressed (2,706,141 bytes), expands
to 5,467,648 bytes and contains a newc CPIO archive.

### Exact stock fstab findings

The actual `fstab.samsungexynos7870` defines:
- SYSTEM -> /system, ext4, read-only, wait + verify.
- CACHE -> /cache, ext4, wait + check.
- USERDATA -> /data, ext4, wait + check + encryptable=footer.
- EFS -> /efs, ext4, wait.
- HIDDEN -> /preload, ext4, vold-managed.
- SD card path under dwmmc2; USB path under the Exynos DWC3/xHCI tree.

All four named internal partitions use
`/dev/block/platform/13540000.dwmmc0/by-name/`.
These are confirmed Android 6.0.1 stock values only. They do not prove PIT
sizes, offsets, Android 10 first-stage mount suitability, AVB design, or
Android 10 encryption compatibility.

### Exact stock init findings

- Stock `default.prop` sets `ro.zygote=zygote32`.
- `init.samsungexynos7870.rc` imports USB, baseband and Wi-Fi init files.
- Stock Wi-Fi init creates the expected data directories, loads
  `/lib/modules/cnss_sdio.ko` on boot and sets `wlan0`.
- Stock wpa_supplicant and P2P supplicant are disabled oneshot init services
  using nl80211.
- Device-specific init contains extensive Exynos devfreq/CPU sysfs permissions,
  Bluetooth UART/rfkill permissions, sensor/IIO permissions and EFS actions.
  These must be selectively ported and SELinux-labeled, not bulk-copied.
- Stock init.rc includes compatibility imports and Android 6-era cgroup,
  storage and mount setup. Do not copy the entire file into Android 10.

### Next unresolved items

1. Confirm the exact PIT partition geometry and boot/recovery image limits.
2. Establish Android 10 first-stage mount and verified-boot strategy for this
   legacy Samsung boot image.
3. Verify exact Android 10 32-bit build target and vendor/HAL ABI.
4. Port only necessary init actions and build enforcing SELinux policy.
5. Complete vendor/HAL compatibility and host build validation.

The new init/fstab files remain templates, not active build inputs. No
flashable image exists and no tablet partition has been modified.
