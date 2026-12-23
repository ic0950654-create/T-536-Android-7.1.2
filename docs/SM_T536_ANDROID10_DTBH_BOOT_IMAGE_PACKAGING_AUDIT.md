# SM-T536 Android 10 — Samsung DTBH / boot-image packaging audit

Date: 2026-12-23
Target: Samsung SM-T536 / `matisse10wifikx` / Exynos7870
Android target: Android 10 / LineageOS 17.1 candidate

## Executive result

The exact-device kernel source and an Exynos7870 Samsung kernel packaging script provide strong source-level evidence that the SM-T536 Korean `matisse10wifi` board family uses Samsung's legacy **DTBH v2** multi-DTB container, not an arbitrary concatenation of the four DTBs. The script explicitly selects all four `matisse10wifi_kor_open_00..03` DTBs and supplies DTBH platform code `0x50a6` and subtype code `0x217584da`.

This is enough to identify the correct packaging family and the expected metadata values for a controlled *packaging-only* validation. It is **not** enough to build a flashable boot image: the exact AVG5 stock boot image/ramdisk, boot header and partition constraints, actual bootloader acceptance details, selected physical board revision, and the target Android 10 boot/ramdisk integration are not established.

## Exact-device DTB metadata

The pinned T536 kernel source is `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

Its four compiled DTB source files carry these root properties:

| DTB | model_info-chip | model_info-platform | model_info-subtype | hw_rev range |
|---|---:|---|---|---:|
| `matisse10wifi_kor_open_00.dtb` | 7870 | `android` | `samsung` | 0–0 |
| `matisse10wifi_kor_open_01.dtb` | 7870 | `android` | `samsung` | 1–1 |
| `matisse10wifi_kor_open_02.dtb` | 7870 | `android` | `samsung` | 2–2 |
| `matisse10wifi_kor_open_03.dtb` | 7870 | `android` | `samsung` | 3–255 |

The independent `dtbgen.sh` script in `jcadduono/android_kernel_samsung_exynos7870` explicitly handles `matisse10wifi` with Korean variants `kor|ktt|lgt|skt`, lists exactly these four DTBs, and sets:
- DTBH platform code: `0x50a6`
- DTBH subtype code: `0x217584da`
- DTB page size: 2048 bytes

The same script invokes the Exynos DTB tool with those values. This is unusually strong target-specific corroboration because the device name, Korean variant, and four source filenames match the pinned T536 kernel tree.

## DTBH v2 structure and tool behavior

The Samsung Exynos7870 hardware repository `Exynos7870/android_hardware_samsung-new`, commit `8783821c45e63c1cbcadee4bfd45f7b0e3391886`, contains the original host-side DTBH tooling:

- `dtbhtool/samsung_dtbh.h` defines `DTBH_VERSION 2`; the checked-in header is explicitly a dummy example with device-specific values disabled, so it must not be copied as the T536 configuration.
- `dtbhtool/dtbimg.c` reads each DTB's `model_info-chip`, `model_info-platform`, `model_info-subtype`, `model_info-hw_rev`, and `model_info-hw_rev_end`; it rejects DTBs whose platform/subtype strings do not match the target header. It records chip, numeric platform/subtype, revision bounds, offsets, padded sizes, and a 0x20 delimiter.
- The DTBH header is `DTBH` magic + version + entry count; each record contains eight 32-bit fields; DTB payloads are page-aligned; the implementation appends a zero end-of-table marker.
- The `dtbhtool/Android.mk` builds a host executable named `dtbhtoolExynos` and a separate `mkdtbhbootimg` executable.
- `dtbhtool/mkbootimg.c` accepts a DTB directory or prebuilt DTBH file and stores its size in a custom `dt_size` field. It writes the DTBH payload as a separate page-aligned boot-image section after the kernel/ramdisk/optional second stage.
- Its matching `bootimg.h` has a legacy Samsung-style header with `page_size`, `dt_size`, and `unused` fields. This is **not the same thing as Android 10 boot header version 2**. The words “DTBH v2” refer to the Samsung DTBH table format, not AOSP boot header v2.

The code shows how this toolchain creates and parses the legacy format. It does not independently prove that every S-BOOT revision accepts every generated image, nor does it replace validation against the actual SM-T536 stock boot image and bootloader.

## Android 10 format distinction

AOSP's Android 10 boot-image documentation permits DTB data in the boot image, but describes standard concatenated FDT blobs or DTB/DTBO-table formats and their corresponding boot-header fields. That generic Android 10 mechanism is distinct from Samsung's legacy DTBH v2 container and custom `dt_size` boot header.

Therefore:
- Do not append the four raw DTBs directly to `Image.gz`.
- Do not use generic `mkbootimg.py --dtb` or an Android boot-header-v2 layout as a substitute for the Samsung DTBH contract without evidence that the stock T536 bootloader supports that layout.
- The best-supported packaging candidate is the Samsung DTBH v2 path using the exact T536 metadata and 2048-byte page alignment, subject to stock-image and bootloader verification.
- Do not copy partition sizes, load offsets, command lines, signing behavior, or BoardConfig values from another Exynos7870 model.

## Remaining evidence gates before any boot image

1. Obtain and inspect the exact stock `T536KXU1AVG5` boot image and ramdisk from the matching KOO firmware; extract the actual header fields, kernel/ramdisk/DTBH ordering, page size, offsets, image size, and any signature/footer.
2. Confirm the stock boot image contains DTBH v2 and parse it with an independent unpacker; compare its metadata values to the source-derived T536 values above.
3. Establish the exact stock S-BOOT/bootloader version and whether the Android 10 kernel/ramdisk can retain the same legacy boot-image contract.
4. Determine the physical board revision from trusted device evidence. The four DTBs are alternatives; do not guess which one to package alone.
5. Reconcile the LineageOS 17.1 build's custom boot-image rule and host tool invocation with the pinned Android build snapshot; no generic variable is accepted without source proof.
6. Verify boot partition size and PIT/partition map from exact AVG5 evidence. These are currently unavailable; do not infer them from another universal7870 device.
7. Only after the above, create a non-flash test image in CI, unpack it again, compare every section and metadata field, and verify it fits the proven partition size. This remains a packaging test, not permission to flash.

## Safety and current status

- Existing CI run `51195119920` compiled `Image.gz` and all four explicit T536 DTBs. That does not create a boot image.
- No stock AVG5 boot image was unpacked in this audit; no exact boot-image size/offset/PIT values are asserted.
- No boot.img, recovery.img, flashable ZIP or OTA was generated.
- No tablet command, ADB, unlock, flash, wipe, recovery replacement or device operation occurred.

**Status: Samsung DTBH v2 is the source-supported T536 packaging candidate; exact stock boot-image/bootloader contract and Android 10 integration remain UNVERIFIED. No image is flash-ready.**

## Source references

- Pinned T536 rev00 DTS: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_00.dts
- Pinned T536 rev01 DTS: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_01.dts
- Pinned T536 rev02 DTS: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_02.dts
- Pinned T536 rev03 DTS: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/boot/dts/exynos7870-matisse10wifi_kor_open_03.dts
- Exynos7870 T536-aware DTB generation script: https://github.com/jcadduono/android_kernel_samsung_exynos7870/blob/twrp-6.0/dtbgen.sh
- Samsung Exynos DTBH tool source: https://github.com/Exynos7870/android_hardware_samsung-new/tree/8783821c45e63c1cbcadee4bfd45f7b0e3391886/dtbhtool
- AOSP Android 10 DTB placement documentation: https://source.android.com/docs/core/architecture/bootloader/dtb-images
- Successful four-DTB CI run: https://github.com/ic0950654-create/T-536-Android-7.1.2/actions/runs/51195119920


## Exact stock AVG5 firmware availability identified — 2026-12-23

A public firmware record matching the project's exact stock baseline has been located:
- Model: `SM-T536`
- PDA/AP: `T536KXU1AVG5`
- CSC: `T536KOO1AVG5` (KOO / South Korea)
- Android: 6.0.1
- Reported full package size: 1.37 GB
- Reported MD5: `002ed3d2cb766483ba0105ae48ab2717`

Samsung's own software-update record confirms SM-T536, build `T536KXU1AVG5`, Android 6.0.1, release date 2022-07-18, and security patch level 2017-06-01. A third-party firmware index lists the matching PDA/CSC and package details and states that the file is served from Samsung Cloud; the file itself has **not** been downloaded or independently hash-verified in this project.

This identifies a plausible exact source package from which the AP archive's boot image could be extracted. It does **not** yet provide the boot image, its header values, DTBH contents, ramdisk, partition size or bootloader evidence. Do not claim any of those are verified until the actual package is acquired and inspected. The user's Windows 10 32-bit / 2 GB RAM computer is not an appropriate host for a large Android source build, but it may still be able to handle a firmware archive with suitable free disk space and an archive tool; no download is assumed.

References:
- Samsung update record: https://doc.samsungmobile.com/SM-T536/000191170327/kor.html
- Matching firmware index (reported MD5 and package size): https://samfw.com/firmware/sm-t536/KOO/T536KXU1AVG5

**Gate status:** exact stock package identified publicly; package acquisition, MD5 verification, AP extraction, boot.img/DTBH inspection and stock header comparison remain OPEN.


## Low-bandwidth AP extraction path — 2026-12-23

The AP archive itself need not be uploaded to chat or copied into the public repository. The user has a Windows 10 32-bit / 2 GB RAM PC, so use a file-manager/archive-tool workflow rather than a local Android build or heavy extraction script:

1. If the downloaded firmware is the SamFW child archive named `AP_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip`, extract that ZIP locally to obtain the AP `.tar.md5` file. Do not extract or flash BL/CSC as part of this task.
2. Open the resulting AP `.tar.md5` with a compatible archive manager (for example, a 32-bit-compatible 7-Zip version or WinRAR). Browse its contents and extract only the member named `boot.img`; do not unpack every member.
3. Record the extracted file's exact name and byte size. If the archive tool reports an error, stop and report the exact error; do not rename or modify the image to bypass verification.
4. Before any further use, verify that the source package is the exact AVG5 KOO AP and compare the full firmware package against the reported MD5 `002ed3d2cb766483ba0105ae48ab2717` if the full package is available. The reported hash belongs to the full package, not automatically to the AP child archive or boot.img.
5. Do not upload the proprietary stock `boot.img` to the public GitHub repository or redistribute it. The repository should contain only analysis notes, metadata, and hashes unless redistribution rights are independently established. If a small extracted image is shared privately for analysis, first check its size and avoid exposing personal data.

This is a proposed extraction workflow only. The user has not confirmed downloading the package or extracting `boot.img`. No file was acquired, extracted, uploaded, or inspected in this step. No device-side action is involved.


## Actual uploaded boot.img structural inspection — 2026-12-23

The user uploaded a file to this repository at boot.img. The GitHub connector fetched the exact repository object and its bytes were decoded and inspected read-only. This is a real file inspection, not an inferred result from the screenshot.

- Repository path: boot.img
- Git blob SHA: 4ecc53e01fd2405e80d5f79fd9750a9fd3231b64
- File size: 17,348,896 bytes (16,942.28 KiB)
- Boot magic: ANDROID!
- Legacy boot header page size: 2048 bytes
- Kernel size: 14,176,944 bytes
- Ramdisk size: 2,706,141 bytes
- Second-stage size: 0
- Header dt_size: 460,800 bytes
- Computed DTBH section offset: 16,887,808 bytes
- Computed DTBH section end: 17,348,608 bytes, within the file
- Exactly one DTBH magic occurrence was found at the computed DT section start.

The DTBH header decodes as version 2 with four records. All four records contain chip 7870, platform code 0x50a6, subtype code 0x217584da, and 2048-byte page alignment. The four revision ranges are exactly 0–0, 1–1, 2–2, and 3–255. Each DTB payload is 114,688 bytes; offsets are 2,048, 116,736, 231,424, and 346,112 bytes relative to the DTBH section. This matches the previously identified T536 Korean DTB metadata and all four revision alternatives.

**Interpretation:** the uploaded image is structurally a legacy Android boot image containing a Samsung DTBH v2 section whose metadata matches the source-derived SM-T536 Korean matisse10wifi DTB family. This is strong evidence of correct format and device-family metadata. It does not independently prove the file was extracted from the exact AVG5 KOO firmware: the repository filename/path and matching size alone are not provenance. The original stock package identity, cryptographic hash chain, stock ramdisk provenance, S-BOOT acceptance, and physical board revision are still unverified. The four-entry table is not evidence that the device's actual revision is known.

The file has not been flashed, repacked, modified, or used to create a boot image. No tablet operation occurred.

### Workflow note / user constraint

The user was working from a phone and could not install an archive app. The earlier local PC extraction steps above are therefore not an immediate next action for the current workflow. The user instead uploaded the extracted boot.img directly to the existing repository. The repository audit workflow file .github/workflows/stock-bootimg-audit.yml was added at commit 1ecea1f847209a422858d5ebc16308e1f3126c6f, but no successful workflow run has yet been observed; do not report it as executed. The structural values above were independently parsed from the repository file through the GitHub connector.

**Updated status:** stock-format/DTBH structural inspection PASSED; exact AVG5 provenance and bootloader acceptance remain OPEN; no image is flash-ready.


## Workflow correction — phone-only upload path (2026-12-23)

The earlier local archive-manager extraction procedure above is historical guidance and is not applicable to the user's current phone-only situation (no app installation available). The user subsequently uploaded a `boot.img` object directly to the repository, and its structure was inspected read-only as documented above. Do not ask the user to repeat the extraction or install an archive app. This upload does not establish exact AVG5 KOO provenance. The four DTBH revision ranges are 0–0, 1–1, 2–2, and 3–255; specifically, REV03—not REV02—covers 3–255. No successful run of `.github/workflows/stock-bootimg-audit.yml` has been observed; structural parsing was performed independently from the repository object.
