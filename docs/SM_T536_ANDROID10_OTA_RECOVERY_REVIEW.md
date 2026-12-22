# SM-T536 Android 10 OTA / recovery update architecture review

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos 7870 / KOO AVG5
Scope: static AOSP architecture and project-evidence review only. No recovery or OTA image was built or installed.

## AOSP Android 10 update models

Android supports non-A/B recovery-based updates and A/B update_engine-based updates. A/B requires duplicated slot partitions, bootloader slot selection/retry/success behavior, slot-aware fstab entries and a boot-control implementation. A/B devices generally do not need a separate recovery or cache partition; recovery ramdisk is carried in boot. Non-A/B updates apply from recovery and require a recovery image capable of safely writing the target partitions. Android 10 CDD says A/B support is recommended, while Wi-Fi-capable devices must support OTA download followed by offline update via reboot; update packages must be signed and verified against a public key stored on-device.

## Exact SM-T536 evidence and decision boundary

The retained project evidence describes the target as an Android 6.0.1-era device and records stock boot.img extraction, but the exact AVG5 PIT geometry, recovery partition capacity and a verified recovery.img are still unavailable. No evidence establishes duplicated _a/_b partitions, slot metadata, boot-control HAL or bootloader slot-selection semantics. Therefore A/B or Virtual A/B must not be enabled or inferred. Virtual A/B is not a shortcut around missing slot/bootloader support.

A legacy non-A/B recovery-based update is the provisional architecture candidate for investigation because it avoids inventing dual-slot partitions, but it is NOT yet approved or build-ready. It depends on proving the actual recovery partition and size from the exact PIT, preserving a trusted stock restore route, validating Samsung boot/recovery image packaging and bootloader recovery entry, and implementing a compatible recovery that can verify signed packages and safely update only verified partitions.

## Required gates before any OTA package

- Obtain and parse the exact trusted AVG5 PIT read-only; confirm BOOT, RECOVERY, SYSTEM, USERDATA, CACHE and MISC geometry and image-fit constraints.
- Obtain/verify the exact stock recovery image and preserve a trusted full restore set.
- Confirm bootloader recovery-entry behavior and the misc bootloader-message protocol from exact-device evidence; do not assume AOSP defaults match Samsung behavior.
- Build and validate recovery independently before packaging an OTA; confirm filesystem, crypto, mount, SELinux and block-device behavior.
- Define signed full/block OTA generation and on-device signature verification using a public key embedded in the trusted system/recovery path. Never disable signature verification.
- Verify data preservation, interruption/failure handling, rollback/recovery behavior and package compatibility in a controlled test environment before distribution.
- Do not add AB_OTA_UPDATER, AB_OTA_PARTITIONS, update_engine, boot_control HAL, slot suffixes, dynamic partitions or Virtual A/B metadata without proving the corresponding partition and bootloader architecture.

## Result

Architecture review completed; actual recovery image, OTA package, signing configuration, update client and runtime installation remain unimplemented. No OTA, recovery, PIT, partition, bootloader or device operation was performed. The project is not flash-ready.

## References

- AOSP OTA overview: https://source.android.com/docs/core/ota
- AOSP bootloader OTA requirements: https://source.android.com/docs/core/architecture/bootloader/updating
- AOSP A/B implementation: https://source.android.com/docs/core/ota/ab/ab_implement
- Android 10 CDD OTA requirements: https://source.android.com/docs/compatibility/10/android-10-cdd.pdf
