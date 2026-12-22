# AVG5 ELF ABI and dependency closure audit for Android 10

Date: 2026-12-22
Target: Samsung SM-T536 / matisse10wifikx / KOO / T536KXU1AVG5
Source: preserved read-only system-image audit artifact 17438534170 (workflow run 50805191248)
System image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`

## Scope and method

Re-analysed the existing system-image audit ZIP from the exact AVG5 system image. The ZIP contains path/hash inventories and `readelf` metadata; it does not redistribute proprietary ELF payloads. This is host-side static analysis only. No firmware was downloaded in this pass, no tablet was connected, and no device files were changed.

The ELF metadata report contains 543 ELF records:
- 541 ELF32 ARM objects.
- 2 ELF64 AArch64 objects.
- The AArch64 records are the kernel module `lib/modules/qca_cld/qca_cld_wlan.ko` and `lib64/libSecMMCodec.so`.
- All audited hardware HALs and the identified graphics stack are ELF32 ARM.

This is strong additional evidence for testing a 32-bit ARM primary Android userspace with the existing ARM64 kernel. It is not proof that every executable in the image or every external firmware dependency has been captured; the inventory is the set covered by this audit workflow.

## Exact hardware HAL ABI inventory

| Subsystem | AVG5 object | ELF ABI | Direct NEEDED dependencies / notes |
|---|---|---|---|
| Audio | `lib/hw/audio.primary.universal7870.so` | ELF32 ARM | tinyalsa, tinycompress, audioroute, audio-ril, Samsung preprocess/postprocess libraries, secril-client |
| Bluetooth | `lib/hw/bluetooth.default.so`, `lib/libbt-vendor.so` | ELF32 ARM | power, bt-iopdb, Samsung native feature helper; controller transport still needs confirmation |
| Camera | `lib/hw/camera.universal7870.so` | ELF32 ARM | Exynos V4L2/utils, Hwjpeg, CSC, ION, camera metadata and Exynos camera libraries |
| GPS | `lib/hw/gps.default.so` | ELF32 ARM | log, cutils, utils; separate location stack dependencies remain to be mapped |
| Graphics allocator | `lib/hw/gralloc.exynos5.so` | ELF32 ARM | ION, hardware, cutils, utils |
| Composer | `lib/hw/hwcomposer.exynos5.so` | ELF32 ARM | EGL/GLESv1, sync, Exynos V4L2/display/MPP/scaler/virtual-display services |
| Mali | `vendor/lib/egl/libGLES_mali.so` | ELF32 ARM | hardware, ui, utils, binder, ION and core runtime |
| Sensors | `lib/hw/sensors.universal7870.so` | ELF32 ARM | log, cutils, dl, utils |
| Power | `lib/hw/power.exynos5.so` | ELF32 ARM | log, secril-client, cutils |
| Gatekeeper / keystore | `lib/hw/gatekeeper.exynos7870.so`, `lib/hw/keystore.exynos7870.so` | ELF32 ARM | both depend on `libMcClient.so`; secure-world pairing/provisioning is a separate high-risk gate |
| Memtrack | `lib/hw/memtrack.exynos5.so` | ELF32 ARM | log and C++ runtime |

The table lists direct dynamic dependencies from the ELF metadata, not a complete transitive dependency closure. Presence of a dependency in the system image does not prove Android 10 linker-namespace visibility or ABI compatibility.

## Dependency name gaps found by static basename comparison

A rough comparison of all recorded ELF `DT_NEEDED` names against the audited system-file basename inventory found seven names not represented in that inventory:

- `libloc_core.so`
- `libgps.utils.so`
- `liblbs_core.so`
- `libfrsdk.so`
- `libGLESv3.so`
- `libseckeyprov.so`
- `libloc_api_v02.so`

Interpretation:
- This is a **candidate unresolved-dependency list**, not a definitive loader failure list. The audit inventory may omit files, alternate partitions, symlink targets or libraries supplied by the Android framework.
- The location libraries likely belong to the Qualcomm/IZat GPS-location dependency group and need path/symlink resolution from the exact AVG5 package.
- `libGLESv3.so` needs resolution against the actual EGL/GLES provider and framework export set.
- `libseckeyprov.so` and `libfrsdk.so` must be investigated cautiously; do not copy security/provisioning payloads from another build or device.
- Resolve each name to an exact source path and hash before writing a proprietary-files manifest.

## Android 10 compatibility implications

1. Keep the 32-bit primary userspace as the first test configuration. The audited exact AVG5 HAL set is overwhelmingly ELF32 ARM, and the only AArch64 non-kernel record is a media/security-related library outside the core display/audio/sensor HAL set.
2. Retain the ARM64 kernel candidate; kernel bitness and userspace bitness are separate. Existing target defconfig evidence enables 32-bit COMPAT, 32-bit Binder and ashmem, but the exact LineageOS 17.1 product configuration still needs a make-configuration test.
3. Treat graphics as a coupled group: gralloc, HWC, Mali, ION and Exynos support libraries must be validated together. A successful ELF dependency-name match is not a runtime test.
4. Audio, Bluetooth, GPS and sensors each depend on Samsung/Qualcomm helper libraries. Do not create service rc files or copy partial blob sets until their complete dependencies and Android 10 HIDL/service owners are identified.
5. Keep Gatekeeper/Keystore and Trustonic/MobiCore dependencies out of any provisional blob-copy list until secure-world compatibility, exact firmware pairing and provisioning requirements are proven. Never copy per-device secrets, certificates, secure-storage IDs or EFS data.
6. Camera remains low priority, but keep its libraries and shared Exynos dependencies in the audit inventory until the dependency graph proves they can be omitted safely.

## Result

- Exact AVG5 ELF ABI census: complete for the available system-image audit metadata.
- Primary ABI evidence: strengthened; 32-bit ARM first remains the conservative test direction.
- HAL direct dependency map: expanded for the major hardware HALs.
- Candidate missing dependency names: seven identified for path/symlink resolution.
- Android 10 linker, service/HIDL, SELinux and runtime compatibility: not validated.
- No proprietary payload was committed; no Android 10 product configuration was activated; no ROM or boot image was built.

## Remaining long-running work

1. Resolve the seven candidate missing dependency names against the complete exact AVG5 AP/system package, including symlinks and alternate partitions.
2. Build a complete transitive dependency graph for the selected audio, graphics, Bluetooth, GPS and sensor HALs.
3. Pin/sync the LineageOS 17.1 source manifest and run a minimal 32-bit product configuration test with an ARM64 kernel.
4. Complete target-specific Android 10 init/fstab, VINTF and enforcing SELinux design.
5. Obtain the exact trusted AVG5 archive and verify its bytes; inspect PIT and partition geometry read-only.
6. Only after those gates pass, attempt the full Android 10 ROM build and static artifact validation.
