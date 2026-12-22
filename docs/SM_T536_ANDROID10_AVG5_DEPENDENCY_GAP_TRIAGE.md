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