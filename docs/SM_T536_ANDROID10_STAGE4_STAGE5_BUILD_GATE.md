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
