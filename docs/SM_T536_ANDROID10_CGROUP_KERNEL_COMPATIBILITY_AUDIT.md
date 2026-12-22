# SM-T536 Android 10 — cgroup Kernel Configuration Compatibility Audit

Date: 2026-12-22
Target: SM-T536 / `matisse10wifikx`, pinned Linux 3.18.14 kernel
Android target: LineageOS 17.1 / Android 10 candidate

## Scope and source revisions

Before this task, re-read the current master closure matrix, build readiness tracker and kernel/Android integration audit. The prior report already established that the exact-device defconfig disables CPUSETS, MEMCG and BLK_CGROUP. This audit compares the actual pinned defconfig with Android 10's cgroup controller and task-profile declarations; it does not repeat or rerun the kernel-only compile.

Kernel source:
- `moooonje/matisse10wifikx_kernel`
- Commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`
- Defconfig `arch/arm64/configs/matisse10wifi_00_defconfig`

Android framework source observed:
- `LineageOS/android_system_core`
- Branch `lineage-17.1`
- Observed branch commit `6d27634866be5b646a8cea1f9abeae902fd831e5`
- This is the observed branch tip, not a resolved SHA pinned by a completed full source sync. The source contract must be rechecked against the eventual resolved manifest before implementation.

## Android 10 cgroup declarations

The inspected Android 10 `libprocessgroup/profiles/cgroups.json` declares these legacy controllers:
- `blkio` at `/dev/blkio`
- `cpu` at `/dev/cpuctl`
- `cpuacct` at `/acct`
- `cpuset` at `/dev/cpuset`
- `memory` at `/dev/memcg`
- `schedtune` at `/dev/stune`

It also declares a cgroup2 path `/dev/cg2_bpf`.

The matching `task_profiles.json` uses:
- cpuset attributes and process/service capacity profiles;
- memory controller attributes (memory limits, soft limits, swappiness);
- schedtune profiles (boost/prefer-idle and performance groups);
- blkio groups for I/O priority;
- CPU controller uclamp attributes.

These are upstream default declarations, not proof that every controller must be enabled unchanged on this particular legacy kernel. Device-specific cgroup configuration and task profiles must match the kernel features actually available.

## Exact-device kernel defconfig findings

| Kernel option | Pinned defconfig | Android 10 relationship | Assessment |
|---|---|---|---|
| `CONFIG_CGROUPS` | `y` | Base cgroup framework | Present |
| `CONFIG_CGROUP_SCHED` | `y` | CPU controller scheduling support | Present |
| `CONFIG_CGROUP_CPUACCT` | `y` | CPU accounting controller | Present |
| `CONFIG_CPUSETS` | disabled | Android task profiles use cpuset groups for process/service capacity | Missing; candidate required if retaining cpuset profiles |
| `CONFIG_MEMCG` | disabled | Android profiles use memory controller attributes and system-memory grouping | Missing; candidate required if retaining these memory profiles |
| `CONFIG_BLK_CGROUP` | disabled | Android cgroups config and task profiles declare blkio controller/groups | Missing; candidate required if retaining blkio profiles |
| schedtune controller | No schedtune source file or schedtune defconfig symbol was found in the pinned kernel tree inventory | Android profiles declare schedtune groups and attributes | Not established; do not pretend enabling a guessed config symbol solves it |
| cgroup v2 BPF | Android config declares a cgroup2 path | Kernel tree is Linux 3.18.14; no modern cgroup2/BPF controller implementation has been established by this audit | Do not enable or configure cgroup2/BPF based on this generic Android config |

Important distinction: the pinned defconfig has `CONFIG_CGROUP_SCHED=y`, but that is not the same thing as the separate Android schedtune controller. The kernel tree inventory contains ordinary scheduler source files but no `schedtune` implementation file. A CPU controller must not be treated as a drop-in schedtune replacement.

## Recommended compatibility direction (not yet implemented)

1. Keep the exact-device kernel config unchanged until the complete Android cgroup/task-profile integration is selected.
2. Prepare a device-specific Android cgroup configuration that only declares controllers supported by the final kernel. At minimum, cpuset, memory and blkio need explicit kernel support if their upstream Android 10 profiles are retained.
3. For schedtune-dependent profiles, first determine whether the Android framework can operate with those profiles omitted or replaced by supported CPU/cpuset behavior. Do not map schedtune boost/prefer-idle attributes onto unrelated scheduler knobs.
4. Do not add cgroup2/BPF declarations to a 3.18 kernel without direct implementation evidence.
5. If a minimal kernel config diff is eventually approved, record the resulting `.config`, `kernelrelease`, compiler/toolchain identity, Image.gz hash and module symbol CRCs together. A config change invalidates any assumption that existing vendor module ABI matches.

## What this proves and what it does not

Proven by static source inspection:
- Android 10's observed generic cgroups/task profiles refer to cpuset, memory, blkio and schedtune.
- The exact pinned T536 defconfig already enables cgroups, CPU scheduling cgroups and CPU accounting.
- The same defconfig disables cpuset, memory cgroups and blkio cgroups.
- The inspected kernel tree does not expose an evident schedtune implementation.

Not proven:
- Which exact controller declarations are mandatory for the selected LineageOS product configuration after device-specific overrides.
- Whether a minimal Android 10 configuration can omit schedtune and cgroup2/BPF without framework regressions.
- Whether the target kernel has all required controller files, mounts and runtime semantics after config changes.
- Whether any changed kernel config remains ABI-compatible with the stock QCA CLD and other vendor modules.
- Any device runtime behavior.

## No changes / safety

- No kernel defconfig or source was modified.
- No cgroup config or task-profile JSON was activated or copied into the T536 device tree.
- No kernel build, Android ROM build, or device-side test was run.
- No unlock, flash, wipe, partition, recovery, or other tablet operation was performed.

**Status: CONTROLLER GAP IDENTIFIED; FINAL DEVICE-SPECIFIC CONTROLLER SET AND KERNEL CONFIG DIFF NOT APPROVED.**

## Source references

- Kernel defconfig: https://github.com/moooonje/matisse10wifikx_kernel/blob/0b788fd1dbe22efd0e6b72cceae503dae53cc92b/arch/arm64/configs/matisse10wifi_00_defconfig
- Kernel source tree: https://github.com/moooonje/matisse10wifikx_kernel/tree/0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Android cgroups: https://github.com/LineageOS/android_system_core/blob/6d27634866be5b646a8cea1f9abeae902fd831e5/libprocessgroup/profiles/cgroups.json
- Android task profiles: https://github.com/LineageOS/android_system_core/blob/6d27634866be5b646a8cea1f9abeae902fd831e5/libprocessgroup/profiles/task_profiles.json
- Android init cgroup setup: https://github.com/LineageOS/android_system_core/blob/6d27634866be5b646a8cea1f9abeae902fd831e5/rootdir/init.rc


## Follow-up: init.rc and profile-to-controller coupling

The same Android 10 source revision's `rootdir/init.rc` was inspected after the initial controller comparison.

- It explicitly states that cgroups are mounted immediately before `early-init` using `/etc/cgroups.json`.
- It then assumes `/dev/memcg`, `/dev/blkio`, `/dev/stune`, `/dev/cpuctl` and `/dev/cpuset` exist, and creates controller-specific directories/files and permissions.
- The init script writes blkio weights, creates schedtune groups, and creates cpuset groups for foreground/background/system-background/restricted/top-app.
- Therefore, merely deleting unsupported controllers from `cgroups.json` is not sufficient: the matching init actions and any framework task-profile references must be reconciled too.
- The generic Android 10 task profile file contains profile actions for cpuset, blkio, memory and schedtune, plus CPU uclamp attributes. The generic root init script contains additional references to memory and controller paths. A device-specific integration must audit all references across init RC, processgroup profiles, framework service calls and product inheritance before pruning anything.
- The inspected generic source does not establish which profile calls are actually reachable in the final SM-T536 product. The product tree is still inactive and no complete resolved Android source tree exists, so the final set of safe omissions cannot yet be proven.

### Updated research conclusion

The upstream generic cgroup/task-profile/init contract is now mapped at source level. This closes the **generic requirement research**. It does not close the target integration: no device-specific cgroups.json, task_profiles.json, init RC edits or final kernel config diff should be committed until the product inheritance and all profile references are known.

No kernel config or device files were changed; no build or device operation was performed.
