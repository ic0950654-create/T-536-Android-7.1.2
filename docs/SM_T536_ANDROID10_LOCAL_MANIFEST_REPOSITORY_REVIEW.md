# SM-T536 Android 10 — Target Local Manifest Repository Review

Date: 2026-12-22
Target: Samsung SM-T536 / matisse10wifikx / Exynos7870
Intended base: Android 10 / LineageOS 17.1 candidate

## Decision

**No final target local manifest is approved yet.** The exact-device kernel source is pinned and suitable as a kernel-source candidate. A newly discovered public SM-T536 Android device tree is explicitly LineageOS 22.1, not 17.1, and is therefore excluded from the Android 10 local manifest. No vendor repository is approved.

## Repository candidates

| Repository | Exact immutable revision | Assessment for Android 10 / LOS 17.1 |
|---|---|---|
| `moooonje/matisse10wifikx_kernel` | `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` (2022-04-26, commit subject `T536KXU1AQF1`) | Exact-device Linux 3.18.14 source already pinned and kernel-only build passed. Candidate for local manifest kernel project only; Android 10 integration and module ABI remain unproven. |
| `ancalina/android_device_samsung_matisse10wifikx` | `9c9a322075664b8ae03edec4c65c00374708f5a4` (2026-07-25) | Explicit README says LineageOS 22.1. Its manifest, HIDL versions, product config and dependency set target a newer Android base. Do not add to LOS 17.1 local manifest or transplant its config. Reference material only, subject to separate source review. |
| `ancalina/android_manifest_matisse10wifikx` | `69c346767227e40de61fc45055dacd24adf32043` (2026-07-25) | README explicitly requires a LineageOS 22.1 checkout and carries patches for system/core, frameworks/base, LatinIME and Trebuchet. Not an Android 10 manifest. Excluded from LOS 17.1. |
| `ancalina/twrp_device_samsung_matisse10wifikx` | Not pinned in this review | README describes a T536 customization/repack based on T580 upstream recovery sources, not a clean Android 10 device tree. Not a ROM local-manifest dependency. |
| `android_vendor_samsung_matisse10wifikx` | None found/approved | No exact, complete, provenance-verified vendor repository approved. Extract from the exact AVG5 stock image only after the vendor extraction plan and legal/provenance checks. |

## Important compatibility finding

The exact-codename device tree is useful new evidence that a public T536 tree exists, but it is specifically an Android 15 / LineageOS 22.1 tree. Its manifest advertises newer HIDL interfaces (for example audio 5.0, camera provider 2.4, graphics composer 2.1, sensors 1.0, power 1.0). This is not evidence that those choices or its product inheritance are compatible with Android 10 / LineageOS 17.1. Do not downgrade by simply changing the branch label.

The LineageOS 17.1 universal7870-common trees found during repository search are generic Exynos7870 references for other device families, not an exact T536 tree. They may be examined for isolated shared SoC patterns, but must not be added as dependencies without proving each required file/API against the T536 kernel and Android 10 base.

## Local-manifest disposition

- Kernel project: eligible as a pinned source candidate:
  `<project name="moooonje/matisse10wifikx_kernel" path="kernel/samsung/matisse10wifikx" remote="github" revision="0b788fd1dbe22efd0e6b72cceae503dae53cc92b" />`
  This is a candidate record only; no local manifest was activated and no sync was run.
- Device project: do not point to the LineageOS 22.1 tree. The existing SM-T536 project repository contains inactive scaffold templates; keep those templates in the project repo until their Android 10 product integration is reviewed and implemented.
- Vendor project: none. The proprietary payload remains incomplete/quarantined.
- Additional dependencies: none approved from the newer tree's `lineage.dependencies`; its hardware/samsung and devicesettings dependencies are not automatically proven necessary for the Android 10 scaffold.

## Remaining proof items

1. Review the current SM-T536 scaffold files against the pinned LOS 17.1 base and identify actual source imports before creating a local device project.
2. Confirm the kernel repository path expected by the build tree and preserve the pinned SHA; then test the Android 10 kernel integration without device operations.
3. Complete exact AVG5 proprietary extraction inventory and provenance before creating a vendor project.
4. Only after those reviews, create the local manifest and later export the fully resolved `repo manifest -r` lock from a real synchronized checkout.

## Safety / claims

No source project was synced, no local manifest was activated, no product configuration was changed, no Android ROM was built, and no tablet-side operation was performed. The project remains **NOT BUILDABLE / NOT FLASHABLE**.

## Evidence links

- Exact-device kernel pinned commit: https://github.com/moooonje/matisse10wifikx_kernel/commit/0b788fd1dbe22efd0e6b72cceae503dae53cc92b
- Public T536 Android device tree README: https://github.com/ancalina/android_device_samsung_matisse10wifikx
- Public T536 Android 22.1 patch manifest README: https://github.com/ancalina/android_manifest_matisse10wifikx
- Public T536 recovery customization: https://github.com/ancalina/twrp_device_samsung_matisse10wifikx
- Previous manifest pinning audit: docs/SM_T536_ANDROID10_LINEAGE_MANIFEST_PINNING_AUDIT.md
- Master closure matrix: docs/SM_T536_ANDROID10_MASTER_INVESTIGATION_CLOSURE.md
