# SM-T536 APF4 public stock dump — boot, DTB, WLAN and storage cross-check

Date: 2026-12-21
Target: SM-T536 / matisse10wifikx
Reference firmware: T536KXU1APF4 (Android 6.0.1, MMB29K)
Active target remains AVG5 (T536KXU1AVG5) → Android 10 / LineageOS 17.1 candidate.

## Source and trust boundary

Public dump repository: https://github.com/Exynos7870-labs/samsung_matisse10wifikx_dump
Branch: `matisse10wifikx-user-6.0.1-MMB29K-T536KXU1APF4-release-keys`
README identifies exact model codename, Android 6.0.1, fingerprint ending T536KXU1APF4 and ABI `armeabi-v7a,armeabi`.

This is an exact-model public dump, but it is APF4, not the active AVG5 baseline. Its contents are reference-only until binary and configuration equivalence with AVG5 is checked. The dump is not a signed Samsung AP/BL/CSC package and does not provide PIT geometry.

## Newly confirmed APF4 inventory

The repository's `all_files.txt` contains 2,453 inventory entries. Relevant entries include:

- `boot.img`: 17,279,264 bytes
- `recovery.img`: 17,938,720 bytes
- `bootimg/00_kernel`: 16,820,224 bytes
- `bootimg/01..04_dtbdump...`: four DTB files
- `boot/ramdisk/init.wifi.rc`
- `boot/ramdisk/fstab.samsungexynos7870`
- `system/lib/modules/qca_cld/qca_cld_wlan.ko`: 6,051,024 bytes
- `system/etc/firmware/qwlan30.bin`: 599,080 bytes
- `system/etc/firmware/qwlan30_ibss.bin`: 557,516 bytes
- `system/etc/firmware/utf30.bin`: 360,612 bytes
- `system/etc/firmware/otp30.bin`: 24,917 bytes
- `system/etc/firmware/utfbd30.bin`: 8,124 bytes
- `system/etc/firmware/bdwlan30.bin`: 8,124 bytes
- `system/etc/firmware/wlan/qcom_cfg.ini`: 16,086 bytes
- `system/etc/firmware/wlan/WCNSS_cfg.dat`: 10,234 bytes
- `system/lib/libkeymaster1.so`, `libsoftkeymasterdevice.so`, and `system/lib/hw/gatekeeper.exynos7870.so` are listed.

The inventory establishes file names and recorded sizes only. It does not provide file hashes, binary content, firmware compatibility with AVG5, or proof that the active device uses every listed file.

## WLAN init behavior found in APF4

The APF4 `boot/ramdisk/init.wifi.rc` shows:

- On boot, it inserts `/lib/modules/cnss_sdio.ko`.
- It sets `wifi.interface wlan0`.
- It creates `/efs/wifi` and applies permissions to `/efs/wifi/.mac.info`.
- It starts a `macloader` service.
- It defines legacy wpa_supplicant, p2p_supplicant, dhcpcd and hostapd services.

This is stronger evidence that the legacy CNSS SDIO platform module and a separate MAC provisioning path are part of this APF4 software stack. It does not prove the exact module/firmware set is interchangeable with AVG5 or suitable for Android 10. Do not transplant this legacy init file unchanged.

The APF4 fstab uses second-stage/legacy-style mount behavior and lists SYSTEM, CACHE, USERDATA, EFS, HIDDEN, removable SD and USB paths. USERDATA is ext4 with `encryptable=footer`. These APF4 entries are not a source of AVG5 partition capacities and do not resolve Android 10 encryption compatibility.

## DTB observation

APF4 contains four separately named Korean open-market MATISSE10 WIFI DTB candidates (00–03). The rev03 DTS reports:
- model: Samsung MATISSE10 WIFI rev03 board based on Exynos7870
- compatible: `samsung,exynos7870`
- hardware revision: 3

This independently supports the four-candidate DTB family already found in AVG5 research. It does not establish the physical PCB revision in the user's tablet or bootloader DTB selection.

## Comparison with current AVG5 evidence

- AVG5 boot image, DTBH table and four candidate DTBs were independently parsed in the existing project evidence.
- Existing AVG5 system audit records the 32-bit QCA CLD WLAN module path and its vermagic, but does not include the proprietary firmware payload.
- APF4 gives a useful list of likely firmware/config filenames and legacy init behavior, but there is no verified byte-for-byte comparison against AVG5.
- The APF4 stock dump does not list a PIT binary at repository root and its public file inventory is not a partition table.

## Impact on Stage 4/5

This evidence improves the WLAN and boot-reference inventory, but it does not clear the full-ROM build gate. Still missing:
1. Exact AVG5 AP/BL/CSC extraction or equivalent checksum-verified proprietary payloads.
2. Exact Korean SM-T536 PIT binary parsed offline; actual partition capacities and offsets.
3. Active Android 10 product/device files and pinned LineageOS 17.1 source manifest.
4. Android 10 kernel integration, correct DTB/boot image packaging and verified module dependency closure.
5. AVG5 WLAN firmware, board data and per-device MAC source verified against the exact AVG5 CLD module.
6. Keymaster/gatekeeper/TEE and userdata encryption strategy validated for Android 10.
7. Host-side ROM artifacts before Stage 5 static validation can begin.

No binary from APF4 was imported into the Android 10 tree, no proprietary file was copied, no module was built, and no tablet operation or flashing was performed.

## Decision

Use APF4 only as an exact-model reference source. Do not treat APF4 as AVG5, do not copy its WLAN firmware or init file into the target tree, and do not infer PIT sizes from boot/recovery file sizes.


## WLAN config file content check — follow-up

The APF4 `system/etc/firmware/wlan/qcom_cfg.ini` was fetched as base64 because the GitHub connector could not decode the file response as UTF-8. Its decoded visible text contains static example values for multiple interface MAC addresses and a SoftAP MAC address (for example, `Intf0MacAddress`, `Intf1MacAddress`, `Intf2MacAddress`, `Intf3MacAddress`, and `gAPMacAddr`). These are configuration defaults, not verified per-device MAC identity. Do not reuse them in a T536 Android 10 build. The file also contains numerous WLAN tuning parameters; those must not be copied blindly because the APF4 driver/firmware pairing and target board calibration have not been validated.

The APF4 `WCNSS_cfg.dat` was inventoried but not decoded or validated. No WLAN firmware or boarddata payload has been imported.

## Keymaster, Gatekeeper and secure-storage inventory — follow-up

A targeted scan of the APF4 all_files.txt inventory found the following security-related paths (the inventory records path and byte size, not verified binary contents):

- Keymaster/keystore: system/lib/libkeymaster1.so, system/lib/libsoftkeymasterdevice.so, system/lib/libsoftkeymaster.so, system/lib/hw/keystore.exynos7870.so, system/lib/libkeymaster_messages.so, system/lib/libkeystore_binder.so, system/lib/libkeystore-engine.so, and system/bin/keystore.
- Gatekeeper: system/lib/hw/gatekeeper.exynos7870.so, system/lib/libgatekeeper.so, and system/bin/gatekeeperd.
- Samsung secure storage / TEE-facing components: system/lib/libsecure_storage.so, system/lib/libsecure_storage_jni.so, system/lib/libtlc_tz_keystore.so, system/bin/secure_storage_daemon, system/bin/secure_storage_pm, and system/bin/efsks.
- Boot/recovery ramdisk trust-related files: boot/ramdisk/sbin/firmware_key.cer and recovery/ramdisk/sbin/firmware_key.cer.
- The inventory also contains many system/etc/secure_storage/**/ss_id entries and a ss_config; these are APF4-specific secure-storage metadata, not generic Android 10 configuration.

### Android 10 implications

This inventory is evidence that the APF4 Samsung Android 6.0.1 stack contains a legacy Keymaster 1-era userspace path, a Gatekeeper implementation, and Samsung TrustZone/secure-storage integration. It is not evidence that those binaries implement the Keymaster/Gatekeeper HAL versions required by the chosen Android 10/LineageOS 17.1 framework, that the corresponding TrustZone trusted applications/firmware are available, or that the AVG5 payload is byte-identical.

Do not copy APF4 security binaries, certificates, ss_id records, secure-storage metadata, or TEE-related files into the Android 10 target. Do not reuse per-device secrets or provisioning data. The next valid comparison requires exact AVG5 payload hashes/ELF metadata and a source-backed mapping of its Keymaster and Gatekeeper interfaces to the Android 10 framework. Separately, FDE/FBE support remains unresolved against the pinned kernel and Android 10 vold/fs_mgr path.

No security payload was imported, no key material was read or changed, and no device-side operation was performed.
## Android 10 Keymaster interface reference — follow-up

Reference comparison: the SM-T580 Exynos7870 LineageOS 17.1 device tree declares Keymaster HIDL 3.0 and packages android.hardware.keymaster@3.0-impl/service. The newer exact SM-T536 device tree independently declares the same HIDL 3.0 interface and package pair. This is a useful Android 10-era integration lead.

It does not establish that APF4's listed Keymaster 1-era libraries, AVG5 binaries, or Samsung TrustZone trusted applications are compatible with that service. The target still needs an exact AVG5 ELF/dependency and TEE-interface audit. Treat Keymaster 3.0 as a candidate interface only; Gatekeeper and storage encryption require separate validation.