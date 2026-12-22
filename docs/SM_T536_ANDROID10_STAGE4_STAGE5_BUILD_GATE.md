# SM-T536 Android 10 — Stage 4/5 Build and Verification Gate

Date: 2026-12-21  
Target: Samsung Galaxy Tab 4 Advanced SM-T536 / `matisse10wifikx`  
Target OS: Android 10, LineageOS 17.1 candidate  
Result: **Stage 4 ROM build is BLOCKED; Stage 5 ROM verification is NOT STARTED.**  
This is a source/repository readiness audit only. No device operations were performed.

## Executive result

The project has enough evidence to build the pinned stock-era kernel in CI, but it does not yet contain a buildable Android 10 product. It would be misleading and unsafe to start a full ROM build or claim Stage 4/5 completion.

The repository currently contains research documents and deliberately incomplete templates. The device directory has no active `BoardConfig.mk`, `device.mk`, `AndroidProducts.mk`, or product makefile; the vendor directory and kernel directory contain README placeholders only. The kernel is fetched from a pinned external repository by a kernel-only workflow. No Android 10 source checkout/local manifest or proprietary vendor payload is present.

## Repository completeness audit

| Required build input | Current evidence | Gate |
|---|---|---|
| Android 10 source tree + pinned manifest | No synced source tree or local manifest in repository | BLOCK |
| Active T536 device/product tree | Only `*.template` files; no active product registration | BLOCK |
| Active BoardConfig | `BoardConfig.mk.template` intentionally leaves architecture/boot/partition values unset | BLOCK |
| Kernel integrated into ROM build | External pinned kernel can build `Image.gz` in isolated CI; no ROM kernel integration | BLOCK |
| Vendor proprietary payload | `vendor/samsung/matisse10wifikx/README.md` only; no blobs or vendor makefile | BLOCK |
| Proprietary-files manifest | Inventory template only; no approved exact-AVG5 blob list | BLOCK |
| Exact AVG5 AP/system extraction | Existing audit artifact covers boot/ramdisk and a separate system audit inventory; not a complete preserved AP/system/vendor payload for extraction/reproducible blob generation | BLOCK |
| PIT and partition geometry | PIT filename identified, binary not acquired/parsed; capacities and offsets unknown | BLOCK |
| Boot image/DTB selection | Stock boot header and four DTBs parsed; physical board revision and bootloader selection unresolved | BLOCK |
| Init/fstab/sepolicy | Templates and research only; no active validated Android10 files | BLOCK |
| WLAN module/firmware | SDIO ID matches candidate QCA9377 table; actual AVG5 firmware/boarddata/MAC and module pairing not verified | BLOCK |
| Graphics/audio/sensors/power | Static source/HAL audits only; no Android10 runtime proof | BLOCK |
| Stock restore path | Full verified AP/BL/CSC + PIT restore set not assembled and tested | BLOCK |

## Encryption/storage compatibility gate

### Kernel facts from pinned T536 defconfig/source

- `CONFIG_DM_CRYPT=y`
- `CONFIG_DM_VERITY=y`
- `CONFIG_CRYPTO_AES=y`
- `CONFIG_CRYPTO_CBC=y`
- `CONFIG_CRYPTO_XTS` is disabled
- `CONFIG_CRYPTO_CTS` is disabled
- `CONFIG_F2FS_FS` is disabled
- No `CONFIG_FS_ENCRYPTION`, `CONFIG_EXT4_ENCRYPTION`, or fscrypt implementation/API was found in the pinned kernel source search.

### Android 10 / LineageOS 17.1 userspace facts

- LineageOS 17.1 vold includes both legacy FDE (`cryptfs.cpp`) and file-based encryption support (`FsCrypt.cpp` / `KeyStorage.cpp`).
- The FBE key-storage implementation uses AES-256-XTS key material and fscrypt/keymaster interfaces.
- The T536 kernel evidence above does not establish the required fscrypt/XTS kernel path. Therefore **FBE must be treated as unsupported on the current kernel baseline** until a reviewed kernel port adds and successfully tests the required interfaces and algorithms.
- Stock AVG5 fstab marks USERDATA `encryptable=footer`, which is evidence of a legacy FDE-era design, not proof that Android 10 vold/keymaster integration will work.
- DM-crypt + AES + CBC support makes legacy FDE a possible investigation route, but the actual crypto mode, footer layout, keymaster HIDL version, key derivation, and vold compatibility have not been demonstrated.

### Safe decision

Do not silently disable encryption, do not format USERDATA, and do not change fstab to guess an encryption mode. The encryption strategy remains a build gate. First identify the stock keymaster/gatekeeper/TEE stack and exact footer metadata, then prove either a supported FDE migration path or a properly implemented FBE kernel path on host-side tests. Any device test requires a complete verified stock restore route and adult supervision.

## Wi-Fi gate refinement

- Candidate qcacld native SDIO ID table resolves to vendor/product `0271:0701`, matching the observed T536 SDIO ID.
- Candidate's `CONFIG_CNSS && HIF_SDIO` registration path is incompatible with T536's legacy CNSS registration API. The candidate's native Linux SDIO path with `CONFIG_CNSS` absent is the plausible compile experiment.
- Candidate config contains example fixed MAC addresses; do not reuse these as per-device values.
- Exact-device newer-tree firmware inventory is a reference only. It does not prove the exact AVG5 CLD module, firmware, boarddata/NVRAM and MAC source are mutually compatible.
- No qcacld module has been built for T536, and no Wi-Fi runtime test has occurred.

## What has actually been built

1. Pinned exact-device stock-era kernel source `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` compiled successfully in CI.
2. A second kernel-only CI probe enabled `CPUSETS`, `MEMCG`, and `BLK_CGROUP` in the generated configuration and compiled `Image.gz`.
3. These artifacts are kernel compile probes only. They are not an Android 10 kernel integration, boot image, recovery, system image, ROM ZIP, or flashable package.
4. No Android 10 ROM build has been started; no Stage 5 ROM validation has been run.

## Stage 4 entry criteria

All of the following are required before a full ROM build can honestly start:

- Obtain and checksum a complete exact SM-T536 AVG5 AP package/system image and extract required blobs read-only.
- Obtain the exact SM-T536 PIT binary and parse it offline; verify all partition sizes and image-fit limits against the same firmware family.
- Confirm physical PCB revision/DTB selection and complete boot header/cmdline parameters.
- Create a real Android 10 source manifest and active T536 device/product tree with architecture, boot, partition, init, fstab, SELinux and package settings justified by evidence.
- Reproducibly build the kernel with the Android10-required config, integrate it into the ROM build, and close module/symbol dependencies.
- Establish exact vendor HAL ABI/service compatibility and a defensible WLAN/Bluetooth firmware plan.
- Resolve userdata encryption and keymaster compatibility.
- Preserve a complete stock restore set before any device-side testing.

## Stage 5 verification plan (after Stage 4 artifacts exist)

Host-side checks:
- Verify SHA-256, file type, boot image header/page size/offsets, DTBH entry table and image/partition fit.
- Inspect kernel config, module vermagic/symbol dependencies, SELinux policy compilation, AVB/vbmeta assumptions and filesystem/fstab consistency.
- Verify ZIP contents, updater metadata, target product/codename and absence of unrelated model files.
- Run static checks on init imports, HAL manifests, VINTF compatibility, required firmware files and executable architectures.

Device-side checks must remain deferred until stock restore is verified and an experienced adult supervises:
- Recovery detection and backup/restore rehearsal.
- Boot to recovery/system, display/touch, storage, charging/thermal, Wi-Fi/Bluetooth, audio/sensors, suspend/resume and reboot loops.
- Encryption setup/unlock and data integrity only after the supported encryption path is established.

## Current truthful stage status

| Stage | Status | Meaning |
|---|---|---|
| 1. Device/firmware research | 🟡 Mostly researched | PIT, physical revision and complete AP extraction remain open |
| 2. Android 10 device configuration | 🟡 Research/templates only | No active product/device config |
| 3. Kernel/hardware integration | 🟡 Partial | Kernel-only compile works; HAL/modules/boot/runtime not integrated |
| 4. Full Android 10 ROM build | 🔴 BLOCKED / NOT STARTED | Missing active tree, source manifest, blobs, PIT and integration gates |
| 5. ROM verification | 🔴 NOT STARTED | No ROM artifacts exist to validate |

**Do not label the project buildable or flashable until the Stage 4 entry criteria are satisfied.**


## APF4 exact-device reference update — 2026-12-21

A public APF4 dump for exact model/codename was inspected. It provides boot/recovery image inventory, four Korean MATISSE10 WIFI DTBs, a legacy Wi-Fi init script, fstab, QCA CLD module and QCA firmware/config file names. The init script loads `cnss_sdio.ko`, sets `wlan0`, provisions `/efs/wifi/.mac.info` through `macloader`, and starts legacy supplicant services.

This is APF4, not AVG5. Inventory file names/sizes are not binary payload verification. No APF4 firmware, module, init or fstab was copied into the Android 10 target. The APF4 dump contains no verified PIT geometry. The Stage 4 build gate remains blocked and Stage 5 remains not started for the reasons above. See `docs/SM_T536_ANDROID10_APF4_STOCK_DUMP_CROSSCHECK.md`.


## Active-tree / vendor-payload gate recheck — 2026-12-21

A fresh GitHub Contents API inspection of the current `main` branch confirms:
- `device/samsung/matisse10wifikx/` contains only scaffold templates (`BoardConfig.mk.template`, `device.mk.template`, product templates, fstab/init templates) plus README/overlay notes. No active `BoardConfig.mk`, `device.mk`, `lineage_matisse10wifikx.mk`, or `AndroidProducts.mk` exists.
- `vendor/samsung/matisse10wifikx/` contains only a README, not proprietary HAL/firmware payloads or an active `Android.mk`/manifest.
- The device README explicitly marks the tree "NOT BUILDABLE — RESEARCH SCAFFOLD ONLY" and lists the remaining gates: Android10 graphics/ION/Mali validation, WLAN/BT, touch/DTB, AVG5 HAL dependencies, Android10 kernel adaptation, PIT/partition map, complete product/init/fstab/sepolicy/overlay/proprietary manifest, and verified stock restore route.

Decision: do not rename templates to active files and do not launch a full ROM build. The required product and vendor inputs are absent, and guessed BoardConfig/fstab/proprietary settings would produce an invalid or unsafe image. Stage 4 remains not started; Stage 5 remains blocked until an actual host-built image exists. The kernel-only CI probes remain the only successful builds, not Android ROM builds.
## Public PIT-source search — 2026-12-21

GitHub code search was run for the exact identifiers `matisse10wifikx.pit`, `T536KXU1AVG5`, `SM-T536 PIT`, and `matisse10wifikx boot.img recovery.img`. No matching PIT file or exact AVG5 firmware package was returned. This is only a bounded public GitHub search, not proof that no PIT exists elsewhere. No unrelated-model PIT or partition sizes were substituted. The exact T536 PIT remains a Stage 1/4 blocker; obtain it only from a trustworthy exact-model firmware source and parse it offline before using any partition-size values.

## Exact-model firmware and PIT catalogue lead — 2026-12-21

A broader public-web search found two useful references that were not returned by the earlier GitHub-only search:

- Samsung's official SM-T536 update history identifies build `T536KXU1AVG5` as Android 6.0.1, with release date 2022-07-18 and security patch 2017-06-01.
- SamFw's KOO page lists the full `T536KXU1AVG5` firmware package (1.37 GB), AP/CSC identifiers `T536KXU1AVG5` / `T536KOO1AVG5`, and package MD5 `002ed3d2cb766483ba0105ae48ab2717`. Its child list shows AP, BL and CSC packages; no PIT file is listed as a child.
- A public PIT catalogue explicitly maps `SM-T536` to `MATISSE10WIFI_KOR_OPEN.pit` under Galaxy Tab 4 10.1. This is a valuable exact-model filename/source lead, but the catalogue page itself does not expose a verified downloadable PIT payload in the inspected section.

Evidence links: Samsung official update history `https://doc.samsungmobile.com/SM-T536/000191170327/kor.html`; SamFw exact AVG5 listing `https://samfw.com/firmware/sm-t536/KOO/T536KXU1AVG5`; PIT catalogue `https://www.full-repair-firmware.com/p/pit-files.html`.

Status correction: the earlier GitHub-only search found no PIT, but the broader web search has now found a catalogue entry for the exact SM-T536 PIT filename. The PIT binary is still **not acquired, hashed, parsed, or verified against AVG5**. Do not infer partition sizes from the filename or use it on-device. Stage 1/4 remains blocked pending payload verification and offline parsing.

The exact AVG5 firmware listing is a promising acquisition lead, not proof that the package has been downloaded or independently validated. No firmware or PIT payload was downloaded/imported in this step, and no device-side action was performed.

## APF4 security-stack inventory follow-up — 2026-12-21

A targeted scan of the exact-model APF4 dump inventory found legacy Keymaster/keystore components (libkeymaster1.so, keystore.exynos7870.so), Gatekeeper components (gatekeeper.exynos7870.so, gatekeeperd), Samsung secure-storage/TrustZone-facing components (libtlc_tz_keystore.so, secure_storage_daemon, libsecure_storage.so) and boot/recovery firmware_key.cer entries. The inventory also lists numerous app/system-specific secure-storage ss_id metadata files.

This is filename/size inventory evidence only. It does not establish binary contents, trusted-application/TEE firmware availability, AVG5 equivalence, or Android 10 Keymaster/Gatekeeper HAL compatibility. In particular, a legacy Keymaster 1 userspace library is not proof of a working Android 10 key-management service. Do not copy APF4 security binaries, certificates, secure-storage metadata, or device secrets into the target. Exact AVG5 payload comparison and an Android 10 HAL/TEE compatibility plan remain required. FDE/FBE support remains unresolved.

This follow-up does not clear the build gate: active device/product files, vendor payloads, exact PIT geometry, Android 10 kernel/HAL integration and a host-built ROM are still missing.
## Android 10 Keymaster service reference cross-check — 2026-12-21

A source-level cross-check narrowed the Android 10 security-service target:
- The related Exynos7870 SM-T580 LineageOS 17.1 device tree declares android.hardware.keymaster HIDL 3.0 and packages android.hardware.keymaster@3.0-impl plus android.hardware.keymaster@3.0-service.
- The newer exact-device SM-T536 tree also declares android.hardware.keymaster HIDL 3.0 and packages the same 3.0 implementation/service pair.
- The APF4 inventory, by contrast, only establishes the presence of legacy-looking Keymaster 1-era userspace libraries and Samsung secure-storage components by filename/size. It does not show that those APF4 binaries expose the HIDL 3.0 service interface.

Decision: treat Keymaster 3.0 as a source-backed Android 10 candidate for the T536 target, not as a proven working implementation. Determine whether the AVG5 Keymaster/TEE stack can back the 3.0 service, whether required trusted applications and firmware are available, and whether Gatekeeper is separately supported. No APF4 security binary or metadata is to be copied. The encryption and build gates remain blocked pending exact AVG5 payload analysis and runtime validation.
## Keymaster/Gatekeeper source-tree detail — 2026-12-21

Further inspection of the newer exact-device T536 tree found:
- device.mk packages android.hardware.keymaster@3.0-impl and android.hardware.keymaster@3.0-service; manifest.xml declares android.hardware.keymaster HIDL 3.0.
- sepolicy contains hal_keymaster_default.te and gatekeeperd.te. The latter only provides a small set of allow rules; it does not identify the Gatekeeper hardware implementation or prove enrollment/unlock operation.
- The inspected proprietary-files.txt contains no filenames matching keymaster, gatekeeper, secure_storage, TrustZone or TEE. This does not prove no such dependency exists: it may be supplied through another package, extraction source, or platform path not visible from this manifest.
- The related SM-T580 LOS17.1 tree also contains a gatekeeperd SELinux policy and the Keymaster 3.0 package pair.

Interpretation: Keymaster 3.0 is the strongest source-backed interface candidate so far, but its backing implementation and secure-world dependency chain remain untraced. Gatekeeper remains a separate open item. Do not assume the APF4 gatekeeper.exynos7870.so or libtlc_tz_keystore.so are usable on AVG5/Android 10.
## Exact-device newer-tree secure-world dependency inventory — 2026-12-21

A deeper recursive-tree and manifest audit of the external exact-device SM-T536 tree (ancalina/android_device_samsung_matisse10wifikx, main; Android 15 reference, not an Android 10 source drop) refined the earlier Keymaster finding:

- Its proprietary-files.txt explicitly lists Trustonic/MobiCore-style secure-world payloads: app/FFFFFFFF000000000000000000000001.drbin, numerous app/mcRegistry/*.tlbin trusted-application binaries, bin/mcDriverDaemon, etc/srm.bin, etc/ca.pem, and vendor/lib/libMcClient.so plus vendor/lib/libMcRegistry.so.
- Its device.mk packages android.hardware.keymaster@3.0-impl and android.hardware.keymaster@3.0-service; manifest.xml declares Keymaster HIDL 3.0.
- Its SELinux tree includes tee.te, keystore.te, hal_keymaster_default.te and gatekeeperd.te. tee.te grants access to EFS/provisioning-EFS paths, indicating secure-world integration has device-specific policy and provisioning dependencies.
- The inspected proprietary manifest does not enumerate files literally named keymaster or gatekeeper. That does not mean no Keymaster backing exists: it may be implemented by the generic HIDL service and the MobiCore/Trustonic secure-world stack, but the exact call chain and trusted-application mapping have not yet been proven.

Important distinction: this external newer tree is a substantial exact-device reference and is not the same as this project's own incomplete device/samsung/matisse10wifikx template scaffold. Do not copy Android 15 files or proprietary payloads into the Android 10 project. The secure-world payloads must be sourced from the correct AVG5 baseline, checked for provenance/compatibility, and mapped to the Android 10 Keymaster 3.0 service before encryption or lock-screen security can be considered supported.
## APF4 versus newer exact-device MobiCore init comparison — 2026-12-21

Direct init.rc comparison produced a useful but version-sensitive distinction:

- APF4 stock boot/ramdisk/init.rc actively defines `service mobicore /system/bin/mcDriverDaemon` with three `-r` trusted-application payloads from `/system/app` and `/system/app/mcRegistry`; it also defines `service gatekeeperd /system/bin/gatekeeperd /data/misc/gatekeeper` in `late_start`.
- APF4 init creates `/data/app/mcRegistry`, its TbStorage subdirectory, and `/efs/TEE`. The same init describes `/data` mounting as dependent on Keymaster for file encryption.
- The newer exact-device SM-T536 Android 15 reference tree still lists MobiCore/Trustonic payloads in proprietary-files.txt and retains TEE device/EFS policy references, but its inspected `ramdisk/init.samsung.rc` has `start mobicore` commented out and the entire `service mobicore` stanza commented out. This is a material warning not to transplant APF4's old service startup into a newer Android build without understanding the newer vendor stack.
- The newer reference also packages Keymaster HIDL 3.0 and includes `tee.te`, `hal_keymaster_default.te`, `keystore.te`, and `gatekeeperd.te`; its proprietary list does not name a dedicated gatekeeper/keymaster binary. The actual modern secure-world service chain is not yet traced.
- The AVG5 system audit report inspected so far contains no Keymaster/Gatekeeper/MobiCore entries, but that report is a focused 16-file audit artifact rather than a complete secure-world/vendor partition dump. Therefore this is **not** evidence those files are absent from AVG5.

Conclusion: APF4 proves that its own Android 6.0.1 boot sequence starts MobiCore and Gatekeeper; the newer exact-device tree shows a different init arrangement even though it retains Trustonic payloads and Keymaster 3.0 declarations. Neither establishes the correct Android 10/AVG5 startup sequence. Required next evidence: full exact AVG5 AP/BL/CSC and relevant vendor/boot file inventory, trusted-application provenance and hashes, TEE driver/device-node mapping in the pinned T536 kernel, and the actual Android 10 Keymaster/Gatekeeper implementation path. Keep encryption/lock-screen hardware security marked unsupported until validated. No service configuration or security payload was copied into the target.
## Exact AVG5 secure-world inventory and boot-init verification — 2026-12-21

Correction to the preceding APF4/newer-tree comparison: the statement that the focused AVG5 system audit contained no Keymaster/Gatekeeper/MobiCore entries was incorrect. The audit artifact was re-downloaded and its full path inventory, SHA-256 list and ELF metadata were inspected directly. The artifact does contain these exact AVG5 components.

### AVG5 system image evidence
- Artifact: `sm-t536-avg5-system-audit`, ID `17438534170`, workflow run `50805191248`; artifact ZIP SHA-256 `dd7c4f9332b83a70d622827b7000a63d425401306015243830f57945c0fe5c69`.
- Secure-world payload inventory includes `app/FFFFFFFF000000000000000000000001.drbin`, numerous `app/mcRegistry/*.tlbin`, `bin/mcDriverDaemon`, and `etc/srm.bin`.
- MobiCore client libraries are present: `lib/libMcClient.so` SHA-256 `98a1efe70877304e3c923af8d4022d9f3fa7dffab6f0c7a058612741e7407b50`; `lib/libMcRegistry.so` SHA-256 `e421fa347d4ecd5f8bb2b2506714317ad75f5467db0c2b84b76fbab33e0a39f7`.
- Hardware-backed legacy keystore path is present: `lib/hw/keystore.exynos7870.so` SHA-256 `7de5778e7e80a9fcbd0995e9845a9a933e874bb763086e6fae0bee54ed004da0`; its ELF NEEDED list includes `libMcClient.so`.
- Gatekeeper path is present: `lib/hw/gatekeeper.exynos7870.so` SHA-256 `2d61d5ca506c058ce1a5d7581cbb3604b84f498c2c4c654110d4d1797ac958f1`; its ELF NEEDED list also includes `libMcClient.so`.
- Legacy Keymaster components include `lib/libkeymaster1.so` SHA-256 `ffe7cb3da09ef897963617013c54d6b688464cadf8b26fa428f1d91da4cfd6df` and `lib/libkeymaster_messages.so` SHA-256 `1188597438072ec69806c9871c106e2d8edb7d95a584cfb718074941f5b198f0`.
- Trustonic keystore bridge `lib/libtlc_tz_keystore.so` SHA-256 `2b95bafced54e700103e400521092807160b454ea8f0067e99be9c938cd852c6`; its ELF NEEDED list includes `libtlc_comm.so`, which in turn depends on `libMcClient.so`.
- Secure-storage components include `bin/secure_storage_daemon`, `bin/secure_storage_pm`, `lib/libsecure_storage.so` SHA-256 `66792df7aaab572f750d6d22e0d59dc05b4653149ae53ee998cbc6af488192e6`, and `lib/libsecure_storage_jni.so` SHA-256 `7766d9766b5960dd6dae1ee686377d155ae7e8df5e81d7fec2a03419d4739962`.
- The audited ELF metadata identifies these libraries as 32-bit ARM/EABI5 userspace objects. The inventory also contains many per-component `etc/secure_storage/**/ss_id` entries; do not copy or expose their contents as build configuration.

### Exact AVG5 boot ramdisk service wiring
- Preserved boot artifact: `sm-t536-avg5-boot-preserved`, artifact ID `17421315347`, run `50759806450`. Boot image SHA-256 remains `d17a831a05aa05717e16fcffab1921e367f6b002a1f35a5a7a6904a967c29762`; extracted stock ramdisk gzip SHA-256 `4e0f837a2d8a3dbf247fd8209e755103a7d5aabe9e7c780cf621fc8381f63488`.
- The exact AVG5 `init.rc` defines active `service mobicore /system/bin/mcDriverDaemon` with three trusted-application `-r` payload paths, and active `service gatekeeperd /system/bin/gatekeeperd /data/misc/gatekeeper`.
- `init.samsungexynos7870.rc` contains a separate MobiCore stanza that is commented out; do not confuse it with the active service in the main `init.rc`.
- The Samsung init file defines `service secure_storage /system/bin/secure_storage_daemon` as disabled and starts it only when `ro.securestorage.knox=true` or `ro.securestorage.support=true`. It also creates `/dev/.secure_storage` and restores its SELinux context.
- The ramdisk sets up `/efs/TEE`, `/data/app/mcRegistry`, and `/data/misc/gatekeeper`; ueventd assigns permissions to `/dev/mobicore` and `/dev/mobicore-user`.

### Compatibility conclusion
AVG5 does contain the legacy Trustonic/MobiCore, Keymaster 1, Gatekeeper and Samsung secure-storage stack, and its stock boot ramdisk explicitly wires the daemons and device nodes. This is substantially stronger than the APF4-only inventory evidence. It still does not prove that the Android 6.0.1 legacy HALs can serve Android 10's Keymaster HIDL 3.0 interface, that the pinned kernel exposes all required TEE drivers/device nodes with compatible ABI, or that the legacy storage service can support Android 10 FDE/FBE. The modern exact-device Android 15 tree's commented MobiCore stanza is not a substitute for this exact AVG5 evidence and must not be copied blindly.

Next technical check: map AVG5's `/dev/mobicore`, `/dev/mobicore-user`, `/dev/s5p-smem`, `/dev/t-base-tui`, `/proc/iccc_ready` and TEE-related init operations against the pinned T536 kernel source and its device tree. No security payload was copied, no secret or `ss_id` contents were read, and no tablet-side action occurred.
## Pinned T536 kernel Trustonic driver cross-check — 2026-12-21

The pinned kernel commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` was checked directly after the AVG5 init audit. This resolves an important part of the secure-world dependency question:

- The exact T536 kernel source contains `drivers/gud/gud-exynos7870/MobiCoreDriver/` (Trustonic MobiCore kernel driver) and `security/tz_iccc/`.
- The source defconfig explicitly has `CONFIG_TRUSTONIC_TEE=y`, `CONFIG_TRUSTONIC_TEE_LPAE=y`, `CONFIG_TZ_ICCC=y`, and `CONFIG_SECURE_OS_CONTROL=y`; `CONFIG_TRUSTONIC_TRUSTED_UI` is disabled.
- `drivers/gud/gud-exynos7870/Makefile` builds `MobiCoreDriver/` under `CONFIG_TRUSTONIC_TEE`; its Kconfig supports ARM64 and LPAE. `main.c` registers a `trustonic_tee` character-device class and creates admin/user character devices.
- `security/tz_iccc/tz_iccc.c` creates `/proc/iccc_ready`; writing to it marks ICCC ready and, when SELinux is enabled, invokes secure-world ICCC operations through `mc_open_device`, `mc_open_session`, shared memory, `mc_notify` and `mc_wait_notification`.
- The AVG5 Samsung init fragment's `on property:sys.mobicoredaemon.enable=true` writes to `/proc/iccc_ready`. This is a concrete init-to-kernel-to-Trustonic secure-world integration point.
- The TEE source's `platform.h` has explicit Exynos7870 interrupt and CPU mappings. This is much stronger than merely seeing a `/dev/mobicore` permission line in ueventd.

### What this resolves and what remains
The pinned T536 kernel source includes the Trustonic TEE driver and ICCC bridge, and the source defconfig enables them. Therefore the secure-world kernel driver is not an absent component in the baseline kernel tree. This supports retaining the AVG5 MobiCore/ICCC architecture as a candidate for Android 10.

It still does not prove the run-7 generated `.config` retained these options (that must be checked in the actual CI config), that the built kernel's driver ABI matches the AVG5 userspace/TEE firmware exactly, that the correct TEE trusted applications are provisioned for the device, or that Keymaster HIDL 3.0/Gatekeeper HIDL and Android 10 FDE/FBE can be implemented over the legacy Keymaster 1 / Samsung services. No source code or configuration was changed in this audit.
## Run 7 generated-config verification for Trustonic TEE — 2026-12-21

The actual run-7 CI artifact `sm-t536-kernel-build-probe-run7.zip` (artifact ID `17444893501`) was downloaded and its generated `kernel-config.txt` inspected. It confirms the following options survived `matisse10wifi_00_defconfig`, the cgroup compatibility adjustments, and `olddefconfig`: `CONFIG_TRUSTONIC_TEE=y`, `CONFIG_TRUSTONIC_TEE_LPAE=y`, `CONFIG_TZ_ICCC=y`, and `CONFIG_SECURE_OS_CONTROL=y`. `CONFIG_TRUSTONIC_TRUSTED_UI` remains disabled, as in the source defconfig.

This closes the configuration-preservation check for the TEE/ICCC driver in the successful run-7 kernel compile probe. It does not test runtime communication with the secure world, firmware/trustlet matching, Android 10 Keymaster/Gatekeeper services, or encrypted userdata.
## Android 10 Exynos7870 Trustonic/Keymaster/Gatekeeper reference port — 2026-12-22

A LineageOS 17.1 (`lineage-17.1`) common device tree for Samsung Exynos7870 devices was inspected as an Android 10-era implementation reference: `gonicdroid/android_device_samsung_universal7870-common`. Its proprietary-files list explicitly labels the Trustonic Kinibi/MobiCore set as sourced from Android 10 firmware M105MUBUACWC2 / A600GNUBUACVE2.

### Reference implementation findings
- `rootdir/init.mobicore.rc` starts `/vendor/bin/mcDriverDaemon` at `post-fs`, exports `MC_AUTH_TOKEN_PATH=/efs`, creates `/efs/TEE` and `/mnt/vendor/efs/TEE`, and passes selected `.drbin`/`.tlbin` trusted applications with `-r` arguments. It creates `/data/vendor/mcRegistry` for non-encrypted and post-decryption boot paths.
- `proprietary-files.txt` records `mcDriverDaemon`, `libMcClient.so`, `libMcRegistry.so`, `gatekeeper.exynos7870.so` (renamed to `gatekeeper.universal7870.so`), a set of Trustonic trustlets, and the Android 10 Keymaster 3.0 service/implementation blobs (`android.hardware.keymaster@3.0-service`, its init rc, and `android.hardware.keymaster@3.0-impl.so`). It also lists Samsung Keymaster-related libraries including `keystore.mdfpp.so`, `libkeymaster2_mdfpp.so`, `libkeymaster3device.so`, `libskeymaster3device.so`, and helper/soft-keymaster libraries.
- `common.mk` packages Gatekeeper HIDL 1.0 service and implementation. It deliberately comments out the generic Keymaster 3.0 service/implementation package stanza with the note that Keymaster is provided by vendor prebuilt blobs from `m10lte`. This indicates the prebuilt Samsung Keymaster stack must be treated as a coordinated group rather than replacing it with an unrelated generic service.
- The same device manifest declares both `android.hardware.keymaster@3.0::IKeymasterDevice/default` and the Samsung extension `vendor.samsung.security.skeymaster@3.0::ISKeymasterDevice/default`. `hwservice_contexts` maps the Samsung extension to `sec_keymaster_hwservice`; `hwservice.te` defines that type.
- Gatekeeper's SELinux policy permits its HAL to create/read/write `/efs/TEE/gk_context_*` under EFS/provisioning-EFS labels. The TEE policy grants EFS access and permits the TEE property. File contexts label `/dev/mobicore` and `/dev/mobicore-user` as `tee_device` and `/dev/s5p-smem` as `secmem_device`.

### Relevance to SM-T536
This is a close SoC-family Android 10 precedent for the overall Trustonic + Keymaster 3.0 + Gatekeeper 1.0 architecture. It demonstrates a practical migration path from the legacy Android 6 Trustonic daemon to an Android 10 vendor service stack, and confirms that Samsung-specific Keymaster HIDL extension and vendor blobs can be part of the dependency chain.

It is not an exact SM-T536 port: the source device family and firmware are different, and even the proprietary-files list names other model firmware. Do not copy its binaries, trustlets, `.rc`, SELinux rules, EFS paths, or Keymaster implementation without proving exact compatibility and licensing. In particular, T536's AVG5 Trustonic trustlet set may differ from M105/A600 and the T536 bootloader/TEE secure OS must accept any selected payload. The T536 exact-device Android 15 tree declares standard Keymaster 3.0, but this does not prove its implementation is Android10-compatible.

### T536-specific design decision (provisional)
- Keep the pinned T536 kernel's existing Trustonic TEE + ICCC support enabled; run-7 generated config confirms these options survive configuration.
- Treat the AVG5 `mcDriverDaemon`, `libMcClient`, `libMcRegistry`, Keymaster1/keystore and Gatekeeper binaries/trustlets as the exact-device baseline evidence. Preserve them for dependency analysis, not as an automatically approved Android10 blob set.
- Android 10 target likely needs a Keymaster 3.0 HIDL-facing service/adapter plus Samsung-specific implementation/extension if required by the selected vendor stack. The exact mapping between the AVG5 Keymaster1 HAL, Samsung `skeymaster` service, `libkeymaster3device` and Trustonic trustlets remains unproven.
- Gatekeeper HIDL 1.0 can be investigated separately from Keymaster, using the exact AVG5 `gatekeeper.exynos7870.so` and EFS context behavior as the baseline. Do not silently substitute software Gatekeeper if hardware-backed authentication is a desired acceptance criterion.
- The T536 kernel defconfig disables `CONFIG_TRUSTONIC_TRUSTED_UI`; therefore `/dev/t-base-tui`/Trusted UI is optional and must not be treated as a prerequisite for basic Keymaster/Gatekeeper operation.

Next checks: inspect the Samsung Keymaster HIDL interface/implementation source and vendor service rc from the Android10 reference, identify the actual service process and required libraries, then compare those interfaces and dependencies to AVG5. No foreign proprietary binary or trustlet was copied into the T536 target.
## Samsung Keymaster 3.0 extension cross-check — 2026-12-22

A further Exynos7870 Samsung Android 10-era dump/proprietary manifest cross-check found the vendor implementation file `vendor/lib/hw/vendor.samsung.security.skeymaster@3.0-impl.so` alongside `vendor/bin/hw/android.hardware.keymaster@3.0-service`, its service rc, `vendor/lib/hw/android.hardware.keymaster@3.0-impl.so`, and `vendor/lib/hw/keystore.mdfpp.so`. This corroborates that the Samsung `vendor.samsung.security.skeymaster@3.0` interface seen in the universal7870-common VINTF manifest is backed by a separate vendor implementation library in at least one Samsung Exynos7870 Android 10 firmware family.

This is additional architecture evidence only. The exact AVG5 T536 inventory does not establish the presence of this HIDL 3.0 implementation; its legacy Keymaster1/Trustonic libraries are a different stack. The file must not be borrowed from another model. The target still needs a T536-compatible bridge or a verified exact-device Android10 vendor implementation, with all Trustonic trusted applications and EFS provisioning dependencies matched.

## Rapid Stage 4–5 repository readiness recheck — 2026-12-22

The active repository tree was inspected rather than relying only on prior notes.

### Confirmed repository state
- `device/samsung/matisse10wifikx/` contains template-suffixed scaffold files only: `AndroidProducts.mk.template`, `BoardConfig.mk.template`, `device.mk.template`, `lineage_matisse10wifikx.mk.template`, `fstab.samsungexynos7870.template`, `init.matisse10wifikx.rc.template`, and `proprietary-files.txt.template`. No active Android product/device makefiles are present.
- `vendor/samsung/matisse10wifikx/` contains only a README. There is no approved proprietary blob payload set.
- Existing CI history's latest successful run is run 7, the pinned-kernel compile probe. It is not a full Android build.
- The repository's current workflow inventory contains audit/reference-collection and kernel-probe workflows; no complete LineageOS 17.1 ROM build workflow is present.
- No ROM zip, target-files package, Android 10 boot image or recovery image has been produced.

### Decision
Stage 4 remains blocked before the full ROM build. It would be misleading to start or claim a ROM build with template-only product configuration and an empty vendor tree. Stage 5 remains not started because there is no ROM artifact to inspect.

### Work completed in this recheck
- Corrected `vendor/samsung/matisse10wifikx/README.md` to identify Android 10 as the target and explicitly document the empty/unapproved vendor state (commit `61a17d5cbdae9b0b4d718419f3e3d4d6c0463d31`).
- Updated `docs/BUILD_READINESS.md` with the Stage 4–5 gate recheck and acceptance criteria (commit `56fc48972ffbe0e35b6d6d70c9381c06e8942e9c`).

### Fastest remaining path
1. Extract and audit the exact AVG5 vendor payloads with hashes, ELF dependencies and licensing/provenance checks.
2. Acquire and parse the exact SM-T536 PIT; confirm partition geometry and boot/recovery packaging.
3. Promote only verified scaffold values into active Android 10 product/device files.
4. Resolve WLAN CLD, graphics/ION/Mali, audio/sensor and Keymaster/Gatekeeper interfaces.
5. Add and run a reproducible full-ROM build workflow.
6. Run static artifact checks, then separately prepare supervised device validation and stock recovery.

No device partitions, bootloader, recovery or firmware were modified. No foreign-device blobs or guessed partition values were added.


## Newer exact-device tree: Android-version and configuration quarantine — 2026-12-22

A read-only inspection of `ancalina/android_device_samsung_matisse10wifikx`
(main branch) examined `device.mk`, `lineage_matisse10wifikx.mk`,
`AndroidProducts.mk`, `BoardConfig.mk`, `manifest.xml` and
`proprietary-files.txt`. This is a newer Android 15 reference tree, not an
Android 10 device configuration.

Useful reference facts:
- It identifies PRODUCT_DEVICE as `matisse10wifikx`, model SM-T536 and
  Exynos7870; its product makefile uses 64-bit userspace plus 32-bit
  compatibility.
- Its manifest declares newer HIDL services including audio 5.0, sensors
  1.0, graphics allocator 2.0 and related services.
- It lists Samsung/Trustonic secure-world payload names and legacy Exynos
  graphics/WLAN proprietary dependencies; these are dependency leads only.

Explicit quarantine / do-not-copy findings:
- The newer BoardConfig contains concrete boot/recovery/system/userdata/cache
  partition-size constants. They are not accepted for Android 10: exact AVG5
  PIT bytes and partition geometry have not been acquired or parsed.
- It sets Android15-specific build and kernel paths, 64-bit userspace and
  product/service choices. None are validated against the Android10 target.
- The newer product makefile includes Go/product defaults and package
  selections that are unrelated to the current Android10 build gate.
- Its proprietary manifest is a file-name/dependency list, not the actual
  AVG5 blob payload and not proof that those blobs match AVG5.
- Its init, fstab, SELinux, MobiCore, graphics and vendor configuration must
  not be copied wholesale into the Android10 tree.

Decision: use this repository only as a source of exact-device dependency
questions and interface leads. Do not promote any partition constants,
product files, vendor binaries or init/security policy into the Android10
target without version-specific evidence and validation.

No source files from the newer tree were copied into the project target.
No active Android10 device configuration was created. No firmware was
downloaded; no device/ADB/Odin/flash/partition operation was performed.


## Android 10 device-template field audit — 2026-12-22

The current repository templates were re-read directly:
- `BoardConfig.mk.template`
- `device.mk.template`
- `lineage_matisse10wifikx.mk.template`
- `AndroidProducts.mk.template`
- `fstab.samsungexynos7870.template`
- `init.matisse10wifikx.rc.template`

### Fields with reliable identity evidence
- Product identity candidate: `matisse10wifikx`, Samsung SM-T536, Exynos7870.
- Stock userspace ABI: 32-bit ARM (`armeabi-v7a`, `armeabi`).
- Kernel architecture: ARM64, with 32-bit compatibility support in the pinned kernel baseline.
- Stock init uses `ro.zygote=zygote32`.
- Stock boot image observations already recorded: legacy boot image v0 style, 2048-byte page, base/offset evidence from the preserved boot image audit.
- Stock block-device by-name root: `/dev/block/platform/13540000.dwmmc0/by-name/`.
- Stock fstab names SYSTEM, CACHE, USERDATA, EFS and HIDDEN, but its Android 6 mount flags are not accepted as Android 10-ready.

### Do not activate yet
1. **Userspace architecture:** 32-bit-only product is a candidate, not a final decision. Resolve Android 10 branch support, vendor ABI/dependencies, binder configuration and framework build rules before choosing `TARGET_ARCH`.
2. **Kernel/boot packaging:** stock offsets and DTB observations are useful evidence, but Android 10 boot image generation, DTB append/placement, cmdline and recovery packaging still need a reproducible parser/build comparison.
3. **Partitions:** no exact AVG5 PIT has been parsed. Do not set partition sizes, offsets or image-fit limits.
4. **Fstab:** do not carry over Android 6 `verify` or `encryptable=footer` options without Android 10 fs_mgr, encryption and recovery validation. First-stage mount design is unresolved.
5. **Init/services:** do not copy stock Wi-Fi supplicant services or bulk sysfs permissions. Reconcile Android 10 Wi-Fi HAL/supplicant ownership, module load path, firmware, device nodes and SELinux labels.
6. **Packages/vendor:** no verified AVG5 proprietary payload exists in the vendor tree. Keep product package list and vendor makefiles unpopulated.
7. **SELinux/VINTF:** active policy and manifest must be derived from the chosen Android 10 branch and verified T536 interfaces, not copied from Android 15.

### Current conclusion
The templates contain a useful inventory of evidence and unknowns, but are correctly still templates. Promoting them to active build files now would require guesses in architecture, boot packaging, partition geometry, mount/encryption, service ownership and vendor dependencies. Stage 2 therefore remains a research/template stage, not an active device configuration. Stage 4 remains blocked before full ROM build; Stage 5 remains not started.

No active product files were created, no vendor blobs copied, and no device-side operation performed.


## Android 10 reference BoardConfig follow-up — 2026-12-22

The SM-T580 LineageOS 17.1 Exynos7870 reference was inspected at source level.
It confirms a concrete Android 10-era mixed-ABI pattern (ARM64 + ARM32,
Cortex-A53) and explicitly enables 64-bit Binder. It also separates
`TARGET_BOARD_PLATFORM=exynos5` from `TARGET_SOC=exynos7870`, and uses
legacy `system/vendor` layout and custom separated-DTB boot packaging.

These are now recorded as T536 investigation candidates only. The T580
partition sizes, boot offsets, fstab, Wi-Fi module settings and board-specific
recovery/display values are expressly excluded from reuse. T536's exact
AVG5 PIT and boot packaging still govern those decisions.

The BoardConfig template remains inactive. Stage 2 scaffold creation and preparation documentation are complete, but final buildable device/product configuration is still blocked by the unresolved input and integration gates listed above.


## Exact AVG5 boot packaging evidence follow-up — 2026-12-22

The exact KOO AVG5 boot image's v0-style header, 2 KiB image page size,
kernel/ramdisk load addresses and offsets, and Samsung DTBH v2 four-slot
DTB container are now consolidated in the boot-flow plan. A key distinction
is recorded: boot-image page size is 2048 bytes, whereas the ARM64 kernel
defconfig uses 4 KiB kernel pages. These are not interchangeable.

This narrows the boot packaging investigation but does not finish it:
Android 10 mkbootimg output must reproduce or deliberately replace Samsung
DTBH packaging and the trailing SEANDROIDENFORCE marker. The SM-T580 custom
mkbootimg/DTB tool remains reference-only. No test boot image was generated.

Architecture notes are also reconciled: the active hypothesis is 64-bit
Android userspace with 32-bit compatibility, based on LOS17.1 Exynos7870
reference and exact-device newer tree, while AVG5's stock HALs/zygote are
32-bit. This still requires Android 10 build and vendor ABI validation.


## Exact T536 DTBH generator source lead — 2026-12-22

A public Exynos7870 `dtbgen.sh` explicitly enumerates the four
`matisse10wifi_kor_open_00..03` DTBs, uses DTBH platform/subtype codes
matching AVG5, aligns DTB output to 2048 bytes and invokes
`scripts/dtbTool/dtbTool`. This substantially narrows the DTBH generator
research. It remains an unexecuted source lead; it is not a tested Android
10 packaging pipeline. Tool version, pinned-kernel correspondence,
header/checksum, Samsung trailer, S-BOOT selection and PIT capacity remain
open. No boot image was generated.


## DTBH C implementation and gzip compatibility — 2026-12-22

Follow-up source inspection confirmed the public Exynos7870 dtbTool C
implementation: DTBH v2 header, 32-byte/eight-word entries, root-property
extraction for chip and hardware-revision ranges, and page-aligned FDT
payloads. The exact T536 script supplies the same platform/subtype codes
and 2048-byte page size as the stock image analysis.

A critical cross-device difference was found: the pinned T536 defconfig
has `CONFIG_RD_GZIP=y`, while LZMA is disabled; the AVG5 ramdisk is gzip.
The newer SM-T580 `mkbootimg-dt` helper explicitly assumes an LZMA-only
kernel and rejects gzip. It is therefore not a drop-in T536 helper.
Keep gzip as the evidence-backed baseline.

The helper's legacy v0 DT append and header image-ID patching are useful
reference concepts, but its handling of the T536 SEANDROIDENFORCE tail,
S-BOOT and AVB remains unproven. Byte-for-byte host-side comparison of
DTBH records/slots and boot header remains open. No boot image was built.


## DTBH tool safety and scope gate — 2026-12-22

The inspected public T536-family `dtbgen.sh` is a DTB/DTBH generation
helper, not a complete Android boot-image builder. It assumes a fixed local
Linaro toolchain path and removes all files in its generated DTB output
folder before compiling. Do not execute it directly in a shared or uncertain
working directory. Any future test must be isolated in a disposable host
worktree with a verified empty output directory and copied input DTBs.

Its output alone cannot establish boot-image header/image-ID correctness,
SEANDROIDENFORCE trailer handling, signing, AVB policy, S-BOOT acceptance,
or partition fit. It also comes from a public Exynos7870 reference commit,
not yet proven identical to the pinned T536 kernel source revision. The
script and tool remain unexecuted; no boot image exists. Stage 4 remains
blocked and Stage 5 remains not started.


## Exact AVG5 boot/DTBH/trailer host-side revalidation — 2026-12-22

Reopened the preserved exact AVG5 boot artifact and recomputed the boot image SHA-256; it matches the recorded hash. A fresh host-side structural parse confirmed a 2,048-byte legacy image layout, DTBH v2 with four entries, a 460,800-byte DTBH block beginning at offset 16,887,808, and four valid FDT payload headers with revision ranges 0..0, 1..1, 2..2 and 3..255.

The 460,800-byte DTBH length matches the preserved boot-header metadata's DT-size field. A further 288-byte trailer remains after DTBH; it begins with SEANDROIDENFORCE and includes additional binary bytes. Its signature/verification semantics are not decoded or claimed.

This removes uncertainty about the static AVG5 DTBH block boundary and record layout, but does not resolve S-BOOT acceptance, signature/trailer verification, actual board revision, or image-fit/partition constraints. No Android 10 boot image was generated. Stage 4 remains blocked; Stage 5 remains not started.


## DTBH generator and legacy header cross-check — 2026-12-22

The exact AVG5 image's word at byte offset 40 is 460,800. A fresh read confirms this is the DTBH size field and not an Android modern header-version value. It matches the DTBH block length calculated from its four-entry table and the preserved boot-header metadata. The integrated inspector now cross-checks all three values and reports the separate 288-byte suffix.

A same-SoC Exynos 7870 DTBH generator reference and the generic LineageOS Samsung DTBH implementation both use the observed v2 record shape, platform/subtype codes, 0x20 entry delimiter, 2,048-byte page padding and DTB payload layout. These are format references only, not proof of the exact source revision used for AVG5. Generic LineageOS boot rules append a 16-byte SEANDROIDENFORCE marker, while AVG5 contains a 288-byte suffix with additional opaque bytes; the target suffix must not be simplified based on that generic rule.

Latest synthetic parser CI run 50922380138 passed. Stage 4 remains blocked before full ROM build; Stage 5 remains not started.


## Exact AVG5 DTB root selector cross-check — 2026-12-22

A fresh read-only parse of the four FDT payloads inside the preserved exact AVG5 boot image confirmed that every DTBH entry matches its FDT root selector properties. The actual payloads identify MATISSE10 WIFI KOR rev00, rev01, rev02 and rev03; their chip property is 7870 / 0x1ebe, platform is android, subtype is samsung, and revision ranges are 0..0, 1..1, 2..2 and 3..255. The root compatible strings include the matching revision-specific board name and samsung,exynos7870.

This resolves the static DTBH-entry-to-FDT selector consistency question for AVG5. It does not reveal the tablet's physical board revision, bootloader's live selection decision, Samsung signature validation, or successful boot behavior.

The DTBH inspector now parses FDT root selector properties and compares them with DTBH entry fields; mismatches are intended to fail inspection. Synthetic tests cover a valid matching block and a deliberately mismatched selector. The selector-metadata parser CI run `50923083010` subsequently completed successfully, as recorded below; the exact AVG5 image parse remains host-side evidence, not device boot validation.


The selector-metadata parser CI run `50923083010` completed successfully. Synthetic unit tests passed, including a deliberate DTBH/FDT selector mismatch rejection. The exact AVG5 image itself was separately parsed on the host; this does not constitute device boot validation.

## Additional DTBH guardrails — 2026-12-22

The four exact AVG5 entries all use `space=0x20` and non-reversed hardware-revision ranges. The host inspector now rejects entries with an unexpected `space` value or reversed revision range and requires the FDT_END token to occur after all nodes are closed. Synthetic tests cover both DTBH guardrails. Latest CI run `50923449796` passed. This does not change the build gate: Stage 4 remains blocked before full Android 10 ROM build and Stage 5 remains not started.

## S-Boot DTBH selection evidence boundary — 2026-12-22

A further public cross-device comparison found a documented and source-implemented DTBH selection policy in the Starbite project for Samsung Exynos9810 (commit 75176551f3234c4e662d04da6e81f5918dbff621; `shim/starlte/dtmerge.c`, `dtbh_pick` and `fdt_board_id`). That implementation first looks for a DTBH entry whose chip matches and whose inclusive hardware-revision range contains the selected revision; its revision source is S-Boot's `/chosen/revision` when present, otherwise the base FDT root `model_info-hw_rev`. It then has a same-chip fallback pass. The project's documentation describes observed S-Boot FDT state on its own Exynos9810 device.

This is useful as a testable Samsung-family hypothesis, not as proof of SM-T536 / Exynos7870 S-BOOT behavior. The Starbite implementation is a host-side selector/merge implementation for a different SoC and board; it is not Samsung's T536 bootloader source. The exact AVG5 image establishes that the T536 DTBH entries carry four revision ranges, but no T536 S-Boot FDT capture, UART boot log, or source code currently establishes the runtime revision source, fallback policy, or selected entry. Do not choose a T536 DTB based on the Starbite policy alone.

A same-SoC Exynos7870 J7xelte public bring-up report also shows a S-Boot boot path and a revision-specific DTBH metadata build, but it does not establish the T536 selection algorithm. No change to the target boot packaging or selector policy is authorized by these cross-device references.


## Consolidated 2026-12-22 host-side research batch

The following additional read-only work has now been completed and recorded:

1. Exact AVG5 system-image ELF census: 543 records, 541 ELF32 ARM and two ELF64 AArch64 (the QCA CLD WLAN kernel module and `lib64/libSecMMCodec.so`). The audited hardware HALs are ELF32 ARM.
2. Direct HAL dependency mapping was expanded for audio, graphics/HWC, Mali/ION, Bluetooth, GPS, sensors, power and secure-world HALs. Seven candidate unresolved dependency names were identified for exact path/symlink resolution.
3. Critical HAL and WLAN module SHA-256 values and radio firmware/configuration candidate paths were recorded. Six `secure_storage/**/ss_id` files are explicitly excluded from extraction/copying.
4. LineageOS 17.1 make logic was checked: `TARGET_ARCH := arm` is the direct 32-bit userspace path; `TARGET_2ND_ARCH` is optional; ARMv8-A AArch32/Cortex-A53 code generation is supported. The ARM64 kernel remains independently selected with `TARGET_KERNEL_ARCH := arm64`. Do not rely on `FORCE_32_BIT` because no direct consumer was found in the selected build/vendor source.
5. The four Korean target DTS variants and GPIO includes were inspected. rev00, rev01, rev02 and rev03 use different revision selector ranges; rev01 and rev02 have material GPIO differences. Common DTSI clues include FTS touchscreen, K2HH accelerometer, 1280x800 DECON/DSIM display, WLAN_EN/host-wake and SM5703 power/battery nodes. The inherited J7 model label and SELinux-disabled bootarg are flagged; the included modem data must not enable cellular services on the Wi-Fi model without evidence.

Detailed reports:
- `docs/AVG5_ANDROID10_ELF_ABI_DEPENDENCY_AUDIT.md`
- `docs/SM_T536_ANDROID10_HAL_ABI_MATRIX.md`
- `docs/SM_T536_ANDROID10_DTS_BOARD_REVISION_AUDIT.md`

### What this batch does not change

These checks do not create the missing Android 10 source checkout, active device/product configuration, exact AVG5 proprietary vendor payload, exact AVG5 PIT, encryption implementation, or Android 10 runtime proof. The source DTS is not asserted to be byte-identical to the AVG5 DTB payloads. No boot image, recovery, ROM ZIP or installable package was built.

## Updated truthful stage status after this batch

| Stage | Status | Remaining decisive blockers |
|---|---|---|
| 1. Device/firmware research | 🟡 Further advanced | Exact AVG5 PIT binary/geometry, physical PCB revision and exact DTB/runtime selection |
| 2. Android 10 device configuration | 🟡 Further advanced, still templates only | Sync/pin LOS17.1 source; run actual product config; build active device/product/init/fstab/VINTF/sepolicy |
| 3. Kernel/hardware integration | 🟡 Static maps expanded; kernel-only build passes | Android10 kernel integration, module ABI, Wi-Fi firmware pairing, HAL/runtime, SELinux and encryption |
| 4. Full Android 10 ROM build | 🔴 BLOCKED / NOT STARTED | Missing source checkout, active device tree, verified vendor payload, PIT and integration gates |
| 5. ROM verification | 🔴 NOT STARTED | No ROM artifact exists |

No device-side operation, ADB operation, flashing or partition modification was performed.
