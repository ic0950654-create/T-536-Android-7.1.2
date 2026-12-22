# SM-T536 Android 10 ART and ABI compatibility review

Date: 2026-12-22

## Scope and prior-work check

Before this review, the current `main` branch was checked for existing ART, ABI, zygote and 32/64-bit runtime investigations. No dedicated ART/ABI review was found. The device scaffold README and build-readiness record were reread. This review is static source/config analysis only.

## Verified target evidence

- The existing SM-T536 device scaffold README records the AVG5 stock userspace as 32-bit ARM (`armeabi-v7a,armeabi`). This is the established stock userspace baseline, not proof that the SoC or kernel lacks 64-bit capability.
- The preserved stock ramdisk analysis previously recorded `zygote32` as the stock zygote mode.
- The exact pinned device kernel source commit is `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`, Linux 3.18.14, built as ARM64.
- The exact pinned `arch/arm64/configs/matisse10wifi_00_defconfig` contains `CONFIG_ARM64=y`, `CONFIG_COMPAT=y`, and `CONFIG_BINFMT_ELF=y`. This supports the kernel-side 32-bit ARM compatibility execution path on the ARM64 kernel. It does not by itself prove complete Android userspace or proprietary HAL compatibility.

## Android 10 build-system behavior

Read-only review of AOSP Android 10 release source:
- `target/product/base_system.mk` includes `init.zygote32.rc` and sets `ro.zygote=zygote32` as its baseline.
- `target/product/core_64_bit.mk` is an explicit opt-in for devices supporting both 32-bit and 64-bit apps. It selects a 64-bit primary / 32-bit secondary zygote (`ro.zygote=zygote64_32`) and sets both `TARGET_SUPPORTS_32_BIT_APPS` and `TARGET_SUPPORTS_64_BIT_APPS`.
- The separate 64-bit-only product path is a different configuration and must not be inferred from an ARM64 kernel alone.
- ART runtime binaries and app native libraries must agree with the selected userspace ABI/zygote model. A 64-bit kernel does not require a 64-bit Android userspace.

## Compatibility assessment

**Lowest-risk initial product candidate: 32-bit ARM userspace with 32-bit zygote (zygote32), on the existing ARM64 kernel.**

Reasons:
1. It matches the exact stock userspace ABI inventory and stock zygote evidence already recorded.
2. The pinned ARM64 kernel config explicitly enables `CONFIG_COMPAT` and ELF binary format support.
3. AOSP Android 10 base system has a 32-bit zygote baseline; dual-ABI support requires an explicit product configuration choice.

This is a provisional architecture candidate, not a final device configuration or build approval. It avoids importing a 64-bit userland choice from the newer LineageOS 22.1 reference tree, whose architecture does not prove Android 10 compatibility for this target.

## Remaining checks before architecture can be frozen

- Audit all exact AVG5 proprietary ELF payloads by ELF class, machine, interpreter, SONAME and dependency closure; the existing stock system inventory is not a complete raw-ELF closure.
- Confirm the target's 32-bit Android 10 linker namespace and vendor interface compatibility with every retained proprietary HAL.
- Verify Android 10 ART/dex2oat 32-bit target configuration and boot class path in a complete source/build environment.
- Resolve native media/OMX, graphics/Mali, audio and other HAL dependencies under the 32-bit userspace choice.
- Check the final product makefile inheritance and generated build variables; no active SM-T536 product makefile exists yet.
- Only consider dual-ABI if there is affirmative exact-device evidence and a complete 64-bit proprietary/runtime dependency plan. Do not inherit `core_64_bit.mk` just because the kernel is ARM64.

## Decision

Keep **32-bit ARM userspace + zygote32** as the preferred initial Android 10 architecture candidate. Do not activate product makefiles, alter ABI flags, change zygote properties, remove 64-bit support, or modify proprietary payloads based on this review alone.

No source tree was synced, no ROM was built, no product configuration was activated, and no device/ADB/flash/wipe/partition operation was performed.

## Public source references

- AOSP Android 10 `base_system.mk`: `https://android.googlesource.com/platform/build/+/android-10.0.0_r40/target/product/base_system.mk`
- AOSP Android 10 `core_64_bit.mk`: `https://android.googlesource.com/platform/build/+/android-10.0.0_r40/target/product/core_64_bit.mk`
- AOSP Android 10 `aosp_arm64.mk`: `https://android.googlesource.com/platform/build/+/android-10.0.0_r40/target/product/aosp_arm64.mk`
- Exact kernel defconfig: `moooonje/matisse10wifikx_kernel`, commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`, path `arch/arm64/configs/matisse10wifi_00_defconfig`.


## ART compiler-bitness cross-check — 2026-12-22

A second, narrower source review checked the ART compiler side of the selected zygote candidate:
- AOSP ART build logic contains an explicit target-bitness selection for `dex2oat`: 64-bit is selected when the product's primary zygote is `zygote64`; otherwise the target dex2oat is built as 32-bit. This is consistent with the Android 10 base-system `zygote32` candidate and means ART's target compiler bitness must follow the product's primary runtime architecture rather than the kernel's ARM64 bitness.
- AOSP ART change 9389c54713d8a25413068fb7605d587ba0c95c73 (April 2020) also documents the dual dex2oat32/dex2oat64 arrangement used for devices that need both bitnesses. This is evidence that ART supports multilib arrangements, not evidence that SM-T536 needs or can support dual-ABI.
- The exact AVG5 raw proprietary ELF files are not present in the audited project material. Therefore no honest ELF-class/dependency closure audit can be completed in this step. Existing inventory/hash metadata is not a substitute for the raw ELF payload.

**Updated gate:** retain 32-bit ARM + zygote32 as the preferred candidate; when the full build environment exists, verify the generated `dex2oat` target is 32-bit and inspect actual build outputs. Keep vendor compatibility blocked until exact AVG5 ELF payloads or an expanded machine-readable ELF audit artifact are available.

No build, binary extraction, product activation, or device operation was performed.

### Source references
- AOSP ART change: https://android.googlesource.com/platform/art/%2B/9389c54713d8a25413068fb7605d587ba0c95c73
- AOSP ART dex2oat build logic: https://android.googlesource.com/platform/art/%2B/refs/heads/android10-mainline-release/Android.mk
