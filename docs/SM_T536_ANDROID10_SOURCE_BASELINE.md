# Android 10 source baseline — LineageOS 17.1 candidate

Date checked: 2026-12-22  
Purpose: record an immutable manifest-repository snapshot for the SM-T536 Android 10 port. This is a source-baseline identification step, not a completed source sync or a build.

## Manifest repository snapshot

- Repository: `LineageOS/android`
- Branch observed: `lineage-17.1`
- Branch head commit at check time: `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`
- Committer date: 2026-04-08T19:25:21Z
- Commit message: `Track our own forks for 2025-03 ASB patching`
- `default.xml` blob SHA at that commit: `9b7c9e24cd7de730302193856503bd020893a23d`
- AOSP remote baseline in that manifest: `refs/tags/android-10.0.0_r41`
- Default LineageOS project revision in `default.xml`: `refs/heads/lineage-17.1`

The manifest commit is a stable reference for the manifest definition. It does **not** by itself freeze every project revision: most LineageOS projects in `default.xml` still refer to the branch name `refs/heads/lineage-17.1`.

## Reproducibility boundary

A full source baseline is not yet locked. The next source-control step, once a suitable host with sufficient storage is available, is to initialize from this exact manifest commit, sync the declared projects, and export a resolved manifest using repo's revision-locking option (for example, `repo manifest -r`). That resolved manifest must be retained with the build logs and toolchain/container versions.

Do not label the Android 10 source as fully pinned until the resolved project SHAs are captured. The project has not performed a full LineageOS source sync, created a local manifest, or run a lunch/build from this baseline.

## SM-T536 applicability

This is the chosen Android 10 framework candidate only. It does not provide an SM-T536 device tree, proprietary vendor binaries, PIT/partition geometry, bootloader recipe, or working hardware support. The device-specific gates in the master investigation closure remain mandatory. No unrelated device tree or vendor blob is approved by identifying this source baseline.

## Status

- Manifest snapshot identified and recorded: **complete**.
- Resolved project-SHA manifest: **not started**.
- Full source sync: **not started**.
- Reproducible host build environment: **not pinned**.
- SM-T536 full ROM build: **not started**.


## Exact manifest-definition audit — 2026-12-23

The raw `default.xml` was fetched from the exact recorded manifest commit `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56` and parsed without changing it.

- Manifest file SHA-1 (Git blob): `9b7c9e24cd7de730302193856503bd020893a23d` (matches the recorded value).
- XML project entries: **652**.
- Default remote revision: `refs/heads/lineage-17.1` (a moving branch reference).
- AOSP remote revision: `refs/tags/android-10.0.0_r41`.
- Only two project entries carry their own explicit `revision` attribute; the remaining projects inherit the default LineageOS branch revision unless overridden by manifest mechanics.

This confirms that the manifest repository commit is pinned, but the 652-project source checkout is not yet a reproducible immutable source baseline. Do not call the source tree pinned until a full sync has succeeded and `repo manifest -r` (or equivalent resolved project-SHA export) has been retained and reviewed. No source sync, local manifest, host build environment or Android ROM build was performed in this audit.
