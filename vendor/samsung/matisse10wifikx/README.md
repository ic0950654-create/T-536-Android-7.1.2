# SM-T536 vendor files

Target: Samsung Galaxy Tab 4 Advanced (SM-T536 / `matisse10wifikx`)
Android target: Android 10 (LineageOS 17.1 investigation baseline)
Stock extraction baseline: `T536KXU1AVG5` (Android 6.0.1, KOO)

## Current status: NOT READY — NO APPROVED VENDOR SET

No proprietary vendor binaries are included in this repository. The vendor directory currently contains this documentation only; it is not a populated Android 10 vendor tree and cannot satisfy a ROM build.

Before approving any extracted component:
- identify the exact source firmware and build number;
- record source path, file size and SHA-256;
- inspect ELF architecture, SONAME and shared-library dependencies;
- map each HAL to the Android 10 interface/version and VINTF declaration;
- verify kernel-module ABI, firmware/calibration pairing and device-specific provisioning;
- confirm redistribution rights and do not publish proprietary files without permission;
- reject files from T530/T531/T535 or other variants unless independently proven identical and compatible.

AVG5 system/ramdisk audits provide useful exact-device evidence, but they are not yet a complete, approved Android 10 vendor payload set. In particular WLAN CLD, graphics, audio, sensors, Keymaster/Gatekeeper/Trustonic and encryption dependencies remain subject to compatibility review.

Do not create placeholder binaries, copy foreign-device blobs, or mark the vendor set complete based on filenames alone.


## AVG5 dependency artifact status — 2026-12-22

The latest preserved CI artifact contains text-only file/hash/ELF metadata, not proprietary binary payloads. The repository still has no approved populated proprietary vendor set. A focused triage maps the seven candidate unresolved DT_NEEDED basenames to exact referrer paths and separates FLP/IZat, SAIV vision, face-detection and SmartManager JNI feature groups; see `docs/SM_T536_ANDROID10_AVG5_DEPENDENCY_GAP_TRIAGE.md`. These are candidate gaps only because the audit's `find -type f` inventory omits symlink paths/targets and no Android 10 namespace/runtime test exists. No vendor files were copied or approved.
