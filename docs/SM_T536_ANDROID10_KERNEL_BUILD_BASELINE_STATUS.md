# SM-T536 Android 10 kernel build baseline status

Date: 2026-12-21

## Verified successful build

A preserved GitHub Actions artifact `sm-t536-kernel-build-probe`
(artifact ID `17430943867`) contains the full build log and summary for:
- Kernel source commit:
  `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Defconfig: `matisse10wifi_00_defconfig`
- Target: `Image.gz`
- Output SHA-256:
  `9b1b8b755ae0a8afdb43ad95aa43cc25a08b06ade47176f00ca3d72b205f9737`
- Output format: gzip-compressed ARM64 kernel image; uncompressed size
  reported as 13,544,688 bytes.

The log reaches `OBJCOPY arch/arm64/boot/Image` and
`GZIP arch/arm64/boot/Image.gz`, then exits both make levels normally.
No warning, error, fatal-error or undefined-reference lines were found in
the captured build log.

## What this proves

- The pinned kernel source and its own target defconfig can compile in the
  captured CI environment.
- The current kernel baseline is not blocked by an immediate compiler/linker
  failure in this configuration.
- The output hash is a reproducibility reference for that specific build.

## What it does not prove

- It is a kernel-only probe, not an Android 10 / LineageOS 17.1 build.
- The artifact stores the build log and summary, not the actual Image.gz
  binary; the hash is recorded, but the kernel image itself is not retained
  in this artifact.
- It does not prove DTB selection, boot-image repacking, first-stage init,
  vendor/HAL compatibility, SELinux, encryption, partition layout or boot.
- It does not prove that the kernel is Android 10 ready without additional
  Android 10 kernel configuration and integration work.
- No image from this probe was flashed or used to alter the tablet.

## Next kernel integration gates

1. Confirm the correct physical board revision and matching DTB selection.
2. Resolve Android 10 binder, ashmem, namespaces, seccomp, cgroups and
   kernel feature requirements against the LOS 17.1 build configuration.
3. Reconcile module built-in/module status and exact vendor firmware requests.
4. Integrate the kernel through the real Android device configuration and
   build system; retain the kernel build artifact for reproducibility.
5. Only after a complete ROM build exists, validate boot image layout and
   first-stage init offline. No device flashing is authorized by this status.
