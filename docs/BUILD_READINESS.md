# Build readiness tracker

Last updated: 2026-12-21

## Current state
- Documentation: prepared.
- Kernel candidate: located, source-reviewed at a basic level; not built.
- Device tree: non-buildable templates only.
- Vendor blobs: none collected or approved.
- Boot image parameters: unknown.
- Partition map: unknown.
- Stock restore package: not verified in this repository.
- ROM ZIP / boot image: not built.

## Build gates
| Gate | Required evidence | Status |
| --- | --- | --- |
| Exact identity | SM-T536 and matisse10wifikx confirmed on device | Pending |
| Stock baseline | Exact firmware build and fingerprint | Pending |
| Architecture | Stock ABI properties and vendor ELF classes | Pending |
| Boot format | Header, page size, offsets, DTB arrangement | Pending |
| Partitions | Exact names, sizes, filesystem types | Pending |
| Kernel | Source/config/toolchain match and successful host build | Pending |
| Device tree | Complete Android 7.1.2 product and board config | Pending |
| Vendor | Compatible HALs/blobs with provenance and license | Pending |
| Recovery | Verified stock restore path | Pending |
| ROM | Reproducible host build and artifact validation | Blocked |

## Release rule
Do not publish or install a flashable artifact until every required gate is passed. Never treat a successful compile as proof that the tablet will boot or that its hardware will work.

## Community availability cross-check
- [x] Checked current Galaxy Tab 4 community firmware index: Android 7.1.2 packages are listed for SM-T530/SM-T531, not SM-T536.
- [x] Checked a January 2026 SM-T536 discussion: community moderator reports no unofficial ROM for the Korean Exynos SM-T536 and warns against using global Snapdragon-model builds.
- Result: confirms there is no verified prebuilt SM-T536 Android 7.1.2 package in the reviewed sources. A device-specific port remains research/build work, not an install-ready download.
