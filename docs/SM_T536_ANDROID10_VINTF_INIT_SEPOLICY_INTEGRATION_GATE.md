# SM-T536 Android 10 integration gate: VINTF, init and SELinux

Date: 2026-12-23  
Target: Samsung Galaxy Tab 4 SM-T536 / `matisse10wifikx` / Exynos7870  
Baseline: Android 6.0.1 AVG5 (KOO)  
Target: Android 10 / LineageOS 17.1 candidate

## Status

**RESEARCH / PREPARATION ONLY — NOT BUILDABLE, NOT FLASHABLE.**

This document records integration constraints. It does not activate device-tree templates or claim a working HAL, service, policy, ROM, recovery or boot image.

## 1. VINTF architecture

Android 10 uses VINTF device/framework manifests and compatibility matrices. The pairs must agree; checks occur during build, OTA package generation, boot and VTS. A manifest entry only declares a HAL service contract. It does not convert a legacy `hw_get_module` HAL into a HIDL service, provide missing vendor binaries, or prove runtime registration.

Android 10 supports VINTF manifest fragments attached to installed HAL service modules. The fragment, service binary/package, HIDL interface version, instance name, init service declaration and SELinux service labels must be treated as one integration unit.

### T536-specific constraints

- Existing HAL/VINTF dependency matrix is research only. Exact AVG5 module APIs, symbols, dependency closure and Android 10-compatible service choices remain incomplete.
- No target `manifest.xml`, compatibility matrix, service fragment or approved HAL service package exists in the active tree.
- Do not copy a manifest from the newer exact-device tree, T580, goldfish, or another vendor. Do not list every researched HAL as though it exists.
- Do not set `DEVICE_MANIFEST_FILE`, `DEVICE_MATRIX_FILE`, `PRODUCT_ENFORCE_VINTF_MANIFEST` or service `vintf_fragments` until the service set is real and selected.
- Do not assume `target-level="4"` solely because Android 10 introduced FCM level 4. This product launched with Android 6.0.1. AOSP permits an old-device vendor upgrade to increment its target FCM only after implementing all required HAL versions and removing deprecated interfaces. The correct target FCM level remains undecided pending the final HAL set and exact Android 10 branch.
- Once source and services are pinned, generate/validate manifests with `assemble_vintf`, run `checkvintf` / `check_vintf`, and separately verify service registration and VTS compatibility.

## 2. Init service graph

Exact AVG5 boot-ramdisk contents and stock init/fstab categories have been inspected and recorded. The system.img-only RC inventory is not the complete init graph. APF4 common-init scripts and newer SM-T536 init files are reference-only, not files to copy into the Android 10 port.

No Android 10 device init graph is authored or activated. For each future service, first prove:
1. Exact executable/module and ABI.
2. Complete direct/transitive/dlopen dependency closure.
3. Required device nodes, sysfs paths, properties, sockets and firmware.
4. Correct user/group, capabilities, class, trigger and shutdown behavior.
5. Matching VINTF interface/instance, if it is a HAL service.
6. Dedicated SELinux domain and exact permissions.

Do not add GPS, telephony, NFC, security/provisioning or other optional daemons simply because they appear in a legacy reference script.

## 3. SELinux enforcing policy

Android 10 CDD requires SELinux global enforcing mode, all domains enforcing, and upstream neverallow rules preserved. The stock DTB command line contains `androidboot.selinux=disabled`; the Android 10 port must not inherit this setting as a shortcut.

The existing `device/samsung/matisse10wifikx/sepolicy/README.md` is preparation-only. No device/vendor policy rules or approved `file_contexts`, `service_contexts`, `property_contexts` or `hwservice_contexts` are present.

Do not:
- set global or per-domain permissive mode to hide denials;
- copy Android 6 policy wholesale;
- add broad wildcard allow rules or guessed sysfs/device paths;
- invent a numeric `BOARD_SEPOLICY_VERS` or kernel policy DB version.

Before authoring policy, pin the Android 10 source tree, verify kernel SELinux support and policy DB version, inventory the actual service graph and paths, then compile policy with upstream neverallow checks. Enforcing-mode validation is a later controlled test gate, not something static research can claim.

## 4. Integration status

| Area | Current status | Next evidence gate |
|---|---|---|
| VINTF architecture | Research closed | Exact service/HAL selection, FCM target decision, pinned source tree |
| Device manifest / matrices | Not authored | Implemented service binaries and exact interface versions |
| Init | Stock ramdisk inspected; Android 10 graph not authored | Exact executable, dependency, trigger, node and property mapping |
| SELinux | Requirements documented; policy not authored | Kernel policy version, exact paths/domains, build-tree compilation |
| Build checks | Not run | Pinned LineageOS 17.1 source sync and active product configuration |
| Runtime / VTS | Not run | Complete build, enforcing policy and safe supervised validation plan |

## 5. Immediate blockers retained

- Trusted exact AVG5 PIT and partition geometry.
- Complete exact AVG5 raw SYSTEM/VENDOR payload and vendor dependency closure.
- Physical board revision / DTB selection.
- Fully resolved LineageOS 17.1 per-project source manifest and provisioned host.
- Android 10 kernel adaptation and boot strategy.
- Selected HAL services and their actual binaries/APIs.
- Active product/device/vendor implementation.
- Verified stock restore route before any device-side validation.

No ADB, tablet-side command, bootloader unlock, wipe, repartition, recovery change or flash is part of this stage.

## AOSP references

- VINTF manifests and Android 10+ manifest fragments: https://source.android.com/docs/core/architecture/vintf/objects
- VINTF build tools and `assemble_vintf`: https://source.android.com/docs/core/architecture/vintf/resources
- Device manifest and target FCM upgrade rules: https://source.android.com/docs/core/architecture/vintf/dm
- VINTF and SEPolicy matching rules: https://source.android.com/docs/core/architecture/vintf/match-rules
- Android 10 CDD, SELinux requirements: https://source.android.google.cn/docs/compatibility/10/android-10-cdd.pdf
