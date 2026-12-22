# SM-T536 Android 10 Device-Tree Scaffold Review

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos7870
Base candidate: Android 10 / LineageOS 17.1

## Scope checked

Reviewed the latest master closure matrix, BUILD_READINESS, local-manifest repository review, device-tree draft status, and the actual research templates under `device/samsung/matisse10wifikx/`. No already-closed hardware, Wi-Fi wiring, kernel baseline, or boot-image research was repeated.

## File-by-file findings

| File | Current content | Decision |
|---|---|---|
| `BoardConfig.mk.template` | Device identity and evidence notes; architecture, board platform, boot arguments, DTB tooling, partition sizes and vendor layout deliberately unset | Keep as template. Do not activate until ABI, PIT, boot packager and LOS17.1 build semantics are proven. |
| `device.mk.template` | Explicit placeholder; no product packages/blobs | Correctly empty. Do not add guessed T530/T580/T536 Android 15 packages. |
| `lineage_matisse10wifikx.mk.template` | Product identity variables only; inherited makefiles, packages and manufacturer unresolved | Identity is a draft, not an active product. Keep extension and no registration. |
| `AndroidProducts.mk.template` | Product registration commented out | Correctly inactive. |
| `fstab.samsungexynos7870.template` | Verified stock Android 6 mount facts only, all commented; Android 10 first-stage, AVB and encryption unresolved | Correctly non-active. Do not reuse stock `verify` or `encryptable=footer` blindly. |
| `init.matisse10wifikx.rc.template` | Comment-only stock behavior evidence and migration TODOs; no active actions/services | Correctly non-active. Android 6 init must not be bulk-copied. |
| `proprietary-files.txt.template` | Empty inventory with evidence requirements | Correctly empty; exact AVG5 payload/extraction and redistribution checks remain blocked. |
| `sepolicy/README.md` | Preparation guidance only; no policy rules | Correctly non-active; enforcing policy implementation remains not started. |
| `overlay/README.md` | Preparation guidance only; no guessed resource overlays | Correctly non-active. Portrait-first UI preference can be implemented later after framework resource names and panel configuration are verified. |

## Corrections made

The device-tree README previously stated that the stock HWC1.5 version was known. The master closure matrix and retained exact API audit say only the HWC1 family is established; the exact composer `hw_device_t.version` is not conclusively decoded. Updated the README to remove the overclaim and accurately preserve this uncertainty.

Commit: `f19071bb639dba916d6dcd0e7b3b867b9650239a`.

## Key architectural conclusion

The scaffold is intentionally conservative and should remain inactive. There is no evidence-based path to turn it into a buildable LOS 17.1 product simply by renaming templates:
- exact AVG5 PIT and partition capacities are missing;
- Android 10 first-stage mount / boot / AVB / encryption strategy is unresolved;
- full exact AVG5 proprietary payload and Android 10 HAL compatibility are incomplete;
- 32-bit primary vs mixed ABI decision is not finalized;
- exact composer device version and graphics/ION/Mali closure remain incomplete;
- no target VINTF implementation or enforcing SELinux policy exists;
- Android 10 kernel integration and module ABI are not complete;
- board revision / DTB selection remains unproven.

The public exact-codename Android 15 tree remains reference-only. Its newer manifest, HIDL declarations, product inheritance, partition values and vendor dependencies are not imported.

## Next safe implementation gate

Do not activate product files. The next implementation-adjacent task should be a host-only, source-backed Android 10 build-system compatibility matrix for the current templates: verify each intended variable/file name against the pinned LineageOS 17.1 source commit and mark values as supported, unsupported, or requiring target evidence. This can validate syntax/semantics without guessing hardware values or running a full ROM build.

## Safety and build status

No source tree was synced, no active build configuration was created, no ROM/boot/recovery image was built, and no tablet operation was performed. Status remains **NOT BUILDABLE / NOT FLASHABLE**.
