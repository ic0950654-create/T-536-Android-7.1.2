# SM-T536 Android 10 — LineageOS 17.1 Manifest Pinning Audit

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Android 10 / LineageOS 17.1 candidate.

## Result

**PARTIAL — upstream manifest snapshot identified; resolved source-project revisions and target local manifest are not pinned.**

The previously recorded manifest snapshot is verified:
- Repository: LineageOS/android
- Branch: lineage-17.1
- Commit: c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56
- Commit date: 2026-04-08T19:25:21Z
- Commit subject: Track our own forks for 2025-03 ASB patching

The commit is the current tip returned for the lineage-17.1 branch at audit time. The root manifest at this commit declares:
- AOSP remote default revision: refs/tags/android-10.0.0_r41
- LineageOS default revision: refs/heads/lineage-17.1
- sync-c=true and sync-j=4
- An included snippets/lineage.xml file.

## Critical reproducibility distinction

Pinning the manifest repository commit does **not** pin every project revision.

The root manifest's default LineageOS revision is a branch name (lineage-17.1). The included LineageOS additions also contain explicit moving refs such as main and master for selected projects. A repo sync against these branch refs resolves the branch tips at sync time. The root manifest commit alone therefore cannot recreate an identical full source checkout indefinitely.

The correct final source lock must be generated from the actual resolved checkout, using the repo manifest revision-pinned output (commonly `repo manifest -r`) and preserving that complete XML as a build input. That output must include every project path, remote, and resolved commit SHA, including local device/kernel/vendor projects. Do not invent SHAs or hand-convert moving branch names into guessed commit IDs.

## Target-specific manifest status

No target-specific local manifest has yet been approved as a final source lock. The exact-device device-tree and kernel references previously researched are useful candidates, but their presence in a local manifest is not equivalent to proving Android 10 build compatibility. Vendor blobs are incomplete and quarantined; do not add a speculative vendor project or substitute another model's proprietary tree.

Before source sync can be called reproducible:
1. Confirm the intended LineageOS/android manifest commit (currently verified above).
2. Create a reviewed local manifest for the exact SM-T536 device tree, exact kernel tree, and only proven required dependencies.
3. Record each local project's immutable commit SHA and validate path/repository uniqueness.
4. Complete the source sync in the pinned host environment.
5. Export the fully resolved manifest with every project revision SHA and archive it with the build metadata.
6. Verify that a clean checkout using that resolved manifest produces the same project revision set.

## Explicit exclusions

- Do not use a current LineageOS branch tip as a permanent pin.
- Do not treat the manifest repository commit as a complete source lock.
- Do not use SM-T580/other Exynos device trees or vendor blobs as drop-in T536 sources.
- Do not claim source sync or ROM build completion.
- No tablet commands, unlock, flash, recovery or device test were performed.

## Evidence references

- Root manifest at pinned commit: https://github.com/LineageOS/android/blob/c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56/default.xml
- Included LineageOS manifest additions: https://github.com/LineageOS/android/blob/c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56/snippets/lineage.xml
- Manifest commit metadata: https://github.com/LineageOS/android/commit/c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56
- Project master closure matrix: docs/SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md
- Host environment baseline: docs/SM_T536_ANDROID10_HOST_BUILD_ENVIRONMENT.md
