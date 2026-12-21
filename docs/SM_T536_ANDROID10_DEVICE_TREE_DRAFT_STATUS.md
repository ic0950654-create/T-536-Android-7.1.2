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
