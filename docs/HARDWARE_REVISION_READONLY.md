# Read-only hardware revision identification

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / MATISSE10 WIFI KOR

## What we know from the exact-device device tree

The four Korean board DTS files declare root properties:

- `model_info-chip = <7870>`
- `model_info-platform = "android"`
- `model_info-subtype = "samsung"`
- `model_info-hw_rev = <0>`, `<1>`, `<2>`, or `<3>`
- `model_info-hw_rev_end = <0>`, `<1>`, `<2>`, or `<255>`

The stock AVG5 DTBH table contains matching hardware-revision ranges. The selected flattened device tree exposes its `model_info-hw_rev` property to the running kernel.

## User-device read-only result — 2026-12-21

The user ran the following commands on the booted SM-T536 through an already-authorized ADB shell:

- `adb shell ls /proc/device-tree/` — the listing included `model_info-hw_rev`.
- `wc -c /proc/device-tree/model_info-hw_rev` — returned `4`, confirming a four-byte property.
- `toybox od -An -t u4 /proc/device-tree/model_info-hw_rev` — returned decimal `50331648`.

Android on this ARM64 platform uses little-endian native integer reads. The decimal result `50331648` is `0x03000000`, corresponding to the four property bytes `00 00 00 03` when interpreted in the device-tree's big-endian cell format. Therefore, the currently selected DTB reports:

**`model_info-hw_rev = 3` (rev03).**

This is strong evidence that the running device tree selected for this boot identifies itself as rev03. It is **not an independent physical PCB measurement**: the property describes the revision encoded in the selected DTB. Cross-checking the touchscreen controller and, if possible, the PCB/service marking remains desirable before treating rev03 as the definitive physical board revision.

The command `hexdump` was unavailable in the device's shell; no installation or modification was needed. All commands above were read-only. No partition, bootloader, recovery, or firmware was changed.

## Preferred software-only check (read-only; only if Android boots)

If the tablet is booted and ADB access is already authorized, the selected device-tree property can be read from the standard path:

```sh
adb shell ls /proc/device-tree/model_info-hw_rev
adb shell wc -c /proc/device-tree/model_info-hw_rev
adb shell toybox od -An -t u4 /proc/device-tree/model_info-hw_rev
```

Device-tree integer properties are stored as big-endian 32-bit cells. On this little-endian ARM64 device, `toybox od -t u4` interprets the same four bytes as a native little-endian integer, so the expected output mapping is:

- property bytes `00 00 00 00` → output `0` → rev00
- property bytes `00 00 00 01` → output `16777216` → rev01
- property bytes `00 00 00 02` → output `33554432` → rev02
- property bytes `00 00 00 03` → output `50331648` → rev03

If the shell supports a byte-oriented `od` invocation, `toybox od -An -t x1 -N 4` is preferable because it displays the raw bytes directly.

This property reports the revision encoded in the currently selected DTB. It is useful evidence about the bootloader's selection, but it is **not an independent measurement of the physical board revision**. If the bootloader selected a mismatched DTB, the property may simply repeat that mismatch. Cross-check with the touchscreen controller and other revision-specific hardware information.

## If Android does not boot or ADB is unavailable

There is no confirmed, safe software-only way established yet to read the physical board revision while the device is powered off. Do not try random dialer codes, engineering menus, bootloader commands, or flashing tools.

Safer options, in order:
1. If the tablet can boot normally, use the read-only device-tree check above.
2. If it cannot boot, ask an experienced repair technician to identify the board revision from the board's printed PCB marking or Samsung service documentation. Do not open the tablet yourself for this project.
3. Keep the physical revision unconfirmed until there is reliable independent evidence. Do not guess a DTB.

## Important limitation

A stock DTB may be selected by Samsung's bootloader using SoC/platform/subtype/revision information, but the exact S-BOOT selection algorithm has not been independently verified in this project. The DTBH table's revision ranges are decoded directly from AVG5; they do not by themselves prove the bootloader's complete selection behavior.

## Safety status

This procedure is read-only. It does not require Odin, PIT, repartitioning, bootloader unlocking, root, recovery flashing, or writing to the tablet. No flashing or tablet modification has been performed.
