# SM-T536 device tree scaffold

Target: Samsung Galaxy Tab 4 Advanced, SM-T536
Device codename: matisse10wifikx
Target platform: Android 7.1.2 / LineageOS 14.1

## Status: NOT BUILDABLE

This directory is a preparation scaffold only. It is not a complete device tree and must not be used to build or flash an image.

## Required validation before enabling builds
- Confirm the exact model and device codename from the tablet's stock system.
- Confirm the stock firmware baseline (AVG5 versus APF4) and collect matching boot/vendor data.
- Confirm the actual kernel release, boot image header, DTB layout, partition map, and filesystem types.
- Verify the MATISSE10 WIFI Korean board revision and all DTS includes against this exact tablet.
- Determine the correct Android userspace bitness from stock build properties and vendor libraries.
- Identify Android 7.1.2-compatible proprietary HALs and licensing/redistribution status.
- Create and test a verified stock restore procedure before any device test.

## Files in this scaffold
- `BoardConfig.mk.template`: intentionally incomplete board settings.
- `device.mk.template`: placeholder product package configuration.
- `lineage_matisse10wifikx.mk.template`: placeholder product definition.
- `AndroidProducts.mk.template`: product registration template.
- `proprietary-files.txt.template`: inventory template; contains no proprietary binaries.

Do not rename templates to active build filenames until all required values are verified. Unknown values are intentionally left unset.