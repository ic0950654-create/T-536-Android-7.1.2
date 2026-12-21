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


## Follow-up binary inspection: DTBH / FDT and ramdisk — 2026-12-21

The downloaded ZIP was unpacked locally and the ramdisk and bytes after the kernel/ramdisk sections were inspected directly.

### Samsung DTBH container and four FDT blobs — corrected byte layout

A byte-level re-check of the preserved AVG5 boot image established the following layout:

- The post-ramdisk area begins at image byte offset **16,887,808** and starts with ASCII magic `DTBH`.
- The Samsung DTBH table occupies the first **2,048-byte page**. It is **not** a 288-byte header.
- The boot-header-declared DTB payload/table area is **460,800 bytes**.
- The table is version 2 and contains four records. Each record is eight little-endian 32-bit words.
- Record allocations are 114,688 bytes each; the FDT total sizes are smaller and the remainder is padding.

| Entry | Board revision | Offset within DTBH area | Allocated size | FDT total size |
|---|---|---:|---:|---:|
| 1 | rev00 (0..0) | 2,048 | 114,688 | 113,508 |
| 2 | rev01 (1..1) | 116,736 | 114,688 | 113,538 |
| 3 | rev02 (2..2) | 231,424 | 114,688 | 113,366 |
| 4 | rev03 (3..255) | 346,112 | 114,688 | 113,418 |

All four FDTs contain `samsung,exynos7870` compatible strings and board descriptions identifying MATISSE10 WIFI KOR OPEN revisions 00 through 03. The 288 bytes after the declared DTBH area are outside that area and begin with `SEANDROIDENFORCE`; they are not the DTBH header.

The table records provide strong evidence of the intended revision ranges and DTB offsets. Samsung S-BOOT's exact matching algorithm has not been independently verified. The currently running DTB property reports rev03, but this is not an independent physical PCB measurement.

The extracted FDT files are research material only and are not flashable images.

### Ramdisk archive inspection

- `stock-ramdisk.img` passes gzip integrity testing.
- Gzip-decompressed size: **5,467,648 bytes**.
- The archive contains 53 filesystem entries (including directories and symlinks).
- Notable files: `init`, `init.rc`, `init.samsungexynos7870.rc`, `init.wifi.rc`, `fstab.samsungexynos7870`, `default.prop`, `sepolicy`, `file_contexts`, `property_contexts`, `service_contexts`, `sbin/adbd`, and two kernel modules under `lib/modules` (`ansi_cprng.ko`, `cnss_sdio.ko`).
- `init.zygote32.rc` and `ro.zygote=zygote32` show that the stock Android userspace is configured for a 32-bit zygote.
- The fstab references named partitions `SYSTEM`, `CACHE`, `USERDATA`, `EFS`, and `HIDDEN` under `/dev/block/platform/13540000.dwmmc0/by-name/`; it also defines removable SD and USB storage rules. This is useful naming evidence, but it does not provide partition sizes or offsets.
- The ramdisk's fstab uses `verify` for SYSTEM and `encryptable=footer` for USERDATA. These stock settings must be reviewed when designing a new verified-boot and encryption configuration; do not blindly copy them.
- The stock ramdisk includes a prebuilt SELinux policy and context files. The DTB command line strings observed in the DTBs include `androidboot.selinux=disabled`; a new build must not blindly inherit that insecure stock setting.

### DTB command-line and source compatibility warning

The four DTBs' embedded command-line strings include `androidboot.hardware=samsungexynos7870`, `firmware_class.path=/vendor/firmware`, and `androidboot.selinux=disabled`. Their board strings align with the exact-device kernel DTS source family already collected. However, this does not resolve the previously noted inconsistency in the common DTSI's model text or prove all peripheral configuration is correct for the physical unit.

### Remaining work

- Decode the Samsung DTBH entry structure and confirm bootloader revision selection.
- Parse each FDT structurally with `dtc`/libfdt and compare all nodes/properties with the pinned kernel DTS/DTSI sources.
- Identify the physical tablet's hardware revision before selecting a DTB.
- Audit all ramdisk init services, module loading, fstab, SELinux policy, and vendor dependencies for an Android 7.1.2 port.
- Determine actual partition sizes/offsets from a trusted PIT; the fstab names alone are insufficient.

These checks are research-only. No kernel was built and no tablet was flashed.


### Exact DTBH record-table decode — correction and confirmation

A byte-level re-check decoded the DTBH container at image offset 16,887,808:

- `DTBH`, version 2, 4 records.
- Table header/records occupy a 2,048-byte page-aligned table area (not 288 bytes; the earlier 288-byte interpretation was incorrect).
- Each record is 8 little-endian 32-bit words: chip 7870, platform 0x50a6, subtype 0x217584da, hardware revision start/end, DTB offset, allocated DTB size, and 0x20 delimiter.
- Revision ranges and DTB offsets in the DTBH area:
  - rev00: 0..0, offset 2,048, allocation 114,688 bytes.
  - rev01: 1..1, offset 116,736, allocation 114,688 bytes.
  - rev02: 2..2, offset 231,424, allocation 114,688 bytes.
  - rev03: 3..255, offset 346,112, allocation 114,688 bytes.
- The boot header declares the DTBH area as 460,800 bytes. The following 288 bytes are outside that declared area and begin with `SEANDROIDENFORCE`; they must not be mistaken for the DTBH header.
- FDT blobs begin at the record offsets above; their declared FDT sizes are smaller than the 114,688-byte record allocations, which include page padding.

This corrects the earlier provisional FDT offsets and the mistaken 288-byte header description. The exact table structure and revision metadata are now directly decoded from the stock image. Samsung S-BOOT's precise matching behavior and the physical tablet's revision remain unverified.

## AVG5 secure-world init and device-node wiring — 2026-12-21

The preserved AVG5 stock ramdisk was unpacked read-only and its CPIO init files inspected. The main `init.rc` defines an active MobiCore service (`/system/bin/mcDriverDaemon`) with trusted-application payloads under `/system/app` and `/system/app/mcRegistry`, and an active Gatekeeper service (`/system/bin/gatekeeperd /data/misc/gatekeeper`). It also creates `/data/misc/gatekeeper`, `/data/app/mcRegistry`, and `/efs/TEE`.

`init.samsungexynos7870.rc` contains a second MobiCore service stanza commented out; it is not the active main init service. The same Samsung init fragment defines a disabled `secure_storage_daemon` service and starts it on `ro.securestorage.knox=true` or `ro.securestorage.support=true`, creating `/dev/.secure_storage` and restoring its SELinux context. The ramdisk's ueventd fragments assign permissions to `/dev/mobicore` and `/dev/mobicore-user`.

This is exact AVG5 Android 6.0.1 startup evidence, not an Android 10 port recipe. Map these device nodes and any TEE shared-memory/ICCC interfaces against the pinned T536 3.18.14 kernel before deciding which daemons or policies can be retained. Do not copy the legacy init sequence blindly.

## Exact-device DTBH build-tool source found — 2026-12-22

A public Exynos7870 kernel source script `dtbgen.sh` was inspected. Its
device switch contains an explicit `matisse10wifi` + `kor|ktt|lgt|skt`
case and enumerates four source DTBs:
- `exynos7870-matisse10wifi_kor_open_00`
- `exynos7870-matisse10wifi_kor_open_01`
- `exynos7870-matisse10wifi_kor_open_02`
- `exynos7870-matisse10wifi_kor_open_03`

It sets the same DTBH platform code `0x50a6`, subtype code
`0x217584da`, and 2048-byte DTB page alignment seen in the preserved
AVG5 image. The script builds DTBs with the kernel's DTC and invokes
`scripts/dtbTool/dtbTool` to create the DTBH container. This is strong
source-level corroboration of the exact T536 Korean four-revision DTB
family and a concrete candidate packaging path.

The Android 10-era SM-T580 reference BoardConfig separately uses
`BOARD_KERNEL_SEPARATED_DT := true`, `TARGET_CUSTOM_DTBTOOL :=
dtbhtoolExynos`, and custom Samsung boot-image tooling. Its header file
defines DTBH v2, platform/subtype codes, and eight 32-bit words per entry.
A newer Exynos7870 device-tree README describes the DTBH tooling as
LineageOS Samsung hardware tooling and says it appends DTBH after kernel
and ramdisk.

### Important limitations
- The public dtbgen.sh is a source lead, not proof that its entire kernel
  revision matches the pinned T536 kernel commit or Android 10 build tree.
- Do not execute this script as-is: it hardcodes a developer's local
  toolchain path, deletes files in its generated DTB output directory,
  and must be adapted/reviewed in a clean host build environment.
- The T580 mkbootimg/partition constants and device tree settings are not
  copied.
- The four DTBs are exact family candidates, but physical PCB revision and
  S-BOOT's selection behavior are still unconfirmed.
- This source does not validate the SEANDROIDENFORCE trailer, boot-image
  header hash/checksum, boot partition capacity, or AVB/signature behavior.

Decision: DTBH generation is no longer an entirely unknown subsystem; an
exact T536-family source path is identified. It remains a host-side
reproducibility task before Android 10 boot packaging can be considered
complete. No tool was executed, no boot image generated, and no device
operation performed.

Reference source:
- `jcadduono/android_kernel_samsung_exynos7870/dtbgen.sh`
- `Valera1978/android_device_samsung_gtaxlwifi/include/samsung_dtbh.h`
- `Valera1978/android_device_samsung_gtaxlwifi/BoardConfig.mk`
