# Samsung Galaxy Tab 4 Advanced (SM-T536) — Android 7.1.2 Port

> **Status: research and preparation only. No installable ROM is available yet.**

This repository is separate from the LCH OS project. Its goal is to investigate a device-specific Android 7.1.2 Nougat port for the Samsung Galaxy Tab 4 Advanced **SM-T536**.

## Target device

- Model: Samsung Galaxy Tab 4 Advanced (SM-T536)
- Device codename: `matisse10wifikx`
- Known stock firmware: `T536KXU1AVG5`
- Stock Android version: Android 6.0.1
- Target Android version: Android 7.1.2 Nougat
- Candidate base: LineageOS 14.1 (must be verified for this exact device)

## Important safety notice

- Builds for SM-T530, SM-T531, SM-T535, or other Galaxy Tab 4 variants are **not interchangeable** with SM-T536.
- Do not flash images, recoveries, kernels, or ROM ZIPs unless they are verified for the exact SM-T536 hardware and boot chain.
- Preserve a complete, verified stock-firmware recovery path before any device testing.
- Never attempt to bypass FRP, secure download protections, or account locks.
- Initial work in this repository is documentation and source validation; it does not authorize flashing.

## Project status

- [x] Create a separate repository for the Android upgrade project
- [ ] Verify exact-device source trees and their history
- [ ] Identify and validate required stock vendor blobs
- [ ] Prepare an Android 7.1.2-compatible device configuration
- [ ] Audit kernel compatibility and required device drivers
- [ ] Build and run static checks on a development computer
- [ ] Review recovery and rollback procedures with an experienced adult
- [ ] Only then consider controlled device testing

## Planned repository layout

```
.
├── README.md
├── docs/
│   ├── DEVICE_INFO.md
│   ├── COMPATIBILITY.md
│   ├── BUILD_PLAN.md
│   └── TEST_PLAN.md
├── device/
│   └── samsung/
│       └── matisse10wifikx/
├── kernel/
│   └── samsung/
│       └── exynos7870/
├── vendor/
│   └── samsung/
│       └── matisse10wifikx/
└── patches/
```

Directories for device, kernel, and vendor sources will be populated only after their compatibility and licensing are checked.

## Contribution rule

Every source, patch, and binary must record its origin, exact device compatibility, license, and verification status. Unverified files must be clearly marked and must not be presented as flashable.
