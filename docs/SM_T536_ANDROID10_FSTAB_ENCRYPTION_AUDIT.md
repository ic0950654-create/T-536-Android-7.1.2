# SM-T536 Android 10 fstab / userdata encryption audit

Date: 2026-12-22
Scope: read-only source review; no device commands, formatting, flashing, or active fstab creation.

## Verified stock baseline

The preserved AVG5 stock ramdisk research draft records these entries:

- `SYSTEM` -> `/system`, ext4, read-only, `wait,verify`
- `CACHE` -> `/cache`, ext4, `wait,check`
- `USERDATA` -> `/data`, ext4, `wait,check,encryptable=footer`
- `EFS` -> `/efs`, ext4, read/write
- `HIDDEN` -> `/preload`, ext4, vold-managed
- Removable microSD and USB are vold-managed by device paths.

The device block path recorded by the stock ramdisk is
`/dev/block/platform/13540000.dwmmc0/by-name/`.

These are stock Android 6.0.1 facts only. They do not establish the correct Android 10 mount stage, encryption mode, or recovery behavior.

## Android 10 source findings

Reviewed AOSP `platform/system/core/fs_mgr/fs_mgr.cpp` at `android-10.0.0_r1` and Android 10 QPR1 source excerpts.

- Android 10 fs_mgr distinguishes legacy block encryption, file-based encryption, and metadata encryption paths.
- The fs_mgr code has explicit handling for `file_encryption`, `force_fde_or_fbe`, and metadata encryption. Therefore, the stock `encryptable=footer` marker must not be treated as an Android 10 FBE configuration.
- fs_mgr treats first-stage-mounted entries differently from later mounts. Whether this tablet should use first-stage mounting must be derived from the actual boot image, kernel/ramdisk arrangement, and device-tree design; it must not be enabled merely because the framework supports it.
- AOSP fs_mgr supports ext4 checks and quota/encryption feature handling, but that does not prove the target kernel, recovery, or userdata filesystem has the required features.

Sources:
- https://android.googlesource.com/platform/system/core/+/refs/tags/android-10.0.0_r1/fs_mgr/fs_mgr.cpp
- https://android.googlesource.com/platform/system/core/+/refs/heads/android10-qpr1-c-s1-release/fs_mgr/fs_mgr.cpp

## Decisions and safety boundaries

1. Keep the current fstab as a commented research template. Do not create an active fstab yet.
2. Do not carry over `encryptable=footer` as-is. The target must choose a tested encryption design (legacy FDE, FBE, or intentionally unencrypted development image) with matching kernel crypto support, vold/fs_mgr configuration, key handling, and recovery support.
3. Do not add `fileencryption=`, `metadata_encryption=`, `keydirectory=`, `quota`, `first_stage_mount`, `avb`, or dynamic-partition flags without exact-device evidence and a full compatibility check.
4. Keep `EFS` and other identity/security partitions out of normal userdata or formatting workflows. Never use EFS as a test target.
5. Do not infer partition sizes, offsets, or image-fit limits from mount names.
6. Do not copy fstab lines from a different Exynos 7870 tablet without verifying its partition labels, boot flow, and encryption implementation.

## Remaining evidence required

- Exact AVG5 boot and recovery ramdisk fstab/init contents, with provenance retained.
- Exact AVG5 PIT partition geometry and block-device mapping.
- Kernel config/runtime support for the selected encryption mode.
- Matching Android 10 vold/fs_mgr and recovery support.
- SELinux policy and mount-label validation.
- A host-side fstab parse/build test against the pinned LineageOS 17.1 source tree.

## Result

The stock partition map is understood at the label/mount/filesystem level, but an Android 10-ready fstab cannot yet be responsibly authored. This is a documentation/research completion, not a build or boot validation.
