# LOS 17.1 task-profile action compatibility notes for SM-T536

Date: 2026-12-21
Source: LineageOS/android_system_core, branch lineage-17.1
task_profiles.json blob: 74a39cd1a5035493da2eec97b14225394ce51495

## Full profile inventory

The generic LOS 17.1 task_profiles.json defines 32 profiles and 10 attributes.
The seven profiles that directly refer to schedtune are:

- HighEnergySaving
- NormalPerformance
- HighPerformance
- MaxPerformance
- RealtimePerformance
- CpuPolicySpread
- CpuPolicyPack

The other profiles use cpuset, blkio, memory, timer slack, or SetClamps.

## Important SetClamps clarification

In the exact LOS 17.1 task_profiles.cpp implementation, both
SetClampsAction::ExecuteForProcess() and ExecuteForTask() contain a TODO
stating that the action is unsupported until the kernel supports util_clamp;
they log a warning and return false.

Therefore PerfBoost and PerfClamp are not proof that the SM-T536 kernel must
provide util_clamp for the generic LOS 17.1 userspace to start. Their
performance-clamp actions will not work with this implementation unless
kernel support is separately added. Do not count this as a newly discovered
fatal boot blocker; record it as a known unsupported performance feature.

## schedtune override strategy

The exact LOS 17.1 TaskProfiles constructor loads /etc/task_profiles.json
first and /vendor/etc/task_profiles.json second. During Load(), a later
profile with an identical name replaces the earlier profile. Attributes,
however, are not replaced if already defined.

A vendor file can therefore override the seven named schedtune profiles with
empty Actions arrays, avoiding attempts to join the missing schedtune
controller or set the missing STunePreferIdle attribute. This is a candidate
compatibility workaround, not yet implemented or runtime-tested. It disables
those seven schedtune-specific behaviors; it does not recreate their
performance effects.

Before adoption, verify the exact vendor/system file installation paths,
init mount layout, SELinux labels and policies, and all framework callers.
Retain cpuset, memory and blkio profiles unchanged. Confirm the generated
kernel has CPUSETS, MEMCG and BLK_CGROUP enabled.

## Status

This is source-level compatibility analysis only. No ROM or device was
modified, and no boot/runtime behavior is claimed.
