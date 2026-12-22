# LineageOS 17.1 source pinning — SM-T536

Status: **PARTIAL — source manifest snapshot identified; resolved per-project SHA lock not yet generated.**

## Verified immutable inputs

- Manifest repository: `LineageOS/android`
- Root manifest commit: `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`
- Root `default.xml` blob at that commit: `9b7c9e24cd7de730302193856503bd020893a23d`
- Included `snippets/lineage.xml` blob at the same commit: `0cc92dd190f81d7f3104ca54406c1867c5f083f5`
- Root manifest contains 652 project declarations and includes one LineageOS snippet.
- The included snippet contains 149 project declarations. Combined manifest declaration count: 801.
- The default remote revision is `refs/heads/lineage-17.1`; project-level overrides include additional branch names such as `main`, `master`, CAF branch names, and a small number of fixed revisions.
- The root manifest also declares AOSP remote default revision `refs/tags/android-10.0.0_r41`.
- Therefore the immutable root-manifest commit alone does **not** freeze all project source revisions. The manifest has moving branch references.

## Why the full lock is still open

A correct resolved lock must capture the checked-out 40-character commit SHA for every project after the manifest is initialized and all intended projects have synced. Replacing branch names with guesses or today's branch heads would not reproduce the historical source snapshot and is not acceptable.

The current Windows 10 32-bit PC is not a suitable Android 10 full-build host. The project has not yet provisioned its planned x86_64 Linux build environment, and a full source sync has not been run. Consequently no per-project SHA lock is claimed.

## Lock-generation procedure

On the eventual x86_64 Linux build host:

1. Initialize from the exact root manifest commit above, not the moving branch:
   `repo init -u https://github.com/LineageOS/android.git -b c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`
2. Apply the project-approved local manifest only after its contents are reviewed and pinned. Do not add unverified T536 device/vendor projects.
3. Sync all manifest projects successfully, including non-default groups if they are part of the intended build:
   `repo sync --all -c -j4`
4. From the source checkout root, run:
   `bash tools/resolve-los17-manifest.sh docs/lineage-17.1-resolved-manifest.xml`
   (Copy this repository's script into the Android source checkout first.)
5. Commit the generated resolved manifest and record the source checkout date, repo tool version, local-manifest commit(s), and any sync failures. The script rejects any project whose revision is not a full 40-character SHA.

Do not call the lock complete until the script reports success and the resulting XML is committed. Keep the original root manifest commit and local manifest commits alongside the resolved lock.

## Build-readiness consequence

This resolves the exact manifest structure and creates a repeatable lock-generation procedure, but it does not produce the resolved SHA lock, sync Android sources, provision the host, or build a ROM. The T536 project remains **NOT BUILDABLE / NOT FLASHABLE** until the separate PIT, exact vendor payload, board-revision, implementation, and safe restore gates are satisfied.


## Tool validation

- The committed shell script passed a local `bash -n` syntax check.
- Functional validation against a real 801-project checkout remains pending; no Android source checkout exists in the current environment, so no resolved lockfile is claimed.
