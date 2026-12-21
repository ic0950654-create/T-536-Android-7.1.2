# LineageOS 17.1 schedtune compatibility and vendor override investigation

Date: 2026-12-21

## Findings

Inspected exact `LineageOS/android_system_core` branch `lineage-17.1`.

- `libprocessgroup/task_profiles.cpp` loads `/etc/task_profiles.json`
  first, then loads `/vendor/etc/task_profiles.json` if present.
- In `TaskProfiles::Load()`, profile names are assigned into
  `profiles_[profile_name]`; a later vendor definition therefore replaces
  a system profile with the same name.
- Attributes behave differently: an existing attribute name is not replaced;
  the code logs a warning and keeps the first definition.
- When a referenced controller is absent, the loader logs a warning and
  skips the affected attribute or JoinCgroup action instead of failing the
  entire JSON load.
- The generic LOS 17.1 `task_profiles.json` contains schedtune attributes
  and schedtune actions, including the named `STuneBoost` and
  `STunePreferIdle` profiles, plus inline schedtune actions in composite
  profiles.

## Implication for SM-T536

The pinned SM-T536 kernel tree has no schedtune implementation. A device
vendor `/vendor/etc/task_profiles.json` can potentially override named
system profiles, because vendor profiles are loaded later and replace
matching profile names. However, every generic composite profile that embeds
schedtune actions inline must also be overridden in full, otherwise those
actions remain in use (they will be skipped with missing-controller warnings,
but may leave performance behavior different from intended).

A device-specific override is therefore a possible compatibility route,
but it must be carefully derived from the exact LOS 17.1 profile file and
validated. It is not yet implemented, and it must not be described as a
complete fix.

## Next steps

1. Finish the CI cgroup build probe enabling CPUSETS, MEMCG and BLK_CGROUP.
2. Verify the resulting `.config` and Image.gz artifact.
3. Generate a device-specific vendor task_profiles override only after
   enumerating every profile containing schedtune actions and preserving
   supported cpuset, memory and blkio actions.
4. Separately verify cgroup mount definitions and vendor init scripts.
