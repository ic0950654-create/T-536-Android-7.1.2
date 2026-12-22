# SM-T536 AVG5 unresolved ELF dependency triage

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / KOO / T536KXU1AVG5
Source artifact: `sm-t536-avg5-system-audit`, artifact ID `17527307434`, workflow run `51011001303`
System image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`

## Acquisition status — exact distinction

- The exact AVG5 AP archive has been downloaded and checksum-verified by the existing CI workflow; the extracted system image was audited read-only.
- The retained workflow artifact contains text reports (paths, hashes, ELF headers, SONAME and DT_NEEDED metadata). It does **not** contain proprietary ELF payloads.
- The repository's `vendor/samsung/matisse10wifikx/proprietary/` directory is still unpopulated; there is no approved vendor binary set.
- Therefore the project has exact source identity and metadata for selected blobs, but has **not acquired/committed the actual proprietary libraries** for Android 10 integration.
- The latest audit artifact was downloaded and its report ZIP inspected locally for this triage. No firmware or binary payload was extracted or copied from the artifact into the repository.

## Exact DT_NEEDED referrer mapping

The seven previously identified absent basenames resolve to these exact referring ELF objects in the 543-record report:

| Candidate absent basename | Exact AVG5 referring ELF object(s) | Likely feature group | Triage |
|---|---|---|---|
| `libloc_core.so` | `vendor/lib/hw/flp.default.so`; `vendor/lib/libflp.so`; `vendor/lib/libgeofence.so`; `vendor/lib/libizat_core.so` | Qualcomm location / FLP / geofence | Keep unresolved. The stock GPS HAL's direct dependency list does not include this group. Do not assume FLP/geofence is required for basic GPS or remove it without service/package graph evidence. |
| `libgps.utils.so` | Same four location objects above | Qualcomm location / FLP / geofence | Same group-level gate; resolve exact partition path, symlink or omitted payload. |
| `liblbs_core.so` | `vendor/lib/hw/flp.default.so`; `vendor/lib/libflp.so`; `vendor/lib/libgeofence.so` | Qualcomm location / FLP / geofence | Same group-level gate. |
| `libloc_api_v02.so` | `vendor/lib/libizat_core.so` | Qualcomm IZat/location API | Same group-level gate. |
| `libGLESv3.so` | `lib/libsaiv_vision.so` | Samsung SAIV vision / graphics | Resolve against framework exports, alternate paths and symlinks before treating as a missing vendor blob. The referring object is an optional-looking vision feature path, not the core gralloc/HWC object in this report. |
| `libfrsdk.so` | `lib/libfilterpack_facedetect.so` | Face-detection filter / camera-vision feature | Feature dependency, not a demonstrated core boot dependency. Keep camera/vision files quarantined until product package selection; user camera preference alone is not permission to remove shared dependencies. |
| `libseckeyprov.so` | `priv-app/SmartManager_v3_NoIcon/lib/arm/libjni_drk.so` | SmartManager app JNI | The observed direct referrer is the SmartManager app JNI library. This does **not** establish a Gatekeeper, Keymaster or TEE HAL dependency. Do not transplant a guessed security provider or provisioning material. |

## Exact referrer identity (SHA-256)

These hashes identify the referring AVG5 objects, not the absent dependency files:

- `lib/libsaiv_vision.so`: `744e7e9edfe0c0b1aa95538b2ba4587bd32112727139dff38bbf609eab578c9c`
- `lib/libfilterpack_facedetect.so`: `f0b6de2b89aeb4bb621c8e20ba38c5c2b5d15539c5389074bafd36fc3674c723`
- `vendor/lib/hw/flp.default.so`: `bb96efe013f5ea3c68fd14ccdbdb7c7a491a16ba1cad0d2115bb3a0190d7afc2`
- `vendor/lib/libflp.so`: `385f58a4feff970a5bfe2c85ff84b6988daeee0d1480405d2891b7113d43f495`
- `vendor/lib/libgeofence.so`: `6327ebe58b83cf6fda834e31873bedfee3dbc1e92f59499545d2cb5c42769bdf`
- `vendor/lib/libizat_core.so`: `991ea717ee22a8a259525a86885848a909c2f0a9f47e7b6dd4a39cc696452f4e`
- `priv-app/SmartManager_v3_NoIcon/lib/arm/libjni_drk.so`: `04ae44a3766794e852553d25aa0ba00c4dc0189e4db64a87a25d076dc9882d8a`

## What this triage establishes — and does not

Established:
- The seven candidates are not one single missing core library group; they split into location/FLP, SAIV vision, face-detection, and SmartManager JNI feature groups.
- Five location-library references are concentrated in four FLP/IZat objects; the stock `lib/hw/gps.default.so` is not among those referrers.
- The exact system inventory contains SmartManager and SAIV/face-related package and framework paths corresponding to the referrer families.
- All seven referring objects are ELF32 ARM, consistent with the stock 32-bit userspace evidence.

Not established:
- Whether any candidate basename exists under an unindexed alternate partition or outside the mounted system image. The completed AVG5 audit now includes system-image symlinks, but it does not prove absence from every firmware partition or Android 10 framework namespace.
- Whether each referring library is loaded by a service/package retained in the eventual Android 10 product.
- Whether Android framework namespaces provide any candidate basename.
- Whether a candidate dependency is truly absent at runtime, dynamically loaded, optional, or unused.
- Android 10 linker namespace, symbol-version, API, service/HIDL, SELinux or runtime compatibility.

## Next safe evidence steps

1. Completed: extend the read-only audit to record symlink paths and targets across the mounted exact AVG5 system image, then re-run basename/path resolution. One alias was found (`libGLESv3.so` -> `libGLESv2.so`); six other candidate basenames had no exact system-file or system-symlink match.
2. Map the four FLP/IZat referrers to exact stock service declarations and package permissions; keep basic GPS separate from optional fused-location/geofence functionality.
3. Map SAIV and face-detection referrers to the packages/services that load them; only then decide whether those features belong in the initial Android 10 product.
4. Inspect SmartManager JNI loading context before deciding whether its app package is included. Do not substitute a guessed security library.
5. For every retained object, require exact source path, SHA-256, ELF ABI, transitive dependency closure, licence/redistribution decision and Android 10 interface/namespace plan before adding it to a proprietary manifest.

## Safety and status

No proprietary ELF binary was committed or redistributed. No active vendor/product makefile was created. No device, ADB, flashing, wipe, partition or runtime test was performed. The project remains NOT BUILDABLE / NOT FLASHABLE.


## Completed system-image symlink follow-up — 2026-12-22

- Workflow run: `51023396364` (success), head commit `bd19f398dab8815ab4294aa8501f67e6dc641727`.
- Artifact: `sm-t536-avg5-system-audit`, artifact ID `17530744474`; artifact digest `sha256:9a700b18077a1dfd374379d0740e570e49723058a42330715e138a28ddeaa0c7`.
- Audited system image SHA-256 remains `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`.
- Symlink inventory: 155 links; exactly one candidate dependency alias match.
- `libGLESv3.so` resolves through `lib/libGLESv3.so -> libGLESv2.so` to the in-image `lib/libGLESv2.so`. The target is an ELF32 ARM shared object with SONAME `libGLESv2.so`. This establishes a filesystem alias, not proof that the SAIV consumer is ABI/API-compatible with the alias.
- No exact system-file or system-symlink basename match was found for the other six candidates: `libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, `libloc_api_v02.so`, `libfrsdk.so`, and `libseckeyprov.so`.
- Scope limitation: these are findings for the mounted system image inventory only. They do not establish absence from other firmware partitions, framework-provided libraries, dynamically loaded dependencies, or the eventual Android 10 runtime.
- The report contains metadata and path inventories, not proprietary ELF payloads. No blobs were committed or redistributed; no device/ADB/runtime operation was performed.


## Qualcomm location stack mapping — partial static evidence — 2026-12-22

Confirmed from the exact AVG5 system-image path and ELF metadata inventory:

- The stock basic GPS HAL is `lib/hw/gps.default.so`, SONAME `gps.samsungT0EVOLightandroid.so`. Its direct DT_NEEDED set is `liblog.so`, `libcutils.so`, `libutils.so`, `libc++.so`, `libdl.so`, `libc.so`, and `libm.so`; it does **not** directly require the four unresolved Qualcomm location candidates.
- The separate Qualcomm FLP/geofence group is represented by `vendor/lib/hw/flp.default.so`, `vendor/lib/libflp.so`, `vendor/lib/libgeofence.so`, and `vendor/lib/libizat_core.so`. Their DT_NEEDED edges show the unresolved group is internally connected: FLP and geofence objects depend on `libloc_core.so`, `libgps.utils.so`, and/or `liblbs_core.so`; IZat additionally depends on `libloc_api_v02.so`.
- The stock system file inventory contains `priv-app/FusedLocation/FusedLocation.apk`, `app/SLocation/SLocation.apk`, `lib/slocation/libsgeo.so`, `bin/gpsd`, `etc/gps.conf`, `etc/gps.xml`, and the GPS/location/SLocation permission XML paths. This is evidence that Samsung fused/location feature components are present in the stock system image, but filenames alone do not prove which native libraries are loaded or which services are declared.
- The exact package manifest contents, declared permissions/components, and init service declarations were not included in the earlier text-only artifact. They remain unverified; do not infer a specific Qualcomm service name or app permission from paths alone.

A follow-up read-only CI audit was added to capture all system-image init RC text, the GPS/location configuration and permission XML contents, and AAPT badging/permissions/manifest component output for the two location APKs. Workflow run `51024384512` is currently in progress; no manifest or service mapping is claimed until its artifact is reviewed.

Safety: this is static inspection only. No proprietary payload is committed, and no device, ADB, flash, wipe, partition or runtime operation is performed.


## Partition boundary discovered for init service declarations — 2026-12-22

Review of the already completed exact AVG5 system-image file inventory confirms that the mounted `system.img` contains no `*.rc` files. The only init-named system paths in that inventory are `etc/init.goldfish.sh` and `etc/init.sec.boot.sh`. Therefore, the in-progress workflow's system-image `*.rc` collection cannot by itself establish the stock init service graph. The relevant init RC declarations are expected to require a separate read-only inspection of the exact AVG5 boot ramdisk (and any applicable other partition), rather than treating an empty system-image RC report as evidence that no services exist.

The same inventory confirms these location-related system paths: `priv-app/FusedLocation/FusedLocation.apk`, `app/SLocation/SLocation.apk`, `lib/slocation/libsgeo.so`, `bin/gpsd`, `etc/gps.conf`, `etc/gps.xml`, `etc/permissions/android.hardware.location.gps.xml`, `etc/permissions/com.android.location.provider.xml`, and `etc/permissions/com.sec.feature.slocation_level10.xml`. This establishes presence only; manifest declarations and actual native-library loading remain unverified until the new report is reviewed.


## AVG5 location APK manifest audit — 2026-12-22

- Workflow run `51024384512` completed successfully (head `c654eaca96a04b18198903096f4493d522998fbb`). Artifact `17533206080`, digest `sha256:47b0e8ea71a20f0dc68a7233ad896152481eecaa13ddd43553bbafd533c32d8c`.
- AAPT identifies `priv-app/FusedLocation/FusedLocation.apk` as package `com.android.location.fused`, version 6.0.1, target SDK 23, shared UID `android.uid.system`. It declares COARSE_LOCATION, FINE_LOCATION, INSTALL_LOCATION_PROVIDER and INTERACT_ACROSS_USERS_FULL, uses the `com.android.location.provider` shared library, and declares `com.android.location.fused.FusedLocationService` with action `com.android.location.service.FusedLocationProvider` and service permission WRITE_SECURE_SETTINGS.
- `app/SLocation/SLocation.apk` is package `com.samsung.location`, version `v5.12j`, target SDK 23. AAPT output did not provide a useful declared-permission/component mapping for it; do not infer its native library loading or service graph from its package name.
- `etc/gps.xml` identifies a Broadcom GLGPS configuration and serial path `/dev/ttySAC1`; it enables LBS but disables RIL integration. `gps.conf` contains SUPL and XTRA settings. Feature XML declares Android location/network/GPS and Samsung SLocation level 10.
- Important scope correction: the downloaded artifact did not contain an `init-rc-content.txt` report, so this run does not establish init service declarations. The system-image inventory previously showed no `*.rc`; boot-ramdisk analysis remains a separate pending step. Do not equate the manifest service declaration with an init RC service.
- Static evidence only; no proprietary binaries committed, and no device/ADB/flash/wipe/partition/runtime operation performed.

## AVG5 boot-ramdisk init/GPS service mapping — 2026-12-22

- Reused the existing exact AVG5 preserved boot artifact (run 50759806450, artifact 17421315347); verified ramdisk SHA-256 4e0f837a2d8a3dbf247fd8209e755103a7d5aabe9e7c780cf621fc8381f63488. No duplicate firmware extraction was run.
- Unpacked the gzip/Cpio ramdisk read-only. init.samsungexynos7870.rc declares gpsd /system/bin/gpsd -c /system/etc/gps.xml as a main-class service running as user gps with system/inet/net_raw groups. It configures /dev/ttySAC1, the Samsung GPS power sysfs node and /data/system/gps.
- No init RC service named FLP, IZat, fused-location or geofence was found. This only means no separate init daemon with those names was declared; the fused framework service is separately declared inside FusedLocation.apk, and native libraries can be loaded inside app/service processes.
- init.rc links /vendor to /system/vendor; default.prop sets ro.zygote=zygote32. The board RC imports init.fac.rc, but that file is absent from the ramdisk CPIO listing; contents and significance remain unknown.
- Keep three layers separate: stock gpsd daemon, Android com.android.location.fused.FusedLocationService, and Qualcomm FLP/IZat native library set. Android 10 integration is not established by stock RC evidence.
- Static host inspection only; no device/ADB/flash/wipe/partition/runtime action.
## Dangling factory RC import follow-up — 2026-12-22

- Exact AVG5 ramdisk CPIO inventory confirms `init.fac.rc` is imported by `init.samsungexynos7870.rc` but absent from the archive. `init.remove_recovery.rc` is also imported and absent. Do not infer the contents or create a guessed file.
- Related public Helios_7870 Cronos branch contains the same `init.fac.rc` import pattern in its 7870 board RCs, but its recursive tree also has no `init.fac.rc` file. This does not resolve the import and is not target-specific implementation evidence.
- Factory-mode behavior remains unresolved and separate from the confirmed `gpsd` service. No Android 10 init RC changes are justified from this evidence.
## GPS / fused-location / Qualcomm FLP boundary and Android 10 interface gap — 2026-12-22

### Stock AVG5 basic GNSS path

- The exact stock system audit identifies `lib/hw/gps.default.so` as ELF32 ARM, SONAME `gps.samsungT0EVOLightandroid.so`. Its recorded direct `DT_NEEDED` set is only `liblog.so`, `libcutils.so`, `libutils.so`, `libc++.so`, `libdl.so`, `libc.so`, and `libm.so`. It does not directly name the Qualcomm FLP/IZat candidates.
- The preserved AVG5 boot ramdisk independently declares `gpsd /system/bin/gpsd -c /system/etc/gps.xml` as an init service. The stock XML is explicitly Broadcom GLGPS configuration: UART `/dev/ttySAC1`, Samsung GPS power sysfs path, and `/data/system/gps/` storage. `LbsEnable=true`, but `RILEnabled=false` and `SuplEnable=false`; `gps.conf` separately contains SUPL host/port and XTRA URLs. Treat this as a configuration discrepancy to resolve, not proof that SUPL works or is enabled.
- The system image also contains `lib/libwrappergps.so`, but the current ELF report does not prove that `gps.default.so` or `gpsd` loads it. Dynamic `dlopen`/JNI relationships and actual runtime ownership are not established by `DT_NEEDED` alone.

### Separate Qualcomm FLP / IZat group

- `vendor/lib/hw/flp.default.so` and `vendor/lib/libflp.so` both directly require `libloc_core.so`, `libizat_core.so`, `libgps.utils.so`, `libgeofence.so`, and `liblbs_core.so` (plus common Android libraries). `libgeofence.so` requires the location core/IZat/LBS group; `libizat_core.so` additionally requires `libloc_api_v02.so`.
- The exact audited system-file inventory contains the four FLP/IZat entry objects (`flp.default.so`, `libflp.so`, `libgeofence.so`, `libizat_core.so`) but no exact file paths for `libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, or `libloc_api_v02.so`. The six prior candidate symlink audit did not resolve these four. This is an unresolved transitive dependency closure, not a demonstrated basic-GNSS blocker.
- No separate init daemon named FLP, IZat, fused-location or geofence was found in the stock ramdisk. This does not rule out libraries loaded in-process by an app or HAL service.

### Android framework fused provider is a third layer

- `FusedLocation.apk` is package `com.android.location.fused`; its manifest declares `com.android.location.fused.FusedLocationService`, action `com.android.location.service.FusedLocationProvider`, system UID, and `com.android.location.provider` shared library. This is an Android framework provider component, not an init daemon and not evidence that Qualcomm FLP binaries are loaded.
- `SLocation.apk` is package `com.samsung.location` version `v5.12j`; the captured manifest audit did not establish a useful service/component or native loading graph. Do not assume it is required for baseline GPS.

### Android 10 porting consequence

- Android 10 AOSP defines the GNSS HAL as HIDL `android.hardware.gnss@2.0` (extending `@1.1`); its interface includes framework callbacks, configuration/debug extensions, A-GNSS/RIL extensions, measurements, batching, and other optional interfaces. The Android 10-era AOSP reference manifest advertises GNSS 2.0/1.1 over `hwbinder`.
- The AVG5 audit identifies a legacy Android 6.0-era `gps.default.so` module and a separate `gpsd` init service, but does not identify an Android 10 HIDL GNSS service binary, service registration, VINTF fragment, or compatible implementation. A legacy module's presence and simple direct ELF dependencies do not make it an Android 10 GNSS HAL. A wrapper/adapter or a replacement HIDL implementation would need source/API proof and validation; none is implemented.
- This is a Wi-Fi-only target. Stock `gps.xml` has `RILEnabled=false`; cellular AGNSS/RIL support is not a baseline requirement unless new device-specific evidence contradicts that. Keep network assistance separate from radio/RIL integration.

### Porting decision

- Keep basic GNSS, Android fused provider, Samsung SLocation, and Qualcomm FLP/IZat as four separately tracked concerns.
- For a first Android 10 bring-up, prioritize a valid Android 10 HIDL GNSS service path backed by exact AVG5 hardware evidence. Do not make the incomplete Qualcomm FLP/IZat dependency group a prerequisite for basic satellite GPS without proof that the chosen GNSS implementation loads it.
- Before any proprietary manifest entry, still require the exact missing dependency payloads and hashes, transitive ELF closure, license/redistribution decision, linker namespace plan, VINTF service declaration, SELinux policy and Android 10 API compatibility review.
- No proprietary binaries were copied or committed. No device, ADB, flash, wipe, partition or runtime test was performed. GPS, fused location and FLP are not ported or validated.
## GNSS HIDL source-candidate comparison — 2026-12-22

### Exact-device public reference tree: `ancalina/android_device_samsung_matisse10wifikx`

- A public device tree for the exact `matisse10wifikx` codename was found. Its `device.mk` includes `android.hardware.gnss@1.0-impl`, `android.hardware.gnss@1.0-service`, and a separate 32-bit `gpsd_shim`; its `manifest.xml` advertises `android.hardware.gnss` version `1.0`, instance `default`, over `hwbinder`.
- The same tree's proprietary manifest lists `bin/gpsd`, `lib/hw/gps.default.so`, and `lib/libwrappergps.so`. Its `configs/gps/gps.xml` describes Broadcom GLGPS on `/dev/ttySAC1`, with the same Samsung GPS power sysfs node and `/data/system/gps/` storage observed in the preserved AVG5 image. This is a strong hardware/configuration lineage match, not proof that every blob hash matches this project's AVG5 baseline.
- The `gpsd_shim` source is not a GNSS HIDL adapter: it supplies compatibility stubs for Android `SensorManager` methods and an `SSLv3_client_method` alias. It is a 32-bit shared library. The actual GNSS 1.0 service/implementation is a separate package.
- This exact-device reference advertises GNSS HIDL 1.0, not 2.0. Its source is a useful lineage/reference candidate for understanding the old Broadcom GPS path, but it does not by itself satisfy the Android 10 GNSS 2.0 target. The repository's branch/build provenance and binary identity must be established before reuse; do not copy its proprietary files or device configuration into this project.

### Exynos 7870 family reference: `revived7870/android_device_samsung_exynos7870-common`

- Its common product makefile adds `android.hardware.gnss@2.0-service`; the common proprietary manifest lists a different generation of Samsung GNSS assets: `vendor/bin/hw/gpsd`, `vendor/lib/libwrappergps.so`, `vendor/lib64/hw/gps.default.so`, and GNSS config/CA files. The manifest does not advertise a GNSS HAL entry in the captured common `manifest.xml`.
- This is evidence that an Exynos 7870-family Android 10/11-era device configuration packaged the generic GNSS 2.0 service alongside Samsung GPS blobs. It is not proof of compatibility with SM-T536: the blob source label is Galaxy A7 (2018) firmware `A720SKSU5CUJ2`, it uses 64-bit vendor paths, and the device is not the T536.
- No exact T536-specific GNSS 2.0 implementation or verified adapter source was identified in this comparison. A package line for `android.hardware.gnss@2.0-service` alone does not prove that it binds to this AVG5 `gps.default.so`/`gpsd` stack.

### Candidate ranking and decision

1. **Best exact-device reference:** the matisse10wifikx GNSS 1.0 + `gpsd_shim` tree, for legacy Broadcom hardware/configuration lineage only. Not accepted as Android 10 GNSS 2.0 implementation.
2. **Best Exynos-family Android 10+ packaging reference:** the exynos7870-common GNSS 2.0 service package plus A720 vendor GNSS blob list. Reference only; hardware/vendor mismatch and 64-bit payload paths prevent direct reuse.
3. **Not yet identified:** a source-backed GNSS 2.0 adapter that explicitly wraps the AVG5 32-bit `gps.default.so` and/or `gpsd`, with documented ABI, socket/protocol, service, SELinux and VINTF behavior.

### Next evidence gate

- Compare exact AVG5 `gps.default.so`, `gpsd`, `libwrappergps.so`, GPS XML and init service details against the exact-device reference tree's provenance and hashes. This must be metadata/source comparison only unless the matching licensed source artifact is already available; do not redistribute firmware blobs.
- Inspect the Android 10 `android.hardware.gnss@2.0-service` implementation and its actual legacy adapter path. Do not assume the generic service package automatically loads a legacy `gps.default.so`.
- Keep target manifest, product package list, init, SELinux and proprietary manifest unchanged until the service-to-driver bridge is proven.
- No implementation, binary import, build, device, ADB, flash, wipe, partition or runtime test was performed. GNSS remains unported and unvalidated.
## Legacy GPS HAL → GNSS HIDL bridge source review — 2026-12-22

### Important implementation detail confirmed

- AOSP's HIDL 1.0 default GNSS implementation is a legacy GPS HAL wrapper: its `HIDL_FETCH_IGnss` path calls `hw_get_module(GPS_HARDWARE_MODULE_ID, ...)`, opens the module, and obtains `gps_device_t::get_gps_interface`. This is the missing architectural bridge between Android's HIDL service and a conventional `gps.default.so` implementing the legacy `hardware/gps.h` ABI.
- An independently published SM-T536/matisse10wifikx device tree packages `android.hardware.gnss@1.0-impl` and `android.hardware.gnss@1.0-service` together with the exact-device GPS config and a `gpsd_shim`. Its GNSS manifest entry is HIDL 1.0 `IGnss/default` over hwbinder. Its SELinux rules explicitly allow `hal_gnss_default` to connect to the `gpsd` domain over a Unix stream socket and write `gps_socket`; the gpsd policy labels the socket under `/dev/socket/gps`. This strongly supports the architecture `framework → HIDL 1.0 legacy wrapper → gps.default.so → gpsd socket/daemon` for this device lineage.
- The exact-device `gpsd_shim` source is not the GNSS adapter: it defines inert SensorManager compatibility methods and maps `SSLv3_client_method()` to `TLS_client_method()`. The HIDL adapter is the separate AOSP `@1.0-impl` module. The reference device tree packages all three modules, but this inspection did not establish how/when the shim is dynamically loaded (for example, an ELF dependency or preload mechanism); do not assume it is active merely because it is in PRODUCT_PACKAGES.
- The exact-device reference `gps.xml` repeats Broadcom GLGPS, `/dev/ttySAC1`, `/sys/class/sec/gps/GPS_PWR_EN/value`, and `/data/system/gps/`, matching the AVG5 ramdisk/config lineage already audited. This is unusually strong target-specific corroboration, but the public tree's binary hashes/provenance have not been compared to the AVG5 blobs in this project.

### Android 10 compatibility boundary

- This evidence makes the **legacy HIDL 1.0 wrapper path a credible candidate** for the T536's existing GPS stack; it corrects the earlier overly broad statement that no bridge approach had been identified. It is not yet a verified Android 10 port.
- The public exact-device tree advertises HIDL 1.0, whereas the separate Exynos 7870 common tree packages a generic HIDL 2.0 service with a different A720 64-bit vendor stack. Do not combine the A720 2.0 service with T536 AVG5 blobs based on package names alone.
- Before choosing the Android 10 interface version, check the Android 10 framework compatibility matrix and HIDL inheritance/compatibility rules for whether the 1.0 implementation is accepted or whether a 2.0-facing adapter is required. Also verify that AVG5 `gps.default.so` exports the expected legacy `gps_device_t` / `GpsInterface` ABI, that the library resolves all dependencies, and that its gpsd IPC/socket protocol and shim loading requirements match the reference.
- The existing AVG5 GPS XML says `RILEnabled=false` and `SuplEnable=false`; keep RIL/AGNSS support out of the baseline until independent evidence requires it. Basic GNSS can be investigated separately from fused location, Samsung SLocation and Qualcomm FLP/IZat.

### Decision / next steps

1. Keep HIDL 1.0 legacy-wrapper architecture as the leading target-specific candidate, not a selected implementation yet.
2. Compare AVG5 GPS HAL ELF exported symbols and dependency closure against the public T536 reference's declared blob provenance, without copying proprietary payloads.
3. Verify Android 10 framework/VINTF acceptance for HIDL 1.0 and inspect the exact Android 10 AOSP HIDL wrapper/service source and init/SELinux expectations.
4. Establish the `gpsd_shim` load mechanism from source/build/link metadata before including it.
5. Do not modify target product packages, VINTF, init, SELinux, or proprietary manifests until those gates pass.

- No code or binary was imported, no build/device/ADB/flash/wipe/partition/runtime test was performed. GNSS remains unported and unvalidated.

### Android 10 framework compatibility-matrix check — 2026-12-22

- Checked AOSP Android 10 framework compatibility matrix level 5 (compatibility_matrix.5.xml). Its optional android.hardware.gnss HIDL entry specifies version 2.0-1 for IGnss/default; it does not list 1.0 as the accepted GNSS version for that matrix.
- Therefore, the exact-device public tree's GNSS HIDL 1.0 manifest/package set is useful legacy lineage evidence but cannot be adopted unchanged as the Android 10 target service declaration.
- HIDL GNSS 2.0 extends the 1.1 interface lineage; a 2.0-facing service/adapter may still wrap the existing legacy gps_device_t / GpsInterface implementation. The unresolved engineering question is whether a source-backed Android 10 GNSS 2.0 adapter can bridge the AVG5 32-bit HAL and gpsd stack while preserving ABI and daemon IPC compatibility.
- Keep the old 1.0 package as reference evidence only. Do not copy the unrelated Exynos/A720 2.0 proprietary stack. Target 2.0 adaptation remains unimplemented and requires the AVG5 dynamic-symbol/dependency result first.
- AOSP matrix source: platform/hardware/interfaces/compatibility_matrices/compatibility_matrix.5.xml, framework matrix level 5, GNSS entry specifies HIDL 2.0-1 for IGnss/default.


### Exact-device gpsd_shim build/load cross-check — 2026-12-22

- In the exact-codename public reference tree, shims/libshim_gpsd/Android.mk builds gpsd_shim as a 32-bit shared library (LOCAL_MULTILIB := 32), with libssl and libutils as shared dependencies. gpsd.cpp supplies SensorManager compatibility stubs and an SSLv3_client_method compatibility alias.
- device.mk includes gpsd_shim in PRODUCT_PACKAGES, but the inspected board init RC starts gpsd directly as /system/bin/gpsd -c /system/etc/gps.xml and contains no LD_PRELOAD setting or explicit shim invocation. The checked source paths do not establish whether gpsd_shim is loaded through DT_NEEDED, another preload/configuration mechanism, or is merely packaged unused. Do not assume it is active.
- The reference proprietary-files.txt lists bin/gpsd, lib/hw/gps.default.so and lib/libwrappergps.so, but provides no source firmware hash or build identity tying those exact payloads to this project's AVG5 files. No binary provenance equivalence is established.
- A new AVG5 audit run (51026462364) is extracting the gps.default.so, libwrappergps.so and gpsd candidate ELF dynamic-symbol/dependency inventories. Until that artifact is available and reviewed, legacy GPS HAL ABI compatibility remains unknown.


### AVG5 GPS HAL ELF symbol audit — 2026-12-22

Audit provenance:
- Workflow run 51026462364 succeeded; artifact 17533368017, digest sha256:0bf45fc115f84443443c7835b9bd95d331c317ececfcfe79de2c074cedda700f.
- Exact system image SHA-256 remains ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0.

Observed in AVG5:
- system/lib/hw/gps.default.so is ELF32 ARM EABI5; SHA-256 346472f6ea0118bb5f4eed243337003b49cf7bc19d436a73df02513474eea5b4; SONAME gps.samsungT0EVOLightandroid.so.
- Its defined dynamic symbols include HMI, gps_get_hardware_interface and gps_proxy_get_gps_interface. HMI is the legacy Android HAL module-info export expected by hw_get_module("gps"), which is strong evidence this is a legacy hardware GPS HAL module rather than only an internal vendor library. The report does not decode the HMI structure contents or prove the returned gps_device_t / GpsInterface function-table ABI at runtime; wrapper compatibility is therefore strongly indicated but not fully proven.
- Direct DT_NEEDED entries are liblog, libcutils, libutils, libc++, libdl, libc and libm. No Qualcomm FLP/IZat dependency appears in this direct dependency list. This is not a complete dlopen/transitive dependency closure.
- system/lib/libwrappergps.so is ELF32 ARM; SHA-256 22de0c55a5ada404716bf7c24f1efb56baafcf67815f6572efefc127498d1fd0. Its exported symbols are RIL wrapper/OEM request callbacks; it is not the GNSS HIDL adapter.
- system/bin/gpsd is ELF32 ARM; SHA-256 29defba22027ffabce66ba37220ed19f95b8b98d39856bf685ec41758d0d5dde. Its DT_NEEDED includes libwrappergps.so, libssl.so, libcrypto.so, libgui.so, libbinder.so, libandroid.so and other platform libraries. Its undefined dynamic symbols include SSLv3_client_method and the legacy SensorManager API family.

Shim implication:
- The exact-device reference gpsd_shim source defines SSLv3_client_method as a TLS_client_method alias and implements SensorManager compatibility methods; its Android.mk builds a 32-bit shared library linked with libssl/libutils. This matches the missing symbol families visible in AVG5 gpsd, so the shim's intended purpose is now well corroborated.
- However, gpsd's recorded DT_NEEDED list does not include gpsd_shim, and the inspected reference init service starts gpsd directly without an LD_PRELOAD setting. Repository code search found no explicit preload reference. The actual symbol-injection/load mechanism remains unresolved; do not assume PRODUCT_PACKAGES alone causes the shim to load.

Conclusion:
- AVG5 exposes the legacy HAL module marker and GPS interface-related exports needed to keep the HIDL 2.0 adapter-over-legacy-HAL path under consideration. This is a meaningful ABI feasibility improvement, not proof of exact struct/API compatibility or working GNSS.
- Remaining gates: inspect HMI/module structure and open() device API version safely from static metadata/disassembly; resolve gpsd_shim injection mechanism; close gpsd and HAL dependencies; verify gpsd socket protocol against the HIDL adapter; establish Android 10 vendor/system linker compatibility. No binary was imported or redistributed and no device/runtime operation occurred.


## Exact AVG5 location APK/init metadata audit — workflow 51024384512 (completed 2026-12-22)

- The previously pending read-only CI audit completed successfully. Artifact `17533206080` (`sm-t536-avg5-system-audit`, SHA-256 `47b0e8ea71a20f0dc68a7233ad896152481eecaa13ddd43553bbafd533c32d8c`) includes APK manifest metadata and exact location config text; the artifact contains paths/hashes and audit output, not redistributed proprietary binaries.
- `priv-app/FusedLocation/FusedLocation.apk` is package `com.android.location.fused`, version 6.0.1 / SDK 23, with declared fused provider service `com.android.location.fused.FusedLocationService` and intent action `com.android.location.service.FusedLocationProvider`; it requests coarse/fine location, INSTALL_LOCATION_PROVIDER and INTERACT_ACROSS_USERS_FULL and uses `com.android.location.provider` shared library.
- `app/SLocation/SLocation.apk` metadata identifies `com.samsung.location` v5.12j (SDK 19–23); retained manifest output shows no declared permission or component entries beyond the application node. This does not prove its runtime role or native dependencies.
- Exact config text shows legacy Broadcom GPS settings: `/dev/ttySAC1`, `/sys/class/sec/gps/GPS_PWR_EN/value`, LBS server `BCMLS2.glpals.com`, and `RILEnabled=false`, `LbsCellEnable=false`. These are static config values, not proof of a working target GNSS chain or a reason to implement cellular/RIL support.
- GNSS remains low priority because the user does not use GPS. Do not port/enable this legacy location stack unless a mandatory dependency is demonstrated. The audit closes only the pending APK-manifest/config inventory task; gps.default/gpsd ABI, shim load path and Android 10 GNSS 2.0 adapter remain unimplemented/unvalidated.
