# SM-T536 Android 10 — Vibrator/Haptics Source Audit

Date: 2026-12-22  
Target: SM-T536 / matisse10wifikx  
Kernel source: `moooonje/matisse10wifikx_kernel`, pinned commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`

## Result

**CLOSED (available DTS/defconfig source research). Physical vibrator presence and Android 10 support remain unproven.**

## Evidence checked

The four exact-device Korean board DTS files (`exynos7870-matisse10wifi_kor_open_00.dts` through `_03.dts`) and shared `exynos7870-matisse10wifi_common.dtsi` were searched for vibrator, haptic, motor, timed-output, and PWM/GPIO vibrator declarations. No such device node or actuator declaration was found.

The pinned `matisse10wifi_00_defconfig` explicitly disables:
- `CONFIG_INPUT_DRV260X_HAPTICS`
- `CONFIG_INPUT_DRV2667_HAPTICS`
- `CONFIG_ANDROID_TIMED_OUTPUT`

No target-specific haptic controller or vibrator driver binding was established from the reviewed source.

## Android 10 integration implication

- The previously observed generic Android vibrator module is not proof of a physical actuator or a working device-specific backend.
- Do not enable a generic timed-output or GPIO vibrator provider based on assumptions.
- Keep vibrator capability disabled or unadvertised in the provisional product until exact AVG5 hardware/service evidence identifies an actuator and control path.
- A physical hardware inspection/runtime test would be needed to establish whether this tablet variant contains an actuator; none was performed.

## Scope and safety

No kernel config, DTS, HAL, product, VINTF, init or SELinux files were changed. No build, flash or device test was performed.
