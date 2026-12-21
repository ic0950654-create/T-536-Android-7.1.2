# SM-T536 Android 10 / LineageOS 17.1 cgroup compatibility audit

Date: 2026-12-21

## Scope and evidence

This audit compares the actual generated kernel configuration from GitHub
Actions run 6 (artifact ID `17445651284`) with the exact
`lineage-17.1` branch of `LineageOS/android_system_core`.

Evidence inspected:
- `kernel-config.txt` from the run 6 artifact, SHA-256
  `5b92504dc7f5851c8d5895c203eaf9b5df8aa9bee90483fcd6c79c905c8ecee9`.
- `rootdir/init.rc` at LineageOS `lineage-17.1`, blob
  `d5afabce8698ae040d3a8e6d0fc704fcb8556e04`.
- `libprocessgroup/profiles/cgroups.json` at LineageOS `lineage-17.1`,
  blob `5871a63fa23feebcf2776dd0fedad7d70b79279c`.
- `libprocessgroup/profiles/task_profiles.json` at LineageOS `lineage-17.1`,
  blob `74a39cd1a5035493da2eec97b14225394ce51495`.
- Kernel source commit
  `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.

## Compatibility matrix

| Controller / feature | LOS 17.1 default config uses it | Actual kernel config | Finding |
|---|---|---|---|
| Base cgroups | Yes | `CONFIG_CGROUPS=y` | Present |
| CPU accounting | Yes (`cpuacct`) | `CONFIG_CGROUP_CPUACCT=y` | Present |
| CPU scheduler groups | Yes (`cpu`) | `CONFIG_CGROUP_SCHED=y` | Present |
| CPU sets | Yes (`cpuset`; task profiles use foreground/background/top-app CPU files) | `CONFIG_CPUSETS` unset | Required mismatch |
| Memory controller | Yes (`memory`; task profiles use memory limit, soft limit and swappiness) | `CONFIG_MEMCG` unset | Required mismatch |
| Block I/O | Yes (`blkio`; init writes blkio weights and task profiles join blkio groups) | `CONFIG_BLK_CGROUP` unset | Required mismatch |
| Scheduler tuning | Yes (`schedtune`; task profiles use boost and prefer_idle) | No schedtune config symbol or implementation found in pinned kernel source tree | Unsupported mismatch |
| Device cgroup | Not listed in LOS 17.1 default cgroups.json/task_profiles.json | `CONFIG_CGROUP_DEVICE` unset | Not a default-profile blocker based on inspected files |
| Cgroup freezer v2 | No controller is listed in this branch's Cgroups2 object | `CONFIG_CGROUP_FREEZER=y` | No immediate missing-controller finding |

The LOS 17.1 default `init.rc` also creates and writes files under
`/dev/memcg`, `/dev/blkio`, `/dev/cpuset`, and `/dev/stune`.
The absent cpuset, memory and blkio controllers therefore cannot satisfy
the unmodified default configuration.

## Safe configuration test selected

The pinned kernel source Kconfig confirms:
- `CPUSETS` is available under `CGROUPS`; `CGROUPS` is already enabled.
- `MEMCG` depends on `RESOURCE_COUNTERS`; `RESOURCE_COUNTERS=y` and
  `EVENTFD=y` are already present.
- `BLK_CGROUP` depends on `BLOCK`; `BLOCK=y` is already present and
  `IOSCHED_CFQ=y` is selected.

A CI-only test configuration will enable these three options in the generated
`out/.config`, then run `olddefconfig` and compile the kernel. The tracked
vendor defconfig and upstream kernel source commit remain unchanged. This is
an offline build experiment only; it does not alter the tablet.

The kernel Kconfig notes that MEMCG adds 8 bytes per page on a 64-bit system.
For a 2 GiB memory configuration this is approximately 4 MiB of page-tracking
metadata, subject to the actual RAM/page configuration.

## Remaining integration decision: schedtune

The pinned kernel source tree has no schedtune implementation. The LOS 17.1
generic profiles expect it. Do not pretend it is supported or add a fake
config symbol. Before a ROM build, either:
1. port and validate a compatible schedtune implementation for this 3.18
   Samsung kernel, or
2. provide a device-appropriate task-profile/cgroup override that removes
   schedtune-dependent profiles and safely preserves the other supported
   resource controls.

The second route must be validated against the exact LineageOS 17.1
libprocessgroup behavior; it is not yet implemented.

## Separate unresolved gates

- Device-specific init scripts and any vendor cgroup overrides have not yet
  been created or audited.
- `CONFIG_PSTORE` is disabled; crash-log persistence is a diagnostic gap.
- `CONFIG_CRYPTO_XTS` and `CONFIG_CRYPTO_CTS` are disabled. The exact
  SM-T536 Android 10 data-encryption strategy and fstab requirements still
  need a separate audit; do not assume encryption is supported.
- This is not a complete Android 10 ROM build and does not establish boot
  compatibility or hardware runtime behavior.
