# Read-only hardware revision identification plan

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / MATISSE10 WIFI KOR

## What we know from the exact-device device tree

The four Korean board DTS files declare root properties:

- `model_info-chip = <7870>`
- `model_info-platform = "android"`
- `model_info-subtype = "samsung"`
- `model_info-hw_rev = <0>`, `<1>`, `<2>`, or `<3>`
- `model_info-hw_rev_end = <0>`, `<1>`, `<2>`, or `<255>`

The stock AVG5 DTBH table contains matching hardware-revision ranges. This means the selected flattened device tree may expose its own `model_info-hw_rev` property to the running kernel.

## Preferred software-only check (read-only; only if Android boots)

If the tablet is booted and ADB access is already authorized, read the selected device-tree properties. Do not unlock the bootloader, root the tablet, change settings, or write to any partition for this check.

First check whether the standard device-tree paths exist:

```sh
adb shell ls -l /proc/device-tree/model_info-hw_rev /sys/firmware/devicetree/base/model_info-hw_rev
```

If one path exists, read the raw four bytes:

```sh
adb shell od -An -t x1 -N 4 /proc/device-tree/model_info-hw_rev
```

If only the sysfs path exists, substitute:
``/sys/firmware/devicetree/base/model_info-hw_rev``.

Device-tree integer properties are stored as big-endian 32-bit cells. Interpret the four bytes as:
- `00 00 00 00` → 0
- `00 00 00 01` → 1
- `00 00 00 02` → 2
- `00 00 00 03` → 3

This property reports the revision encoded in the currently selected DTB. It is useful evidence about the bootloader's selection, but it is **not an independent measurement of the physical board revision**. If the bootloader selected a mismatched DTB, the property may simply repeat that mismatch. Cross-check with the touchscreen controller and other revision-specific hardware information.

## If Android does not boot or ADB is unavailable

There is no confirmed, safe software-only way established yet to read the physical board revision while the device is powered off. Do not try random dialer codes, engineering menus, bootloader commands, or flashing tools.

Safer options, in order:
1. If the tablet can boot normally, use the read-only device-tree check above.
2. If it cannot boot, ask an experienced repair technician to identify the board revision from the board's printed PCB marking or Samsung service documentation. Do not open the tablet yourself for this project.
3. Keep the revision unknown until there is reliable evidence. Do not guess a DTB.

## Important limitation

A stock DTB may be selected by Samsung's bootloader using SoC/platform/subtype/revision information, but the exact S-BOOT selection algorithm has not been independently verified in this project. The DTBH table's revision ranges are decoded directly from AVG5; they do not by themselves prove the bootloader's complete selection behavior.

## Safety status

This procedure is read-only. It does not require Odin, PIT, repartitioning, bootloader unlocking, root, recovery flashing, or writing to the tablet. No new commands should be run until the tablet's current boot/ADB state is known and the user is ready.
