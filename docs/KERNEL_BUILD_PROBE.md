# SM-T536 kernel build feasibility probe

Created: 2026-12-21
Workflow: `.github/workflows/kernel-build-probe.yml`
Run: `50783524143`
Commit: `5d35c803464b17f8bfc063c003f5543336dea9bd`

## Purpose

Test whether the pinned exact-device Linux 3.18.14 source and its matching ARM64 defconfig can produce a baseline kernel image in a reproducible host environment. This is a prerequisite check only; it is **not** an Android 10 kernel port and does not establish boot compatibility.

## Pinned inputs

- Kernel repository: `moooonje/matisse10wifikx_kernel`
- Kernel commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Defconfig: `matisse10wifi_00_defconfig`
- Cross compiler: LineageOS AArch64 Android GCC 4.9, branch `lineage-19.1`
- Intended output: `arch/arm64/boot/Image.gz`
- Host container: Ubuntu 18.04 on GitHub Actions Ubuntu 22.04 runner

## Status

At creation, GitHub Actions accepted the workflow and queued run `50783524143`. No build result is available yet.

## Interpretation limits

Even if the baseline build succeeds:
- It only proves that this source/config/toolchain combination builds a kernel image.
- It does not prove Android 10 compatibility, correct DTB packaging, matching vendor modules, SELinux policy, boot image fit, or successful tablet boot.
- Android 10-specific kernel patches and validation remain separate work.
- No output from this probe is authorized for flashing.

If it fails, preserve the first failing compiler/configuration error and fix the build environment or source incompatibility before proceeding. Do not silently change the pinned kernel revision or defconfig.
