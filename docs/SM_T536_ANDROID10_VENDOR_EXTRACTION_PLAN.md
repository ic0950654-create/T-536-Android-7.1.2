# SM-T536 Android 10 vendor extraction plan

Date: 2026-12-22
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / matisse10wifikx
Baseline: T536KXU1AVG5 (Android 6.0.1)
Target OS: Android 10 / LineageOS 17.1

## Result of this investigation

An exact-codename public device-tree reference exists at
`ancalina/android_device_samsung_matisse10wifikx`. Its
`proprietary-files.txt` is a useful inventory/reference for the device's
vendor dependencies, but it is not a verified AVG5 extraction payload and
must not be treated as an Android 10-ready vendor tree.

The reference includes, among other items:
- Exynos7870 audio, camera, GPS, gralloc and sensor HAL libraries.
- Mali GLES implementation and Exynos OMX libraries.
- Qualcomm CLD WLAN module and QCA firmware/configuration.
- Trustonic/MobiCore secure-world binaries and registry payloads.
- Bluetooth, RIL, DRM and Samsung multimedia libraries.

The public reference's `extract-files.sh` is NOT safe to run as-is:
- It hardcodes `DEVICE=gtaxlwifi`, not `matisse10wifikx`.
- It starts by running `rm -rf $BASE/*`, which can erase an existing
  proprietary directory.
- Its ADB mode reads from a live connected device; its stock-ROM mode assumes
  an already extracted filesystem tree.
Therefore it was inspected only and was not executed or copied.

## Safe source and extraction requirements

1. Obtain the exact official SM-T536 KOO AVG5 firmware package from a
   trustworthy source and verify its published checksum before extraction.
2. Extract the AP/system and boot/recovery ramdisks offline. Do not connect
   the user's tablet or run ADB extraction for this project.
3. Compare every candidate blob against the exact AVG5 inventory, recording
   source path, SHA-256, ELF architecture, dependencies and license status.
4. Separate ordinary HAL/firmware files from device-unique provisioning
   material. Do not copy EFS contents, Wi-Fi MAC/calibration data, secure
   storage IDs, certificates, Keymaster secrets or per-device TEE state.
5. Validate every selected blob against Android 10 linker namespaces,
   service/HIDL interfaces, SELinux policy, kernel ABI and firmware loading
   paths before generating vendor makefiles.
6. Keep 32-bit-only AVG5 libraries distinct from the 64-bit kernel. Do not
   assume that newer Android15 device-tree architecture settings are valid
   for the Android10 target.

## Specific high-risk dependencies

- WLAN: stock module vermagic is
  `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`; it does
  not match the current kernel build identity. A matching source/ABI path is
  still required. Do not force-load or rewrite vermagic.
- Graphics: legacy Exynos gralloc/HWC/Mali userspace requires Android10
  compatibility work and runtime validation.
- Security: MobiCore/Keymaster/Gatekeeper payloads are version- and
  provisioning-sensitive. Do not transplant APF4 or Android15 secure-world
  startup rules into AVG5 Android10 without matching evidence.
- Audio/sensors: stock HAL binaries are 32-bit and need Android10 service,
  linker and SELinux integration.
- Partition/boot: PIT geometry and final boot/recovery packaging remain
  unresolved; vendor extraction alone cannot make a flashable ROM.

## What was changed

No proprietary binary was downloaded, copied, modified or committed.
No active device configuration was enabled.
No tablet operation, ADB operation, flashing or partition modification was
performed.

## Remaining vendor gate

The repository still has no populated
`vendor/samsung/matisse10wifikx/proprietary/` payload. A public manifest
is not the same as actual verified binary files. The vendor gate remains
blocked until exact AVG5 files are safely extracted and audited.


## Acquisition-route follow-up — Samsung support tools and package identity

A second pass checked Samsung's own SM-T536 support/download page and exact AVG5 package indexes.

- Samsung's SM-T536 support page identifies the product as Galaxy Tab 4 Advanced (Wi-Fi) and exposes the Samsung software download area.
- Samsung Electronics Service's download catalogue filtered for SM-T536 lists Smart Switch, Samsung USB driver and Kies 2.6 among its software tools.
- Samsung's official update-history endpoint independently confirms the AVG5 build, Android 6.0.1 and release date.
- SamFW lists the exact KOO AP/CSC identifiers and a published MD5. SamFrew independently lists the full archive name KOO-T536KXU1AVG5-20220718090639.zip and size 1,467,881,235 bytes. These are useful cross-check targets, not cryptographic verification.

### What this does and does not establish

Samsung's support catalogue establishes that Samsung support software is available for this model; it does not establish that Smart Switch/Kies will export a complete raw AP/BL/CSC archive for offline extraction today. The third-party indexes identify a matching full package, but no package bytes have been downloaded in this task and no published checksum has been verified locally. Keep the target checksum as a comparison value only.

The original samloader/samloader project is archived and unmaintained. Do not base a beginner's download procedure on old installation instructions or run an unfamiliar download script. For any future package acquisition, prefer Samsung's own supported update/recovery path where it provides the required file; otherwise an experienced adult should obtain the exact model/CSC/build package from a reputable source, preserve the original archive, and verify its checksum before offline extraction. This project must not use Odin, repartitioning, or any device flashing step to acquire files.

References:
- Samsung SM-T536 support page: https://www.samsung.com/sec/support/model/SM-T536NZWAKOO/
- Samsung service download catalogue (SM-T536): https://www.samsungsvc.co.kr/download?code=sm-t536
- Samsung AVG5 release history: https://doc.samsungmobile.com/SM-T536/000191170327/kor.html
- SamFW AVG5 package index: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5
- SamFrew AVG5 archive metadata: https://samfrew.com/download/Galaxy__Tab__4__Advanced__/42qs/KOO/T536KXU1AVG5/T536KOO1AVG5
- Archived original samloader project: https://github.com/samloader/samloader

No package was downloaded, decrypted, extracted or flashed. No tablet connection or ADB operation was performed.


## AVG5 package member inventory and PIT separation — 2026-12-22

A direct inspection of the exact SM-T536/KOO AVG5 package index exposes the following child archive names:
- `AP_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — listed size 1.31 GB.
- `BL_T536KXU1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — listed size 1.13 MB.
- `CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip` — listed size 29.36 MB.

The same page lists the combined full package as 1.37 GB and publishes MD5 `002ed3d2cb766483ba0105ae48ab2717`. The child-file table does not expose individual MD5 values in the retrieved page text, and it does not list a PIT member. This confirms package organization only; it does not establish that a PIT is absent from every possible distribution or from the device's existing partition layout.

The older APD1 KOO repair archive is publicly indexed with a `MATISSE10WIFI_KOR_OPEN.pit` member, but that is an older firmware build. Its PIT may be useful only for a later read-only comparison if a trustworthy exact binary is obtained; it must not be assumed to describe AVG5 partition geometry.

No download or checksum verification was performed. No AP/BL/CSC archive, PIT, or proprietary binary was copied into the project. Do not use Odin or any repartition option. The next meaningful evidence step is to obtain the exact AVG5 archive and independently verify its MD5/SHA-256, then inspect AP contents offline; PIT geometry remains a separate gate.

Source: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5 (package metadata and child-file table, inspected 2026-12-22).


## AVG5 CSC PIT-content evidence boundary — 2026-12-22

A fresh exact-filename search reconfirmed the SamFW index for
SM-T536/KOO/T536KXU1AVG5 and its listed CSC child archive
`CSC_KOO_T536KOO1AVG5_CL11698733_QB53806592_REV00_user_low_ship.tar.md5.zip`
(29.36 MB). The public child-file table still exposes only the archive name
and listed size; it does not expose an internal TAR member listing or confirm
a PIT file inside that CSC archive. The fact that some Samsung CSC packages
may contain PIT data is only a general format lead, not proof for this exact
AVG5 package.

Therefore the prior plan to inspect CSC offline remains conditional on
obtaining the exact archive. Do not state that the CSC contains a PIT until
its contents have actually been listed and any PIT binary parsed. No archive
was downloaded, no checksum was verified locally, and no PIT was acquired or
parsed in this follow-up. No device connection, ADB, flashing or partition
write was performed.

Source: SamFW exact AVG5 package index, inspected 2026-12-22:
https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5


## Additional AVG5 mirror and Smart Switch route check — 2026-12-22

A further public-index cross-check found the exact KOO AVG5 release listed by
SamFW, SamFrew and Sfirmware. SamFrew exposes the full archive filename
`KOO-T536KXU1AVG5-20220718090639.zip` and listed size 1,467,881,235 bytes;
SamFW exposes the AP/BL/CSC child archive names and listed sizes; Sfirmware
also indexes T536KXU1AVG5CSC / T536KOO1AVG5. These independent listings
corroborate release identity and provide acquisition leads, but none of
these page listings substitutes for locally obtaining and hashing the bytes.

Samsung Smart Switch emergency-recovery documentation describes restoring
a device after a failed software update; it does not document exporting a
raw AP/BL/CSC archive for offline ROM extraction. Therefore Smart Switch
remains an official support/recovery route, not a verified firmware-archive
export route for this project.

No firmware was downloaded, no checksum was verified locally, and no
archive was extracted. The exact AVG5 CSC PIT content and partition geometry
remain unknown. No Odin, tablet connection, ADB, flashing or repartitioning
was performed.

References:
- SamFW exact AVG5 listing: https://samfw.com/firmware/SM-T536/KOO/T536KXU1AVG5
- SamFrew exact AVG5 archive metadata: https://samfrew.com/download/Galaxy__Tab__4__Advanced__/42qs/KOO/T536KXU1AVG5/T536KOO1AVG5
- Sfirmware SM-T536 firmware index: https://sfirmware.com/samsung-sm-t536/
- Samsung Smart Switch emergency recovery guide: https://update.kies.samsung.com/SmartSwitchPC_recovery_guide/firmware/emergencyrecovery/


## Public exact-codename manifest dependency triage — 2026-12-22

Read-only review of the public exact-codename reference manifest
`ancalina/android_device_samsung_matisse10wifikx/proprietary-files.txt`
found 129 listed paths. This is a reference inventory only: it is not
proof that these exact files exist in AVG5, that their hashes match the
retained stock audit, or that all are needed by the Android 10 product.
No proprietary payload was copied.

### Dependency groups identified

- Audio: primary universal7870 audio HAL, tinyalsa/tinycompress, audioroute,
  Samsung preprocessing/SoundAlive components and RIL audio helper.
- Graphics: Exynos gralloc, EGL/GLES/Mali and Vulkan-related entries.
- Camera: camera HAL, Exynos camera/scaler components and sensor setfiles.
  Camera remains low priority for this project's user requirements, but
  dependencies should not be deleted until the graphics/media build graph
  and init/service dependencies are understood.
- GPS/sensors: gpsd, GPS HAL/wrapper, universal7870 sensors HAL and sensor
  helper libraries.
- WLAN: QCA firmware/configuration files and the qca_cld kernel module.
  The manifest's module path is `lib/modules/qca_cld/qca_cld_wlan.ko`;
  the module is not interchangeable with the kernel's native CNSS driver.
- Bluetooth/radio: Bluetooth configuration/vendor library, WCNSS helper,
  RIL libraries and PLMN data.
- Multimedia/DRM: Exynos OMX codecs, scaler/V4L2/JPEG helpers and DRM files.
- Secure-world-sensitive entries: Trustonic/MobiCore `.drbin`, `.tlbin`,
  registry files, McClient/McRegistry and related daemon paths. These are
  excluded from any blind copy. Do not copy registry payloads, device
  provisioning state, certificates, secure-storage identifiers or secrets.

### Extraction and integration consequences

1. The reference manifest is substantially broader than a handful of HAL
   libraries. A correct vendor set requires dependency closure and init,
   permission, firmware-path, SELinux and service-interface review.
2. The exact AVG5 stock audit already confirms some 32-bit ARM audio,
   graphics and sensor HALs, but the reference manifest alone cannot
   establish a complete AVG5 file list or Android 10 linker compatibility.
3. WLAN must be handled as a separate kernel/firmware integration problem:
   exact module ABI/vermagic and firmware/configuration compatibility are
   required. Do not force-load the stock module into a different kernel.
4. Camera may be deferred as a feature goal, but do not remove its kernel
   or media dependencies speculatively.
5. Secure-world and provisioning-sensitive payloads remain quarantined;
   an Android 10 build must not depend on blindly transplanting them.

### Outcome

This improves the dependency map but does not unlock the vendor gate. The
exact AVG5 AP/CSC bytes, full per-file hashes/ELF dependency closure,
Android 10 HAL compatibility and approved vendor payload are still missing.
No active vendor makefile was generated, no binary was downloaded/copied,
and no Android ROM build was run.
