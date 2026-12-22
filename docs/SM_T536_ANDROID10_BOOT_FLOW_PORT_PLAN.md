# SM-T536 Android 10 boot-flow port plan

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx / Exynos7870
Base under study: LineageOS 17.1 / Android 10
Status: source-level design analysis only; no boot image produced.

## 1. Preserved stock boot facts

The preserved T536KXU1AVG5 boot image was already analyzed:
- Legacy boot image layout, v0-style header; page size 2048 bytes.
- Kernel and gzip ramdisk are present.
- DTBH v2 contains four Exynos7870 DTB entries.
- Stock ramdisk contains Samsung init scripts and a legacy fstab.
- Stock fstab mounts SYSTEM at /system and includes CACHE, USERDATA, EFS,
  HIDDEN; it uses the by-name path
  `/dev/block/platform/13540000.dwmmc0/by-name/`.
- Stock ramdisk imports Samsung-specific init fragments.
- Stock fstab and init scripts belong to Android 6.0.1 and are not Android 10
  ready.

These facts do not establish the bootloader's complete Android 10 boot-image
requirements, exact boot header compatibility, or AVB behavior.

## 2. LineageOS 17.1 init source evidence

Inspected exact `lineage-17.1` branch source files in
`LineageOS/android_system_core`:
- `init/README.md`, blob
  `1b8b84844f84d38a24fccf14700c1a44e99a9404`.
- `init/first_stage_init.cpp`, blob
  `2b899408a7d6fe3173b946c015bf36a3ca3645a6`.
- `init/first_stage_mount.cpp`, blob
  `3e76556ff745af4af2808f4051d74ec1cc50f57a`.
- `init/init.cpp`, blob
  `e026b60b143d13bca6dc4c543107aa35008ac1d6`.

Source findings:
1. Android init documentation describes legacy devices that do not use
   first-stage mount: primary `/init.rc` imports the hardware-specific
   init rc, and `mount_all` loads post-mount init fragments.
2. Android Q early boot is split into first-stage init, SELinux setup and
   second-stage init.
3. The first stage prepares minimal devices/filesystems and mounts early
   partitions that contain system code. For a ramdisk device, system is
   mounted and switched to root; system-as-root devices start with system
   already at root.
4. First-stage mount reads fstab from device tree or default fstab, filters
   for first-stage entries, initializes required block devices, creates
   logical partitions if configured, and mounts required partitions.
5. Main init later loads `/init.rc` and system/product/odm/vendor init
   directories, unless `ro.boot.init_rc` selects a different boot script.
6. First-stage code can skip first-stage partition mounting when no logical
   partitions are enabled and no compatible first-stage fstab is available.
   This code path alone does not prove that a legacy SM-T536 layout will
   complete a valid Android 10 boot.

## 3. SM-T536 porting implication

Do not copy the stock Android 6 ramdisk unchanged into Android 10.

A candidate Android 10 boot design must decide, with source and hardware
evidence:
- Whether this target uses a ramdisk-based first-stage init path or a
  compatible legacy mount path.
- Whether /system is mounted as a normal system partition or moved to root
  (system-as-root).
- Whether first-stage fstab is sourced from the DTB or a ramdisk fstab file.
- Which exact partition entries are tagged for first-stage mounting.
- Whether vendor partition exists; do not assume it does.
- How the Android 10 framework/vendor split is satisfied on this legacy
  system-only stock layout.
- How the 64-bit kernel launches the intended 32-bit userspace and how the
  static first-stage init binary is provided.
- Which Samsung stock init actions are truly required, and which are replaced
  by Android 10 services/HALs.
- SELinux policy and file labels for all imported init actions/services.
- AVB/verity and userdata encryption behavior.
- Bootloader compatibility with the resulting boot image header and DTB data.

## 4. Porting policy

- Preserve the original AVG5 boot image and extracted ramdisk as immutable
  reference artifacts.
- Build a separate Android 10 ramdisk from selected LineageOS 17.1 platform
  init components and verified device-specific configuration.
- Port only necessary Samsung hardware actions after validating each sysfs,
  device-node, module and firmware dependency.
- Do not bulk-copy stock Samsung init rc files or stock fstab.
- Do not invent vendor, product, odm, super, vbmeta or metadata partitions.
- Do not set boot header parameters, partition sizes or cmdline values until
  exact PIT/firmware/bootloader evidence is available.
- Do not flash or test an unverified boot image on the tablet.

## 5. Current status and blockers

Completed:
- Android 10 init source flow inspected.
- Stock boot/ramdisk facts correlated with Android 10 init stages.
- Design risks and evidence requirements documented.

Open:
- Exact SM-T536 PIT and complete stock AP firmware package unavailable.
- Bootloader's supported boot image header and DTB behavior not fully proven.
- No final decision on system-as-root or first-stage mount strategy.
- Android 10 vendor split for this legacy layout unresolved.
- Android 10 init binary, ramdisk, fstab, SELinux and init scripts not built.
- No full synced LineageOS source tree or product configuration resolution.
- No actual Android 10 build or boot test.

Safety:
No boot image, recovery image or ROM ZIP has been generated. No tablet
partition, bootloader, recovery, firmware or user data has been changed.


## Exact AVG5 boot-image field map for Android 10 packaging — 2026-12-22

The preserved exact KOO AVG5 boot image has a reproducible stock field map:
- Legacy Android boot image v0-style header; page size 2048.
- Kernel load address `0x10008000`; ramdisk load address `0x11000000`;
  tags address `0x10000100`; second-stage size zero.
- Stock kernel begins at image offset 2048; ramdisk begins at 14,180,352.
- Kernel payload size 14,176,944 bytes; gzip ramdisk payload size 2,706,141 bytes.
- Samsung DTBH v2 begins at image offset 16,887,808. It contains four
  114,688-byte allocated DTB slots for board revisions 00–03. FDT payload
  total sizes are 113,508 / 113,538 / 113,366 / 113,418 bytes.
- The trailing 288-byte area begins with `SEANDROIDENFORCE`; it is not
  part of the DTBH table.

Important distinction: the boot image page size is 2048 bytes, while the
pinned ARM64 kernel defconfig enables 4 KiB kernel pages
(`CONFIG_ARM64_4K_PAGES=y`). These are different parameters and must not
be conflated.

### Android 10 build implications
- Keep the stock Samsung DTBH container and revision-selection behavior as
  a compatibility requirement to reproduce or explicitly replace.
- The SM-T580 LOS17.1 reference uses a custom mkbootimg path, separated DTB
  and an Exynos DTB tool. This is only a clue; do not reuse its boot offsets,
  tool or packaging without proving its output matches the T536 stock format.
- A candidate T536 packaging test must be host-side and byte-level: build a
  harmless test image, parse it back, compare header fields, kernel/ramdisk
  alignment, DTBH records, FDT hashes and trailing signature marker.
- Do not select one DTB yet: the physical board revision and S-BOOT matching
  algorithm are not independently confirmed.
- Do not carry the stock DTB command line's
  `androidboot.selinux=disabled` into Android 10.

This is a field map, not a generated boot image. No boot/recovery image was
built and no device operation was performed.


## DTBH generation lead and packaging boundary — 2026-12-22

The Android 10 boot-flow investigation found an exact T536-family DTB
generation script. It selects the four Korean `matisse10wifi` rev00–03
DTBs and uses platform/subtype identifiers matching the stock AVG5 DTBH
records, with 2048-byte alignment. It calls the kernel DTC and
`scripts/dtbTool/dtbTool`.

This provides a plausible exact-device DTBH generator path, but does not
prove the script's parent kernel revision matches the project's pinned
kernel or that the generated Android 10 boot image will satisfy S-BOOT.
The script is reference-only and was not executed. The T580's boot-image
and partition settings remain excluded.

Remaining packaging checks include tool provenance/version pinning,
byte-for-byte DTBH record comparison against stock, kernel/ramdisk padding,
boot header image-ID/checksum, SEANDROIDENFORCE trailer handling, and
actual boot partition capacity from a verified PIT. No boot image exists.


## DTBH generator implementation audit — 2026-12-22

The exact-device source lead was followed into the actual C implementation
(`scripts/dtbTool/dtbtool.c`, public Exynos7870 kernel source). The source
confirms the binary layout rather than only naming the format:

- Magic `DTBH`, version 2, followed by a 32-bit entry count.
- Each entry is eight 32-bit words (32 bytes): chip, platform, subtype,
  hw_rev, hw_rev_end, offset, padded size, and a space delimiter.
- The tool reads the DTB root properties `model_info-chip`,
  `model_info-hw_rev`, `model_info-hw_rev_end`, and `compatible`.
- Each FDT is padded to the selected page size; the header and each blob
  are placed on page boundaries.
- The T536-specific `dtbgen.sh` supplies page size 2048 and platform /
  subtype codes `0x50a6` / `0x217584da`.

This matches the broad structure measured in AVG5 (DTBH v2, four entries,
2 KiB-aligned slots). It does not yet establish byte-for-byte equivalence:
the exact tool revision, DTB source hashes, entry ordering, and stock
reserved-space values must be compared in a host-only test.

### Critical ramdisk-compression correction

The pinned T536 kernel defconfig explicitly has `CONFIG_RD_GZIP=y` and
`CONFIG_RD_LZMA` disabled. The stock AVG5 ramdisk is gzip. Therefore the
newer SM-T580 recovery helper `mkbootimg-dt` must NOT be copied as-is:
that script's documented assumptions require an LZMA-only kernel and it
rejects gzip ramdisks. For the T536 Android 10 candidate, gzip is the
currently evidenced compatible format unless a deliberate kernel
configuration change is separately designed and built.

The newer T580 helper also demonstrates one possible legacy-header
mechanism: append DTBH after the ordinary v0 image, store the padded DT
section size in the header word at offset 40, and recompute the SHA-1
image ID. This is a reference implementation only. It does not handle
or prove the T536 `SEANDROIDENFORCE` trailing area, S-BOOT acceptance,
or AVB/signature requirements. Do not adopt it wholesale.

Status: DTBH v2 layout and 2 KiB packing algorithm are now source-backed.
A safe host-only reproduction/comparison remains unperformed. No boot
image was generated and no device was touched.


## DTBH generator execution-path and safety audit — 2026-12-22

The public Exynos7870 source at commit
`jcadduono/android_kernel_samsung_exynos7870@6a08243a47caf497bf07d34baacbf7e822344b24`
was inspected directly:

- `dtbgen.sh` selects the four T536 Korean-open DTBs for variant
  `kor|ktt|lgt|skt`, sets DTBH platform `0x50a6`, subtype
  `0x217584da`, page size 2048 and `DTB_PADDING=0`.
- It preprocesses each DTS with the kernel include directory, compiles it
  with the kernel-built DTC, then invokes the separate `scripts/dtbTool/dtbTool`
  executable to create `arch/arm64/boot/dtb.img`.
- The script assumes a specific Linaro 4.9 toolchain path under
  `$HOME/build/toolchain`; it is not a portable standalone tool.
- It executes `rm -f ./*` after changing into its generated DTB output
  directory. Never run it with an unexpected/current directory or a path
  containing user data. Any reproduction must use a disposable, isolated
  worktree and a newly created empty output directory.
- The script creates a DTBH block only. It does not build the Android boot
  image, recompute the boot image ID, add the Samsung trailer, sign the image,
  or prove S-BOOT acceptance.

The C implementation confirms that the DTBH header is 12 bytes, each entry
is 32 bytes, and an end marker plus page padding precedes page-aligned DTB
payloads. Entry fields are copied from host-endian 32-bit values; the source
also obtains chip and revision range from DTB root properties. This is
source-level format evidence, not yet a byte-for-byte match to AVG5.

Important boundary: this script/tool commit is a public Exynos7870 reference,
not the pinned T536 kernel commit. The pinned kernel repository has not yet
been shown to contain this exact script/tool revision or identical DTS
inputs. Do not copy the script or its generated DTBs into the Android 10
product until source lineage and DTB hashes are reconciled.

Next host-only test design: use copies of the four exact T536 DTBs in a
fresh temporary directory; build only the DTBH block; parse it back; compare
entry order, chip/platform/subtype/revision values, padded sizes, offsets,
FDT payload hashes and total length against the preserved AVG5 DTBH. Keep
boot-image header, image-ID, Samsung trailer and S-BOOT checks as separate
unresolved gates. No tool was executed and no image was generated.


## Pinned-kernel provenance check — 2026-12-22

The full recursive Git tree for the project's pinned kernel commit
`moooonje/matisse10wifikx_kernel@0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
was inspected (55,793 tree entries; GitHub reports the tree as complete).
No path matching `dtbgen`, `dtbTool`, `mkbootimg` or `bootimg` exists
in that pinned tree. Therefore the public `jcadduono/android_kernel_samsung_exynos7870`
script/tool audited above is not present in the pinned source snapshot and
its source lineage cannot be treated as identical. It is a format/reference
lead only. A future port would need an explicit, reviewed import or a clean
reimplementation, with license notices preserved and input/output paths
hardened; do not silently assume this helper is already part of the kernel.

This also confirms the current kernel build CI success does not establish
DTBH or Android boot-image packaging. The build pipeline still has no
verified T536 Android 10 boot-image generation step. No source was copied,
no helper was executed and no image was generated.



## Pinned T536 DTS input audit — 2026-12-22

A complete recursive tree scan of the pinned kernel commit
`0b788fd1dbe22efd0e6b72cceae503dae53cc92b` found all four exact Korean
open-market T536 DTS inputs and their shared include files:

- `exynos7870-matisse10wifi_kor_open_00.dts`
- `exynos7870-matisse10wifi_kor_open_01.dts`
- `exynos7870-matisse10wifi_kor_open_02.dts`
- `exynos7870-matisse10wifi_kor_open_03.dts`
- shared `exynos7870-matisse10wifi_common.dtsi`

Their root metadata declares chip 7870, hardware revision ranges 0–0,
1–1, 2–2 and 3–255 respectively, and compatible entries naming MATISSE10
WIFI KOR OPEN revisions 00–03 plus `samsung,exynos7870`. This makes the
pinned kernel's DTS files a stronger source candidate than importing
foreign DTBs. The public generator's alphabetical scan of `.dtb` filenames
would order zero-padded revision filenames 00, 01, 02, 03, but that order
still must be checked against AVG5's actual entry table.

The shared DTSI contains legacy bootargs including
`androidboot.selinux=disabled`. It must not be carried into Android 10;
Android 10 SELinux policy/enforcement must be designed independently.
The DTSIs also include board-specific memory and reserved-memory
declarations, which require a separate Android10 kernel/firmware
compatibility review; no DTB changes are authorized by this audit.

The four DTS inputs are present in the pinned kernel, but the DTBH helper
is absent. A safe future test can compile these DTS files using the pinned
kernel's own DTC/build system in an isolated worktree, then feed the output
DTBs to a separately reviewed DTBH generator. Do not use the public
reference script unchanged because it assumes a foreign fixed toolchain
path and deletes files in its output directory. No DTS was compiled and no
DTB/DTBH/boot image was generated in this step.


## Pinned kernel DTB build-pipeline audit — 2026-12-22

Inspected the pinned kernel's `arch/arm64/Makefile`,
`arch/arm64/boot/Makefile`, `arch/arm64/boot/dts/Makefile`,
`scripts/dtc/Makefile`, and `matisse10wifi_00_defconfig`.

Findings:
- Kernel Kbuild builds host `scripts/dtc/dtc` as part of `scripts`.
- The architecture boot Makefile supports `Image.gz-dtb` by concatenating
  `Image.gz` and the DTB object list; it also supports a configurable
  `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE_NAMES` override.
- The active T536 defconfig explicitly disables
  `CONFIG_BUILD_ARM64_APPENDED_DTB_IMAGE`.
- The DTS Makefile's normal Exynos7870 list contains generic SMDK/Universal
  boards, not the four Korean-open T536 variants. Thus ordinary `make dtbs`
  from this defconfig does not, by itself, select the four T536 DTBs.
- The kernel Kbuild has a standard separate `O=` output-directory mode,
  which is the appropriate way to keep generated host tools and DTBs out
  of the source tree during a future isolated host-only test.
- Kernel config enables SELinux and does not disable it; the legacy
  `androidboot.selinux=disabled` bootarg seen in the DTSI is a separate
  command-line issue and must be removed/replaced in the Android 10 port.

Conclusion: use the pinned kernel's own Kbuild/DTC in a disposable
out-of-tree output directory to compile the four exact T536 DTS inputs.
Do not rely on the default `make dtbs` target or appended-DTB mode. Compile
the named DTS targets explicitly, inspect the resulting DTB root metadata,
then pass only verified DTBs to a separately audited Samsung DTBH builder.
The stock boot image's Samsung DTBH packaging is distinct from Linux's
generic `Image.gz-dtb` concatenation feature. No kernel/DTS build was run
and no output image was generated in this audit.


## Four-revision DTS dependency and validation plan — 2026-12-22

Direct inspection of the four pinned DTS source files confirms these top-level includes:

- All four include `exynos7870-matisse10wifi_common.dtsi`,
  `modem-ss315ap-pdata.dtsi`, and the shared battery file
  `exynos7870-matisse10wifi_kor_open_battery_00.dtsi`.
- Revision 00 includes `exynos7870-matisse10wifi_kor_open_gpio_00.dtsi`.
- Revision 01 includes `exynos7870-matisse10wifi_kor_open_gpio_01.dtsi`.
- Revisions 02 and 03 both include `exynos7870-matisse10wifi_kor_open_gpio_02.dtsi`.
- Each root `compatible` string identifies its own MATISSE10 WIFI KOR OPEN
  revision and also `samsung,exynos7870`.

Consequences for a deterministic host-side build:
1. Pin the exact kernel commit and use its own Kbuild and host DTC.
2. Create a fresh output directory with `O=<absolute disposable path>`;
   keep all generated objects outside the source tree.
3. Build the four named DTB targets explicitly. Do not depend on `make dtbs`,
   because the checked-in DTS Makefile's default Exynos7870 list omits these
   four T536 Korean-open DTS files.
4. Convert each resulting DTB back to DTS with the same DTC (`-I dtb -O dts`)
   and verify root `compatible`, chip ID, hardware revision range, and
   required memory/reserved-memory nodes. Treat warnings as review items;
   do not suppress them blindly.
5. Validate each DTB structurally with libfdt/DTC, record byte size and
   SHA-256, and preserve the exact revision-to-file mapping.
6. Only after all four pass, provide the DTB files to an independently
   reviewed DTBH packer. Compare DTBH entry order, identifiers, offsets,
   padding and payload hashes against the preserved AVG5 image.

Do not edit `androidboot.selinux=disabled` in the source DTSI as an isolated
quick fix. The Android10 bootargs must be assembled as part of the full
init/SELinux/boot-flow design, with enforcing policy verified; merely
deleting one token does not establish a working SELinux configuration.

Not performed: no cross-compiler invocation, no DTS compilation, no DTB
output, no DTBH output, and no boot image. This entry defines a reproducible
test plan only.


## Read-only DTB metadata validator added — 2026-12-22

Added `tools/validate_t536_dtbs.py` to check the four expected DTB filenames
and their decoded root metadata using the pinned kernel's host-built `dtc`.
The script checks chip ID 7870, exact hardware-revision start/end values,
platform `android`, subtype `samsung`, and a MATISSE10 WIFI KOR OPEN
compatible string. It also reports file size and SHA-256.

Example invocation after DTBs and the host DTC have been built in an
isolated output tree:

`python3 tools/validate_t536_dtbs.py <dtb-output-directory> --dtc <path-to-host-dtc>`

This is a read-only metadata gate only. A PASS does not validate FDT
electrical configuration, reserved-memory safety, DTBH entry layout,
bootloader selection, Samsung boot-image wrapping, or Android 10 runtime.
The script has been source-reviewed and its regex escaping corrected, but
has not been run against generated DTBs because no DTBs have been compiled.


## Read-only Samsung DTBH v2 inspector added — 2026-12-22

Added `tools/inspect_samsung_dtbh.py` based on the inspected public
`dtbtool.c` layout. It accepts an extracted DTBH block (not a whole boot
image) and validates:
- `DTBH` magic, version 2, plausible nonzero entry count;
- 8 little-endian 32-bit fields per 32-byte entry;
- zero end-of-table marker and 2 KiB (configurable power-of-two) header padding;
- page-aligned, in-bounds, contiguous payload offsets in table order;
- page-multiple padded payload sizes and FDT magic/totalsize;
- full block length and SHA-256, plus per-FDT payload hashes.

Important format details from the reference implementation:
- 12-byte header; each entry is 32 bytes; 4-byte end marker;
- header and payload regions are padded to the selected page size;
- DTB directory entries are consumed in alphanumeric filename order;
- each entry carries chip, platform, subtype, hw_rev, hw_rev_end, offset,
  padded size, and the `0x20` space delimiter;
- the Samsung DTBH block is separate from the trailing
  `SEANDROIDENFORCE` marker in the stock boot image.

Example after extracting the exact DTBH byte range from a preserved AVG5
boot image:

`python3 tools/inspect_samsung_dtbh.py <extracted-dtbh.bin> --page-size 2048`

The inspector intentionally does not guess or extract the DTBH offset from
a complete boot image. Use the already recorded AVG5 offset only when the
input is confirmed to be that exact stock image and its hash matches the
preserved reference. Do not treat this reference tool's format as proof of
bootloader acceptance. No DTBH has been extracted or inspected in this step.


## Combined DTB ↔ DTBH cross-check tool added — 2026-12-22

Added `tools/verify_t536_dtb_dtbh_pair.py`. It composes the read-only
DTBH structural inspector with the pinned kernel DTC decoder and checks:
- exactly four DTBH entries, in expected lexical revision order 00, 01, 02, 03;
- chip ID 7870 and revision ranges 0–0, 1–1, 2–2, and 3–255;
- each DTBH entry's metadata against the corresponding decoded DTB metadata;
- Korean-open T536 compatible string and `0x20` space delimiter;
- candidate platform/subtype values `0x50a6` / `0x217584da`;
- exact DTB payload bytes and FDT totalsize against the corresponding DTBH payload.

Usage with an already-built DTB directory and a separately extracted DTBH:

`python3 tools/verify_t536_dtb_dtbh_pair.py <dtb-dir> <dtbh-block> --dtc <pinned-host-dtc>`

Important limitation: platform/subtype values are currently derived from the
public reference helper's T536 build script. They remain provisional until
compared with the preserved AVG5 DTBH entry table. The tool does not extract
DTBH from boot.img, and does not establish bootloader acceptance.

No DTBs were compiled and no DTBH block was available for a real run. The
tool was source-reviewed and its regular-expression escaping corrected;
execution against actual artifacts remains pending.


## Hash-guarded AVG5 DTBH extraction helper added — 2026-12-22

Added `tools/extract_avg5_dtbh.py` for the preserved AVG5 boot image. It
refuses extraction unless the complete input boot.img SHA-256 equals the
recorded reference hash and the DTBH header at the recorded offset is
`DTBH`, version 2, with four entries.

The helper reads the DTBH table and determines the block end from each
entry's payload offset and padded size. Important correction confirmed
from the reference C implementation: entry payload offsets are relative
to the beginning of the DTBH block, not absolute boot-image offsets.
The extractor therefore adds the recorded boot-image DTBH offset only
when checking file bounds, and extracts exactly the relative DTBH span.

Usage:
`python3 tools/extract_avg5_dtbh.py <exact-AVG5-boot.img> <new-output-dtbh.bin>`
Then run `inspect_samsung_dtbh.py` and the DTB↔DTBH pair validator.

The output path must not already exist. The original boot image is never
modified. The script does not flash or repack anything. It has not been
run because the preserved boot.img bytes are not currently available in
the working session; extraction and all downstream comparisons remain pending.


## DTBH parser synthetic CI tests passed — 2026-12-22

Added `tests/test_inspect_samsung_dtbh.py` and
`.github/workflows/dtbh-tools-tests.yml`. The tests synthesize a small
DTBH-shaped block and cover successful structural parsing, bad magic,
non-contiguous/out-of-range payload rejection, and invalid FDT totalsize.

GitHub Actions run `50920724029` completed successfully; all four unit
tests passed. This validates parser behavior against synthetic fixtures
only. It does not validate the extractor against the actual AVG5 boot.img,
nor does it prove that generated T536 DTBs or a boot image will boot.

Current blocker remains the exact AVG5 boot.img bytes: the working session
does not currently contain the preserved image, so its recorded SHA-256
and DTBH offset cannot yet be rechecked against the actual file.


## Android 10 standard boot-image format vs T536 AVG5 Samsung DTBH — 2026-12-22

### Confirmed AVG5 layout arithmetic

Recorded AVG5 boot image values:
- page size: 2048 bytes;
- kernel size: 14,176,944 bytes;
- gzip ramdisk size: 2,706,141 bytes;
- recorded DTBH start: 16,887,808 bytes.

Using the legacy page-aligned v0 layout:
`2048 + align(14,176,944, 2048) + align(2,706,141, 2048) = 16,887,808`.

This independently reconciles the recorded DTBH offset with the end of the
page-aligned kernel and ramdisk sections. It is arithmetic based on the
recorded boot metadata; the actual AVG5 image bytes still need to be
reopened and hash-verified before extraction.

### Android 10 requirement

AOSP Android 10 boot-image documentation specifies header version 2.
The v2 header extends v1 with `dtb_size` and 64-bit `dtb_addr`; its image
layout places a DTB image after the recovery-DTBO area. The AOSP Android 10
mkbootimg implementation writes the v2 header fields and includes DTB in
the image ID calculation. AOSP's Android 10 DTB guidance also describes
`BOARD_PREBUILT_DTBIMAGE_DIR` and `BOARD_INCLUDE_DTB_IN_BOOTIMG := true`;
multiple `*.dtb` files in that directory are concatenated for the DTB image.

AOSP further states that the bootloader must support the updated image
format and provide `androidboot.dtb_idx` to report which DTB it selected.
Therefore, merely producing a v2 image with concatenated DTBs does not
prove the existing T536 Samsung bootloader can parse it or select a board
revision correctly.

### T536 compatibility finding

AVG5 is recorded as a legacy v0-style boot image with a Samsung DTBH v2
block appended after the kernel and ramdisk. Samsung DTBH has its own
12-byte header, 32-byte metadata entries, zero terminator, page padding,
and per-entry chip/platform/subtype/hardware-revision metadata. This is
not the same representation as the standard Android v2 boot header's
`dtb_size`/`dtb_addr` fields and DTB image section.

Do not append a Samsung DTBH block to a standard Android v2 image and
assume it is valid. Do not discard DTBH metadata or convert it into a raw
DTB concatenation until bootloader behavior and DTB selection have been
proven from exact T536 bootloader evidence or a controlled, recoverable
engineering test. No bootloader binary analysis or device test has yet
established v2-header support or `androidboot.dtb_idx` behavior.

### Current boot packaging gate

- Confirm exact AVG5 boot.img bytes and rerun the SHA-256-guarded extractor.
- Inspect the actual DTBH table and payload boundaries.
- Identify the bootloader version and analyze its accepted header/DTB formats.
- Establish whether it understands v2 header fields and the standard DTB
  image, or whether a vendor-compatible legacy packaging path is required.
- Verify the four-revision selection mechanism; do not assume
  `androidboot.dtb_idx` exists on this device.
- Only then choose the Android 10 `BOARD_BOOTIMG_HEADER_VERSION` and
  `BOARD_INCLUDE_DTB_IN_BOOTIMG` settings.

Until these gates are satisfied, boot-image packaging is a hard blocker
for stage 4. No boot image was created, no device was changed, and no
bootloader compatibility is claimed.


## Android 10 mkbootimg source cross-check — 2026-12-22

The Android 10 release branch header definition was checked directly in
AOSP `platform/system/core/mkbootimg/include/bootimg/bootimg.h`,
blob `9ee786927291e597de1b790b764938ed0af70377`.

Confirmed source details:
- Header v0 contains the legacy kernel/ramdisk/second sizes and load
  addresses, tags address, page size, header-version word, OS version,
  product name, command line, image ID and extra command line.
- Header v1 extends v0 with recovery-DTBO size, 64-bit offset and header
  size.
- Header v2 extends v1 with `dtb_size` and 64-bit `dtb_addr`.
- The documented v2 image order is header, kernel, ramdisk, optional
  second stage, recovery DTBO/ACPIO, then the standard DTB image. The DTB
  is a separately sized/addressed boot-image component, not an opaque
  Samsung DTBH table hidden after the ramdisk.

AOSP's Android 10 boot-image guidance states that Android 10 devices use
header version 2 and that bootloaders must support the updated format.
This is an Android platform/VTS requirement, not evidence that the
SM-T536's existing Samsung S-BOOT implementation supports v2. The
available AVG5 sample only proves the stock image is v0-style with a
Samsung DTBH block; it does not prove how S-BOOT reacts to a v2 header.

### Compatibility decision: two independent requirements

1. **Android 10 platform conformance:** the intended Android 10 image
   should satisfy the v2 header requirement and its standard DTB fields.
2. **Existing Samsung boot chain:** the actual tablet bootloader must
   recognize the chosen header, DTB representation, offsets, and any
   Samsung-specific trailer/verification convention.

These requirements must not be conflated. Forcing a v0-style image may
look closer to AVG5 but could fail Android 10's boot-image conformance.
Forcing a standard v2 image may satisfy the Android 10 format contract
but still fail on an older bootloader expecting Samsung's legacy layout
or DTBH selector. A third-party reference or another Exynos device's
mkbootimg script cannot resolve this device-specific question.

### Required host-side design gates

- Obtain and identify the exact bootloader/S-BOOT version associated
  with the AVG5 firmware; inspect available public source or metadata
  for header-version and DTB-selection behavior. No S-BOOT source or
  binary analysis has yet established v2 support.
- Verify whether S-BOOT selects DTBs from Samsung DTBH metadata, accepts
  standard v2 `dtb_size`/`dtb_addr`, or supports both.
- Determine how the four board-revision ranges are selected. Do not assume
  Android 10's `androidboot.dtb_idx` mechanism exists on this
  device without evidence.
- Treat the trailing `SEANDROIDENFORCE` bytes as a separate Samsung
  image-format concern. They are outside the standard AOSP v2 component
  list; their exact validation/placement semantics must be established
  before any repacking design.
- Build a host-only parser/repacker test only after the above inputs are
  established. Require byte-level round-trip tests and independent
  parsing of header, DTBH/DTB, image ID and trailer. Do not write to or
  flash the tablet.

Status: the Android 10 v2 structure is now source-backed. S-BOOT v2
compatibility, standard-vs-Samsung DTB selection, trailer handling and
a compliant T536 packaging strategy remain unresolved. No image was
generated and no device was changed.


## Public S-BOOT / DTBH evidence follow-up — 2026-12-22

A focused public-source search found useful Samsung Exynos-family evidence, but no T536-specific S-BOOT source or bootloader binary analysis.

### What public evidence supports

- A 2026 U-Boot upstream mailing-list patch series describes DTBH as a Samsung S-BOOT bootloader format: a multi-record container that helps the preceding bootloader select the appropriate FDT. The patch adds explicit DTBH handling to U-Boot's Android boot-image/binman support.
- The same U-Boot discussion states that Exynos7 mobile devices using fused S-BOOT require Android boot-image plus DTBH wrapping. This is strong Exynos7-family evidence that DTBH is not merely an arbitrary kernel-side convention.
- The U-Boot Exynos7870 support discussion explains that S-BOOT supplies identifying command-line information to the next boot stage. It covers A2 Core, J6 and J7 Prime, not SM-T536.
- Public Samsung Exynos7870 device configuration uses a custom boot-image path, a 2048-byte page size, separated DTB handling and an Exynos DTBH tool. This corroborates the packaging family but is not a T536 bootloader compatibility test.
- The public T536-family dtbgen.sh already audited above selects the four matisse10wifi revisions and emits the Samsung DTBH platform and subtype identifiers. This is exact-device DTB packaging evidence, not evidence of the bootloader's accepted Android header version.

### What remains unproven for SM-T536

- Exact S-BOOT binary version/build ID inside the AVG5 BL package.
- Whether this T536 S-BOOT accepts Android boot header v2, or requires the legacy v0-style header plus Samsung DTBH.
- Whether it reads DTBH only at the legacy appended location or supports standard v2 dtb_size/dtb_addr fields as well.
- Exact hardware-revision selection behavior for this tablet's four DTBH entries, including treatment of hw_rev_end.
- Whether SEANDROIDENFORCE is checked by S-BOOT on this exact boot partition image, and whether its placement/length is fixed.
- Whether the U-Boot findings for other Exynos7870 devices apply to T536. They must remain family-level evidence until corroborated.

### Firmware identifier clarification

The public AVG5 firmware listing identifies T536KXU1AVG5 with binary (bit) 1. This is the Samsung firmware anti-rollback/binary revision indicator; it is not an S-BOOT software version number and cannot be used to infer Android boot-header support.

### Decision

Keep Samsung DTBH as a required compatibility element in the working design. Do not yet choose either a standard v2 image or a legacy v0 image for the Android 10 target. The unresolved bootloader acceptance question is a hard gate: Android 10 header conformance and the existing S-BOOT's accepted packaging must both be satisfied, and current evidence does not establish that they can be combined on this device.

Next evidence needed is the exact AVG5 BL archive and its bootloader payload metadata/binary, followed by read-only static analysis of the identified S-BOOT image if legally and technically feasible. Do not flash, unlock, or experiment on the tablet to answer this question.

No bootloader binary was downloaded or analyzed in this step. No image was generated and no device was changed.


## AVG5 BL package and S-BOOT identification follow-up — 2026-12-22

Public firmware catalogues independently identify the exact Korean SM-T536 release as:
- AP/PDA: T536KXU1AVG5
- CSC: T536KOO1AVG5
- Android: 6.0.1
- Samsung binary/bit revision: 1
- Changelist: 11698733
- Package listing size: approximately 1.37 GiB / 1,467,881,235 bytes (SamFrew archive metadata)
- Published full-package MD5 on SamFW: 002ed3d2cb766483ba0105ae48ab2717

The previously recorded SamFW child-file listing identifies a BL archive named
`BL_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip`
with listed size 1.13 MB. The listing does not expose its internal TAR member
names, individual archive checksum, S-BOOT version string, or binary payload.

### What this establishes — and what it does not

- It establishes a specific BL archive candidate associated with the exact
  AVG5 release and its public package metadata.
- The `U1` / bit-1 designation is Samsung binary anti-rollback revision
  metadata. It is not an S-BOOT version identifier.
- The BL archive's small listed size is not enough to infer its contents.
  It may contain bootloader-related components, but names such as
  `sboot.bin`, `aboot.mbn`, or a particular partition image must not be
  asserted until the archive is actually inspected.
- No exact BL ZIP/TAR payload has been downloaded, hash-verified, listed,
  or parsed in this work session. No S-BOOT binary has been extracted or
  statically analyzed.
- The official Samsung update-history page confirms AVG5 is the SM-T536
  Android 6.0.1 release dated 2022-07-18; it does not publish BL internals.

### Next read-only analysis gate

If the exact BL archive becomes available from a trusted source, first
verify its archive checksum against a trusted published checksum, then
list the TAR members without extracting to a user-data directory. Record
member names, sizes, hashes and file signatures. Only then identify which
member, if any, contains S-BOOT and inspect version strings/headers with
read-only tooling. Do not execute any included program, flash any member,
or alter the tablet.

Current conclusion: the exact AVG5 BL archive is identified at catalogue
level, but S-BOOT version and boot-header/DTBH support remain unverified.
No binary was obtained or analyzed, no boot image was generated, and no
device was changed.


## AVG5 BL archive public-index recheck — 2026-12-22

A fresh public catalogue recheck reconfirmed the exact BL child archive listing:
`BL_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip`
with catalogue size 1.13 MB. SamFW lists AP (1.31 GB), BL (1.13 MB), and CSC (29.36 MB) as separate child archives for the KOO AVG5 release. The full package metadata gives MD5 `002ed3d2cb766483ba0105ae48ab2717`; this checksum is for the full firmware package, not a verified checksum for the individual BL child archive.

An independent firmware index confirms the T536KXU1AVG5 build, Android 6.0.1, KOO region and binary revision 1, but exposes no BL member manifest. Another archive catalogue reports the complete package filename `KOO-T536KXU1AVG5-20220718090639.zip` and total size 1,467,881,235 bytes, but likewise does not publish the BL TAR member list.

Searches for the exact BL filename and T536 AVG5 S-BOOT member names did not return a verifiable extracted file manifest or an S-BOOT version string. Thus the archive is discoverable as a catalogue entry, but the actual BL archive contents remain unavailable from the public page data inspected here. Do not infer that it contains a particular filename or assign an S-BOOT version from the firmware build string.

Next safe step remains obtaining the exact BL child archive itself, checking its own checksum from a trustworthy source, and listing TAR members offline before identifying any bootloader payload. The full-package MD5 must not be applied to the BL child archive. No archive was downloaded, no binary was extracted or analyzed, no image was generated, and no device was changed.


## Read-only legacy boot image inspector added — 2026-12-22

Added `tools/inspect_android_boot_image.py` to read the 40-byte common legacy
Android boot header prefix, calculate page-aligned kernel/ramdisk/optional
second-stage ranges, and report `DTBH` magic candidates only in the trailing
region. It reports the image SHA-256 and does not extract, rewrite, sign,
package, or flash an image. A `DTBH` byte sequence is only a candidate marker;
the tool does not prove Samsung signature validity or S-BOOT acceptance.

Added synthetic tests in `tests/test_inspect_android_boot_image.py` covering
component offsets, trailing DTBH candidate discovery, bad magic, invalid page
size, and truncation. The existing `dtbh-tools-tests.yml` workflow now runs
these tests alongside the Samsung DTBH parser tests.

AOSP documents boot header v2 as adding `dtb_size` and `dtb_addr` to the
v1 layout, while v1 adds recovery DTBO/ACPIO metadata. This Android format
specification does not establish that the T536 AVG5 S-BOOT accepts v1/v2.
The T536 stock image is currently documented as a legacy v0-style image with
2,048-byte pages and an appended Samsung DTBH block; exact S-BOOT parsing
behavior remains unverified. Therefore no v2 boot image is selected or
produced by this change.

Validation status: source and synthetic tests committed; GitHub Actions result
must be checked separately. No real AVG5 image was passed through this new
tool in this change because the stock boot image is not present in the active
runtime. No ROM boot image was generated and no device was changed.


### Arithmetic cross-check against recorded AVG5 component sizes

Using the previously recorded stock AVG5 values and 2,048-byte page alignment:
- kernel starts at 2,048; `align(14,176,944, 2,048) = 14,178,304`; therefore ramdisk starts at 14,180,352.
- ramdisk size is 2,706,141; `align(2,706,141, 2,048) = 2,707,456`; therefore the end of the ramdisk page range is 16,887,808.
- This calculated component end exactly matches the previously recorded AVG5 DTBH offset, 16,887,808.

This is a consistency check using the recorded header component sizes, not a fresh parse of the original boot.img. It supports the layout calculation implemented in the inspector but does not prove the bootloader's DTBH search/validation behavior.


## Integrated boot image + DTBH inspector — 2026-12-22

Added `tools/inspect_t536_boot_image.py`. It composes the legacy Android boot
header inspector and Samsung DTBH v2 structural inspector: it locates DTBH
magic candidates after the page-aligned kernel/ramdisk/second-stage region,
derives a candidate DTBH block length from its header/table, and validates
the isolated block without changing the original boot image. Invalid
candidates are reported separately. Exit status 0 means at least one
candidate passed structural checks; status 2 means no candidate passed.

Added synthetic integration tests in `tests/test_inspect_t536_boot_image.py`
for DTBH block-length derivation, invalid DTBH version rejection, and
legacy-image trailing candidate offset. The automated workflow now includes
both the integrated script and its tests.

The new workflow run for commit `f8f9fc435cf0ed696cb3ecb4841396e96a4be123`
was observed queued at the time this note was written; its final result must
be checked before calling the integration tests passed. The prior standalone
inspector test run `50921381418` completed successfully.

No actual AVG5 boot image was reprocessed in this change. The synthetic tests
validate parser mechanics only, not the actual Samsung DTBH block, signature,
S-BOOT behavior, DTB revision choice, or device boot. No ROM image was
produced and no device was changed.


### Integrated inspector test correction — 2026-12-22

The first integrated test run (`50921564759`) exposed an offset-coordinate
bug in the new wrapper: the DTBH entry table stores payload offsets relative
to the beginning of the DTBH block, while the enclosing boot image stores
the candidate at a nonzero absolute offset. The wrapper initially aligned an
absolute file position and compared it to a block-relative table offset.

Corrected `tools/inspect_t536_boot_image.py` to calculate the aligned payload
start relative to the DTBH block. A new workflow run for the fix,
`50921640135`, was observed queued at the time of this note; the corrected
integration suite is not yet marked passed. The earlier standalone tests
remain successful. Do not treat the integration tool as validated until the
new workflow run completes successfully.

The corrected workflow run `50921640135` subsequently completed with
`success`; the `unit-tests` job and its test step both passed. This validates
the synthetic integration tests, not a real AVG5 image or hardware boot.


## Exact AVG5 boot image revalidation from preserved artifact — 2026-12-22

The preserved workflow artifact sm-t536-avg5-boot-preserved (artifact ID 17421315347) was downloaded again and the original boot.img was checked on the host. Its SHA-256 matches the previously recorded value: d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762. The archive's boot-header.json independently records the same digest, image length 17,348,896 bytes, legacy v0-style header, 2,048-byte page size, kernel size 14,176,944, ramdisk size 2,706,141, and DT size field 460,800.

A fresh parse of the exact image confirms:
- Kernel offset 2,048; ramdisk offset 14,180,352.
- End of page-aligned kernel + ramdisk component area / DTBH start: 16,887,808.
- DTBH header: magic DTBH, version 2, four entries.
- DTBH block length derived from the table and payloads: 460,800 bytes.
- DTBH payloads begin at block-relative offset 2,048 and are each padded to 114,688 bytes. Their block-relative offsets are 2,048, 116,736, 231,424 and 346,112.
- All four entries use chip 7870, platform 0x50a6, subtype 0x217584da; hardware revision ranges are 0..0, 1..1, 2..2 and 3..255.
- All four payloads begin with FDT magic; parsed FDT totalsizes are 113,508; 113,538; 113,366; and 113,418 bytes respectively.
- The DTBH block ends at byte 17,348,608, leaving 288 bytes after it. Those bytes begin with ASCII SEANDROIDENFORCE, followed by additional binary data. This records the exact trailer boundary but does not identify or validate the trailing binary's cryptographic meaning.

The exact 460,800-byte DTBH length also matches the dt_size_header_field recorded in the preserved boot-header metadata. This is a strong internal consistency check across the image, header metadata and DTBH entry table.

Validation scope: host-side read-only structural parsing of the preserved AVG5 image. This does not verify the Samsung signature, trailer semantics, S-BOOT acceptance, physical board revision, selected FDT at runtime, or successful device boot. No image was changed, repacked or flashed.


### Trailer byte-boundary note and inspector output update — 2026-12-22

The 288-byte suffix after the exact AVG5 DTBH block was split by byte position:
- bytes 0..15: ASCII SEANDROIDENFORCE
- bytes 16..19: 01 00 00 00
- bytes 20..31: twelve zero bytes
- bytes 32..287: 256 opaque bytes

This is a byte-layout observation only. The 256-byte region is not labelled as a signature in this report because its algorithm, key, coverage and verification rules have not been established.

The integrated inspector was updated to report the number of bytes after the validated DTBH block and a short hex/ASCII prefix, without interpreting the opaque bytes. Its synthetic boundary test was expanded with a trailing SEANDROIDENFORCE marker and 272 following bytes. The corresponding Actions run (50922014964) was still queued at the time of this update; wait for its final result before marking the latest tool/test change passed.


## DTBH generator source cross-check and Samsung dt_size field — 2026-12-22

A public Exynos 7870 kernel source reference was inspected at an immutable commit: ananjaser1211/Helios_7870, commit f4287836ad123f50c41e4369ee37d5c913f88108, scripts/dtbTool/dtbtool.c. This is a same-SoC format reference, not an SM-T536 source tree. Its generator defines DTBH v2, platform code 0x50a6, subtype code 0x217584da, eight 32-bit words per entry, and the 0x20 entry delimiter. It reads the root FDT model_info-chip/platform/subtype/hw_rev/hw_rev_end properties, rounds each DTB payload to the configured page size, writes the 12-byte DTBH header, 32-byte entries, a zero end marker, page-pads the table, then appends page-padded DTBs. The exact AVG5 DTBH values and 2,048-byte page size are consistent with those generator rules. The referenced source sorts filenames alphabetically before emitting entries; the four AVG5 revision entries appear in ascending hardware-revision order. This does not prove the exact AVG5 firmware was built with this particular source revision.

A second reference, LineageOS android_hardware_samsung lineage-18.1 dtbhtool/dtbimg.c, independently confirms the same DTBH table shape and payload layout. Its mkbootimg.mk appends the 16-byte SEANDROIDENFORCE marker after image creation. However, the exact AVG5 image has 288 bytes after its 460,800-byte DTBH: the 16-byte marker, 16 bytes of additional structured-looking data, and 256 opaque bytes. The generic LineageOS 16-byte append rule therefore does not explain the complete AVG5 suffix. Do not replace the full stock suffix with only 16 bytes or claim the opaque region's meaning without device-specific evidence.

Important Samsung legacy header detail: the 32-bit little-endian word at boot-image byte offset 40 is the DTBH byte-size field, not a modern Android header-version field. The exact AVG5 value is 460,800, matching both the DTBH block length and preserved boot-header metadata. The host inspector now parses this field and the integrated inspector requires the DTBH candidate to start at the component-end offset and its structurally derived length to equal the header-declared DTBH size. It separately reports the suffix byte count and prefix.

CI: synthetic parser suite run 50922380138 completed successfully after the header-field and test-fixture updates. This remains host-side structural validation; no signature verification, S-BOOT acceptance, ROM packaging, or device boot is claimed.


## Exact AVG5 DTB root selector audit — 2026-12-22

The preserved exact AVG5 boot image was reopened from artifact 17421315347 and its four DTBH payloads were parsed as flattened device trees. This time the FDT root-node properties were read directly from the actual AVG5 DTB bytes, rather than inferred from the APF4 source dump.

All four actual AVG5 DTBs report:
- root `model_info-chip = 7870` (hex `0x1ebe`)
- `model_info-platform = "android"`
- `model_info-subtype = "samsung"`
- per-entry `model_info-hw_rev` and `model_info-hw_rev_end` exactly match the corresponding DTBH entry
- root compatible begins with `samsung, MATISSE10 WIFI KOR OPEN NN` and includes `samsung,exynos7870`
- root model names the corresponding MATISSE10 WIFI KOR revision.

Exact revision results:
- entry 0: model rev00, range 0..0
- entry 1: model rev01, range 1..1
- entry 2: model rev02, range 2..2
- entry 3: model rev03, range 3..255

The chip number is consistent with the Exynos 7870 DTBH generator's FDT-to-entry conversion: the DTS cell is 0x1ebe, decimal 7870. The platform/subtype text values are mapped by the inspected generator to DTBH numeric codes 0x50a6 and 0x217584da respectively.

This is now direct evidence that the four selector records embedded in the exact AVG5 image agree with the four FDT root selectors. It still does not identify the physical tablet's hardware revision or prove which entry S-BOOT selects at runtime.

The host inspector has been extended to parse the FDT header and root `model_info-*` properties, compare those values against each DTBH entry, and reject a mismatch. Synthetic FDT fixtures and a mismatch-rejection test were added. The selector parser tests subsequently passed in CI run 50923083010; see the passing-run record below.


The selector-metadata parser CI run `50923083010` subsequently completed successfully. The `unit-tests` job and the `Run synthetic DTBH parser tests` step both passed, including the FDT-root/DTBH selector mismatch rejection test. This is synthetic test coverage; the exact AVG5 root-property values were independently checked from the preserved boot artifact on the host as recorded above.

## DTBH record guardrails and latest CI — 2026-12-22

The actual four AVG5 DTBH entries were also checked for the 0x20 `space` field and non-reversed hardware-revision ranges; all four satisfy both checks. The read-only inspector now rejects a non-0x20 entry field, reversed revision range, or FDT_END reached while nodes remain open. Synthetic tests cover the two new DTBH guardrails. CI run `50923449796` completed successfully (`unit-tests` / `Run synthetic DTBH parser tests` passed). An earlier run `50923363460` failed because the mismatch fixture accidentally also created a reversed revision range; the fixture was corrected to keep its range valid while changing the selector, and the corrected run passed.

The earlier note saying the selector parser CI was pending is superseded by successful run `50923083010`; the newer guardrail suite is confirmed by `50923449796`. All results remain host-side/static checks only.

## S-Boot DTBH selection evidence boundary — 2026-12-22

A further public cross-device comparison found a documented and source-implemented DTBH selection policy in the Starbite project for Samsung Exynos9810 (commit 75176551f3234c4e662d04da6e81f5918dbff621; `shim/starlte/dtmerge.c`, `dtbh_pick` and `fdt_board_id`). That implementation first looks for a DTBH entry whose chip matches and whose inclusive hardware-revision range contains the selected revision; its revision source is S-Boot's `/chosen/revision` when present, otherwise the base FDT root `model_info-hw_rev`. It then has a same-chip fallback pass. The project's documentation describes observed S-Boot FDT state on its own Exynos9810 device.

This is useful as a testable Samsung-family hypothesis, not as proof of SM-T536 / Exynos7870 S-BOOT behavior. The Starbite implementation is a host-side selector/merge implementation for a different SoC and board; it is not Samsung's T536 bootloader source. The exact AVG5 image establishes that the T536 DTBH entries carry four revision ranges, but no T536 S-Boot FDT capture, UART boot log, or source code currently establishes the runtime revision source, fallback policy, or selected entry. Do not choose a T536 DTB based on the Starbite policy alone.

A same-SoC Exynos7870 J7xelte public bring-up report also shows a S-Boot boot path and a revision-specific DTBH metadata build, but it does not establish the T536 selection algorithm. No change to the target boot packaging or selector policy is authorized by these cross-device references.


## Android 10-era Samsung DTBH host-toolchain compatibility cross-check — 2026-12-22

A read-only source inspection of the public Exynos7870 device tree `samsungexynos7870/android_device_samsung_gtaxlwifi` at commit `49dadf0ddf3d67cfc0b7a856f54bd101cc2b973a` located a LineageOS-derived Samsung DTBH host-tooling integration. Its Soong definitions build `dtbhtoolExynos` from `mkdtbimg.c` + `dtbimg.c`, and separate unpack tools. Its build task compiles kernel DTBs and packs them into a DTBH container using the 2048-byte page size. The included `samsung_dtbh.h` uses DTBH v2, platform code `0x50a6` and subtype code `0x217584da`, matching the exact AVG5 T536 image's observed format codes. This is useful source-level evidence for a possible host-side DTBH generator; it is not yet built or tested against the pinned T536 kernel/DTB set.

The same tree wraps legacy header-version-0 `mkbootimg` with `tools/mkbootimg-dt`. The wrapper appends the DTBH section, writes its padded size at header offset 40 and recomputes the image ID. Its comments and code explicitly constrain DT append to header version 0. This aligns with the AVG5 header field interpretation and narrows a possible Android 10 packaging approach.

Important incompatibilities and unresolved points:
- The inspected wrapper's BoardConfig expects LZMA ramdisk compression, while the exact AVG5 ramdisk is gzip and the pinned T536 kernel enables gzip decompression. The wrapper has a compression-check option, so the LZMA setting must not be copied; any T536 use would need an independently verified gzip path.
- The reference BoardConfig supplies gtaxlwifi partition sizes, recovery size, boot offsets and filesystem settings. These are device-specific and must not be copied to SM-T536. T536 PIT geometry remains unknown.
- The wrapper appends the DTBH block and patches header size/image ID, but the reviewed script does not establish how to reproduce the exact T536 288-byte post-DTBH suffix (16-byte SEANDROIDENFORCE marker plus 16 additional bytes and 256 opaque bytes), its verification semantics, or S-BOOT acceptance. It is not a complete proven T536 boot-image builder.
- The source tree is a newer TWRP/LineageOS device tree for another Exynos7870 tablet, not the target Android 10 product. Its tooling can be investigated in an isolated host test only after the exact T536 DTB inputs and toolchain revision are pinned; do not execute the reference scripts or import its board settings wholesale.

Decision: DTBH generation and legacy header assembly now have a stronger source-level candidate, but no boot image has been generated. The next safe milestone is a disposable host-only reproducibility test: build the DTBH tool from pinned source, feed only verified T536 DTBs, compare every generated DTBH header/entry/payload byte against the preserved AVG5 block, and separately determine whether the exact suffix can be represented without guessing. Only after that should mkbootimg integration be evaluated. Stage 4 remains blocked before the full Android 10 ROM build; Stage 5 remains not started.


## AVG5 DTBH host-tool reproducibility result (2026-12-22)

A host-only GitHub Actions check now builds the pinned Exynos7870 `dtbhtoolExynos` source and feeds it the four DTBs extracted from the preserved SM-T536 AVG5 boot image.

- Workflow run: `50986816557` — success.
- The source is pinned to `samsungexynos7870/android_device_samsung_gtaxlwifi` commit `49dadf0ddf3d67cfc0b7a856f54bd101cc2b973a`.
- The preserved boot artifact is downloaded by run ID `50759806450`; its previously recorded boot.img SHA256 remains `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`.
- The tool compiles with the host compiler and libfdt.
- The upstream header's optional `DTBH_MODEL` filter is disabled for this test because it names the Galaxy Tab A family, not SM-T536. The actual DTBH chip/platform/subtype fields and each DTB's selector metadata are still checked by the generator and comparison.
- Page size is explicitly passed as `-s 2048`.
- All four selector records and all four FDT payloads were reproduced exactly.

Important nuance: the regenerated DTBH is **not required to be byte-for-byte identical as a whole**. The upstream tool enumerates directory entries and may assign different valid payload offsets; the test therefore compares selector metadata and the actual DTB payloads by selector, rather than requiring identical offset bytes. An earlier raw `cmp` correctly exposed this ordering difference at byte 34; it did not indicate a DTB payload mismatch.

This establishes host-side DTBH generator compatibility with the preserved AVG5 DTBs. It does not establish boot-image repackaging, suffix/signature handling, S-Boot acceptance, or successful boot. No device was modified and no ROM was built.


## AVG5 boot-layout and suffix audit — 2026-12-22

The same host-only workflow was extended with a read-only audit of the preserved stock boot image. GitHub Actions run `50987024102` completed successfully.

Verified from the exact preserved AVG5 `boot.img`:
- Android boot magic is present and the legacy header is interpreted as header v0.
- Page size: 2048 bytes.
- Kernel size: 14,176,944 bytes.
- Ramdisk size: 2,706,141 bytes.
- Second-stage size: 0 bytes.
- Page-aligned section arithmetic places the DTBH at byte offset 16,887,808.
- Header `dt_size` at offset 40 is 460,800 bytes.
- The original DTBH block ends at byte 17,348,608, followed by exactly 288 bytes through end-of-file.
- The suffix begins with `SEANDROIDENFORCE`; the full 288 bytes are preserved as opaque data by the audit. No claim is made about the remaining bytes' cryptographic meaning or bootloader policy.
- Whole boot image SHA256 matches the previously recorded value: `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`.

The regenerated DTBH output was also measured at exactly 460,800 bytes, matching the stock header's `dt_size`. Thus, substituting the regenerated DTBH would not move the existing suffix or change the image's total byte length, assuming all other sections remain unchanged.

This is still an input/layout audit, **not** a repacked boot image. We have not altered the boot header image ID, appended a new DTBH to a boot image, recreated or validated the suffix, verified Samsung signatures, or established S-Boot acceptance. At the time this note was written, the next safe task was to build a host-only *dry-run assembly validator*. **That task was subsequently completed** by `tools/validate_t536_boot_assembly_dryrun.py`; see the dry-run and corrected CI records below, especially run `50987941669`. The validator only calculates/checks structure and preservation rules and does not emit a flashable image. Any real boot image generation remains blocked until suffix/signature behavior and S-Boot acceptance are understood and independently reviewed.


## Read-only boot assembly dry-run — 2026-12-22

A host-only validator was added at `tools/validate_t536_boot_assembly_dryrun.py` and run in CI `50987408604` (all workflow steps passed). It does not write or emit a boot image. It parses the exact AVG5 header, extracts the existing kernel/ramdisk section boundaries, checks the replacement DTBH length, and fingerprints the opaque suffix.

Observed dry-run values:
- page size 2048; kernel 14,176,944 bytes; ramdisk 2,706,141 bytes; second stage 0 bytes
- computed DTBH offset 16,887,808; stock and regenerated DTBH are both 460,800 bytes
- post-DTBH suffix remains 288 bytes; suffix SHA-256: `eacbf63c13bff9b535c211aa59a39a5630ad745c4360ed7382f3764a55d0dcde`
- regenerated DTBH SHA-256: `0ccb5033a3d9c63acdee95c5e5ac35c51291e74fcc93e07f0398f88564470a9f`

The validator calculated a hypothetical legacy mkbootimg-style SHA-1 image ID of `191b25dbc232ba51e090dba0055bb23f1a41c7c9`, while the stock header stores `126e75e00103c0decd7b3c6835b3e0e38f57f35c`. The recipe therefore does **not** reproduce the stock ID. This is an unresolved difference: the stock image may use a Samsung-specific ID recipe or other covered data, but the present evidence does not identify the reason. Do not overwrite the stock ID or claim the reference wrapper's recomputation is correct for AVG5 until the discrepancy is explained.

The successful CI result means only that the dry-run parser, section arithmetic, DTBH-size check and suffix-preservation checks passed. It does not validate a repacked image, image-ID semantics, Samsung signature, or S-Boot acceptance. No boot image was generated or modified.


## Correction: AVG5 image-ID calculation cross-check — 2026-12-22

The initial dry-run note above described the stock/recomputed image-ID mismatch without separating the original DTBH from the regenerated DTBH. A follow-up local calculation resolved that ambiguity:

- Recomputing the legacy mkbootimg SHA-1 over the original stock kernel, ramdisk, absent second-stage marker, and **original stock DTBH** exactly matches the stored stock header ID: `126e75e00103c0decd7b3c6835b3e0e38f57f35c`.
- Recomputing with the regenerated DTBH produces a different hypothetical ID because the generator preserves all four selectors and FDT payloads but may assign different payload offsets/table bytes. The DTBH byte sequence itself therefore differs from stock.
- This is expected for the documented regeneration output and is not evidence of a different Samsung hash algorithm.

The dry-run validator has been corrected to report both values separately: it first verifies that the original stock DTBH reproduces the stored stock ID, then prints the hypothetical ID for the regenerated DTBH. This still does not prove that S-Boot accepts a repacked image or that a replacement DTBH with different offsets is safe at runtime. No image was written or signed.


## Final CI confirmation of the image-ID cross-check — 2026-12-22

The dry-run validator initially encoded the absent second-stage marker incorrectly as the four literal characters `\\x00` repeated, rather than four zero bytes. This was corrected to `bytes(4)`. The corrected workflow run `50987941669` passed all steps and now reports:

- Recomputed ID using the original AVG5 DTBH: `126e75e00103c0decd7b3c6835b3e0e38f57f35c`.
- Stored AVG5 header ID: `126e75e00103c0decd7b3c6835b3e0e38f57f35c`.
- Original-ID recipe match: **yes**.
- Hypothetical ID using the regenerated DTBH: `e97357da0499192ccc3e46eb5bf961da1784ab27`.

This supersedes the earlier dry-run outputs `f214...` and `191b...`, which came from the validator's incorrect absent-second marker. The corrected result confirms the image-ID formula against the stock image. The regenerated DTBH still has different offset/table bytes, so its hypothetical ID is expected to differ. The new ID is a calculation only; it has not been written to a boot image, and bootloader/signature acceptance remains unknown.
