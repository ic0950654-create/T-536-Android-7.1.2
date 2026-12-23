# SM-T536 Android 10 — Host Build Environment Baseline

Date: 2026-12-22
Target: direct Android 10 / LineageOS 17.1 candidate for SM-T536 (matisse10wifikx).

## Scope and status

This records a source-backed candidate baseline. It does not claim a host/container has been provisioned, a full Android source sync has completed, or a ROM build has run.

Status: **PARTIAL — baseline researched; reproducible image and package lock not yet created.**

## Evidence-backed baseline

| Component | Candidate baseline | Evidence / limitation |
|---|---|---|
| CPU architecture | x86_64 Linux build host | LineageOS build instructions describe a relatively recent x86_64 computer. |
| OS family | Ubuntu 20.04 LTS userspace in an isolated container/VM | Legacy LineageOS build guidance uses Ubuntu 20.04 LTS as its tested recommendation. Isolate this old build userspace; do not downgrade or expose the user's everyday host. Exact image digest remains unpinned. |
| RAM | 16 GB minimum planning target | LineageOS guidance lists 16 GB for builds up to 17.1. More is preferable; this is not a guarantee for this device tree. |
| Disk | 200 GB minimum planning baseline; reserve additional headroom if possible | LineageOS guidance lists 200 GB up to 17.1. Actual T536 source/out/cache footprint has not been measured. |
| Java | OpenJDK 9 (JDK 1.9) | LineageOS build guidance states 16.0–17.1 uses OpenJDK 1.9, included in source download. Do not substitute JDK 11 merely because newer branches use it. |
| Python | Python 3 as default | LineageOS guidance states 17.1+ uses Python 3. |
| Build tooling | LineageOS repo, Git/Git LFS and branch-specific packages | Exact tool versions and OS package versions are not yet locked. |
| Source branch | lineage-17.1 | Project decision is direct Android 10 / LOS 17.1 candidate. |
| Manifest snapshot | Existing snapshot reference: c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56 | Previously recorded manifest-repository snapshot; not proof all resolved project SHAs or a full checkout are pinned. |

## Build-environment decision

Use a disposable, isolated Ubuntu 20.04-compatible build container or VM, not the user's everyday operating system. Before calling the environment reproducible, record the immutable container image digest, package list/repository snapshot, repo version, environment variables and build invocation.

Do not use a floating ubuntu:20.04 tag as the final reproducibility pin. Resolve and record an immutable digest when the container is actually created. Do not invent a digest or package version in advance.

## Not yet completed

1. Select and record an immutable container/VM image digest.
2. Lock exact Ubuntu package versions and repository snapshot.
3. Record the exact bundled JDK 9 path/version from the pinned LOS 17.1 source revision.
4. Pin the repo launcher version and Python interpreter version.
5. Record host CPU/RAM/disk limits and build cache policy.
6. Complete LOS 17.1 source sync with resolved project SHAs.
7. Run environment validation and an actual Android product build after device/vendor hard gates are satisfied.

## Safety and build gate

Host-side planning only. No tablet-side commands, unlock, recovery change, partition operation, flash or device test is part of this work. A successful kernel-only build does not mean the Android 10 ROM environment or product is build-ready.

## References

- LineageOS build guide (shared 16.0–17.1 Java/Python guidance): https://lineageos.github.io/lineage_wiki/devices/hltetmo/build/
- LineageOS build guide (Ubuntu 20.04 LTS, 16 GB RAM and 200 GB storage guidance): https://lineage-wiki.mainlining.org/devices/G/build/
- Project readiness tracker: docs/BUILD_READINESS.md
- Project master closure matrix: docs/SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md


## Manifest-level JDK confirmation — 2026-12-22

The pinned LineageOS 17.1 root manifest at `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56` explicitly includes both:
- `prebuilts/jdk/jdk8` → `platform/prebuilts/jdk/jdk8`
- `prebuilts/jdk/jdk9` → `platform/prebuilts/jdk/jdk9`

This confirms that JDK 9 is an explicit source project in the manifest snapshot, rather than a host package assumption. It does not identify the exact JDK binary revision until the complete project checkout is resolved and recorded in a revision-pinned manifest.

### Research closure

The source-backed host baseline is now sufficiently identified for planning: x86_64 Linux, isolated Ubuntu 20.04-compatible userspace, 16 GB RAM / 200 GB disk planning floor, JDK 9 from the manifest's prebuilts project, and Python 3. Exact image digest, OS package snapshot, repo launcher revision, host resource allocation and actual provisioning are **environment implementation/provisioning tasks**, not missing generic research.

Status: **CLOSED (baseline research) / NOT STARTED (reproducible environment provisioning).**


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
