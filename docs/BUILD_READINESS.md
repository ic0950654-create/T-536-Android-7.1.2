# Build readiness tracker

> **Active target changed on 2026-12-21: direct Android 10 / LineageOS 17.1 candidate.** Any Android 7.1.2-specific checklist below is historical/reference evidence, not the active release target. Android 7/8/9 are not prerequisites.

Last updated: 2026-12-25
- Added a low-memory, read-only ZIP helper that extracts only the exact `MATISSE10WIFI_KOR_OPEN.pit` member, plus synthetic tests and a dedicated CI workflow. This removes the need to unpack multi-gigabyte AP/BL/CSC payloads just to obtain a PIT from a ZIP archive. It does not obtain the archive, prove APD1↔AVG5 equivalence, or close the exact AVG5 partition-geometry gate; see `docs/SM_T536_ANDROID10_PIT_ARCHIVE_EXTRACTION.md`.
- Partition-scope correction: the existing AVG5 `system.img` inventory contains no `*.rc` files (only `etc/init.goldfish.sh` and `etc/init.sec.boot.sh` are init-named paths). The current system-only RC collector cannot establish the stock service graph; exact AVG5 boot-ramdisk inspection is still required. Location APK/config path presence is known, but manifest permissions/components and actual native loading remain unverified.
- Partial AVG5 location-stack mapping recorded: the stock `gps.default.so` direct dependency set does not include the four unresolved Qualcomm FLP/IZat candidates; stock paths include FusedLocation/SLocation APKs and GPS/location configuration/permission files. A read-only follow-up CI audit is collecting init RC contents and AAPT manifest/permission/component metadata; run `51024384512` has completed successfully; artifact `17533206080` confirms the FusedLocation provider service declaration and captures the SLocation manifest/config metadata. This closes the pending static inventory only, not GNSS ABI/runtime compatibility. See `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`.
- Completed exact AVG5 system-image symlink follow-up (workflow run `51023396364`, artifact `17530744474`): 155 symlinks scanned; `libGLESv3.so` resolves to in-image `libGLESv2.so` (ELF32 ARM, SONAME `libGLESv2.so`); the other six candidate basenames have no exact system-file or system-symlink match. This is system-image-only evidence, not proof of absence from other partitions/framework/runtime. Detailed report: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. No proprietary payloads or device changes.
- Expanded APF4 common-init import/service inventory: five imported rc files and legacy GPS, Bluetooth transport, storage FUSE, RPMB, PARAM provisioning, debugfs, preload, and vendor daemon hooks classified. All remain reference-only; Android 10 init graph is not authored or activated.
- APF4 exact-model stock init/service reference audited: legacy CNSS SDIO Wi-Fi load path, Wi-Fi-only RIL handling, and security/provisioning daemons identified. APF4 is reference-only (not AVG5); no legacy init scripts were activated or copied into Android 10.
- Android 10 fs_mgr/fstab and userdata-encryption source audit completed; stock `encryptable=footer` is explicitly not accepted as an Android 10-ready FBE decision. The fstab remains a commented research template pending exact AVG5 PIT, kernel encryption support, and recovery/vold validation.

## Current state
- Documentation: research, ELF ABI/dependency inventory, LineageOS 17.1 ABI make-logic review, Korean board-revision/GPIO audit, fresh AVG5 driver/firmware inventory, and an immutable LineageOS 17.1 manifest-repository snapshot recorded through 2026-12-22. Generic Android 10 cgroup/init/task-profile research and the host build-environment baseline research are also closed; actual host provisioning and target-specific implementation remain pending.
- Kernel candidate: exact source/config/toolchain baseline successfully built to Image.gz in kernel-only CI; Android 10 integration not built. **Generic Android 10 cgroup research is complete**: cgroups.json, task_profiles.json and init.rc were cross-checked against the T536 defconfig and pinned kernel source. Device-specific profile/init reconciliation and a final kernel config diff remain implementation work pending product-inheritance audit; see `docs/SM_T536_ANDROID10_CGROUP_KERNEL_COMPATIBILITY_AUDIT.md`. Follow-up source audit confirms the pinned defconfig builds Image.gz with DTBs separately (appended-DTB disabled), has MODVERSIONS enabled, and still disables CPUSETS/MEMCG/BLK_CGROUP; Android build invocation and final config/toolchain pin remain open. See `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.
- Device tree: non-buildable templates only; four Korean DTS revision variants and material GPIO differences documented, but no active Android 10 DTB package. Exact-device display backlight source research is now closed: panel PWM/KTD3156B and Exynos LCD PWM backlight config are mapped; Android 10 Lights HAL/runtime remains unimplemented. See `docs/SM_T536_ANDROID10_LIGHTS_BACKLIGHT_AUDIT.md`. Vibrator/haptics source research is also closed: no actuator node in the four board DTS variants/common DTSI and relevant haptics/timed-output kernel options are disabled; physical actuator presence is not established. See `docs/SM_T536_ANDROID10_VIBRATOR_SOURCE_AUDIT.md`.
- Vendor blobs: no proprietary payload copied or approved. Fresh exact AVG5 audit artifact `17525404422` confirms QCA CLD module dependency/SDIO alias and candidate WLAN/BT firmware files, plus target audio/sensor HAL and mixer XML paths/hashes; firmware request mapping, XML contents, HAL API closure and seven candidate unresolved ELF dependency names remain open.
- Boot image: legacy header, page size, addresses, four-DTB DTBH structure, and stock image-ID recipe audited; bootloader acceptance and physical revision selection remain unknown.
- Partition map: stock by-name labels, mount points and filesystems known; exact AVG5 PIT geometry and capacities remain unknown.
- Stock restore package: full trusted AP/BL/CSC + PIT restore set not verified and assembled.
- Android 10 source: LineageOS 17.1 manifest snapshot identified (`c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`); resolved project-SHA manifest and full source sync not completed.\n- ROM ZIP / Android 10 boot image: not built.

## Build gates
| Gate | Required evidence | Status |
| --- | --- | --- |
| Exact identity | SM-T536 / matisse10wifikx / Exynos7870 established by exact-device project and stock evidence | Pass (research) |
| Stock baseline | T536KXU1AVG5 / KOO / Android 6.0.1 and preserved boot/system evidence | Pass (baseline) |
| Architecture | 32-bit ARM stock userspace, zygote32 and ELF32 HALs; full vendor closure and final Android 10 ABI choice still open | Partial |
| Boot format | Legacy header, 2048-byte page, addresses and four DTBH FDT candidates analyzed; packager/bootloader selection unresolved | Partial |
| Partitions | Names/mounts/filesystems known from stock fstab; PIT sizes/offsets/capacities unavailable | Partial |
| Kernel | Pinned source/config/toolchain successfully produced Image.gz in CI; Android 10 integration/DTB packaging still pending | Partial |
| Device tree | Only research templates; no active BoardConfig/product/Android 10 DTS package | Blocked |
| Vendor | Exact AVG5 module/HAL/firmware path+hash inventory expanded; actual approved blob payload, firmware request mapping, XML contents, ELF closure and Android 10 interface compatibility incomplete | Partial / hard build gate |
| Recovery | Exact trusted stock AP/PIT restore package not verified or preserved as a complete archive | Blocked |
| ROM | Reproducible host build and artifact validation | Blocked |

## Release rule
Do not publish or install a flashable artifact until every required gate is passed. Never treat a successful compile as proof that the tablet will boot or that its hardware will work.

## Community availability cross-check
- [x] Checked current Galaxy Tab 4 community firmware index: Android 7.1.2 packages are listed for SM-T530/SM-T531, not SM-T536.
- [x] Checked a January 2026 SM-T536 discussion: community moderator reports no unofficial ROM for the Korean Exynos SM-T536 and warns against using global Snapdragon-model builds.
- Result: confirms there is no verified prebuilt SM-T536 Android 7.1.2 package in the reviewed sources. A device-specific port remains research/build work, not an install-ready download.


## PIT / partition-map research — 2026-12-21

- Samsung's official update page confirms the baseline firmware record: SM-T536, build T536KXU1AVG5, Android 6.0.1, release date 2022-07-18.
- Public PIT indexes list a Korean SM-T536-specific PIT filename: `MATISSE10WIFI_KOR_OPEN.pit`.
- This is a filename/index-level lead only. The actual PIT binary has not been obtained from a trusted source or parsed; no partition offsets, block counts, or BOOT/RECOVERY sizes are asserted.
- A third-party firmware listing identifies the full KOO firmware package and AP/BL/CSC components, but it is not a substitute for validating the exact package checksum and extracting its PIT locally.
- Do not download or flash a PIT from an unverified mirror. Do not enable Odin Re-Partition. A wrong PIT can damage the device's partition layout.
- Next evidence gate: obtain the exact official T536KXU1AVG5 package through a trusted Samsung firmware channel, verify its checksum, inspect the CSC archive for the embedded PIT, parse it read-only, then compare BOOT and RECOVERY partition capacities with the stock images. No flashing is part of this research step.


## Stock firmware package identification — 2026-12-21

Reference baseline:
- Model: `SM-T536`
- CSC: `KOO`
- PDA/AP: `T536KXU1AVG5`
- CSC build: `T536KOO1AVG5`
- Android: `6.0.1`
- Package listing size: approximately 1.37 GB
- Third-party index reports MD5: `002ed3d2cb766483ba0105ae48ab2717`
- Official Samsung update history: https://doc.samsungmobile.com/SM-T536/000191170327/kor.html
- Package metadata listing: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5

Important limitation:
- The firmware archive has not been downloaded or inspected in this environment. The listed MD5 is a third-party index value, not independently verified here.
- Do not treat the package listing as proof that a PIT is embedded in a particular archive or that boot/recovery partition sizes are known.
- No download, extraction, PIT parsing, or flashing was performed as part of this research.
- Next offline analysis (with adult supervision): obtain the exact KOO package from a trusted Samsung firmware source, verify the full archive hash against an independently trusted value, list archive members, identify the AP/BL/CSC contents, and inspect any PIT read-only. Keep Odin Re-Partition disabled; do not flash a PIT.


## Firmware archive member inventory (listing metadata only) — 2026-12-21

The SamFw package listing exposes these child archive names and approximate sizes:
- AP: `AP_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 1.31 GB.
- BL: `BL_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 1.13 MB.
- CSC: `CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — approximately 29.36 MB.
- The listing does not show a separate CP child archive for this Wi-Fi tablet package.

This is web listing metadata only. The archives have not been downloaded, their contents have not been listed locally, and no boot/recovery image or PIT has been extracted. Do not infer exact image names, sizes, or partition capacities from these archive sizes. Next inspection requires the actual verified archive files and read-only extraction.


## Archive-content access check — 2026-12-21

- Rechecked the SamFw listing. It confirms the AP, BL, and CSC child archive names and listed sizes, but the page's download controls require an interactive download/login flow.
- The web research environment could not retrieve the archive bytes; therefore no claim is made about the actual contents of AP/BL/CSC.
- Samsung's public update-history page confirms only the software release metadata; it does not expose the firmware archive for direct inspection.
- Result: boot.img, recovery.img, DTB, PIT, and partition capacities remain unverified. Do not create device configuration values from archive filenames or package sizes.
- To continue binary inspection, the actual package must be downloaded locally from a trusted source and supplied as an uploaded file. Until then, work is limited to source/document research; no tablet-side action or flashing is needed.


## Existing public stock-dump asset discovery — 2026-12-21

A previously recorded public exact-model stock dump repository was re-opened and its root contents inspected:
- Repository: https://github.com/Exynos7870-labs/samsung_matisse10wifikx_dump
- Branch: `matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`
- README identifies Samsung, codename `matisse10wifikx`, Android 6.0.1, build `T536KXU1APF4`, fingerprint `samsung/matisse10wifikx/matisse10wifikx:6.0.1/MMB29K/T536KXU1APF4:user/release-keys`, and userspace ABI `armeabi-v7a,armeabi`.
- Root listing contains `boot.img` (17,279,264 bytes), `recovery.img` (17,938,720 bytes), plus extracted `boot/`, `recovery/`, `bootimg/`, `bootdts/`, and `system/` directories and `all_files.txt`.
- The inventory lists `boot/kernel` and `recovery/kernel` at 14,169,904 bytes, and `bootimg/00_kernel` at 16,820,224 bytes.

This is valuable existing reference material and means the user does NOT need to upload the large SamFW archive just to begin preliminary boot/recovery research. However, this dump is APF4, not AVG5. Its boot/recovery images and proprietary files are reference-only until their build compatibility with AVG5 is checked. The dump is not the original SamFW firmware package, does not establish the AVG5 PIT/partition map, and must not be flashed. Binary image header/DTB inspection and partition geometry remain pending; repository file listing alone is not a binary validation.


## Exact AVG5 AP download and boot.img extraction — verified from prior GitHub Actions run (2026-12-20)

The separate LCH-OS repository contains workflow `.github/workflows/avg5-extract.yml`. Its recorded run was independently rechecked:
- Workflow run: `50642744588` (run #2), completed successfully on 2026-12-20.
- Job: `download-and-inspect`, conclusion `success`.
- The completed job's step list confirms: Samsung downloader installation, exact AVG5 release lookup, AP-only download and `boot.img` extraction, then artifact upload.
- The workflow file at the run's exact commit (`67a83244a05bceb2c28fa3660f56a69863f99934`) verifies the extracted file begins with Android boot magic `ANDROID!`, records a SHA-256 checksum, and runs `samloader verify-md5` on the AP archive.
- Uploaded artifact: `sm-t536-avg5-boot-inspection`, artifact ID `17372587468`, reported size 1,473,067,588 bytes, not expired at the time of this check; scheduled expiry 2026-12-27 15:19:30 UTC (2026-12-28 00:19:30 KST).
- The artifact upload manifest in that workflow includes `boot.img`, `boot.sha256`, `ap-contents.txt`, and the full `AP_*.tar.md5` archive.

Important distinction:
- This proves the exact AVG5 AP archive was downloaded in GitHub Actions, the `boot.img` member was extracted and its Android magic checked, the AP archive MD5 was verified by samloader, and the files were uploaded as a temporary Actions artifact.
- It does NOT prove that the boot header fields, kernel, ramdisk contents, DTB, partition geometry, or compatibility with a new Android 7.1.2 build were analyzed.
- The artifact is temporary (7-day retention) and is not a permanent commit in this Android-upgrade repository. It must be retrieved and preserved before expiry if its contents are needed.
- Do not flash the artifact or treat a successful extraction as a boot test.

Updated evidence status:
| Evidence | Status |
| --- | --- |
| Exact AVG5 AP downloaded in Actions | Verified successful run |
| AVG5 `boot.img` extracted | Verified successful run |
| AP archive MD5 check | Workflow ran `samloader verify-md5` successfully |
| Boot image magic | Verified as `ANDROID!` by workflow |
| SHA-256 file generated and value recovered from logs | Verified: `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762` |
| Header / offsets / page size / DTB layout | Not yet inspected |
| Kernel and ramdisk contents | Not yet inspected in this repo |
| Permanent copy in this repo | Not present |

### Retrieved execution-log details
- Extracted AVG5 `boot.img` size: **17,348,896 bytes**.
- Extracted `boot.img` SHA-256: `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`.
- The execution log shows the exact firmware version string `T536KXU1AVG5/T536KOO1AVG5/T536KXU1AVG5/T536KXU1AVG5`, archive member list (`boot.img`, `recovery.img`, `system.img`, `modem.bin`), and successful completion of the boot-magic check.
- The historical run used a **basic magic-only check**; it did not run the newer header/DTB parsing code now visible in the workflow file. Do not attribute those newer checks to the old run.
- The connector's artifact-download action was retried but returned an internal `UNKNOWN: Action failed` error. The artifact's existence and expiry were confirmed earlier, but its bytes have still not been retrieved into this repository.

| Extracted image | Size | SHA-256 |
| --- | ---: | --- |
| AVG5 `boot.img` | 17,348,896 bytes | `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762` |

This checksum is a useful identity record, not a substitute for the image itself. No flashable image has been produced.



## Compact AVG5 boot preservation workflow — 2026-12-21

- Added a dedicated workflow in the companion LCH-OS repository: `.github/workflows/avg5-preserve.yml`.
- Workflow run: [50759679366](https://github.com/ic0950654-create/LCH-OS/actions/runs/50759679366), job ID `156635668466`.
- The workflow is configured to download only the exact SM-T536 KOO `T536KXU1AVG5` AP package, extract `boot.img`, verify the AP archive MD5, parse legacy Android boot header fields, split kernel and ramdisk, and upload a compact 14-day artifact without retaining the full 1.4GB AP archive.
- At the time of this update, the run is in progress at the Samsung downloader installation step. No new artifact has been confirmed yet.
- This workflow does not flash the tablet or modify device partitions. Its header parser records observed values without assuming a particular page size or board name.


## Correction: compact AVG5 boot extraction and parsing completed — 2026-12-21

The earlier statements above that the AVG5 boot header and kernel/ramdisk had not been inspected were accurate at the time they were written, but have since been superseded by a successful workflow in this repository.

- Workflow run [50759806450](https://github.com/ic0950654-create/T-536-Android-7.1.2/actions/runs/50759806450) completed successfully.
- Exact SM-T536 KOO AVG5 AP package was downloaded; archive MD5 verification completed.
- `boot.img` was extracted (17,348,896 bytes; SHA-256 `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`).
- Header parsing recorded a 2,048-byte page size, 14,176,944-byte kernel, 2,706,141-byte gzip-signature ramdisk, and board name `SRPOL30A000KU`.
- Kernel and ramdisk components were split and included in artifact `sm-t536-avg5-boot-preserved`, ID `17421315347`. The 18,656,745-byte artifact was downloaded and inspected. Its ZIP SHA-256 is `964e3f46f569463e7127ef24f20e550d3d270ebd1d6e260e546aed23e4c412d3`; scheduled expiry is 2027-01-04 08:37:34 UTC.

Important caveat: the parser recorded the raw 32-bit value at header offset 40 as 460,800, but its interpretation as a DTB-size field is not yet independently validated. DTB placement/layout remains an open gate. See [AVG5_BOOT_ANALYSIS.md](AVG5_BOOT_ANALYSIS.md) for detailed evidence and limitations.

Updated gates:
| Gate | Status |
| --- | --- |
| Exact AVG5 AP download and archive MD5 verification | Verified |
| AVG5 boot.img extraction and SHA-256 | Verified |
| Basic boot header fields, kernel/ramdisk split | Parsed; independent format review still required |
| DTB/DTBO placement and contents | Pending |
| Partition geometry / PIT | Pending |
| Kernel build and boot validation | Pending |
| Device tree, vendor, recovery, and ROM build | Pending |


## Follow-up: DTB and ramdisk inspection completed — 2026-12-21

A direct local inspection of the downloaded compact AVG5 artifact supersedes the earlier DTB-pending note above:

- The post-ramdisk region begins at offset 16,887,808 with Samsung `DTBH` magic.
- A 288-byte DTBH header is followed by a 460,800-byte DTB payload.
- Four bounded FDT blobs were identified for MATISSE10 WIFI KOR OPEN revisions 00, 01, 02, and 03. Their sizes are recorded in `docs/AVG5_BOOT_ANALYSIS.md`.
- The ramdisk gzip integrity check passed; decompressed size is 5,467,648 bytes.
- The ramdisk contains stock init scripts, fstab, SELinux policy/context files, and module files. It sets `ro.zygote=zygote32` and uses `init.zygote32.rc`.
- Stock fstab provides partition *names* but not sizes or offsets. The DTB revision appropriate to the physical tablet is not yet known.

The raw 460,800-byte header value is now corroborated as the DTB payload length in this image. The Samsung DTBH table semantics and bootloader board-revision selection still need validation. Full structured FDT decoding/node-by-node source comparison is pending because a device-tree compiler/libfdt validation has not yet been run.

Updated evidence gates:
| Gate | Status |
| --- | --- |
| AVG5 boot header, kernel and ramdisk split | Parsed and extracted |
| Samsung DTBH container and four FDT blobs | Located and individually bounded/extracted |
| Full DTBH table semantics / hardware revision selection | Pending |
| Ramdisk gzip and file inventory | Verified |
| Ramdisk init/fstab/SELinux compatibility for Android 7.1.2 | Audit pending |
| Partition geometry / PIT | Pending |
| Kernel build and boot validation | Pending |
| Device tree, vendor, recovery, and ROM build | Pending |

See [AVG5_BOOT_ANALYSIS.md](AVG5_BOOT_ANALYSIS.md) for the detailed findings. These are research results only; no flashable artifact has been produced or tested.


## DTB revision comparison with exact-device source — 2026-12-21

The four AVG5 FDT blobs were structurally parsed and compared with the four Korean board DTS files and common DTSI from the pinned exact-device kernel source.

- All four blobs identify MATISSE10 WIFI KOR / Exynos7870 and map to source board revisions 00, 01, 02, and 03.
- The source revision ranges are 0..0, 1..1, 2..2, and 3..255 respectively.
- A major functional difference: rev00 uses an Atmel maXTouch node at I²C 0x4a and disables the common STM FTS node; rev01–03 use the common STM FTS touchscreen at I²C 0x49.
- GPIO/pinctrl properties also differ substantially across revisions. Do not substitute one revision's DTB for another.
- The physical tablet revision and bootloader DTBH selection behavior remain unknown.

Detailed comparison and per-DTB hashes: [DTB_REVISION_COMPARISON.md](DTB_REVISION_COMPARISON.md).

Updated gates:
| Gate | Status |
| --- | --- |
| Four AVG5 FDT blobs structurally parsed | Completed |
| Mapping to four exact-device Korean DTS revisions | Strong source match |
| Touchscreen-controller revision differences | Identified |
| Physical tablet hardware revision | Pending |
| Samsung DTBH selection semantics | Pending |
| Full dtc/libfdt round-trip and exhaustive source comparison | Pending |
| Android 7.1.2 DTB/device-tree adaptation | Pending |


## Exact AVG5 DTBH table decode — 2026-12-21

The original stock boot image's DTBH container was decoded byte-for-byte:
- Version 2; 4 records; Exynos chip code 7870; platform 0x50a6; subtype 0x217584da.
- Record revision ranges: 0..0, 1..1, 2..2, and 3..255.
- DTB offsets within the DTBH area: 2,048; 116,736; 231,424; 346,112 bytes.
- Each record allocates 114,688 bytes; the table occupies a 2,048-byte aligned header area.
- The earlier interpretation of a 288-byte DTBH header was incorrect. The 288 bytes after the boot-header-declared DTBH area are a separate trailing block beginning with SEANDROIDENFORCE.

Status refinement:
| Gate | Status |
| --- | --- |
| DTBH version, count, fields, record offsets and revision ranges | Directly decoded from AVG5 |
| Intended mapping of record ranges to board DTS revisions | Strong match |
| Exact S-BOOT matching/selection algorithm | Not independently verified |
| Physical tablet hardware revision | Pending |

See [DTB_REVISION_COMPARISON.md](DTB_REVISION_COMPARISON.md) and [AVG5_BOOT_ANALYSIS.md](AVG5_BOOT_ANALYSIS.md) for the corrected byte-level record table.


## Hardware revision read-only identification plan

Added [HARDWARE_REVISION_READONLY.md](HARDWARE_REVISION_READONLY.md). If Android boots and ADB is already authorized, the root device-tree property `model_info-hw_rev` may be read from `/proc/device-tree` or `/sys/firmware/devicetree/base`. This reports the revision encoded in the selected DTB, not an independent physical-board measurement, so it must be cross-checked. If the tablet cannot boot, keep the revision unknown and use a qualified repair technician / service documentation rather than opening or flashing the device.


## Hardware revision read-only result — 2026-12-21

- The user read `/proc/device-tree/model_info-hw_rev` on the booted SM-T536 through the already-authorized ADB shell.
- `wc -c` returned 4 bytes.
- `toybox od -An -t u4` returned decimal `50331648` (`0x03000000`). On this little-endian ARM64 device, this corresponds to device-tree big-endian cell bytes `00 00 00 03`.
- Result: the **currently selected DTB reports rev03** (`model_info-hw_rev = 3`).
- Qualification: this identifies the revision encoded in the selected DTB, not an independent physical PCB measurement. Treat rev03 as the current DTB selection evidence and cross-check touchscreen/controller or service/PCB markings before final hardware sign-off.
- No tablet settings, partitions, bootloader, recovery, or firmware were modified. All checks were read-only.

Updated gates:
| Gate | Status |
| --- | --- |
| Running DTB `model_info-hw_rev` property | Read; reports rev03 |
| Physical PCB revision independently confirmed | Pending |
| rev03 DTB candidate selection for further porting work | Preferred candidate; not yet build/boot validated |
| Android 7.1.2 device tree and kernel validation | Pending |

Detailed command/result interpretation: [HARDWARE_REVISION_READONLY.md](HARDWARE_REVISION_READONLY.md).


## rev03 source-level kernel DTS audit — 2026-12-21

- The running tablet's `/proc/device-tree/model_info-hw_rev` property was read through ADB. It is 4 bytes; `toybox od -An -t u4` returned `50331648`, which on little-endian ARM64 corresponds to device-tree bytes `00 00 00 03`.
- Result: the currently selected DTB identifies itself as **rev03**. AVG5 rev03 is now the working DTB candidate; this is not an independent physical PCB measurement.
- Pinned kernel source rev03 board DTS was inspected. It declares revision 3..255 and includes `exynos7870-matisse10wifi_kor_open_gpio_02.dtsi` plus `exynos7870-matisse10wifi_kor_open_battery_00.dtsi`. Do not replace these with similarly named files based on assumption.
- The GPIO include contains HW_REV0..HW_REV3 pin definitions and board pin-state configuration. The battery include contains SM5703 fuel-gauge and Samsung battery calibration/configuration.
- The common DTSI has inherited J7XELTE model text and `androidboot.selinux=disabled`; both require deliberate resolution for a T536 Android 7.1.2 port. SELinux must not be disabled as a shortcut.
- The rev03 source contains a possible `samsung,pins-function` spelling anomaly in the `acc_int` pinctrl node; compare against the stock rev03 FDT and driver binding before any correction.
- The rev03 DTS and its includes are source-reviewed only. No dtc validation, exhaustive source-to-binary comparison, kernel build, or boot test has been performed.

Detailed findings: [REV03_KERNEL_DTS_AUDIT.md](REV03_KERNEL_DTS_AUDIT.md).

Updated gates:
| Gate | Status |
| --- | --- |
| Running selected-DTB property | Reports rev03 |
| AVG5 rev03 working DTB candidate | Selected for research; not build/boot validated |
| Exact rev03 board DTS and direct GPIO/battery includes | Source-reviewed |
| Physical PCB revision independently confirmed | Pending |
| Full rev03 DTS-to-stock-FDT comparison and dtc validation | Pending |
| Kernel config/driver/module/firmware dependency map | Pending |
| Android 7.1.2 SELinux, vendor HAL and kernel integration | Pending |


## AVG5 rev03 stock-FDT focused comparison — 2026-12-21

- Extracted the rev03 FDT from the preserved AVG5 stock boot image on the host; FDT totalsize is 113,418 bytes.
- Focused parser inspection found 589 nodes and 4,044 properties.
- Root model, compatible strings, `model_info-hw_rev=3`, and `model_info-hw_rev_end=255` match the pinned rev03 DTS.
- The binary confirms STM FTS touchscreen at I²C 0x49, SM5703 MFD at I²C 0x49, SM5703 fuel gauge at I²C 0x71, K2HH accelerometer at I²C 0x1d, and Samsung sec-battery node.
- The unusual `samsung,pins-function` property on the rev03 accelerometer interrupt pinctrl node is present in the stock binary as well as source. It is not to be "corrected" without tracing the vendor driver.
- Stock `/chosen/bootargs` contains `androidboot.selinux=disabled`; do not blindly reuse this for Android 7.1.2.
- This is a focused comparison only, not an exhaustive all-properties comparison or dtc round-trip.

Detailed evidence and limitations: [REV03_KERNEL_DTS_AUDIT.md](REV03_KERNEL_DTS_AUDIT.md).

Updated gates:
| Gate | Status |
| --- | --- |
| AVG5 rev03 FDT extraction | Completed on host; read-only |
| Root identity and revision fields vs pinned rev03 DTS | Focused match |
| Touchscreen / SM5703 / fuel gauge / accelerometer / battery key nodes | Focused match |
| All-node/all-property semantic comparison | Pending |
| dtc compile and source round-trip | Pending |
| Vendor pinctrl driver semantics for plural property | Pending |
| Android 7.1.2 SELinux policy and enforcement port | Pending |


### Pinctrl binding inconsistency found

- The stock rev03 DTB and source both contain `samsung,pins-function` (plural) in the accelerometer interrupt pinctrl node.
- The pinned Samsung pinctrl driver source reads `samsung,pin-function` (singular), and no parser for the plural spelling was found in that driver.
- Status: unresolved stock DTS/driver inconsistency. Do not call it harmless and do not silently edit it. Trace the exact parser path and stock boot logs before deciding whether a port-side correction is justified.
- Details: [REV03_KERNEL_DTS_AUDIT.md](REV03_KERNEL_DTS_AUDIT.md).


## Kernel driver/config audit — 2026-12-21

- Added `docs/KERNEL_DRIVER_CONFIG_AUDIT.md` after read-only inspection of the exact-device `matisse10wifi_00_defconfig` at pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Positive candidate coverage found for Exynos7870/ARM64, Android Binder compatibility, STM FTS7 touchscreen, QCA SDIO Wi-Fi and QCA9377 Bluetooth, SM5703 charging/fuel gauge, K2HH sensor, Exynos camera/media with SR544/SR259, DECON/Mali display-GPU, RT5659 audio, eMMC/EXT4, and Samsung Android USB gadget/MTP.
- `CONFIG_CNSS_SDIO=m` requires a matching module and dependency/firmware packaging; do not assume it will load just because the symbol is selected.
- The defconfig also enables Atmel maXTouch alongside FTS7; selected rev03 DTB points to STM FTS, while Atmel is relevant to rev00. Driver match and revision behavior still need source-level validation.
- Kernel config selects SELinux as default, but the board DTS bootargs say `androidboot.selinux=disabled`; the Android 7.1.2 port must reconcile this and use enforcing policy.
- This is a vendor defconfig candidate, not an Android 7.1.2-ready config. No build, boot test, or flashable output exists. No tablet-side changes were made.
- Current gate: kernel driver source/Kconfig dependency audit and exact stock firmware module/firmware comparison remain pending.


## rev03 driver source cross-check — 2026-12-21

- Added `docs/REV03_DRIVER_SOURCE_CROSSCHECK.md`.
- Confirmed FTS7 Kconfig and Makefile linkage plus source file presence; Kconfig requires I2C. Rev03 DTB points to STM FTS at I2C 0x49.
- Confirmed K2HH sensor Kconfig and source file presence; exact DT match and Android sensor HAL still need verification.
- Confirmed QCOM_WIFI/CNSS_SDIO/WCNSS_MEM_PRE_ALLOC Kconfig options. This does not yet prove the stock QCA CLD driver, firmware/NVRAM, module ABI or Android Wi-Fi HAL are complete; the earlier QCA6174 label is unverified. CNSS_SDIO is modular.
- Confirmed Exynos FIMC-IS2 and DECON 7870 Kconfig linkage. Panel, camera tuning and proprietary userspace compatibility remain unverified.
- No kernel build, ROM build, boot test or flash performed; tablet remains unchanged.


## AVG5 stock Wi-Fi module audit — 2026-12-21

- Added `docs/AVG5_WIFI_MODULE_AUDIT.md` after re-opening preserved AVG5 boot artifact `17421315347`.
- Confirmed stock ramdisk includes `/lib/modules/cnss_sdio.ko` (38,504 bytes) and `ansi_cprng.ko` (9,160 bytes).
- Stock CNSS module vermagic: `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`; OF alias includes `qcom,cnss_sdio`.
- Stock `init.wifi.rc` loads `/lib/modules/cnss_sdio.ko` during boot and configures wlan0, supplicant/P2P services and Wi-Fi data/EFS permissions.
- Exact-device pinned kernel source contains `drivers/net/wireless/cnss/cnss_sdio.c`; candidate defconfig selects `CONFIG_CNSS_SDIO=m`. This is source-level alignment, not binary compatibility proof.
- Limitation: preserved artifact is a boot/ramdisk artifact, not the complete AP package or `system.img`. QCA CLD driver, firmware/NVRAM, Wi-Fi HAL and other system-side assets remain uninspected.
- No build, boot test or flash performed; tablet unchanged.


## Additional exact-driver source audit — 2026-12-21

- Added `docs/ADDITIONAL_DRIVER_SOURCE_AUDIT.md` against pinned exact-device kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Confirmed source bindings for STM FTS (`stm,fts_touch`, firmware filename property `stm,firmware_name`), K2HH (`k2hh-i2c`, GPIO property `k2hh,irq_gpio`), and SM5703 MFD (`siliconmitus,sm5703mfd`).
- Confirmed CNSS SDIO source and Makefile integration; defconfig builds it as a module (`CONFIG_CNSS_SDIO=m`). Stock ramdisk also contains and loads `cnss_sdio.ko`.
- These findings improve source-level confidence but do not prove a working Android port. Exact rev03 DTS property/value comparison, full system/vendor/firmware inventory, PIT/partition map, kernel build, and device tests remain blockers.
- No ROM/recovery/boot image has been built and the tablet remains unchanged.


## Rev03 device-tree binding cross-check — 2026-12-21

- Confirmed rev03 DTS-to-driver binding for K2HH: `k2hh-i2c`, I²C address `0x1D`, and `k2hh,irq_gpio` match the K2HH driver property name.
- Confirmed rev03 DTS SM5703 MFD compatible `siliconmitus,sm5703mfd` matches the MFD core; charger/regulator child compatible family is present.
- Confirmed rev03 DTS CNSS GPIO names `wlan-en-gpio` and `wlan-host-wake` match the CNSS SDIO driver.
- **New high-priority FTS blocker:** the common STM FTS driver requires `stm,regulator_dvdd` and `stm,regulator_avdd` in DT, but the inspected common touchscreen node does not declare them; it declares `stm,regulator_en`. This must be resolved against the stock rev03 FDT and regulator wiring before the touchscreen driver can be considered probe-ready. Do not guess rail names.
- Corrected the AVG5 DTBH analysis: the table occupies 2,048 bytes, not 288; four revision entries point to DTB allocations at offsets 2,048 / 116,736 / 231,424 / 346,112 within the 460,800-byte area.
- No compile, ROM build, boot test, or flash has occurred. These remain research findings only.


## Direct Android 10 target status — 2026-12-21

The active goal is now a direct Android 10 port for SM-T536 (`matisse10wifikx`), with LineageOS 17.1 as a candidate base only. No Android 7.1.2/8.1/9 intermediate release is required.

- [x] Target decision recorded in `docs/ANDROID_10_DIRECT_PORT_PLAN.md`.
- [x] README updated to identify Android 10 as the active target.
- [ ] Run and verify the read-only AVG5 system image audit workflow.
- [ ] Reconcile earlier ADB observations (including WLAN, Bluetooth, audio, touch, ABI and Treble properties) against exact AVG5 DTB/kernel evidence.
- [ ] Resolve STM FTS regulator binding mismatch against stock rev03 FDT.
- [ ] Verify active Wi-Fi/Bluetooth chipset path and collect exact firmware/HAL dependency inventory.
- [ ] Determine whether the stock 3.18 kernel can be adapted and built for Android 10.
- [ ] Build a complete Android 10 device tree, vendor integration, init/fstab and SELinux policy.
- [ ] Complete reproducible Android 10 ROM build and non-flashing artifact checks.
- [ ] Verify complete stock restore procedure before any device-side test.

Current release state remains **not flashable**. No Android 10 ROM, recovery or boot image has been built. No tablet partitions or firmware have been changed.


## Kernel-only baseline build result — 2026-12-21

The pinned Linux 3.18.14 kernel source commit
`0b788fd1dbe22efd0e6b72cceae503dae53cc92b` and
`matisse10wifi_00_defconfig` successfully built `Image.gz` in the
preserved CI probe artifact `17430943867`. Recorded SHA-256:
`9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`.
The log completed normally and contains no warning/error/fatal/undefined
reference matches. See
`docs/SM_T536_ANDROID10_KERNEL_BUILD_BASELINE_STATUS.md`.

This upgrades only the kernel-source build gate to partial/pass for the
pinned baseline. It does not make the Android 10 product buildable: there
is still no active device tree, BoardConfig, product makefile, complete
vendor set, verified PIT/partition geometry, Android 10 init/SELinux,
DTBH-aware boot-image output or ROM ZIP. The CI artifact preserves the log
and hash, not the Image.gz binary. Nothing was flashed.


## Readiness matrix correction — 2026-12-21

The initial table above has been refined as more exact-device evidence was
audited. Identity and AVG5 baseline are research-confirmed. Boot format,
architecture and the stock fstab namespace are only partial because several
critical parameters remain unknown. The kernel-only build gate has a
successful baseline compile, but no Android 10 integration. Active device
configuration, complete vendor set, trusted restore package and ROM build
remain blocked.

The main blockers that cannot be responsibly completed from the retained
evidence are:
1. PIT and exact partition capacities/offsets.
2. Complete, approved AVG5 proprietary blob set and Android 10 HAL interface
   compatibility; the audit artifact contains only paths, hashes and ELF
   metadata, not proprietary file bytes or mixer/policy contents.
3. Verified physical PCB revision and exact Samsung bootloader DTB selection.
4. Bluetooth HCI transport and firmware request mapping; WLAN identity
   conflict also remains open.
5. Android 10 first-stage mount, AVB/encryption and boot-image repacking.
6. Active device/product configuration, SELinux and full reproducible ROM
   build.

No flashable artifact exists. Do not flash the successful kernel probe.


## Remaining major stages (current project plan)

1. **Close hardware/firmware evidence gaps** — PIT and partition geometry,
   physical board revision/DTB selection, complete vendor binary set,
   actual audio policy/mixer XML contents, Bluetooth firmware request mapping,
   and WLAN driver identity.
2. **Create active Android 10 device configuration** — resolve the exact
   LineageOS 17.1 source revision, product/BoardConfig/device makefiles,
   kernel integration, vendor layout and ABI.
3. **Port boot and hardware integration** — Android 10 first-stage mount,
   fstab, init services, VINTF, SELinux, graphics/audio/sensors/Wi-Fi/
   Bluetooth and media dependencies.
4. **Build the complete ROM on the host** — reproducible build, collect
   kernel/DTB/boot and ROM outputs, verify image sizes and checksums.
5. **Offline validation and controlled device test planning** — verify
   package structure and recovery/restore strategy before any device-side
   test. No flashing is part of the current research work.

Current position: the baseline research and kernel-only compile are
substantially advanced, but Stage 1 still has hard evidence gaps. Stages
2–5 cannot be honestly marked complete or started as a valid ROM build
until the required exact-device inputs are available. Do not invent missing
partition values, choose unverified firmware variants, or flash the kernel
probe.


## Consolidated remaining-stage execution — 2026-12-21

The remaining four stages were reviewed together and the current status was consolidated in [SM_T536_ANDROID10_BATCH_EXECUTION_REPORT.md](SM_T536_ANDROID10_BATCH_EXECUTION_REPORT.md).

- Stage 2 (Android 10 device configuration): research scaffold/templates exist, but no active BoardConfig/product configuration is safe to enable until PIT geometry, vendor ABI/HAL closure, boot strategy and DTB selection are verified.
- Stage 3 (kernel/boot/hardware integration): exact pinned kernel source/config completed a kernel-only CI compile to Image.gz. This is not Android 10 integration, DTBH boot packaging, or a tested boot image. WLAN, Bluetooth, audio and other HAL/runtime dependencies remain open.
- Stage 4 (full ROM build): not started. The complete Android 10 source tree has not been synced/pinned and the active device/vendor configuration is incomplete.
- Stage 5 (validation/test preparation): blocked because no ROM or Android 10 boot image exists. A complete verified stock restore package is also required before any device-side test.

The main repository Actions artifact inventory was rechecked (27 artifacts). It includes boot/ramdisk preservation, source/reference collections, system path/hash/ELF inventory, graphics/ION audits and kernel build probes; it contains no PIT and no complete AVG5 AP archive. The system audit is metadata/inventory, not a complete proprietary blob set.

No tablet-side command, unlock, wipe, repartition, recovery change or flash was performed. No flashable ROM exists.


## Run 7 cgroup compatibility probe update — 2026-12-21

The follow-up CI probe (run #7, Actions run ID `50819696740`) completed
successfully. It applied Android 10 cgroup options to the generated
out-of-tree kernel configuration only, without modifying the pinned
upstream source or tracked stock-era defconfig:

- `CONFIG_CPUSETS=y`
- `CONFIG_MEMCG=y`
- `CONFIG_BLK_CGROUP=y`

The kernel compiled to `Image.gz` and the artifact was uploaded
successfully (artifact ID `17444893501`). This is a positive kernel
configuration/build result, not a full Android 10 kernel integration test.

The device-tree research scaffold remains non-buildable. The exact-device
LineageOS 22.1 tree is available as a structural reference only; the
LineageOS 17.1 SM-T580 tree is a related Exynos7870 Android 10 comparison,
not an SM-T536 substitute. No active BoardConfig/product files were enabled.

The following release blockers remain unchanged:
- Exact SM-T536 PIT/partition capacities and offsets.
- Full AVG5 proprietary blob payloads and verified Android 10 HAL dependency
  closure.
- WLAN module source/rebuild compatibility and Bluetooth transport/firmware.
- Samsung DTBH-aware boot image packaging and first-stage mount/AVB/encryption.
- Physical board revision/DTB selection confirmation.
- Active Android 10 device configuration and enforcing SELinux policy.
- Full LineageOS 17.1 source sync, resolved source revisions and ROM build.

No flashable ROM, recovery or boot image exists. No tablet-side changes were
made. Do not flash either kernel probe artifact.


### USB gadget / Wi-Fi follow-up (2026-12-21)

- Confirmed pinned T536 defconfig selects Samsung legacy USB composite and MTP, while `USB_CONFIGFS` and `USB_FUNCTIONFS` are disabled. Exact T536 newer tree and T580 LOS17.1 reference both declare legacy ADB interface. Android 10 configfs USB flow is therefore not approved for this kernel baseline; legacy Samsung USB path remains candidate pending function mapping.
- Exact T536 newer tree identifies qcwcn/NL80211, `lib_driver_cmd_qcwcn`, and vendor `wlan.ko` path. T580 LOS17.1 has a similar userspace pattern. Neither proves that the binary/module is compatible with T536.
- Stock AVG5 contains `qca_cld_wlan.ko` with vermagic `3.18.14-11698733`; pinned source has CNSS SDIO transport but no CLD WLAN driver source, and current kernel release string differs. WLAN remains a blocking integration dependency.
- No active device-tree files enabled, no kernel source/defconfig changed, no ROM build or device operation.


### Graphics compatibility audit (2026-12-21)

- Pinned T536 kernel has Mali T83x R7P0, Exynos DECON7870 framebuffer, ION Exynos, DMA-BUF and Exynos IOMMU; DRM is disabled. This supports investigating the legacy Samsung graphics stack, not assuming generic DRM/Mesa support.
- Related T580 LineageOS 17.1 provides an Android 10 Exynos7870 reference using Exynos common gralloc, DECON 64-bit addressing, DMA-BUF, HWC services and Composer 2.1. It is reference-only and not copied.
- Exact-device newer T536 tree uses custom gralloc/Mali packages and HWC2-on-1 adapter. Its properties force GPU composition and disable shader-cache priming for a gralloc texture-import issue; this is a warning that the graphics path needs careful validation.
- Exact T536 newer manifest and T580 Android10 manifest differ in allocator/mapper declarations. No HIDL manifest or package set is approved for Android10 yet.
- Created `docs/SM_T536_ANDROID10_GRAPHICS_COMPATIBILITY_AUDIT.md`. No kernel source, defconfig, active device configuration, ROM image, or tablet partition changed.


### WLAN packaging and Exynos graphics audit (2026-12-21)

- Exact-device newer SM-T536 tree confirms qcwcn/NL80211 and the stock-named `qca_cld_wlan.ko`, but exposes a module path discrepancy: BoardConfig points to `/vendor/lib/modules/wlan.ko`, setup-makefiles packages `/system/lib/modules/qca_cld/qca_cld_wlan.ko`, and the init fragment's direct insmod is commented out. No path/loading strategy is accepted yet.
- SM-T580 LOS17.1 gives an Android 10-era Exynos7870 WLAN reference: qcwcn/NL80211, lib_driver_cmd_qcwcn, Wi-Fi HIDL 1.0 service, wificond, wpa_supplicant, and QCA firmware/config files. It is a different tablet; do not copy its blobs or board config blindly.
- Graphics narrowed to Exynos legacy gralloc/HWC + Mali: T580 LOS17.1 uses allocator 2.0, mapper 2.0, composer 2.1 and gralloc.exynos5/Mali blobs. Exact T536 newer tree confirms Exynos gralloc metadata version 1 and includes T536 gralloc, Mali GLES and HWC adapter packages. Exact AVG5 blob ABI and Android10 framework compatibility remain unverified.
- Kernel display path remains legacy DECON/framebuffer with DRM disabled; ION/IOMMU enabled. HWC-to-kernel runtime compatibility is not proven.
- New detailed audit: `docs/SM_T536_ANDROID10_WIFI_AND_GRAPHICS_COMPATIBILITY_AUDIT.md` (commit `ad3311c40707bb5a41c759daab27b2366ab5015b`).
- No source config changed, no ROM build, and no tablet operation.


### WLAN CLD source lead and PIT retrieval check (2026-12-21)

- Located public Exynos7870 Tab A6 kernel repository `MrR0b0X/Nethunter_kernel_samsung_exynos7870`, branch `oneui`, with `drivers/net/wireless/qcacld-2.0`, SDIO-specific Kbuild, Kconfig, Android.mk and firmware_bin.
- Its kernel Makefile is Linux 3.18.140 and its qcacld build selects `CONFIG_QCA_CLD_WLAN=m`, `CONFIG_CNSS_SDIO=y`, and `CONFIG_CLD_HL_SDIO_CORE=y`. This is a credible Exynos7870 SDIO source-port lead, but it targets Tab A6/gtaxllte and is not a drop-in match for the pinned SM-T536 Samsung 3.18.14 kernel. No source was imported and no module was built.
- A single source file contains an ISC-style header but also notes prior proprietary distribution; the full qcacld tree's licensing has not been audited. Do not assume the entire driver is freely redistributable based on one file.
- Reconfirmed PIT filename `MATISSE10WIFI_KOR_OPEN.pit`. Service GSM lists a 1.1 KB dedicated ZIP containing that file, but requires paid account access. The APD1 archive listing also names the PIT. The actual bytes were not retrievable here, so no binary parsing or partition geometry is available. APD1-to-AVG5 PIT equivalence remains unverified.
- Detailed evidence: `docs/SM_T536_ANDROID10_WLAN_AND_PIT_FOLLOWUP.md`.

Updated blockers:
1. Port and license-review qcacld source against the exact pinned T536 kernel, including SDIO/CNSS, firmware, board configuration and module ABI.
2. Obtain and hash the exact KOO PIT from a trusted source; parse it offline and compare to AVG5 images/by-name paths.
3. Complete active Android 10 device tree, vendor/HAL closure, boot/fstab/AVB/encryption strategy and enforcing SELinux.
4. Sync/pin the full Android 10 source tree, perform a reproducible host ROM build, and validate artifacts before planning supervised device testing.

No tablet-side action or flash occurred. ROM build remains not started and no flashable artifact exists.


### CNSS SDIO API cross-check (2026-12-21)

- Exact T536 kernel `include/net/cnss.h` and `drivers/net/wireless/cnss/cnss_sdio.c` expose the CNSS SDIO API family used by the kernel's `CONFIG_CNSS_SDIO` path.
- Public Exynos7870 qcacld-2.0 candidate explicitly selects SDIO HIF and includes `<net/cnss.h>` in CNSS-enabled code. This improves the candidate's relevance: the source trees share a CNSS SDIO integration model.
- Still no proof of compatibility: candidate is Linux 3.18.140 / Tab A6, T536 is Samsung 3.18.14. Full symbol/signature/struct/CRC diff and firmware/NVRAM match remain required. No source imported and no module compiled.
- Latest detailed report commit: `f8cb5c0eba11ecbed0d29f50391938fd11b93cac`.


### Concrete qcacld-to-T536 CNSS API gaps (2026-12-21)

- Compared the candidate Tab A6 tree's own `include/net/cnss.h` with the pinned T536 header. Candidate declares `cnss_wlan_force_ldo_reset()` and `cnss_wlan_irq_poll()`; neither is declared/exported by the inspected T536 CNSS SDIO implementation.
- Candidate HDD code also uses CNSS bus-bandwidth voting, a WLAN MAC-buffer helper and diagnostic activation. These require call-site/configuration tracing and a deliberate adaptation plan; no empty stubs are acceptable.
- Candidate CNSS SDIO platform driver has board-specific regulator/GPIO/pinctrl/power-sequence/boarddata behavior and must not be transplanted into T536.
- Conclusion: qcacld remains a reference source, not a build-ready driver. Full symbol/call-site classification and board integration review are mandatory before a compile probe.
- Detailed report commit: `29a6e5a293af27ebead1cf3ac9751aa150aa440b`.


### Refined qcacld CNSS dependency classification (2026-12-21)

A follow-up call-site and preprocessor-path audit refines the earlier WLAN blocker list:

- Candidate `cnss_wlan_force_ldo_reset()` appears in the candidate platform CNSS SDIO header/implementation but no qcacld call site was found.
- Candidate `cnss_wlan_irq_poll()` appears only as a header declaration in the inspected tree; no implementation or qcacld call site was found.
- `cnss_diag_activate_service()` is implemented inside qcacld FWLOG code, not a missing T536 platform export.
- The candidate in-kernel Kbuild sets `WLAN_OPEN_SOURCE=1` and selects SDIO HIF. In its `WLAN_OPEN_SOURCE && !CONFIG_CNSS` branch, platform MAC lookup and bus-bandwidth helpers use local fallback/no-op implementations. HDD MAC initialization falls back to `wlan_mac.bin` or hardware MAC.
- Candidate `CONFIG_CNSS_SDIO` and `CONFIG_CNSS` are distinct compile-time symbols; exact generated module preprocessor definitions still need validation.
- Revised finding: no missing CNSS function has yet been proven to be a required external symbol for the selected qcacld SDIO build path. The candidate CNSS platform driver remains board-specific and must not be transplanted.
- This reduces the apparent CNSS API blocker but does not establish driver compatibility. Native SDIO APIs, device IDs, firmware/MAC/NVRAM, module build and runtime remain unresolved.
- Detailed report commit: `1eff5a0aeb899bfd9655e874f6908112adafbb1a`.


### WLAN SDIO registration-path comparison (2026-12-21)

- The T536 kernel uses a legacy CNSS API: no-argument `cnss_wlan_register_driver(void)`, with legacy OOB/boarddata/time exports.
- The candidate qcacld SDIO HIF has a separate `CONFIG_CNSS && HIF_SDIO` path requiring `struct cnss_sdio_wlan_driver` and a newer registration contract absent from T536's header. Do not enable this path on T536.
- Candidate qcacld also supports a native Linux `struct sdio_driver` path when `CONFIG_CNSS` is absent. Its in-kernel Kbuild sets `WLAN_OPEN_SOURCE=1`, allowing compatibility fallbacks for platform-only helpers.
- T536 defconfig has `CONFIG_CNSS_SDIO=m` and `CONFIG_WCNSS_MEM_PRE_ALLOC=y`; `CONFIG_CNSS` is not set in the source defconfig. Confirm generated config at compile time.
- Candidate's QCA9377 SDIO ID table looks relevant, but macro expansion must be checked against the tablet's observed `0271:0701` ID.
- This identifies a plausible native-SDIO compile experiment while preserving T536's existing CNSS platform driver. It is not yet a build result or a working Wi-Fi port.
- Detailed report commit: `71b2ec3a7c074169a4f1cc1ae2b337f2ebf45d0a`.


- **Positive WLAN finding:** candidate qcacld native SDIO table resolves to vendor `0x0271`, QCA9377 product `0x0701` (`0x0700 | 0x1`), exactly matching the T536-observed `0271:0701` ID. Static ID match is confirmed; firmware/boarddata/power/runtime compatibility remains open.
- WLAN detailed report update: `b3b20cded83ae2a4458a0983819127892e1d1e81`.


### WLAN firmware/configuration and identity follow-up (2026-12-21)

- Candidate qcacld `WCNSS_qcom_cfg.ini` contains fixed example interface/AP MAC addresses; the exact-device newer tree's `qcom_cfg.ini` has the same example values. Neither file is safe to reuse unchanged as a per-tablet MAC source.
- Candidate Android.mk references a `/persist/wlan_mac.bin` symlink; Android10 integration must prove the real T536 MAC provisioning path and directory availability/permissions.
- Exact-device newer tree's proprietary manifest identifies `qca_cld_wlan.ko` and Qualcomm firmware/data assets (`bdwlan30/32.bin`, `nvm_tlv*.bin`, `otp30.bin`, `qwlan30.bin`, `rampatch_tlv*.tlv`, `utf*.bin`, `WCNSS_cfg.dat`, `qcom_cfg.ini`). These Android15 reference assets do not prove binary compatibility with AVG5 or the candidate qcacld branch.
- Preserved AVG5 boot artifact confirms `cnss_sdio.ko`, but does not contain the full system.img; stock AVG5 CLD/firmware/NVRAM inventory remains open.
- Observed SDIO ID `0271:0701` maps to QCA9377 in independent ID references and exactly matches candidate qcacld's QCA9377 table. Earlier “QCA6174” wording in this readiness document is unverified and should not be treated as established.
- WLAN detailed report commit: `657ba98eaf13386252c94c0dba453a401d2779ea`.


## Stage 4/5 hard gate result (2026-12-21)

A fresh repository completeness and Android 10 storage/encryption audit was completed. The project is **not ready to enter a full ROM build**:

- The device directory contains only deliberately incomplete `*.template` files; no active `BoardConfig.mk`, `device.mk`, `AndroidProducts.mk`, or product makefile exists.
- `vendor/samsung/matisse10wifikx` and `kernel/samsung/exynos7870` contain README placeholders only. No approved proprietary payload or integrated kernel source is present in the ROM tree.
- No synced LineageOS 17.1 source tree/local manifest, exact PIT binary, complete exact-AVG5 AP/system extraction, verified DTB selection, or complete stock restore set is present.
- Pinned kernel defconfig has `CONFIG_DM_CRYPT=y`, `CONFIG_DM_VERITY=y`, `CONFIG_CRYPTO_AES=y`, `CONFIG_CRYPTO_CBC=y`, but `CONFIG_CRYPTO_XTS` and `CONFIG_CRYPTO_CTS` are disabled. No fscrypt/FS_ENCRYPTION implementation was found in the pinned 3.18.14 kernel source. LineageOS 17.1 vold includes FBE and FDE; its FBE key-storage path uses AES-256-XTS/fscrypt. Therefore FBE is not established on the current kernel. Legacy FDE may be investigated because stock fstab uses `encryptable=footer` and DM-crypt/AES-CBC exist, but keymaster/footer/vold compatibility is unproven. Do not disable encryption or alter userdata/fstab by guess.
- Candidate qcacld SDIO static ID match is positive, but no T536 qcacld module build or exact AVG5 firmware/boarddata/MAC pairing has been completed.
- Existing successful kernel CI runs are kernel-only probes, not Android 10 ROM builds, boot images or recovery images.

A full Stage 4 build would currently fail at product/device discovery or later missing vendor/boot inputs. Stage 5 cannot begin because there are no ROM artifacts. This is a deliberate safety gate, not a completed ROM build.

Detailed gate report: `docs/SM_T536_ANDROID10_STAGE4_STAGE5_BUILD_GATE.md` (commit `592fa1061df0d38701ec663d468bb2fa6ccf3e80`).

### Stage status
1. Device research — 🟡 mostly researched; PIT/physical revision/full AP extraction remain open.
2. Android 10 device configuration — 🟡 templates/research only; no active product.
3. Kernel/hardware integration — 🟡 kernel-only compile works; Android10 boot/HAL/modules/runtime remain open.
4. Full Android 10 ROM build — 🔴 blocked / not started.
5. ROM verification — 🔴 not started; no ROM artifact exists.


## APF4 exact-device stock dump cross-check — 2026-12-21

- Added `docs/SM_T536_ANDROID10_APF4_STOCK_DUMP_CROSSCHECK.md` (commit `5dad36adb99335d60b0dbf13d20cb295fd26c8fb`).
- Inspected the public exact-model APF4 dump inventory (T536KXU1APF4, not AVG5). It lists boot.img, recovery.img, four Korean MATISSE10 WIFI DTB candidates, legacy Wi-Fi init, fstab, QCA CLD module, and QCA firmware/config filenames.
- APF4 init loads `/lib/modules/cnss_sdio.ko`, configures `wlan0`, creates `/efs/wifi`, applies permissions to `/efs/wifi/.mac.info`, and starts `macloader`. This is useful architecture evidence, not proof of AVG5 binary compatibility.
- APF4 inventory lists `qwlan30.bin`, `qwlan30_ibss.bin`, `utf30.bin`, `otp30.bin`, `utfbd30.bin`, `bdwlan30.bin`, `qcom_cfg.ini`, and `WCNSS_cfg.dat`. Only names and sizes are available; payloads and hashes were not inspected.
- APF4 rev03 DTS identifies a Korean MATISSE10 WIFI rev03 board. Physical revision in the user's tablet remains unknown.
- This does not supply the AVG5 PIT or partition geometry, nor does it resolve Android 10 encryption/keymaster, active device tree, vendor blobs, or boot packaging.
- No APF4 binaries were imported, no device operations were performed, and no flashing occurred.

- Follow-up inspection of APF4 `qcom_cfg.ini` found static example MAC-address defaults for multiple WLAN interfaces and SoftAP. These are not per-device identity and must not be reused; APF4 WLAN tuning values and `WCNSS_cfg.dat` remain unvalidated.

### Exact-model PIT search update (2026-12-21)

- Searched public GitHub code for `matisse10wifikx.pit`, `T536KXU1AVG5`, `SM-T536 PIT`, and `matisse10wifikx boot.img recovery.img`; no matching PIT file or exact AVG5 firmware package was returned.
- This is a limited GitHub search, not proof that no PIT exists elsewhere. No PIT from another model and no inferred partition sizes were used.
- Exact SM-T536 PIT acquisition and offline parsing remain open blockers for Stage 1/4.

### Exact AVG5 firmware and SM-T536 PIT catalogue lead (2026-12-21)

- Samsung official update history confirms SM-T536 `T536KXU1AVG5`, Android 6.0.1, release 2022-07-18, security patch 2017-06-01.
- SamFw lists the KOO full AVG5 package (1.37 GB), AP `T536KXU1AVG5`, CSC `T536KOO1AVG5`, MD5 `002ed3d2cb766483ba0105ae48ab2717`; child files are AP, BL, CSC and do not list PIT.
- A public PIT catalogue maps exact model SM-T536 to filename `MATISSE10WIFI_KOR_OPEN.pit`. This is a catalogue lead only; the PIT bytes are not yet acquired, hashed or parsed.
- Corrects the earlier bounded GitHub-only search result: a broader web search did locate an exact-model PIT filename entry. Do not treat the catalogue entry as a verified PIT binary or infer partition geometry.
- No payload download/import or tablet operation was performed. Stage 1/4 remains blocked until exact PIT bytes and AVG5 firmware are independently checked offline.

References: Samsung `https://doc.samsungmobile.com/SM-T536/000191170327/kor.html`; AVG5 listing `https://samfw.com/firmware/sm-t536/KOO/T536KXU1AVG5`; PIT catalogue `https://www.full-repair-firmware.com/p/pit-files.html`.

### APF4 Keymaster/Gatekeeper/secure-storage inventory follow-up — 2026-12-21

- The exact-model APF4 dump inventory lists a legacy Keymaster 1/keystore path (libkeymaster1.so, keystore.exynos7870.so), Gatekeeper (gatekeeper.exynos7870.so, gatekeeperd), Samsung secure-storage/TrustZone-facing libraries and daemons (libtlc_tz_keystore.so, libsecure_storage.so, secure_storage_daemon), boot/recovery firmware_key.cer, and many secure-storage ss_id metadata entries.
- This is inventory evidence only, not payload/hash/ELF verification and not proof of AVG5 equivalence, TEE trusted-application availability, or Android 10 Keymaster/Gatekeeper HAL compatibility.
- Do not import APF4 certificates, security binaries, secure-storage metadata, or device secrets. Exact AVG5 comparison and Android 10 HAL/TEE mapping remain open. Encryption support is still unresolved; this finding does not clear the Stage 4 build gate.
### Android 10 Keymaster 3.0 reference cross-check — 2026-12-21

- Related SM-T580 LineageOS 17.1 Exynos7870 device tree declares Keymaster HIDL 3.0 and packages android.hardware.keymaster@3.0-impl/service.
- Newer exact SM-T536 device tree independently declares Keymaster HIDL 3.0 and packages the same 3.0 service pair.
- This narrows the Android 10 candidate service interface, but does not prove AVG5's legacy Keymaster/TrustZone binaries or trusted applications can back it. Gatekeeper and FDE/FBE compatibility remain separate unresolved items. No APF4 security payload was copied; Stage 4 remains blocked.
### Keymaster/Gatekeeper source-tree detail — 2026-12-21

- Exact-device newer tree packages Keymaster HIDL 3.0 implementation/service and declares the 3.0 interface. Its SELinux tree contains hal_keymaster_default and gatekeeperd policy files.
- The inspected exact-device proprietary-files.txt has no entries whose filenames mention keymaster, gatekeeper, secure_storage, TrustZone or TEE; this is not proof that no secure-world dependency exists, only that the inspected extraction manifest does not enumerate one under those names.
- Gatekeeper's hardware implementation and the Keymaster 3.0 backing/TEE chain are not traced. APF4 security binaries remain reference-only; no payload reuse is approved.
### APF4/newer-tree MobiCore startup comparison — 2026-12-21

- APF4 stock init.rc actively starts `mcDriverDaemon` with Trustonic/MobiCore trusted-application payloads and defines Gatekeeper daemon startup; it creates `/data/app/mcRegistry` and `/efs/TEE`.
- The newer exact-device SM-T536 reference still lists MobiCore payloads and TEE policy, but its inspected init.samsung.rc comments out both `start mobicore` and the `service mobicore` stanza. Do not copy APF4 startup commands into Android 10 by assumption.
- The focused AVG5 system audit contains no matching Keymaster/Gatekeeper/MobiCore entries, but it is not a complete secure-world or AP/BL/CSC inventory; absence is not established.
- Android 10 secure-world startup, Keymaster 3.0 backing, Gatekeeper, trusted-application hashes/provenance and T536 kernel TEE interface remain unresolved. Encryption and hardware-backed lock-screen security are not approved for the target.
### Correction: exact AVG5 secure-world files are present — 2026-12-21

The earlier readiness note saying the focused AVG5 system audit had no Keymaster/Gatekeeper/MobiCore matches is superseded and incorrect. The audit ZIP was downloaded again and its full path inventory, SHA-256 list and ELF metadata were inspected.

- AVG5 contains `mcDriverDaemon`, a `.drbin`, numerous `.tlbin` trusted-application payloads, `libMcClient.so`, `libMcRegistry.so`, `etc/srm.bin`, Keymaster 1 libraries, Exynos7870 keystore and Gatekeeper HALs, Trustonic `libtlc_tz_keystore.so`, and Samsung secure-storage daemons/libraries.
- ELF metadata confirms the Exynos keystore and Gatekeeper HALs depend on `libMcClient.so`; `libtlc_tz_keystore.so` depends on `libtlc_comm.so`, which depends on `libMcClient.so`.
- The exact AVG5 preserved boot ramdisk actively defines MobiCore and Gatekeeper services. Its Samsung init fragment conditionally starts `secure_storage_daemon` when `ro.securestorage.knox=true` or `ro.securestorage.support=true`.
- Exact hashes and init details are recorded in `SM_T536_ANDROID10_STAGE4_STAGE5_BUILD_GATE.md`. This confirms the legacy Android 6.0.1 security stack is present; it does not prove Android 10 Keymaster 3.0, Gatekeeper HIDL, TEE driver ABI, or FDE/FBE compatibility.
- Do not copy per-device `ss_id` metadata, certificates, or TEE payloads into the Android 10 target. Preserve them only as evidence; compatibility/provenance review is required before any payload selection.
### Run 7 generated kernel config: Trustonic TEE options preserved — 2026-12-21

Downloaded and inspected run-7 artifact ID `17444893501`. Its generated `kernel-config.txt` confirms `CONFIG_TRUSTONIC_TEE=y`, `CONFIG_TRUSTONIC_TEE_LPAE=y`, `CONFIG_TZ_ICCC=y`, and `CONFIG_SECURE_OS_CONTROL=y`; `CONFIG_TRUSTONIC_TRUSTED_UI` remains disabled. Thus the successful kernel compile probe retains the Trustonic TEE/ICCC support required by the AVG5 architecture at config level. Runtime secure-world and Android 10 HAL/encryption compatibility remain untested.
### Android 10 Exynos7870 Trustonic/Keymaster reference found — 2026-12-22

Inspected `gonicdroid/android_device_samsung_universal7870-common` branch `lineage-17.1`, a Samsung Exynos7870 Android 10-era common tree. It explicitly documents Android 10 MobiCore/Trustonic, Keymaster 3.0 and Gatekeeper 1.0 components.

- Its `init.mobicore.rc` starts `mcDriverDaemon`, creates EFS TEE directories, and loads a selected set of trustlets. Its file contexts label `/dev/mobicore`, `/dev/mobicore-user` and `/dev/s5p-smem`.
- Its proprietary manifest includes Keymaster 3.0 service/implementation blobs, Samsung Keymaster support libraries, Trustonic libraries/trustlets and `gatekeeper.exynos7870.so`.
- Its common product config packages Gatekeeper HIDL 1.0 but comments out generic Keymaster service packaging because Keymaster is supplied by vendor prebuilt blobs from `m10lte`.
- Its VINTF manifest declares both standard Keymaster 3.0 and Samsung `vendor.samsung.security.skeymaster@3.0`; this Samsung extension has its own SELinux hwservice label.
- Its Gatekeeper SELinux policy allows the HAL to store `gk_context_*` in `/efs/TEE`.

This is a close SoC-family Android 10 reference, not an exact T536 binary source. Do not copy its blobs/trustlets or init policy. It improves the architecture candidate but does not prove compatibility with T536 AVG5 secure-world provisioning. T536 Keymaster3/Gatekeeper runtime and FDE/FBE remain open blockers.

## Rapid Stage 4–5 gate recheck — 2026-12-22

A direct repository-tree inspection was performed to determine whether a full Android 10 build can be launched safely.

- `device/samsung/matisse10wifikx/` contains only `.template` scaffold files (BoardConfig, product registration, device.mk, fstab, init and proprietary-files manifest), plus documentation/overlay/sepolicy folders. There is no active `BoardConfig.mk`, `device.mk`, product makefile or verified complete Android 10 product configuration.
- `vendor/samsung/matisse10wifikx/` contains only its README; no approved proprietary vendor payload set is present.
- The latest Actions history still shows the successful run-7 **kernel-only compile probe**. It is not a LineageOS/Android 10 ROM build and produced no ROM zip, boot image, recovery image or target-files package.
- Consequently Stage 4 cannot honestly be marked started or successful, and Stage 5 has no ROM artifact to inspect. Launching a full ROM build against templates and an empty vendor tree would fail early or produce no valid device ROM.

The vendor README was corrected to state the actual Android 10 target and the empty/unapproved vendor status. No guessed active product files, partition values, foreign blobs or device-side operations were introduced.

### Fastest safe route to Stage 4
1. Complete exact AVG5 vendor extraction and per-file hash/ELF/dependency audit.
2. Resolve exact PIT/partition geometry and boot image packaging.
3. Turn the device scaffold into an active Android 10 product using only verified values.
4. Resolve WLAN CLD, graphics/ION/Mali and audio/sensor HAL integration.
5. Add a reproducible full-ROM build workflow; only then run the ROM build.

### Stage 5 acceptance gate
Require a real build artifact, then verify archive integrity, expected product/device identity, boot/recovery image headers and sizes against verified partition limits, included kernel/DTB/ramdisk contents, SELinux policy state, VINTF/HAL manifests, and checksums. Hardware boot/runtime tests remain separate and must not be claimed from static artifact checks.

**Current result:** Stage 4 = blocked before full ROM build; Stage 5 = not started. The successful kernel compile remains a useful prerequisite, not a ROM release.


## Automated ROM prerequisite gate added — 2026-12-22

Added `.github/workflows/android10-rom-build-gate.yml` (commit `fbfccec78018e4630e29a2e3a15b9050c0310177`). It checks for the required active SM-T536 Android 10 product files and at least one vendor payload file. If prerequisites are missing, it stops before attempting an expensive LineageOS/AOSP sync or compile and writes the blockers to the Actions summary.

This is intentionally a **preflight guard**, not a ROM build workflow. It has been committed and its contents re-read from GitHub, but no Actions execution or ROM compilation is claimed.


## ROM preflight execution result — 2026-12-22

The newly added preflight workflow was automatically executed on push:
- Workflow run: `50829556640`
- Job: `preflight` (`156872943669`)
- Checkout: success
- Prerequisite check: failed as intended
- No full Android source sync or ROM compile was attempted.

This confirms the guard is active and catches the current missing product/vendor prerequisites. It is not a failed ROM build because the ROM build stage is deliberately not present or entered.


## Vendor extraction investigation — 2026-12-22

Added `docs/SM_T536_ANDROID10_VENDOR_EXTRACTION_PLAN.md`.
An exact-codename public proprietary-files inventory is available as a
reference, but its extraction script hardcodes the unrelated device name
`gtaxlwifi` and begins by deleting the target proprietary directory.
It was not run. No proprietary payload was copied or committed.
The vendor payload gate remains blocked pending offline extraction and
hash/ABI/interface audit of exact T536 AVG5 firmware.


## Exact AVG5 firmware acquisition cross-check — 2026-12-22

The official Samsung software-notification page for SM-T536/Korea confirms:
- Model: Galaxy Tab 4 Advanced (SM-T536)
- Build: T536KXU1AVG5
- Android: 6.0.1 (Marshmallow)
- Release date: 2022-07-18
- Security patch level: 2017-06-01
- Samsung release note: GPS stability improvement

A third-party firmware index (SamFW) separately lists the matching KOO package:
- AP: T536KXU1AVG5
- CSC: T536KOO1AVG5
- Package size: approximately 1.37 GB
- Published MD5: 002ed3d2cb766483ba0105ae48ab2717

Important verification boundary: Samsung's update-notification page confirms the release metadata, but does not publish a downloadable full AP/BL/CSC archive or its checksum on that page. The MD5 above is a third-party index value and has NOT been independently verified against a downloaded package. No firmware archive was downloaded or extracted in this investigation. Therefore it is a useful acquisition/checksum target, not an approved verified source artifact.

Preferred safe acquisition route remains Samsung Smart Switch/Kies or an exact-model package obtained from a reputable Samsung firmware distribution route, followed by local checksum verification before offline extraction. Do not flash the stock package as part of this Android 10 research task. Keep all extraction offline; do not use the reference tree's unsafe ADB extractor.

References checked:
- Samsung official update history: https://doc.samsungmobile.com/SM-T536/000191170327/kor.html
- SamFW exact KOO AVG5 listing: https://samfw.com/firmware/sm-t536/KOO/T536KXU1AVG5
- Samsung SM-T536 support/download page: https://www.samsung.com/sec/support/model/SM-T536NZWAKOO/

Current gate: exact release identity is corroborated, but the full firmware bytes and checksum are not yet locally verified. Vendor extraction remains blocked.


## AVG5 AP/BL/CSC package-member cross-check — 2026-12-22

The exact SM-T536/KOO AVG5 package index exposes three child archives: AP (listed 1.31 GB), BL (1.13 MB) and CSC (29.36 MB). The combined package listing publishes MD5 `002ed3d2cb766483ba0105ae48ab2717`; individual child MD5 values are not exposed in the retrieved table. The child list does not include a PIT entry. An older APD1 archive is separately indexed with `MATISSE10WIFI_KOR_OPEN.pit`, but APD1 partition geometry must not be assumed identical to AVG5.

This is public package-index metadata only. No archive was downloaded, no checksum was independently verified, and no PIT binary was parsed. The vendor and partition gates remain blocked. Details are in `docs/SM_T536_ANDROID10_VENDOR_EXTRACTION_PLAN.md`.


## PIT acquisition lead triage — 2026-12-22

A public host advertises an SM-T536 PIT ZIP of about 1.30 KB, but supplies no verified hash, firmware-build provenance or parsed PIT entry table in the inspected listing. It is not accepted as a source. The best-provenance public lead remains the older APD1 KOO archive inventory naming `MATISSE10WIFI_KOR_OPEN.pit`; APD1-to-AVG5 partition equivalence is unproven. No PIT binary has been acquired or parsed, and no partition values may be entered into BoardConfig. See `docs/SM_T536_ANDROID10_PARTITION_LAYOUT_CHECKLIST.md`.


## Preferred AVG5 PIT inspection target — 2026-12-22

Samsung PIT data is commonly found inside the CSC TAR archive. The exact AVG5 KOO CSC child archive is publicly indexed at 29.36 MB, so it is now the preferred host-side candidate for read-only PIT inspection. Its contents have not been obtained or inspected; PIT presence is unconfirmed. If obtained, preserve and hash the original, inspect the CSC TAR offline, and parse any PIT with Heimdall `print-pit --file` only. No Odin, device connection, or write operation is part of this process. Until an actual PIT is parsed, partition geometry remains unknown and BoardConfig size variables stay unset. See `docs/SM_T536_ANDROID10_PARTITION_LAYOUT_CHECKLIST.md`.


## CSC/PIT evidence correction — 2026-12-22

A fresh exact-package lookup confirms that the 29.36 MB AVG5 KOO CSC child
archive is listed publicly, but the listing does not reveal its internal TAR
members. General knowledge that PIT data can occur in Samsung CSC packages
does not establish that this specific AVG5 CSC contains a PIT. PIT presence
and partition geometry remain unverified. No archive was downloaded and no
PIT was parsed. Keep all partition-size and offset values unset; Stage 4
remains blocked before a full ROM build and Stage 5 remains not started.

Source: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5


## Additional firmware mirror cross-check — 2026-12-22

SamFrew and Sfirmware independently index the same SM-T536 KOO
T536KXU1AVG5 release already listed by SamFW. SamFrew provides the archive
name and byte-size metadata; Sfirmware provides a matching build/CSC entry.
This improves confidence in the package identity, but the binary archive has
not been acquired or checksum-verified locally.

Samsung's Smart Switch emergency-recovery guide documents device recovery,
not raw firmware package export. Do not treat Smart Switch as a proven
offline AP/BL/CSC acquisition method. Vendor extraction and PIT gates remain
blocked; Stage 4 has not started and Stage 5 has not started.

References:
- https://samfrew.com/download/Galaxy__Tab__4__Advanced__/42qs/KOO/T536KXU1AVG5/T536KOO1AVG5
- https://sfirmware.com/samsung-sm-t536/
- https://update.kies.samsung.com/SmartSwitchPC_recovery_guide/firmware/emergencyrecovery/


## Android 15 exact-device reference tree audit — 2026-12-22

Read-only review of the newer exact-device tree confirms useful identity and
dependency leads (SM-T536 / matisse10wifikx / Exynos7870, mixed 64/32-bit
userspace, newer HIDL and secure-world dependency manifests). It is not an
Android 10-ready configuration. Its concrete partition-size constants are
quarantined because AVG5 PIT geometry remains unverified; its Android15
BoardConfig, product defaults, fstab, init, SELinux, vendor files and
proprietary manifest are not to be copied wholesale into this target.

No active Android10 device files were created and no foreign binaries were
copied. This is a static source audit only. Stage 2 remains incomplete;
Stage 4 remains blocked before full build; Stage 5 remains not started.

Detailed record: `docs/SM_T536_ANDROID10_STAGE4_STAGE5_BUILD_GATE.md`.


## BoardConfig ABI test-priority correction — 2026-12-22

The inactive `device/samsung/matisse10wifikx/BoardConfig.mk.template` now
records 32-bit primary Android userspace with the ARM64 kernel as the FIRST
strategy to test. This reflects exact AVG5 evidence: stock zygote32 and
known 32-bit Samsung HAL binaries, alongside an ARM64 kernel with 32-bit
compatibility/Binder support. The earlier ARM64-primary + ARM32-secondary
hypothesis is retained only as an alternative if the complete vendor
executable/dependency inventory requires it.

This is a documentation/template correction only. No architecture variable
was activated, no Android source tree was synced, and no ROM build was run.
The full vendor ELF/dependency inventory, Android 10 linker/HAL validation,
PIT geometry and active device configuration remain outstanding. Stage 4
remains blocked before full ROM compilation; Stage 5 remains not started.


## Vendor dependency triage update — 2026-12-22

The public exact-codename proprietary-files reference manifest was reviewed
read-only and contains 129 listed paths across audio, graphics, camera,
GPS/sensors, WLAN firmware/driver, Bluetooth/radio, multimedia/DRM and
secure-world-sensitive groups. This is a dependency map, not an AVG5
extraction or a verified Android 10 vendor payload. Secure-world registry
and provisioning-sensitive entries are quarantined from blind copying.
The WLAN module and firmware require a separate kernel ABI/firmware match;
stock module loading into a different kernel is not approved.

No binaries were acquired or copied, no vendor makefile was activated, and
no ROM build was run. Vendor gate remains blocked pending exact AVG5 payload
and complete hash/ELF/dependency/HAL compatibility audit. Stage 4 remains
blocked before full ROM compilation; Stage 5 remains not started.



## Exact AVG5 system-image ELF ABI and HAL dependency audit — 2026-12-22

Re-analysed the preserved read-only system audit artifact (workflow run
`50805191248`, artifact `17438534170`). The recorded system.img SHA-256 is
`ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`.

The audit metadata contains 543 ELF records:
- 541 ELF32 ARM objects.
- 2 ELF64 AArch64 objects: `lib/modules/qca_cld/qca_cld_wlan.ko` and
  `lib64/libSecMMCodec.so`.
- The inspected audio, graphics, Bluetooth, GPS, sensors, power, camera,
  Gatekeeper and keystore HAL objects are ELF32 ARM.

The exact AVG5 evidence therefore strengthens the 32-bit ARM primary
userspace as the first Android 10 product configuration to test, while
retaining the ARM64 kernel. This is still a static ABI conclusion, not a
completed LineageOS 17.1 product configuration or runtime compatibility
result.

The direct dependency map was expanded for audio, graphics/HWC, Mali, ION,
Bluetooth, GPS, sensors, power and security HALs. A rough basename comparison
found seven candidate unresolved dependency names:
`libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`,
`libfrsdk.so`, `libGLESv3.so`, `libseckeyprov.so` and
`libloc_api_v02.so`. These require exact path/symlink/partition resolution;
they are not yet confirmed loader failures.

Detailed report: `docs/AVG5_ANDROID10_ELF_ABI_DEPENDENCY_AUDIT.md`.

No proprietary payload was committed or redistributed, no active device
configuration was enabled, no full ROM build was run, and no tablet operation
was performed. Stage 2 remains incomplete, Stage 4 remains blocked, and
Stage 5 remains not started.


## LineageOS 17.1 32-bit userspace / ARM64 kernel make-logic check — 2026-12-22

Inspected the selected LineageOS 17.1 `android_build` source:
- `core/board_config.mk` requires `TARGET_ARCH` and only configures a
  secondary ABI when `TARGET_2ND_ARCH` is defined.
- `core/combo/TARGET_linux-arm.mk` supports Cortex-A53 with ARMv8-A AArch32
  code generation; `core/combo/arch/arm/armv8-a.mk` provides the ARMv8-A
  AArch32 feature mapping.
- The Android 10 manifest baseline is AOSP `android-10.0.0_r41` with
  LineageOS projects on `lineage-17.1`.

Correction to the earlier reference rationale: although the unrelated
WT88047 device tree sets `FORCE_32_BIT := true`, no direct consumer for that
variable was found in the selected LineageOS 17.1 android_build or vendor
configuration. Do not rely on `FORCE_32_BIT` for this target.

The appropriate first configuration test is a 32-bit primary userspace
(`TARGET_ARCH := arm`, ARMv8-A/Cortex-A53 AArch32, no
`TARGET_2ND_ARCH`) with the independently built kernel architecture set to
ARM64 (`TARGET_KERNEL_ARCH := arm64`). This matches the exact AVG5 ELF ABI
census and the pinned kernel's COMPAT/32-bit Binder/ashmem settings. It
remains a source-level test design: the Android source tree has not been
synced and no product make-configuration has been run.

Detailed rationale: `docs/SM_T536_ANDROID10_HAL_ABI_MATRIX.md`.
Stage 2 remains incomplete; Stage 4 remains blocked before the full ROM
build; Stage 5 remains not started.


## Korean board DTS revision / GPIO audit — 2026-12-22

Read-only inspection of the pinned exact-device kernel source found four
Korean MATISSE10 WIFI board DTS variants:
- rev00 selects GPIO include 00 and battery include 00.
- rev01 selects GPIO include 01 and battery include 00.
- rev02 selects GPIO include 02 and battery include 00.
- rev03 covers hardware revisions 3–255 and reuses GPIO include 02.

The GPIO include files contain real pin-state differences, including the
TSP vendor/eMMC reset signal assignment between GPIO GPD1-5 and GPD4-2.
The common DTSI also identifies the 1280x800 display/touch path, STM FTS
touchscreen, K2HH accelerometer, WLAN_EN/host-wake signals and SM5703
battery/charger nodes. It contains an inherited J7XELTE model string and
`androidboot.selinux=disabled`; both must be corrected/reviewed for Android
10. Its included SS315AP modem platform data must not cause cellular/RIL
services to be enabled on the Wi-Fi model without proof.

This is source-level evidence from the candidate kernel source, not proof
that these DTS blobs exactly match AVG5 DTBH payloads or the tablet's physical
revision. Keep all four DTB candidates; do not select one or change GPIO,
battery, SELinux or modem configuration without exact AVG5 comparison.

Detailed record: `docs/SM_T536_ANDROID10_DTS_BOARD_REVISION_AUDIT.md`.
Stage 2 remains incomplete; Stage 4 remains blocked; Stage 5 remains not
started.


## Kernel defconfig Android 10 gap audit — 2026-12-22

Inspected the exact target `matisse10wifi_00_defconfig`. It confirms ARM64,
32-bit COMPAT/Binder, ashmem, ION/IOMMU, CNSS SDIO, FTS7 touchscreen,
K2HH accelerometer, Exynos MFC, Mali T83x and SELinux. The stock-era
configuration lacks CPUSETS, MEMCG, BLK_CGROUP and USB_CONFIGFS; it uses the
legacy Samsung USB composite/MTP gadget. The previously built cgroup
candidate enabled CPUSETS/MEMCG/BLK_CGROUP but does not add schedtune or
configfs support. The common DTSI's inherited `androidboot.selinux=disabled`
must be removed and enforcing policy must be built independently.

Detailed record: `docs/SM_T536_ANDROID10_KERNEL_CONFIG_GAP_AUDIT.md`.
This is source/config inspection, not proof of runtime compatibility.


## Android 10 HAL / VINTF dependency matrix — 2026-12-22

Created a subsystem matrix mapping retained exact AVG5 ELF/HAL evidence
against Android 10 HIDL service patterns for graphics allocator/mapper,
composer, audio, sensors, power, lights, Bluetooth, Wi-Fi, GNSS, camera,
health, thermal, memtrack and security.

Key conclusions:
- ELF32 ARM proves vendor process ABI, not HIDL generation or service
  transport. A legacy HAL needs a compatible wrapper/adapter or replacement;
  a VINTF manifest declaration alone cannot perform that conversion.
- Android 10 reference manifests demonstrate version variation by device.
  Do not copy a foreign manifest or pin HAL versions without inspecting the
  exact AVG5 module API and matching implementation.
- Graphics/HWC, audio, Wi-Fi, health/charging and thermal remain high-risk
  integration areas. Security/provisioning payloads remain quarantined.
- The target Android 10 VINTF manifest is not authored or activated.

Detailed record: docs/SM_T536_ANDROID10_HAL_VINTF_DEPENDENCY_MATRIX.md.
This is source-level planning only: no new blob acquisition, active device
configuration, full build, runtime validation or tablet operation occurred.
Stage 2 remains incomplete; Stage 4 remains blocked; Stage 5 remains not
started.


## Android 10 HAL service wrapper audit — 2026-12-22

Inspected LineageOS 17.1 hardware-interface service sources and init/build
definitions for graphics allocator 2.0, composer 2.1 and sensors 1.0, plus
the audio HIDL implementation layout.

Concrete findings:
- Allocator 2.0 passthrough calls the legacy gralloc module loader; it does
  not replace the device's gralloc implementation.
- Composer 2.1 passthrough calls the legacy HWC loader. HWC2-on-1 and
  framebuffer adapter libraries are linked in the reference build, but
  applicability to the target HWC module is not established.
- Sensors 1.0 default wrapper calls legacy hw_get_module()/sensors_open_1()
  and explicitly requires legacy Sensors device API >= 1.3.
- Audio HIDL 5.0 definitions are separate from the shared default core
  wrapper that adapts the legacy audio HAL. A HIDL interface definition alone
  does not make the stock audio.primary module a HIDL service.

Detailed record: docs/SM_T536_ANDROID10_HAL_SERVICE_WRAPPER_AUDIT.md.
Exact AVG5 legacy module API versions are not yet resolved. No service,
VINTF entry, SELinux rule or product package was activated; no full build or
tablet operation occurred. Stage 2 remains incomplete; Stage 4 remains
blocked; Stage 5 remains not started.

## Exact AVG5 legacy HAL module API metadata — 2026-12-22

Re-opened the preserved exact-AVG5 system audit artifact and decoded the
`hw_module_t` prefixes from its retained section dumps:
- `gralloc.exynos5.so`: module API 0.2; common HAL structure field 0.0.
- `hwcomposer.exynos5.so`: module API 0.1; common HAL structure field 1.0.
- HWC exported types/callback signatures confirm the stock composer is from
  the HWC1 family, not a native HWC2 implementation. The exact opened
  `hw_device_t.version` remains unresolved, so no HWC minor version is
  asserted.
- The audit artifact does not contain equivalent data-section dumps for
  sensors/audio/power/GPS/Bluetooth/camera/memtrack. Their module API
  versions remain unknown. Sensors device API >= 1.3 is still a hard
  unresolved prerequisite for the Android 10 default Sensors 1.0 wrapper.

Detailed record: docs/SM_T536_ANDROID10_HAL_API_VERSION_AUDIT.md.
This was metadata-only offline analysis; no proprietary ELF payload was
committed, no active Android configuration or VINTF/init/SELinux rule was
created, and no tablet operation/build/flash occurred. Vendor integration
remains blocked; Stage 2 remains incomplete, Stage 4 remains blocked, and
Stage 5 remains not started.

## Remaining AVG5 HAL investigation — 2026-12-22

Expanded the exact-AVG5 metadata review and inspected additional LineageOS
17.1 passthrough wrappers for Audio, GNSS, Bluetooth, Camera Provider,
Lights and Memtrack.

Confirmed:
- Gralloc module API 0.2.
- Composer module API 0.1 / common HAL field 1.0; exported HWC1 callback
  signatures establish the HWC1 family. Exact opened device version remains
  unknown.

Still unknown from the retained metadata:
- Exact legacy module/device API versions for Sensors, Audio, Power, GNSS,
  Bluetooth, Camera and Memtrack.
- Sensors device API >= 1.3 remains a hard prerequisite for the Android 10
  default Sensors 1.0 wrapper.
- No target-specific lights module was identified in the audited
  `lib/hw` inventory (only emulator-named `lights.goldfish.so`).
- No target-specific thermal or health HAL provider was identified.
- Generic `vibrator.default.so` presence does not prove tablet vibrator
  hardware support.

Audio's Android 10 default adapter calls `hw_get_module_by_class()`,
`audio_hw_device_open()` and legacy audio-device/stream callbacks. GNSS
wraps a legacy `gps_device_t`; Bluetooth and Camera Provider passthrough
services still depend on compatible legacy vendor/controller implementations;
Memtrack 1.0 calls legacy `memtrack_module_t` methods; Lights 2.0 requires a
legacy lights module. These are source-level contracts, not target runtime
proof.

Detailed record: docs/SM_T536_ANDROID10_REMAINING_HAL_INVESTIGATION.md.
The preserved artifact does not contain raw data-section metadata for all
HALs. Their API versions are intentionally marked unknown rather than
guessed. A permitted exact AVG5 HAL binary copy or expanded audit artifact
is required to decode the remaining versions. No proprietary payload,
active device configuration, VINTF/init/SELinux rule, full ROM build or
tablet operation was performed. Vendor integration remains blocked; Stage
2 remains incomplete, Stage 4 remains blocked, and Stage 5 remains not
started.


## Thermal and power-supply audit update (2026-12-22)

Static inspection of the preserved Exynos7870 kernel source found enabled Exynos TMU/thermal framework support, CPUCL0/CPUCL1/G3D thermal DTS nodes, and enabled SM5703 fuel-gauge/charger plus Samsung battery framework support. This refines the earlier inventory-only finding: kernel-side thermal and battery hardware paths do exist in source. It does **not** establish Android 10 userspace HAL compatibility or runtime behavior. The TMU DTS nodes share the same register base and IRQ, so their independent operation must not be assumed. Runtime thermal-zone/cooling-device and power_supply names, units, mappings, and behavior remain unverified. See `docs/SM_T536_ANDROID10_THERMAL_POWER_SUPPLY_AUDIT.md`.

Status: kernel-side source support identified; Android 10 Thermal/Health HAL integration remains blocked pending verified runtime interfaces and adapter design. No active config, HAL, init, VINTF, SELinux, kernel modification, build, or flash was performed.


## Master investigation closure index — 2026-12-22

The consolidated no-repeat source of truth is now
[SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md](SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md).
It separates closed static investigations from missing-input blockers,
device-test blockers, and implementation work. Do not repeat closed
investigations unless new source/binary/hardware evidence appears.

Corrections incorporated into the master matrix:
- Bluetooth stock path clues already narrow to UART/rfkill (`ttySAC0`,
  `wcnss_filter`, `rfkill0`, BT GPIOs); exact controller/HCI sequence and
  TLV firmware request mapping remain unresolved.
- RT5659 is the best-supported audio machine-driver path; COD3026X is not
  the enabled machine-card path. Mixer/policy/effects contents remain absent
  from the retained metadata artifact.
- Gralloc module API 0.2 and HWC1 family are confirmed. Exact opened HWC
  device API version remains unknown; do not treat the older HWC1.5 summary
  as conclusively decoded.
- K2HH accelerometer path is supported; generic IIO permissions do not
  prove gyro/proximity/light sensors.
- Kernel TMU and SM5703 battery/charger support exist statically; Android 10
  Thermal/Health providers and runtime sysfs mappings are not implemented.
- Android 10 Health integration must include recovery considerations for
  this non-A/B legacy layout.

The exact AVG5 AP download and boot extraction are verified in CI, but this
does not provide the exact PIT, complete system/vendor payload, complete
restore set, or runtime validation. The ROM remains not build-ready and
not flashable.


## Status reconciliation — device-tree scaffold already created (2026-12-22)

A full repository tree review confirms that Stage 2 preparation was not
"not started". The following deliverables already exist under
`device/samsung/matisse10wifikx/`:
- `AndroidProducts.mk.template`
- `BoardConfig.mk.template`
- `device.mk.template`
- `lineage_matisse10wifikx.mk.template`
- `fstab.samsungexynos7870.template`
- `init.matisse10wifikx.rc.template`
- `proprietary-files.txt.template`
- `README.md`, `overlay/README.md`, and `sepolicy/README.md`

The exact AVG5 stock fstab entries, block-device namespace, init import chain,
Wi-Fi module-load behavior, zygote32 setting and init permission categories
have already been inspected and recorded. BoardConfig evidence matrix and
device-tree draft status document the verified facts and intentionally
unresolved settings.

**Corrected Stage 2 status:** scaffold/templates and preparation documentation
are **COMPLETE**. Final buildable configuration is **BLOCKED**, not unstarted:
exact PIT/partition geometry, complete vendor blobs/dependency closure,
final ABI/HAL/VINTF, Android 10 first-stage mount/encryption, and enforcing
SELinux implementation remain hard gates. Do not recreate the existing
templates or mark the scaffold itself as pending.

Evidence correction: the kernel touchscreen regulator parser and DTS
property names match in source; physical wiring and runtime behavior remain
unverified. Gralloc module API 0.2 and HWC1 family are confirmed; exact
opened composer device API version remains unknown.

This correction changes project status documentation only. No template was
activated, no tablet command was run, and no build/flash was performed.


## Keymaster / Gatekeeper / TEE security review — 2026-12-22

- Static Android 10 architecture review is documented in `docs/SM_T536_ANDROID10_KEYMASTER_GATEKEEPER_TEE_REVIEW.md`.
- Exact AVG5 security-related Trustonic/MobiCore candidates remain quarantined; a complete TEE + trusted applications + Keymaster/Gatekeeper + secure storage/RPMB provisioning chain is not proven.
- No keys, trustlets, keyboxes, RPMB keys or secure-storage contents were accessed, copied or modified. No security HAL/service/VINTF/init/SELinux integration was enabled.
- Hardware-backed Keystore, secure credential verification and attestation remain unvalidated; do not claim a security level or use software stubs as substitutes.


## Android 10 OTA / recovery architecture review — 2026-12-22

- Static review documented in docs/SM_T536_ANDROID10_OTA_RECOVERY_REVIEW.md.
- No exact AVG5 PIT geometry, verified stock recovery image/capacity, A/B slot metadata or boot-control behavior is established. Do not enable A/B, Virtual A/B, slot suffixes, update_engine or boot_control HAL.
- Non-A/B recovery-based OTA is only a provisional investigation candidate, not an approved implementation. It remains blocked on exact PIT, stock recovery/restore evidence, Samsung recovery-entry behavior, signed-package verification and controlled recovery validation.
- Android 10 CDD requires signed update verification and offline OTA via reboot for Wi-Fi-capable devices; A/B support is recommended, not assumed mandatory for this legacy target.
- No recovery/OTA package was built or installed; no device, partition or bootloader operation occurred.


## Android 10 CTS / VTS validation plan — 2026-12-22

- Added `docs/SM_T536_ANDROID10_CTS_VTS_VALIDATION_PLAN.md` (commit `a3f0eddb64ac627f07c0bbff1db303df2607bf90`).
- Mapped the Android 10 CDD requirement for applicable CTS and CTS Verifier tests, plus the distinct roles of CTS, CTS Verifier, VTS and focused platform tests.
- Recorded device-relevant test groups: boot/framework, display/touch, Wi-Fi/USB/Bluetooth, audio, sensors, power/thermal, storage/media, security/update and stability.
- Defined staged gates from reproducible build provenance through offline checks, controlled first boot, basic hardware validation, VTS, CTS and release review.
- Current status remains **not test-ready**: no full Android 10 build, active vendor/VINTF implementation or verified restore route. No tablet tests, ADB commands, reset, wipe or flashing were performed.
- Safety note: CTS preparation can involve a factory reset and data erasure; do not perform this without an adult and a verified backup/restore plan.


## Android 10 APEX / Mainline kernel compatibility — 2026-12-22

- Added `docs/SM_T536_ANDROID10_APEX_KERNEL_COMPATIBILITY.md` (commit `79352efec7ba4620efdf99fb5f21edcd674f495b`).
- AOSP Android 10 APEX documentation requires Linux 4.4+ for supported APEX Mainline modules and 4.9+ for devices launching with Android 10 or later. Its limited 4.4 path is scoped to devices upgrading from Android 9 to Android 10.
- The pinned SM-T536 kernel baseline is Linux 3.18.14, so it is outside the documented APEX support range. This is an APEX integration blocker, not proof that all Android 10 builds are impossible.
- APEX kernel config/command-line details and exact Android 10 product dependencies remain to be inspected. Do not disable APEX packages or alter kernel configuration based on this review alone.
- No kernel source/config/product changes, APEX package operations, ADB commands, device tests, wipes or flashing were performed.


## Exact APEX config audit and flattened APEX clarification — 2026-12-22

- Read-only inspection of the pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` found AIO, loop, dm-verity, SHA-1, SHA-256 and device-mapper enabled; `CONFIG_BLK_DEV_LOOP_MIN_COUNT=8`, below the 16 required for non-flattened/updatable APEX. Built-in `CONFIG_CMDLINE` is empty; bootloader-supplied runtime parameters remain unknown.
- Correction to earlier wording: Linux 3.18.14 is not automatically a blocker for Android 10 APEX. AOSP documents flattened APEX for legacy kernels; it avoids loop-device activation and is the Android build default unless the product inherits `updatable_apex.mk`.
- Current device scaffold has no active product config, so exact LineageOS 17.1 inheritance is still unknown. Evaluate flattened APEX first; do not alter kernel config or APEX flags before confirming product inheritance.
- No kernel/product changes or device actions were performed. Detailed evidence: `docs/SM_T536_ANDROID10_APEX_KERNEL_COMPATIBILITY.md`.


## LineageOS 17.1 APEX product-inheritance audit — 2026-12-22

- Reviewed the actual SM-T536 repository tree: product files remain inactive `.template` files; AndroidProducts registration is commented out and the lineage product template has no inheritance. No active target product graph exists.
- LineageOS 17.1 reference review: the common tablet Wi-Fi-only config inherits common_full -> common_mobile -> common; this chain does not itself inherit `updatable_apex.mk` or `mainline_system.mk`.
- The explicit updatable path is `mainline_system.mk` -> `updatable_apex.mk`, which sets `ro.apex.updatable=true` and `TARGET_FLATTEN_APEX := false` unless overridden. A separate `mainline_system_arm64` product in the generic product list does not imply the SM-T536 product uses it.
- Flattened APEX remains the leading candidate for a conventional tablet product, but cannot be declared selected until the SM-T536 product is activated and its complete inheritance/build variables are resolved.
- No product, kernel or device settings changed; no build or device operation performed. See `docs/SM_T536_ANDROID10_APEX_KERNEL_COMPATIBILITY.md`.


## ART / userspace ABI review — 2026-12-22

- Existing scaffold records stock userspace ABI as 32-bit ARM (`armeabi-v7a,armeabi`) and stock ramdisk zygote32. Exact pinned kernel is ARM64 and its defconfig has `CONFIG_COMPAT=y` and `CONFIG_BINFMT_ELF=y`.
- AOSP Android 10 `base_system.mk` defaults to `init.zygote32.rc` / `ro.zygote=zygote32`. Dual 32/64-bit app support is an explicit `core_64_bit.mk` opt-in and selects `zygote64_32`; an ARM64 kernel alone does not imply 64-bit userspace.
- Preferred initial candidate: 32-bit ARM userspace + zygote32 on the ARM64 kernel, matching stock ABI and existing zygote evidence. This is provisional, not an activated product/build decision.
- Remaining gates: exact proprietary ELF closure, linker namespaces/vendor compatibility, full ART/dex2oat source/build validation, media/graphics/HAL dependency closure and final product inheritance. Do not inherit core_64_bit.mk merely because the kernel is ARM64.
- Detailed review: `docs/SM_T536_ANDROID10_ART_ABI_COMPATIBILITY.md`. No source tree sync, build, product activation or device action performed.


## ART dex2oat target-bitness cross-check — 2026-12-22

- AOSP ART build logic selects target `dex2oat` bitness based on primary zygote bitness (`zygote64` selects 64-bit; otherwise 32-bit), not kernel bitness. This supports keeping the Android 10 `zygote32` candidate internally consistent with a 32-bit target ART compiler.
- AOSP's 2020 ART change 9389c54713d8a25413068fb7605d587ba0c95c73 documents dual dex2oat32/dex2oat64 support; it does not prove target need or vendor compatibility.
- Exact AVG5 raw proprietary ELF payloads are absent from audited project materials, so ELF class and dependency closure remain unverified. Existing metadata inventory cannot replace raw ELF inspection.
- Keep vendor compatibility blocked pending exact payload or expanded ELF audit artifact. Detailed update: `docs/SM_T536_ANDROID10_ART_ABI_COMPATIBILITY.md`. No build or device operation performed.


## AVG5 unresolved ELF dependency triage — 2026-12-22

- Reopened the latest exact AVG5 SYSTEM audit artifact 17527307434 (run 51011001303; system image SHA-256 unchanged) and extracted the exact referrer paths for all seven candidate missing DT_NEEDED basenames.
- The seven candidates split into four feature groups: Qualcomm FLP/IZat location stack (five library names, referenced by four FLP/geofence objects), SAIV vision (`libGLESv3.so` from `libsaiv_vision.so`), face-detection (`libfrsdk.so` from `libfilterpack_facedetect.so`), and SmartManager JNI (`libseckeyprov.so` from `libjni_drk.so`). The basic GPS HAL is not among the FLP/IZat referrers. The SmartManager referrer does not prove a Keymaster/Gatekeeper dependency.
- The audit artifact contains metadata only, not proprietary ELF payloads; vendor proprietary directory remains unpopulated. The current inventory uses `find -type f` and omits symlinks, so all seven remain candidate gaps pending symlink/alternate-path and framework namespace resolution.
- Detailed referrer hashes, feature triage and next evidence steps: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. No binaries copied, no product/vendor activation, no build or device operation performed.


## AVG5 location manifest audit — 2026-12-22

- Workflow run `51024384512` succeeded; artifact `17533206080` was reviewed. The stock Fused Location APK declares package `com.android.location.fused`, the fused-provider service/action, and four location/system permissions. Samsung SLocation package presence is confirmed, but its service/native loading graph remains unverified.
- GPS config identifies a Broadcom GLGPS setup and `/dev/ttySAC1`; feature XML declares GPS/network location and Samsung SLocation.
- The artifact did not include an init RC report. System-image inventory has no `*.rc`, so boot-ramdisk inspection is still required for init service declarations. No build or device action performed.
- Detailed evidence: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`.

## AVG5 boot-ramdisk init/GPS mapping — 2026-12-22

- Reused existing preserved boot artifact 17421315347 (run 50759806450) and inspected its gzip/Cpio ramdisk; no duplicate extraction was needed.
- Confirmed stock board init declares gpsd /system/bin/gpsd -c /system/etc/gps.xml, configures /dev/ttySAC1 and Samsung GPS power permissions, and creates /data/system/gps.
- No separately named FLP/IZat/fused/geofence init daemon was found. The Fused Location Android service is separately declared in its APK manifest; do not conflate app service with init daemon.
- Stock init links /vendor to /system/vendor; ro.zygote=zygote32. An import of init.fac.rc has no matching file in the ramdisk listing and remains unexplained.
- Detailed evidence: docs/SM_T536_AVG5_BOOT_RAMDISK_AUDIT.md and docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md. Static inspection only; no device action.
## init.fac.rc dangling import follow-up — 2026-12-22

- Exact AVG5 ramdisk file/import inventory confirms `init.fac.rc` and `init.remove_recovery.rc` are imported by the board RC but absent from the CPIO archive. A related public 7870 reference tree repeats the `init.fac.rc` import but also lacks that file; no implementation source was recovered.
- Treat factory-mode RC content as unresolved. Do not copy a different device's factory RC or fabricate a replacement. Confirmed `gpsd` mapping is unaffected.
## GPS / location Android 10 porting boundary — 2026-12-22

- Stock AVG5 basic GPS evidence is a Broadcom GLGPS `gps.xml`, `gpsd` init service, and ELF32 ARM `lib/hw/gps.default.so`; the GPS HAL's recorded direct `DT_NEEDED` set does not include the Qualcomm FLP/IZat group.
- Qualcomm FLP/IZat is a separate, incompletely resolved dependency group: its entry libraries reference `libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, and `libloc_api_v02.so`, for which no exact path was found in the audited system-file inventory. This is not yet proof of a basic GPS blocker.
- The Android fused provider APK, Samsung SLocation APK, stock gpsd service, and Qualcomm FLP libraries are distinct layers. Their Android 10 integration is not implemented.
- Android 10 requires a GNSS HIDL service path (AOSP `android.hardware.gnss@2.0`/`@1.1` era). The legacy AVG5 `gps.default.so` alone does not establish a compatible Android 10 service; no target HIDL service/VINTF implementation has been identified.
- Detailed evidence and restrictions: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. Static audit only; project remains NOT BUILDABLE / NOT FLASHABLE.
## GNSS HIDL implementation candidate review — 2026-12-22

- Found an exact-codename public reference tree (`matisse10wifikx`) that packages GNSS HIDL 1.0 plus a 32-bit `gpsd_shim`; it uses Broadcom GLGPS config and the same UART/power-node lineage. This is a useful legacy reference, not an Android 10 GNSS 2.0 implementation.
- Found an Exynos 7870-family common tree that packages `android.hardware.gnss@2.0-service` alongside A720 (Galaxy A7 2018) GNSS blobs and 64-bit paths. It is not T536-compatible evidence and cannot be copied as-is.
- No verified T536-specific Android 10 GNSS 2.0 adapter wrapping the AVG5 32-bit GPS HAL/gpsd was identified. Do not add package/manifest/init/SELinux/proprietary entries until that bridge is demonstrated.
- Detailed comparison and next evidence gate: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. GNSS remains unported; project remains NOT BUILDABLE / NOT FLASHABLE.
## GNSS legacy-wrapper architecture follow-up — 2026-12-22

- Stronger target-specific evidence found: the exact-codename public T536 device tree packages AOSP GNSS HIDL 1.0 `@1.0-impl` + `@1.0-service`, the same Broadcom GPS XML/UART/power-node lineage, and `gpsd_shim`; its SELinux policy explicitly models HIDL GNSS connecting to gpsd through `/dev/socket/gps`.
- AOSP HIDL 1.0 default implementation is a legacy GPS HAL wrapper using `hw_get_module("gps")`, opening `gps_device_t`, and retrieving `GpsInterface`. Thus a credible architecture candidate exists: Android GNSS HIDL service → legacy wrapper → `gps.default.so` → gpsd IPC. The shim itself only provides SensorManager/OpenSSL compatibility symbols; its load mechanism is not yet proven.
- This materially improves feasibility but is not proof the AVG5 binary matches the public tree or that HIDL 1.0 satisfies Android 10 framework/VINTF requirements. Keep target configuration unchanged until ABI exports/dependencies, shim loading, IPC and Android 10 compatibility are checked.
- Details and evidence gates: `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. No build or runtime validation; NOT BUILDABLE / NOT FLASHABLE.
## GNSS Android 10 framework matrix gate — 2026-12-22

- AOSP Android 10 framework compatibility matrix level 5 lists GNSS HIDL 2.0-1 for IGnss/default, not HIDL 1.0. The exact-device public T536 HIDL 1.0 tree is legacy lineage evidence only and is not an Android 10-ready service declaration.
- A 2.0-facing adapter over the stock legacy GPS HAL/gpsd path remains a candidate, but AVG5 dynamic symbols/dependency closure and gpsd_shim loading/IPC are still unverified. No target configuration was changed; GNSS remains unported.
- Detailed evidence: docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md. Project remains NOT BUILDABLE / NOT FLASHABLE.

## GNSS gpsd_shim load/provenance check — 2026-12-22

- Exact-device reference builds gpsd_shim as a 32-bit shared library linked to libssl/libutils and includes it in PRODUCT_PACKAGES. The inspected gpsd init service invokes gpsd directly; no LD_PRELOAD or explicit shim invocation was found. Whether the shim is loaded through ELF DT_NEEDED or another mechanism remains unknown.
- Reference proprietary-files metadata lists gpsd, gps.default.so and libwrappergps.so but does not establish matching AVG5 binary hashes/provenance. The new AVG5 symbol audit is running (workflow 51026462364); no ABI conclusion yet.
- Details: docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md. GNSS remains unported; project remains NOT BUILDABLE / NOT FLASHABLE.

## AVG5 GPS HAL symbol audit result — 2026-12-22

- AVG5 gps.default.so is 32-bit ARM and exports HMI, gps_get_hardware_interface and gps_proxy_get_gps_interface. This strongly supports a conventional legacy Android GPS HAL module path that a GNSS HIDL adapter could wrap, but static symbol names alone do not prove the full gps_device_t / GpsInterface ABI or runtime operation.
- AVG5 gpsd has DT_NEEDED on libwrappergps.so and legacy undefined SensorManager plus SSLv3_client_method symbols. The exact-device gpsd_shim supplies those compatibility symbols, but no DT_NEEDED or explicit LD_PRELOAD/invocation path has yet been proven; shim loading remains a blocker.
- Audit run 51026462364 succeeded; artifact 17533368017. Detailed hashes, symbol evidence and remaining gates: docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md.
- GNSS remains unported and unvalidated. Project remains NOT BUILDABLE / NOT FLASHABLE.


## User-confirmed UI and feature priorities — 2026-12-22

- Preferred UX: portrait/vertical phone-like default and persistent on-screen Back/Home/Recents three-button navigation. The Android 10 framework supports build-time navbar presence through the `config_showNavigationBar` resource; implement via the eventual device overlay, not a device-side property change. Gesture navigation is optional, not the requested baseline.
- Do not disable physical key mappings as part of this documentation step. Power/Volume remain useful for power and recovery; physical navigation-key remapping requires a separate evidence-based review.
- GPS is low priority because the user does not use it. Defer GNSS 2.0 adapter, FLP, SLocation and related work unless later evidence shows a mandatory dependency. Prioritize bootability and core hardware/framework paths.
- Existing direct port plan already specified portrait and on-screen navigation generally; this update records the user's exact preference for visible three-button navigation.
- No product config, overlay, keylayout, build, flash or runtime/device operation was performed. Project remains NOT BUILDABLE / NOT FLASHABLE.


## Exact T536 WLAN board-wiring source check — 2026-12-22

- Reviewed the pinned exact-device kernel DTS variants rev00–rev03: all declare the enabled `qcom,cnss_sdio` node with WLAN_EN `gpd3-6`, WLAN_HOST_WAKE `gpa2-2`, and `cnss_dcdc_en` supply. Shared pinctrl confirms host-wake input/pull-up and WLAN_EN output configuration.
- This strengthens the CNSS SDIO board-wiring source evidence but does not identify the physical DTB/revision on a particular tablet. Do not select a board revision from this shared node alone.
- The proprietary QCA CLD WLAN module/source and its exact kernel ABI, firmware/NVRAM request mapping, and Android 10 Wi-Fi HAL/supplicant integration remain unresolved. Wi-Fi is still a core integration blocker; no module path or firmware filename has been guessed.
- User does not use GPS; GNSS work is deferred behind core boot/display/touch/Wi-Fi/audio/power compatibility.
- Static source review only. No kernel/device-tree/product files were changed; no build, flash, ADB or runtime device operation occurred. Project remains NOT BUILDABLE / NOT FLASHABLE.


## AVG5 stock WLAN module identity and compatibility gate — 2026-12-22

- New exact AVG5 system audit run `51027269111`, artifact `17533776735`: `qca_cld_wlan.ko` is ELF64 AArch64, vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`, and depends on `cnss_sdio`.
- Its SDIO alias table explicitly contains `0271:0701`, matching the earlier observed SDIO ID. This is strong evidence for the stock Qualcomm CLD WLAN path and reconciles the previous `ar6k_wlan` label as non-authoritative by itself.
- Stock system image contains multiple Qualcomm firmware/board-data candidates (bdwlan30/32, qwlan30, TLV rampatch/NVM/UTF files, WCNSS_cfg.dat and qcom_cfg.ini). The exact runtime firmware request/board revision mapping is not yet established. The CNSS dependency was not found in the system-partition file list, but other partitions were not fully enumerated.
- Do not reuse the stock module until exact kernel release, exported symbol CRCs/config, module load/signature policy and CNSS dependency are matched. Wi-Fi HAL/supplicant integration remains open. No binaries/configs were changed; no build or device operation occurred.
- GNSS remains deferred because the user does not use GPS. Project remains NOT BUILDABLE / NOT FLASHABLE.


## 2026-12-22 no-repeat remaining-work sweep

The master closure matrix was re-read before selecting the next work. No closed audit was repeated. In particular, do not restart Wi-Fi board/module identity, kernel-only build, boot/DTB static inspection, cgroup/APEX/ART, audio-policy framework, or completed HAL/source research absent new evidence.

Remaining tasks are not all independently closable by more web/static research:
- **BLOCKED — INPUT:** exact trusted KOO AVG5 PIT/partition map; complete exact AVG5 raw system/vendor payload or equivalent raw ELF/config/firmware evidence; independent physical board-revision evidence.
- **NOT STARTED:** resolved LineageOS 17.1 per-project SHA lock (requires repo manifest resolution/full source sync on a suitable x86_64 Linux host); actual device/product/vendor implementation; Android 10 kernel+DTB/boot integration; VINTF/init/enforcing SELinux/HAL implementation; full ROM/recovery/OTA build.
- **BLOCKED pending implementation and safe restore route:** offline image validation, controlled first boot, hardware tests, CTS/VTS and release validation.

Priority sequence: trusted PIT + exact vendor payload + board revision evidence → pin complete LOS 17.1 source graph and provision host → implement target device/vendor/framework integration → build and offline validate → only then consider controlled device validation with adult supervision and a verified stock restore path. The successful kernel-only Image.gz is not a full ROM. No flashing, wipe, repartition, ADB, or tablet-side test is authorized by this plan.


## LineageOS 17.1 manifest pinning follow-up — 2026-12-22

- Inspected the exact immutable root manifest commit `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56` and included LineageOS snippet. The source manifest declares 652 root projects + 149 snippet projects = 801 declarations.
- Root default revision points to moving `refs/heads/lineage-17.1`; snippet contains additional moving branch overrides (`main`, `master`, CAF and other named branches). The AOSP remote defaults to `android-10.0.0_r41`. Thus the root manifest SHA alone is not a full per-project lock.
- Added `docs/LINEAGEOS_17_1_SOURCE_PINNING.md` and `tools/resolve-los17-manifest.sh`. The script exports `repo manifest -r` and validates that every project has a 40-character commit SHA.
- **Still partial:** the 801-project resolved manifest cannot be generated until a full sync is completed on the planned x86_64 Linux host. The host is not provisioned and no source sync has occurred. The ROM remains not buildable/flashable; other PIT/vendor/board/implementation gates remain.


## Three-button navigation overlay preparation — 2026-12-22

- AOSP Android 10 `config.xml` defines `config_showNavigationBar=true` for a software navigation bar and `config_navBarInteractionMode=0` for three-button Back/Home/Overview mode (1=two-button, 2=gestural).
- Added an inactive resource template at `device/samsung/matisse10wifikx/overlay/frameworks/base/core/res/res/values/config.xml.template` and updated overlay/device documentation to reflect the confirmed three-button preference.
- Template is not activated or added to product overlay paths because the device/product configuration remains incomplete. No display density/orientation lock was guessed. No build or device operation occurred.


## Navigation overlay template validation gate — 2026-12-22

- Added `.github/workflows/validate-navigation-overlay-template.yml` to parse the inactive XML template and assert the requested three-button resource values. This is a static template guard only, not Android resource compilation or product integration.
- Workflow commit: `f7eca3730d4d803dfe2fe41946c2945a7fdc331f`. No matching Actions run was available at the time of this update; automated run status remains pending. The template remains inactive and the ROM remains NOT BUILDABLE / NOT FLASHABLE.


## ROM preflight reporting correction — 2026-12-22

- Previous run 51067295010 intentionally failed because no active product files or approved vendor payload files exist. Its diagnostics were imprecise: it reported the inactive `.template` scaffolds as generic missing files.
- The gate now distinguishes active files from matching inactive templates and genuinely absent inputs. It continues to block the ROM build until real product configuration and approved vendor payloads exist.
- Three-button template validation run 51067648634 succeeded. This is a static XML/value check only, not Android resource compilation or device validation.
- Corrected gate commits: 3670fed2fa76d0c9ba3955473160e15d572ccd66; loop syntax fix: 5ec19c045359325548d8f02f41be150bf488fc50. Corrected gate run status remains pending.
- No ROM build, source sync, product activation, or device operation was performed.


## Corrected ROM preflight execution result — 2026-12-22

- Corrected workflow run 51067877179 completed with the expected blocking exit code. Its logs now correctly identify all seven scaffold files as `TEMPLATE ONLY (not active)`, rather than falsely reporting them as absent; it also reports zero approved vendor payload files.
- This is a successful diagnostic correction, not a passed ROM preflight. The gate must continue to block until the product files are properly implemented/activated after evidence gates and approved vendor payloads are available.
- Three-button XML template workflow run 51067648634 remains successful. No product activation, full source sync, ROM build, flashing, ADB, or tablet operation occurred.


## Parallel static-scaffold validation track — 2026-12-22

- Added `.github/workflows/validate-device-scaffold.yml` to independently check that all seven inactive device-tree templates exist and are non-empty, parse the navigation overlay XML and assert the requested three-button values, and run `bash -n` on the LineageOS manifest resolver.
- Workflow commit: `f024fc8074729f79a3d96794883163339ec0398b`; Actions run `51068170807` was queued when this note was written. Do not claim pass until its completed result is inspected.
- This adds static guard coverage alongside the separate navigation overlay test. It does not activate templates, resolve the 801-project manifest, create vendor blobs, compile Android resources, or build a ROM.
- The ROM preflight remains correctly blocked: seven device files exist only as inactive templates and there are zero approved proprietary vendor payload files. PIT/partition map, exact vendor payload, physical board evidence, source host/sync, product/HAL implementation, and runtime validation remain open.


## Parallel static-scaffold validation result — 2026-12-22

- Actions run `51068170807` for `.github/workflows/validate-device-scaffold.yml` completed successfully.
- Verified: all seven inactive device-tree template files are present and non-empty; navigation overlay XML parses and asserts `config_showNavigationBar=true` and `config_navBarInteractionMode=0`; `tools/resolve-los17-manifest.sh` passes Bash syntax validation.
- This is static scaffold validation only. No product templates were activated, no Android source sync or resolved manifest lock was produced, and no ROM build or device test occurred. The separate ROM preflight remains blocked on missing active product implementation and approved vendor payloads.


## Android 10 system integration gate — VINTF / init / SELinux — 2026-12-23

The existing HAL/VINTF dependency matrix, inactive device-tree templates, ramdisk/init notes and SELinux preparation README were reviewed first; no template was activated and no prior hardware or HAL discovery was repeated.

### VINTF disposition
- Android 10 VINTF uses paired device/framework manifests and compatibility matrices. They are checked at build time, OTA package generation, boot and VTS; a manifest entry only describes a declared service and does not implement or adapt a legacy `hw_get_module` module.
- Android 10 supports HAL manifest fragments attached to the installed HAL service module. The service binary/package, init declaration, VINTF fragment, service instance/version and SELinux labels must be selected as one consistent unit.
- Do not copy the newer SM-T536 or another device's manifest. Do not declare unproven HALs, and do not choose a target FCM `target-level` by assuming Android 10 target means level 4. This tablet launched on Android 6.0.1; AOSP permits old-device vendor upgrades to increment target FCM only after implementing all required HALs and removing deprecated interfaces. The target FCM level and exact manifest remain undecided until the Android 10 HAL set and source branch are pinned.
- Do not enable `DEVICE_MANIFEST_FILE`, `DEVICE_MATRIX_FILE`, `PRODUCT_ENFORCE_VINTF_MANIFEST` or VINTF fragments yet. After a real source tree and selected service set exist, author the minimal manifest/matrix and run `assemble_vintf`, `checkvintf`/`check_vintf`, then service-registration and VTS checks.

### Init disposition
- Exact AVG5 boot ramdisk contents and stock init/fstab categories have been inspected and recorded; system.img-only RC inventory is not the complete stock service graph.
- APF4 and newer-device init scripts are reference-only. No legacy service graph, GPS/Bluetooth/security daemon, property trigger, module load, or init import is copied into Android 10.
- The Android 10 init graph is not authored or activated. Each retained service must be tied to an exact selected binary, dependency closure, device node/property/socket, user/group, class and SELinux domain before an rc entry is written.

### SELinux disposition
- Android 10 CDD requires SELinux global enforcing mode, all domains enforcing, and preservation of upstream neverallow rules. The stock DTB command line contains `androidboot.selinux=disabled`; this must not be inherited as a porting shortcut.
- The current sepolicy directory is preparation-only. No device/vendor rules, file_contexts, service_contexts, property_contexts or hwservice_contexts have been approved. Do not create broad allow rules from guessed paths and do not use permissive mode to conceal missing policy.
- Policy version compatibility depends on the pinned Android 10 platform policy and the target kernel policy version; no numeric `BOARD_SEPOLICY_VERS`/policy version is asserted yet. Verify kernel SELinux support and policy DB version from the actual adapted kernel/build before setting these values.

### Current gate result
- VINTF architecture research: CLOSED; target manifest/matrix implementation: BLOCKED.
- Init architecture/evidence review: PARTIAL; target Android 10 service graph: NOT STARTED.
- SELinux requirements research: CLOSED; target enforcing policy: BLOCKED.
- The device-tree templates remain inactive. No active configuration, HAL service, VINTF fragment, init rc, SELinux rule, full build, flash or tablet-side test was performed.

AOSP references: VINTF manifests and fragments (https://source.android.com/docs/core/architecture/vintf/objects); VINTF build/check tools (https://source.android.com/docs/core/architecture/vintf/resources); device manifest development and target FCM upgrades (https://source.android.com/docs/core/architecture/vintf/dm); VINTF/SEPolicy matching (https://source.android.com/docs/core/architecture/vintf/match-rules); Android 10 CDD SELinux requirements (https://source.android.google.cn/docs/compatibility/10/android-10-cdd.pdf).


## Android 10 HAL integration priority — 2026-12-23

The current master matrix and HAL/VINTF dependency matrix were reviewed before setting this order. This is a project execution priority, not a claim that every item is a mandatory VINTF HAL or that a manifest can be finalized now. Mandatory FCM requirements depend on the selected launch/target FCM, Android 10 branch and actual product service set; those are not yet resolved.

1. **P0 — Build/boot foundation (blocking):** exact source-manifest revision lock; exact AVG5 payload and reproducible vendor extraction; PIT/partition geometry and first-stage mount design; board revision/DTB proof; Android 10 kernel integration/ABI; active product configuration; minimal VINTF/FCM selection; init service graph; SELinux enforcing policy; trusted stock restore package. No HAL integration can be validated before these foundations.
2. **P1 — Minimum usable device:** display/GPU/gralloc/HWC and touchscreen/input; storage/vold/encryption path; health/battery/charger and thermal safety; Wi-Fi (user connectivity requirement); audio (RT5659 path and mandatory Android 10 audio-policy XML migration). These are the first subsystem implementation targets once P0 inputs exist. Graphics and mount/boot are first because there is no usable UI without them; health/thermal are safety gates before sustained device testing.
3. **P1b — Basic platform completeness:** sensors (at least the proven sensor set and correct legacy-to-HIDL adapter), power HAL (only after actual API/hints are known), Bluetooth (QCA6174 transport/firmware chain), lights/backlight (may be a minimal verified sysfs-backed provider if exact node/permissions are proven). Do not invent sensor types, power hints, LED devices or Bluetooth firmware paths.
4. **P2 — Feature-dependent:** media codec stack (needed for hardware-accelerated media playback/recording, not a reason to block initial framework compile if software fallback is acceptable); camera (user does not use it; retain drivers/payload until dependencies are closed, but defer provider integration); DRM/Widevine (protected playback optional; trust chain/provisioning unproven); memtrack (nonessential initial bring-up); GNSS (user does not use GPS; deferred).
5. **Out of scope for this Wi-Fi-only target:** NFC (no hardware evidence), cellular telephony/modem/RIL/IMS stack. Preserve RIL-named audio dependencies pending symbol/runtime proof; do not remove them as a consequence of excluding telephony.

**Important gates:** This order does not authorize flashing, partition changes, bootloader unlock, recovery replacement, or tablet-side commands. P0 remains blocked by exact PIT/partition map, complete AVG5 vendor payload, physical board/DTB proof, resolved LOS17.1 source tree and verified restore route. A successful kernel-only compile does not satisfy the Android 10 ROM build gate.


## LineageOS source manifest audit — 2026-12-23

The exact recorded manifest commit `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56` was re-fetched and its `default.xml` parsed: 652 project entries; the default remote revision remains moving `refs/heads/lineage-17.1`, while the AOSP remote is pinned to `refs/tags/android-10.0.0_r41`. Only two project entries carry explicit per-project revision attributes. Therefore the manifest-definition commit is pinned, but the complete source checkout is not. Required next gate: a suitable host, full repo sync from the exact manifest commit, export/review of the resolved project SHAs (`repo manifest -r`), and retention of that lockfile and build tool versions. No full sync or ROM build was run. The host environment is not yet specified or validated, so no hardware/OS/RAM/storage suitability claim is made.


## LineageOS 17.1 build-host requirements audit — 2026-12-23

This audit fills the next open build-environment gate only. The already-completed manifest commit/default.xml analysis (652 project entries, moving LineageOS branch refs, no resolved SHA lock) is not repeated.

### Version-specific host baseline
- The LineageOS build wiki's emulator/build guidance states that builds through `lineage-17.1` are workable with approximately 16 GB RAM and 200 GB storage; it recommends a recent x86_64 computer and Ubuntu 20.04 LTS as a tested baseline. These are practical project-era guidance figures, not guarantees for this custom SM-T536 tree.
- The LineageOS package list includes the expected build dependencies (including multilib, git-lfs, protobuf, lz4/lzop, rsync, squashfs tools, XML utilities and related packages). Exact package compatibility must be tested against the pinned LOS 17.1 tree, not copied from a current newer-branch guide without review.
- Current generic AOSP requirements pages describe newer platform branches and quote substantially larger resources (400 GB free / 64 GB RAM). Those figures are not silently substituted as exact LOS 17.1 minimums; retain them as conservative modern AOSP context only.
- Build filesystem must support case-sensitive paths; use a native Linux filesystem such as ext4 rather than a case-insensitive host filesystem. Keep source and output on fast local storage where possible.

### Host-specific result
- No actual build host OS, CPU architecture/core count, RAM, free disk, filesystem/case-sensitivity, swap, or network capacity is recorded in this repository.
- Therefore host readiness is **NOT VERIFIED**. No host was provisioned, no packages installed, no repo sync attempted, and no full source tree downloaded.
- Before source sync, record the actual host facts and verify at least x86_64 Linux, sufficient free storage (plan at least 200 GB for LOS 17.1 source/build workspace), workable memory (16 GB practical baseline; more improves build reliability), case-sensitive filesystem and stable network. If the only available computer is unsuitable, use a suitable Linux build host rather than attempting an unreliable sync/build on it.
- This gate does not resolve the moving manifest refs. After the host is validated, sync from the already-pinned manifest-definition commit, export `repo manifest -r`, review all resolved project SHAs, and retain the lockfile and tool versions.

### Result
**Build host: BLOCKED — HOST FACTS NOT PROVIDED/VERIFIED.** Manifest definition analysis remains complete; full sync and resolved revision lock remain not started. No device operation or flash is involved.

References:
- LineageOS build environment guidance: https://lineageos.github.io/lineage_wiki/emulator.html
- Android Open Source Project host requirements (newer branches; conservative context, not LOS 17.1-specific minimum): https://source.android.com/docs/setup/start/requirements


## Actual available computer assessment — 2026-12-23

The user has now supplied the actual available computer specifications:
- CPU: Intel Pentium (exact generation/model and 64-bit CPU capability not supplied).
- OS: Windows 10 **32-bit**.
- RAM: **2 GB**.
- SSD: **200 GB capacity** (free space and filesystem not supplied).

Assessment against the previously documented LineageOS 17.1 build-host baseline:
- This machine is **not a suitable native Android 10/LineageOS 17.1 full-build host**. The 32-bit Windows installation is not the required x86_64 Linux build environment, and 2 GB RAM is far below the approximately 16 GB practical baseline.
- The SSD's 200 GB total capacity does not establish 200 GB free; even if fully free, it does not remedy the OS/architecture and memory blockers.
- Do not attempt a full source sync or full ROM build on this machine. Do not assume that installing a Linux virtual machine or WSL will solve the 2 GB RAM limitation.
- It remains useful for lightweight tasks: viewing/editing project documentation, managing small files, browsing GitHub, and preparing/checking small scripts. Keep large source sync/build work off this computer.
- Practical next route: use a separate x86_64 Linux host with at least about 16 GB RAM and 200 GB free case-sensitive storage, or a properly provisioned remote Linux build host. No remote host has been provisioned or tested, and no cloud service, payment, account, or build is being assumed.
- Exact Pentium model, free SSD space, and filesystem remain unknown; they are not needed to conclude that the current 32-bit Windows / 2 GB configuration is unsuitable for a native full build.

### Result
**Local full-build host: NOT SUITABLE (confirmed from supplied OS/RAM).**  
**Remote/alternate Linux host: NOT YET AVAILABLE OR VERIFIED.**  
The LineageOS manifest resolution/source sync and full ROM build remain NOT STARTED. Kernel-only CI evidence remains a separate, already-completed result and is not upgraded by this host assessment. No tablet-side operation, flash, wipe, or repartition occurred.


## Remote Linux build-host options assessment — 2026-12-23

The repository's existing GitHub Actions workflows were inspected. They use standard `ubuntu-22.04` runners for lightweight static checks and prerequisite preflight only; neither workflow performs a full Android source sync or ROM build.

### Option A — standard GitHub-hosted Actions runner
- Current GitHub documentation lists standard public-repository Ubuntu runners as x64, 4 vCPU, 16 GB RAM and 14 GB SSD. Standard runners are free and unlimited for public repositories under the documented policy.
- RAM and CPU are potentially adequate for some build tasks, but 14 GB SSD is far below the project's approximately 200 GB LOS 17.1 workspace baseline. Therefore the standard runner is **NOT SUITABLE for a full LOS 17.1 source checkout plus build** without a separately provisioned persistent/expanded storage solution.
- Existing workflows should remain limited to metadata, static validation, small artifact generation and diagnostics. Do not add a full source sync/build job to the current standard runner and assume it will fit.

### Option B — GitHub larger runner
- Official GitHub documentation lists Ubuntu larger-runner configurations including 4 vCPU / 16 GB RAM / 150 GB SSD and 8 vCPU / 32 GB RAM / 300 GB SSD.
- Larger runners are available only to organizations and enterprises on GitHub Team or GitHub Enterprise Cloud, not as an assumed feature of an ordinary personal Free account. They are a managed paid/plan-dependent path and require organization-owner setup.
- The 8-vCPU / 32-GB / 300-GB configuration is the first listed Ubuntu larger-runner size that clears the project's rough 16-GB RAM / 200-GB storage baseline, but actual free disk, build overhead, workflow duration, cost and source compatibility still need validation. Do not select or start it without explicit plan/account access and adult approval of any cost.

### Option C — separate remote x86_64 Linux machine
- A dedicated x86_64 Linux host with at least about 16 GB RAM and at least 200 GB free case-sensitive storage remains the technically straightforward target; more disk/RAM is preferable.
- No provider, account, VM, payment method, budget, SSH key or remote host has been selected or provisioned. Do not create a paid cloud resource or expose credentials in repository files.
- A remote host would still need toolchain/package validation, immutable source manifest resolution, sufficient persistent storage, artifact retention and safe access controls.

### Decision
- Current local PC: NOT SUITABLE for full build (32-bit Windows, 2 GB RAM).
- Standard GitHub-hosted Ubuntu runner: NOT SUITABLE for full build (14 GB SSD).
- GitHub larger runner: technically plausible at 8 vCPU / 32 GB / 300 GB, but plan/account eligibility and cost are unverified; no provisioning authorized.
- Separate remote Linux host: preferred technical route, but not yet available or verified.

No runner configuration was changed, no new workflow was created or launched, no cloud account/resource was created, and no source sync or ROM build was attempted. The manifest SHA lock and full ROM build remain NOT STARTED.


## No-cost remote build-host options assessment — 2026-12-23

The following official provider limits were checked to avoid assuming that a nominally free notebook/VM can host a complete Android build.

- **Oracle Cloud Always Free:** official Always Free quota is up to 2 OCPUs and 12 GB RAM on the Ampere A1 ARM shape, plus 200 GB total block-volume storage shared across boot and data volumes. This is below the project's practical LOS 17.1 baseline of about 16 GB RAM and 200 GB free workspace; the compute host is ARM rather than x86_64, so compatibility with this legacy Android build/toolchain is not established. Capacity availability can also prevent provisioning. **Not selected.**
- **Kaggle Notebooks:** official notebook documentation lists 4 CPU cores, 30 GB RAM, 12-hour CPU/GPU session limit and about 20 GB saved working-disk space (scratch space is not persistent). The short session and small persistent workspace make it unsuitable for full source sync/build.
- **Google Colab Free:** Google states that free-tier resources and usage limits are dynamic and not guaranteed; free sessions can run for at most 12 hours depending on availability and usage. This is not a reliable persistent full-build host.
- **GitHub Codespaces Free:** personal Free accounts include a monthly quota of 120 compute hours and 15 GB-month storage. The documented machine choices start at 2 cores / 8 GB RAM / 32 GB storage, with larger machines available as selectable configurations but billed usage constrained by the included quota. The quota/storage is not enough for a long-lived full Android source/build workspace.
- **Google Cloud free tier:** the published always-free Compute Engine allowance is one e2-micro VM and up to 30 GB standard persistent disk; this is far below the required memory and workspace. The separate $300 trial credit is temporary and is not treated as a no-cost long-term solution.

### Requirements cross-check and decision
- Current generic AOSP documentation (for newer Android branches, not a LOS 17.1-specific minimum) specifies 64-bit x86, 64-bit Linux, at least 400 GB free disk and 64 GB RAM. These modern figures are not substituted as the exact LOS 17.1 minimum; the already-recorded LOS 17.1 practical baseline remains approximately 16 GB RAM / 200 GB storage. They reinforce that a small free notebook/VM is not an appropriate substitute for a real build host.
- No fully free, stable, suitable x86_64 Linux host with sufficient persistent storage and memory was verified in this sweep.
- No account was created, no payment method entered, no cloud resource provisioned, and no notebook/session started. No workflow, source sync, or ROM build was run.

**Disposition:** free notebook/VM options reviewed are NOT SUITABLE or NOT VERIFIED for a full LOS 17.1 build. The project remains blocked on obtaining a suitable build host; manifest SHA resolution and full source sync remain NOT STARTED. Lightweight GitHub documentation and static checks may continue on the existing free infrastructure.

References (official provider documentation):
- Oracle Cloud Always Free resources: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- Kaggle Notebooks: https://www.kaggle.com/docs/notebooks
- Google Colab FAQ: https://research.google.com/colaboratory/faq.html
- GitHub Codespaces included usage: https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage
- Google Cloud Compute Engine free tier: https://cloud.google.com/products/compute
- AOSP host requirements (newer branches; context only): https://source.android.com/docs/setup/start/requirements


## Kernel build integration follow-up — 2026-12-23

- Re-opened the exact observed LineageOS `android_build` commit `71a47798ac090b81c6b7db0b5c470f1fa3e604cd`. Its generic `core/Makefile` sets `$(PRODUCT_OUT)/kernel` as the installed kernel artifact and passes it to `mkbootimg`; separate DTB/DT-image inputs are conditional.
- The inspected generic makefile packages a kernel artifact but does not itself provide a T536 kernel compilation recipe. `core/tasks/kernel.mk` is absent at this commit. Therefore the T536 product must supply the kernel artifact through a separately verified build step/integration; the common `TARGET_KERNEL_SOURCE` / `TARGET_KERNEL_CONFIG` names are not accepted as proof of an invocation.
- This closes one narrow source-level packaging-consumer check only. The actual reproducible kernel build invocation/toolchain pin, final kernel config, DTB/DTBH packager, product integration and ROM build remain open. No source tree sync, kernel/ROM build or device operation occurred.
- Detailed evidence: `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.


## Proven kernel-only build command and compiler — 2026-12-23

- Existing GitHub Actions run `51007507259` completed successfully for pinned kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`; artifact `17525856072` was present and unexpired at review time.
- Run logs prove Android AArch64 GCC `4.9.x 20150123 (prerelease)`; the workflow fetched the LineageOS GCC 4.9 toolchain from branch `lineage-19.1`. Its branch head inspected now is `5e030eafe024784a73cdf47e6936ac0dbfc763dc`, a candidate immutable pin; historical workflow did not itself pin this SHA.
- The successful target was `Image.gz` only, with SHA-256 `73f4654d6981772ae57d7078cb889f87eca6ad5ae6350b333c0cca5e8d2b46a3`. This was a cgroup/TIMA compatibility probe: starting from the exact defconfig, it enabled CPUSETS/MEMCG/BLK_CGROUP and retained TIMA_RKP. It is not a final Android 10 kernel config.
- The exact tested make form is `make -C kernel O="$GITHUB_WORKSPACE/out" ARCH=arm64 CROSS_COMPILE="$GITHUB_WORKSPACE/toolchain/bin/aarch64-linux-android-" -j2 Image.gz`. The command-line CROSS_COMPILE override is required because the source Makefile contains a hardcoded developer-local path.
- The source supports a separate `dtbs` target, but the successful run did not build DTBs. Baseline-only compile, DTB output, final config, modules, boot packaging and ROM remain open. Detailed command sequence and caveats: `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.
- No workflow edit/re-run, no source/defconfig change, no Android ROM build and no device operation occurred.


## Exact SM-T536 DTB target audit — 2026-12-23

- At kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`, the device-tree directory contains four board-specific source files: `exynos7870-matisse10wifi_kor_open_00.dts` (MATISSE10 WIFI KOR rev00; hw_rev 0), `_01.dts` (rev01; hw_rev 1), `_02.dts` (rev02; hw_rev 2), and `_03.dts` (rev03; hw_rev 3 through 255).
- Each includes `exynos7870-matisse10wifi_common.dtsi` and revision-specific GPIO data. The common DTSI has a generic Samsung J7XELTE model string, while the four top-level board files identify MATISSE10 WIFI KOR. This is board-specific source evidence but does not establish the user's physical hardware revision.
- `arch/arm64/boot/dts/Makefile` only adds generic `exynos7870-smdk7870.dtb`, `exynos7870-universal7870.dtb`, and `exynos7870-universal7870_rev01.dtb` under `CONFIG_SOC_EXYNOS7870`; it does **not** register the four MATISSE10 WIFI KOR DTS files in the default `dtbs` list. A generic `make dtbs` therefore does not prove T536 board DTS compilation.
- `arch/arm64/Makefile` provides an explicit `%.dtb: scripts` target delegating to `arch/arm64/boot/dts`; direct named targets are the appropriate compile probe.
- Updated `.github/workflows/kernel-build-probe.yml` to pin the observed GCC 4.9 toolchain branch head SHA `5e030eafe024784a73cdf47e6936ac0dbfc763dc` and build all four exact board-revision targets in the same out-of-tree configuration. It checks each output, records SHA-256 and uploads DTBs/build log. This does not choose a revision or package a boot image.
- GitHub Actions run `51195119920` was queued when this note was written; its compile result was not yet established.
- No DTS source, device-tree Makefile, defconfig or kernel source was modified. No device operation or flashable package was produced.

**Status:** board-specific DTS sources and explicit target names identified. Four-revision DTB compile pending CI result; physical board-revision selection and Samsung DTBH v2 packaging remain unresolved.


## Combined kernel probe and exact T536 DTB CI result — 2026-12-23

- GitHub Actions run `51195119920` completed successfully using pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` and verified GCC 4.9 toolchain commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`.
- The workflow configured `matisse10wifi_00_defconfig`, retained `CONFIG_TIMA_RKP=y`, enabled `CONFIG_CPUSETS=y`, `CONFIG_MEMCG=y`, and `CONFIG_BLK_CGROUP=y`, then compiled `Image.gz`. This establishes compile success for the probe config only; it is **not** the final Android 10 kernel config and does not establish runtime compatibility.
- `Image.gz` SHA-256: `bd5c5c25efcf487c4398ddc2e29f6b36bc2ad8be3ba9a28a7edc73acd93e4f28`.
- Explicit T536 Korean board DTBs rev00/rev01/rev02/rev03 all compiled and passed non-empty checks. Hashes and generated config are recorded in `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.
- Artifact `sm-t536-kernel-build-probe` (ID `17606265541`, 6,026,747 bytes) contains Image.gz, all four DTBs, `.config`, build summary and logs; it expires 2027-01-05 UTC.

### Updated gate disposition

**CLOSED:** kernel-only compile probe with the enabled cgroup options and TIMA/RKP; explicit compilation of all four source-identified T536 board DTB targets.

**STILL OPEN / NOT BUILDABLE:** approve and derive final product kernel config; determine physical board revision; establish Samsung DTBH v2 and boot-image packaging/bootloader contract; validate module ABI; implement device/product/vendor integration and HAL/init/SELinux; obtain exact approved AVG5 vendor payload and trusted partition/PIT evidence; resolve and lock the complete LOS 17.1 source manifest; obtain a suitable persistent x86_64 Linux build host; full Android source sync and ROM build. No flashable package exists and no device operation is authorized.

No tablet command, ADB, unlock, flash, wipe, recovery replacement, source sync or Android ROM build occurred in this CI result.

Evidence: https://github.com/ic0950654-create/T-536-Android-7.1.2/actions/runs/51195119920


## Samsung DTBH v2 boot-image packaging audit — 2026-12-23

- Exact T536 Korean `matisse10wifi` source and a matching DTB generation script identify Samsung DTBH v2 as the best-supported packaging candidate. The script lists all four exact T536 board DTBs and specifies platform code `0x50a6`, subtype `0x217584da`, and 2048-byte page alignment. The four DTS files provide chip 7870, platform string `android`, subtype string `samsung`, and revision ranges 0, 1, 2, and 3–255.
- The Samsung Exynos7870 tool source defines DTBH table version 2 and a legacy boot header containing `dt_size`; DTBH v2 is not AOSP Android boot header version 2. Generic Android 10 DTB concatenation/`--dtb` packaging is not accepted as a replacement without bootloader evidence.
- Exact AVG5 stock boot image/ramdisk and S-BOOT header/offset/size/signature contract are not inspected; physical board revision and trusted PIT/partition map remain unknown. No boot.img, recovery.img, flashable ZIP or OTA has been created.
- Detailed audit: `docs/SM_T536_ANDROID10_DTBH_BOOT_IMAGE_PACKAGING_AUDIT.md`.

**Gate:** packaging family identified; exact stock boot-image/bootloader validation and Android 10 packaging integration remain OPEN. Project remains NOT BUILDABLE / NOT FLASHABLE.


## Exact stock AVG5 baseline package identified — 2026-12-23

A public record now identifies the exact matching Korean stock baseline: SM-T536 / KOO / PDA `T536KXU1AVG5` / CSC `T536KOO1AVG5` / Android 6.0.1. The third-party index reports a 1.37 GB full package and MD5 `002ed3d2cb766483ba0105ae48ab2717`; Samsung's own update record independently confirms the build and release metadata. The firmware file has not been downloaded or independently hash-verified. No boot.img has been extracted or inspected. Exact stock boot header, DTBH payload, ramdisk, boot partition size and S-BOOT acceptance remain unverified.

Detailed evidence and limitations: `docs/SM_T536_ANDROID10_DTBH_BOOT_IMAGE_PACKAGING_AUDIT.md`.

**Gate:** source package identified, but acquisition and inspection remain OPEN; project remains NOT BUILDABLE / NOT FLASHABLE.


## AVG5 AP / boot.img low-bandwidth extraction workflow — 2026-12-23

The 1.31 GB AP archive does not need to be uploaded to chat or committed to the public repository. Proposed local workflow on the user's Windows 10 32-bit PC: extract the AP ZIP to obtain its TAR.MD5, open that archive with a compatible archive manager, and extract only `boot.img`. Record exact filename and byte size; stop on archive errors. The reported MD5 `002ed3d2cb766483ba0105ae48ab2717` applies to the full firmware package, not automatically to the AP child archive or boot.img. Do not publish or redistribute the proprietary stock boot image; keep public GitHub records to metadata, hashes and analysis notes unless redistribution rights are established. This workflow is proposed only: no package download, extraction, hash verification, boot.img inspection or upload has occurred. Detailed steps: `docs/SM_T536_ANDROID10_DTBH_BOOT_IMAGE_PACKAGING_AUDIT.md`.


## Uploaded boot.img structural inspection — 2026-12-23 (supersedes earlier extraction-pending notes)

Read-only inspection of repository object `boot.img` (blob `4ecc53e01fd2405e80d5f79fd9750a9fd3231b64`, 17,348,896 bytes) found legacy Android boot magic, 2048-byte page size, kernel 14,176,944 bytes, ramdisk 2,706,141 bytes, second stage 0, and `dt_size=460800`. The DTBH section is at byte 16,887,808–17,348,608 and contains one DTBH magic at its computed start.

It parses as Samsung DTBH v2 with four records: chip 7870, platform `0x50a6`, subtype `0x217584da`, 2048-byte alignment; revision ranges 0–0, 1–1, 2–2, 3–255. Each payload is 114,688 bytes. **REV03 (not REV02) is the 3–255 range.** Structure matches the source-derived T536 Korean DTB family.

Exact AVG5 KOO AP provenance, package hash chain, ramdisk provenance, S-BOOT acceptance, boot partition size/PIT and physical board revision remain unverified. Four entries are alternatives, not proof of the tablet's physical revision. Audit workflow `.github/workflows/stock-bootimg-audit.yml` exists, but no successful run is observed; values were independently parsed from the GitHub object. User is phone-only and cannot install archive apps, so earlier local archive-manager steps are superseded.

**Gate:** DTBH structure PASS; AVG5 provenance and bootloader acceptance OPEN. No repacking, flashable image, ROM or device operation. Project remains NOT BUILDABLE / NOT FLASHABLE.


## Windows laptop / WSL2 host suitability check — 2026-12-23

The user's available Samsung Notebook 9 NT900X5N was assessed using the configuration reported during setup:
- Windows 10 Home 22H2, 64-bit; RAM 4 GB.
- C: had approximately 26 GB free at the latest check.
- D: is a removable SDXC card, exFAT, approximately 477.44 GB total with 418.91 GB free; the user created `D:\\T536_Linux`.
- WSL reports default version 2; Windows Subsystem for Linux and Virtual Machine Platform were enabled and the machine rebooted successfully.
- `wsl --list --verbose` reported that no Linux distribution is installed. Ubuntu is visible in Microsoft Store, but installation has not started.
- Existing laptop and SDXC contents are to be preserved. No formatting, repartitioning, moving or deleting files is authorized.

**Decision:** This laptop is not a suitable full LineageOS 17.1 build host: 4 GB RAM is below the project's approximately 16 GB planning floor, and 26 GB free on the internal system drive is far below the approximately 200 GB storage planning baseline. The removable exFAT SDXC card is not approved as the active WSL2/build workspace because accidental removal and removable-media reliability make it unsuitable for a persistent build environment. Do not install Ubuntu to C: or place the active distro on this SDXC card as a workaround.

WSL2 feature setup is confirmed at the reported level, but Ubuntu provisioning, source sync and Android build have not occurred. Ubuntu may be reconsidered for small host-side analysis only if a safe storage arrangement is available; it will not make this machine capable of a full ROM build.

No files were deleted/moved/formatted, no cloud account or paid resource was created, and no tablet operation occurred.

**Disposition:** host suitability check CLOSED — NOT SUITABLE for full ROM build. Project remains NOT BUILDABLE / NOT FLASHABLE pending a suitable persistent x86_64 Linux host and all device/vendor integration gates.


## Repository implementation readiness recheck — 2026-12-23

A fresh read-only inspection of the current repository confirmed that the SM-T536 device directory still contains only inactive `.template` files for the product, BoardConfig, fstab, init and proprietary-file list. The active counterparts required by `.github/workflows/android10-rom-build-gate.yml` are absent. The vendor directory contains its README only and has zero approved proprietary payload files. The existing preflight intentionally blocks rather than syncing/building when these conditions remain.

No templates were activated, no placeholder files/blobs were created, and no foreign-device files were copied. The BoardConfig/fstab/init templates retain unresolved values and are not installable configurations. This confirms the product tree/vendor payload remain implementation blockers; it does not change the successful kernel/DTB probe status. Detailed path-by-path findings and remaining gates: `docs/SM_T536_ANDROID10_REPOSITORY_IMPLEMENTATION_READINESS_RECHECK.md`.

**Disposition:** repository readiness audit PASS; Android 10 product remains NOT BUILDABLE / NOT FLASHABLE. No device operation occurred.


## Read-only Samsung PIT parser implementation — 2026-12-25

- Added `tools/inspect_samsung_pit.py`: standard 28-byte Samsung PIT header / 132-byte entry parser, SHA-256, raw geometry fields, duplicate-name detection, truncation/magic/count checks, and JSON output.
- Added `tests/test_inspect_samsung_pit.py`; all four synthetic-fixture tests passed.
- The parser intentionally labels `block_size * block_count` as a capacity candidate only. It does not assert verified partition capacities/offsets.
- The exact SM-T536 AVG5 PIT binary has **not** been parsed in this step. The existing PIT/partition-geometry gate remains **BLOCKED — INPUT**. The known filename lead `MATISSE10WIFI_KOR_OPEN.pit` is not proof of AVG5 provenance.
- No PIT was written, no Odin/Heimdall command was run, no tablet was connected, and no partition/firmware operation occurred.
- Detailed report: `docs/SM_T536_ANDROID10_PIT_PARSER_IMPLEMENTATION.md`.
