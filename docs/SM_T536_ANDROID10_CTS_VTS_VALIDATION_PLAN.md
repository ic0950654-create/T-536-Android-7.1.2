# SM-T536 Android 10 CTS / VTS validation plan

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos 7870 / AVG5 baseline
Status: planning only. No ROM, device-side tests, ADB commands, factory reset, or flashing performed.

## Purpose and limits

This document defines a future validation sequence for an Android 10 candidate. It is not evidence that this tablet currently boots Android 10 or passes compatibility tests. CTS/VTS must only be attempted after a reproducible candidate build exists and an adult-supervised, recoverable test setup is available.

## Android 10 compatibility requirements

The Android 10 Compatibility Definition Document (CDD) requires a device implementation claiming Android compatibility to pass the applicable CTS tests using final shipping software. It also requires applicable CTS Verifier cases to execute correctly, including tests for hardware actually present. The CDD further requires a system-software update mechanism that can replace the full software without wiping user data.

This project is an unofficial device port. Passing selected tests does not itself grant Google certification, GMS licensing, Play Protect certification, or permission to claim official Android compatibility.

## Test suite roles

| Suite | What it checks | Project use |
|---|---|---|
| CTS | Framework/API and app-facing compatibility | Run on a stable, booting candidate from a host; retain complete Tradefed results and failures. |
| CTS Verifier | Human-operated tests for functions such as sensors and other hardware | Run only applicable cases after basic stability; record unsupported/absent hardware separately from failures. |
| VTS | Vendor interface, HAL and native-system/kernel-facing validation | Run after VINTF, HAL service declarations, kernel interface and vendor integration exist. |
| Platform/unit tests | Focused framework/native regression checks during development | Prefer these earlier than full CTS where they can isolate a change. |

## Device-specific test groups to plan

These are test categories, not claims that the hardware or software is already validated.

1. Boot and framework: repeated cold boot/reboot, framework startup, package manager, ART/zygote32, system_server stability, crash and ANR review.
2. Display/input: 1280x800 panel, touch, rotation/orientation policy, on-screen navigation, suspend/resume and brightness controls.
3. Connectivity: Wi-Fi association/reconnect and data transfer; Bluetooth only after its exact AVG5 transport/firmware path is established; USB data/MTP only after gadget mode is identified.
4. Audio: playback, volume, routing, suspend/resume and audio policy; microphone/input only if supported and retained.
5. Sensors/power: accelerometer and any other sensors proven present; battery/charging reporting, thermal reporting, suspend and wake behavior.
6. Storage/media: internal storage, microSD insertion/removal, permissions, media playback and supported codecs; encryption/adoptable storage only if separately validated.
7. Security/update: verified boot state and security reporting; signed recovery update and data-preservation behavior only after the recovery/partition strategy is proven.
8. Stability/performance: memory pressure, app install/uninstall, long-running idle, thermal load and repeated sleep/wake cycles.

Camera is low priority per project scope, but CDD/CTS Verifier cases for any camera hardware the tablet possesses remain applicable if compatibility is claimed. Do not disable or remove camera components merely to avoid tests.

## Ordered validation gates

- Gate 0 — Build provenance: reproducible source manifest, toolchain/container, build logs, image hashes and exact target identity recorded.
- Gate 1 — Offline artifact checks: image/header/DTB consistency, partition-size fit once exact PIT geometry is available, ELF/dependency closure, VINTF consistency, SELinux policy checks and package/signature checks.
- Gate 2 — Controlled first boot: only after a verified full stock restore route and adult-supervised recovery plan exist. Capture boot logs and stop on boot loops, overheating, abnormal charging or unexpected partition behavior.
- Gate 3 — Basic function: display/touch, Wi-Fi, audio, storage, battery/thermal and suspend/resume.
- Gate 4 — VTS and targeted platform tests: only after vendor services and kernel interfaces are integrated.
- Gate 5 — CTS and CTS Verifier: use the Android 10 test packages appropriate to the final Android 10 build and supported ABI(s); preserve complete results and resolve failures.
- Gate 6 — Release decision: no compatibility claim or release until all required gates and applicable CDD requirements are satisfied.

## Current project blockers

The project is not at Gate 0. The full Android 10 source tree and pinned build host are absent; active device configuration and vendor tree are not implemented; VINTF/SELinux integration is not complete; exact AVG5 PIT geometry and complete proprietary payload closure are missing; no Android 10 system image or ROM package has been built. Therefore CTS, CTS Verifier and VTS cannot currently be meaningfully run on this target.

## Safety and non-actions

No new ADB commands are proposed. Do not factory-reset the tablet for CTS preparation. CTS setup instructions can include a factory reset and can erase user data; this project must not follow those steps without an adult and a verified backup/restore plan. No tablet-side action, flashing, repartitioning, wipe or test execution was performed for this document.

## Public references

- Android 10 CDD, especially sections 10 (software compatibility testing) and 11 (updatable software): https://source.android.com/docs/compatibility/10/android-10-cdd
- Android platform testing overview: https://source.android.com/docs/core/tests
- CTS overview: https://source.android.com/docs/compatibility/cts
- VTS for Android 10 and lower: https://source.android.com/docs/core/tests/vts/index10
- CTS setup for Android 10 and lower: https://source.android.com/docs/compatibility/cts/setup-older
