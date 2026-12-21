# SM-T536 KOO AVG5 boot image analysis

Date: 2026-12-21  
Repository: `ic0950654-create/T-536-Android-7.1.2`

## Result

The dedicated GitHub Actions workflow completed successfully:

- Run: [50759806450](https://github.com/ic0950654-create/T-536-Android-7.1.2/actions/runs/50759806450)
- Job: `preserve-avg5-boot` (job ID `156636102102`)
- Artifact: `sm-t536-avg5-boot-preserved` (artifact ID `17421315347`)
- Artifact size: 18,656,745 bytes
- Artifact ZIP SHA-256: `964e3f46f569463e7127ef24f20e550d3d270ebd1d6e260e546aed23e4c412d3`
- Artifact retention: 14 days; scheduled expiry 2027-01-04 08:37:34 UTC (2027-01-04 17:37:34 KST).
- The artifact was downloaded and its ZIP contents inspected.

The workflow installed samloader, looked up the exact SM-T536/KOO firmware, downloaded only the AP package, extracted `boot.img`, ran `samloader verify-md5`, parsed boot-image fields, split the kernel and ramdisk, and uploaded the compact evidence artifact. No tablet was connected or modified.

## Exact firmware identity

```
T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5
```

AP archive member inventory recorded by the workflow:
- `boot.img`
- `recovery.img`
- `system.img`
- `modem.bin`

## Parsed boot image values

| Field | Observed value |
|---|---:|
| Model / CSC | SM-T536 / KOO |
| boot.img size | 17,348,896 bytes |
| boot.img SHA-256 | `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762` |
| Magic | `ANDROID!` |
| Header interpretation | legacy Android boot image, v0-style fields |
| Kernel size | 14,176,944 bytes |
| Kernel load address | `0x10008000` |
| Ramdisk size | 2,706,141 bytes |
| Ramdisk load address | `0x11000000` |
| Second-stage size | 0 bytes |
| Second-stage address | `0x10f00000` |
| Tags address | `0x10000100` |
| Page size | 2,048 bytes |
| Board name | `SRPOL30A000KU` |
| Kernel offset | 2,048 bytes |
| Ramdisk offset | 14,180,352 bytes |
| Ramdisk signature | gzip |
| Raw 32-bit word at header offset 40 | 460,800 (`0x00070800`) |

The workflow split the stock kernel to `stock-kernel.bin` and ramdisk to `stock-ramdisk.img`. These are extracted stock components, not a newly built kernel or recovery image.

## Important parser caveat

The workflow's JSON currently labels the raw 32-bit word at byte offset 40 as `dt_size_header_field` and uses it in a trailing-byte calculation. That label is **not yet independently validated against Samsung's exact boot-header layout**. Treat 460,800 as a raw observed header word only, not as a confirmed DTB size. The actual DTB placement, format, and relationship to the trailing 288 bytes still need binary validation with a suitable boot-image/DTB parser and comparison to the matching device tree source.

Likewise, the values above describe the extracted image structure. They do not prove that a modified boot image will boot.

## What this establishes

- Exact KOO AVG5 firmware was selected by model and region.
- The AP archive's built-in MD5 verification command completed successfully.
- The extracted boot image has Android boot magic and a recorded SHA-256.
- The kernel and gzip-signature ramdisk were split using the parsed sizes and offsets.
- A compact artifact containing the boot image, split components, metadata, firmware history, and archive inventory was uploaded and downloaded for inspection.

## Still unknown / not approved

- Exact DTB/DTBO arrangement and contents.
- Full kernel configuration and toolchain compatibility for Android 7.1.2.
- Ramdisk file contents and required init/fstab/sepolicy changes.
- Verified partition geometry and PIT.
- Complete stock restore procedure and recovery validation.
- Vendor blobs and Android 7.1.2 HAL compatibility.
- A successful build or boot test.

## Safety status

No ROM ZIP, flashable boot image, recovery image, or PIT has been built or approved. Do not flash the extracted stock components or any experimental image. Keep the original firmware and a verified restore path available; any future device-side test must be supervised by an experienced adult.
