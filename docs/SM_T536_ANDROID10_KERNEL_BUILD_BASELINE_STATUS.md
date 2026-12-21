# SM-T536 Android 10 kernel build baseline status

Date: 2026-12-21

## Verified successful build

Two preserved GitHub Actions artifacts now document the baseline kernel build.
The latest corrected workflow run is **run 6** (run ID `50817864078`),
artifact `sm-t536-kernel-build-probe` (artifact ID `17445651284`).

- Kernel source commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Defconfig: `matisse10wifi_00_defconfig`
- Target: `Image.gz`
- Generated build configuration: `kernel-config.txt`, 4,307 lines
- Generated config SHA-256:
  `5b92504dc7f5851c8d5895c203eaf9b5df8aa9bee90483fcd6c79c905c8ecee9`
- Image.gz SHA-256:
  `7b2de181a87b215f52fa5aeba478279806bb213fdc9d05eb255036d258790487`
- Image format: gzip-compressed ARM64 kernel image; uncompressed size
  reported as 13,544,688 bytes.
- Artifact ZIP size: 5,846,724 bytes.

The corrected artifact contains the actual `Image.gz` binary and generated
`.config` copy, in addition to the build log and summary. The build log
reaches `OBJCOPY arch/arm64/boot/Image` and
`GZIP arch/arm64/boot/Image.gz`, and the artifact upload completed.
No compiler error, fatal-error, undefined-reference, or warning lines were
found in the captured log.

The earlier run 5 artifact (ID `17430943867`) is retained as a prior
baseline; it did not include the image binary or generated config. Use run 6
for the complete baseline evidence.

## What the generated configuration confirms

The actual generated configuration—not just the source defconfig—has:
- Enabled: `CONFIG_ANDROID`, `CONFIG_ANDROID_BINDER_IPC`,
  `CONFIG_ANDROID_BINDER_IPC_32BIT`, `CONFIG_ASHMEM`,
  `CONFIG_SECCOMP`, `CONFIG_SECURITY_SELINUX`,
  `CONFIG_CGROUPS`, `CONFIG_CGROUP_FREEZER`,
  `CONFIG_CGROUP_CPUACCT`, `CONFIG_CGROUP_SCHED`,
  `CONFIG_BLK_DEV_DM`, `CONFIG_DM_CRYPT`, `CONFIG_DM_VERITY`,
  `CONFIG_EXT4_FS`, `CONFIG_DEVTMPFS`, `CONFIG_TMPFS`,
  `CONFIG_FUSE_FS`, and `CONFIG_USB_G_ANDROID`.
- Explicitly not set: `CONFIG_CGROUP_DEVICE`, `CONFIG_CPUSETS`,
  `CONFIG_MEMCG`, `CONFIG_BLK_CGROUP`, `CONFIG_USER_NS`,
  `CONFIG_OVERLAY_FS`, `CONFIG_F2FS_FS`, `CONFIG_USB_CONFIGFS`,
  `CONFIG_USB_FUNCTIONFS`, `CONFIG_PSTORE`, and
  `CONFIG_CRYPTO_XTS`.

This confirms that the earlier cgroup gaps are present in the actual
generated build configuration, not merely inferred from the source
defconfig. Their impact must still be checked against the exact Android 10 /
LineageOS 17.1 init, resource-control, storage and encryption requirements.
Do not enable options blindly.

## What this proves

- The pinned kernel source and its own target defconfig compile successfully
  in the captured CI environment.
- The generated kernel configuration and actual compressed kernel image
  are preserved for inspection and reproducibility.
- The baseline kernel build is not blocked by an immediate compiler/linker
  failure in this configuration.

## What it does not prove

- This is a kernel-only baseline probe, not an Android 10 / LineageOS 17.1
  build.
- It does not prove DTB selection, boot-image repacking, first-stage init,
  vendor/HAL compatibility, SELinux policy, encryption, partition layout,
  or successful boot.
- It does not prove that the kernel is Android 10 ready without the required
  Android 10 configuration and integration work.
- No image from this probe was flashed or used to alter the tablet.

## Next kernel integration gates

1. Compare the generated configuration with exact LOS 17.1 kernel/init
   requirements, prioritizing cgroup and memory/resource-control needs.
2. Confirm the correct physical board revision and matching DTB selection.
3. Reconcile module built-in/module status and exact vendor firmware requests,
   including the unresolved Qualcomm WLAN CLD source/module compatibility.
4. Integrate the kernel through the real Android device configuration and
   build system.
5. Only after a complete ROM build exists, validate boot-image layout and
   first-stage init offline. No device flashing is authorized by this status.
