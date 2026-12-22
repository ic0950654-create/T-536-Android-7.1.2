# SM-T536 AVG5 — fresh driver, firmware and HAL inventory

Date: 2026-12-22  
Target: SM-T536 / `matisse10wifikx` / KOO / `T536KXU1AVG5`  
Source: GitHub Actions artifact `sm-t536-avg5-system-audit`, artifact ID `17525404422`, workflow run `51011139283`.  
System image SHA-256: `ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`.

This is a new read-only re-analysis of the exact AVG5 sparse SYSTEM image. The artifact contains file paths, hashes and ELF/module metadata only; proprietary binary and XML payloads were not copied into the repository. The image was mounted read-only.

## 1. Wi-Fi: module dependency and firmware inventory

The exact AVG5 module is present at `lib/modules/qca_cld/qca_cld_wlan.ko`.

- ELF: ELF64 / AArch64 relocatable kernel module.
- `vermagic`: `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`.
- `depends`: `cnss_sdio`.
- SDIO aliases include vendor `0271`, product `0701` (along with a broader supported ID range).
- Module strings include board-data candidates `bdwlan.bin`, `bdwlan11.bin`, `bdwlan13.bin`, `bdwlan20.bin`, and `bdwlan30.bin`, plus generic firmware/board-data loader messages.

Exact AVG5 firmware/config inventory:

| Path | SHA-256 |
|---|---|
| `etc/firmware/bdwlan30.bin` | `03adc099d3289cf95b1bd7756ba81682dfc6f66809c057385996ea816c1511a0` |
| `etc/firmware/bdwlan32.bin` | `8683dbd1b2c0cd4743dea9d1864ea66503afa72e669a428cff927e01972a97dc` |
| `etc/firmware/qwlan30.bin` | `cca86da4f44aa291e42d029390d23e50fcb02d74a1455993d26f817ca506cb42` |
| `etc/firmware/qwlan30_ibss.bin` | `11648660d2b7ec3b46bb26b92557e4e61220577412fbf1e4f9ebc647afe2402b` |
| `etc/firmware/wlan/WCNSS_cfg.dat` | `809289312e2ae46740eb73216355cb04475991a7a0f544a5400fd04bf0709a57` |
| `etc/firmware/wlan/qcom_cfg.ini` | `f057aaf9c362d94b703aa9186cc81c80ea582df4a0b8369d902923f939244197` |

**What this closes:** the exact AVG5 system inventory now confirms the QCA CLD module, its CNSS dependency, its matching `0271:0701` alias, and candidate firmware/board-data files. This is stronger than the earlier inventory-only result.

**What remains open:** the module's actual runtime firmware request sequence and which board-data variant is selected are not established by the strings/path inventory. Do not assume that every listed file is requested, rename files, or copy a different model's firmware. Module vermagic alone is not a full symbol-version or runtime compatibility proof.

## 2. Bluetooth: vendor stack and TLV file inventory

The exact AVG5 system contains:

- `lib/hw/bluetooth.default.so` (ELF32 ARM).
- `lib/libbt-vendor.so` (ELF32 ARM; direct dependencies include libcutils, liblog, libc++, libdl, libc and libm).
- `etc/bluetooth/bt_stack.conf` and related Bluetooth configuration files.
- `bin/wcnss_filter`, whose retained strings include `/dev/ttySAC0`, `WCNSS_FILTER`, and `wc_transport.hci_filter_status`.

TLV/OTP firmware candidates present under `etc/firmware/`:

- `rampatch_tlv.img`
- `rampatch_tlv_1.3.tlv`
- `rampatch_tlv_2.1.tlv`
- `rampatch_tlv_3.0.tlv`
- `rampatch_tlv_3.2.tlv`
- `rampatch_tlv_tf_1.1.tlv`
- `nvm_tlv.bin`
- `nvm_tlv_1.3.bin`
- `nvm_tlv_2.1.bin`
- `nvm_tlv_3.0.bin`
- `nvm_tlv_3.2.bin`
- `nvm_tlv_tf_1.1.bin`
- `otp30.bin`

**What this closes:** exact AVG5 Bluetooth vendor-library presence and a set of candidate controller firmware/config files are now confirmed. The UART/WCNSS clue is reinforced by the exact system binary.

**What remains open:** no retained evidence maps the target controller to a particular rampatch/NVM pair or proves the precise HCI attach/transport sequence. File presence is not proof of the request path. Do not invent an `hciattach` command or enable HCIUART based only on these filenames.

## 3. Audio and sensors: exact target modules and config paths

Confirmed exact AVG5 files:

- `lib/hw/audio.primary.universal7870.so` (ELF32 ARM).
- `lib/hw/audio_policy.default.so` (ELF32 ARM).
- `etc/audio_policy.conf`, `etc/audio_effects.conf`.
- `etc/mixer_paths.xml`, `etc/mixer_paths_rev03.xml`.
- `lib/hw/sensors.universal7870.so` (ELF32 ARM).

The audio primary module's direct dependencies include tinyalsa, tinycompress, audioroute, Samsung post/pre-processing libraries, NXP preprocessing, `libaudio-ril.so`, and Samsung RIL client libraries. Preserve and analyze this full dependency family; do not remove RIL-named libraries merely because the tablet is Wi-Fi-only.

**What this closes:** exact target audio and sensor HAL module filenames and the two board-specific mixer XML paths are confirmed. The previous RT5659 machine-driver finding remains the best-supported kernel path.

**What remains open:** the artifact did not include XML contents, so route selection, mixer controls, and effect configuration are not yet reviewed. The Android HAL API versions and Android 10 compatibility of the audio/sensor modules remain unverified.

## 4. Other HAL inventory findings

- `lib/hw/power.exynos5.so` is present; exact API behavior and Android 10 compatibility remain open.
- The only lights module found in the retained SYSTEM inventory is `lib/hw/lights.goldfish.so`; it is an emulator-named module and is not evidence of a target lights HAL.
- No target-specific Health or Thermal HAL provider was identified in this SYSTEM inventory. Kernel battery/charger and TMU support do not themselves supply Android 10 Health/Thermal HAL services.

## 5. Exact hashes for selected HAL files

| Path | SHA-256 |
|---|---|
| `lib/hw/audio.primary.universal7870.so` | `556661600b9ac2dcf19820e3f22fd3f60df26625744cc6911b8fc1b01466924b` |
| `lib/hw/audio_policy.default.so` | `f3f867984cfb46c8d940fb9d1999b8a454f46c54613067726961fafa6f50a30b` |
| `lib/hw/bluetooth.default.so` | `a8e5362cdb137904fb931e9a6a92ede85441cf0a21873f15e35d2c4269b09d40` |
| `lib/libbt-vendor.so` | `df47c3038434206fae37a4bc6239f396f3c1b9462039d2a0936cee4e531529c4` |
| `lib/hw/sensors.universal7870.so` | `f65c5c534520cd49ef016f8a28013d0dd05f10eeb7eb9e1bfe31a660b6b617e0` |
| `etc/mixer_paths.xml` | `3fa7456acb6001563c4a46b2acc88417ab5f2a1bea1a9c44d8177322702c7374` |
| `etc/mixer_paths_rev03.xml` | `b440ae3aabef6f8f3af5a609196bea1c4f4d4087b878b9e43f463901bb43b016` |


## 7. Supplemental ELF dependency-closure check (latest repeated audit)

A fresh read-only review of the latest identical-hash AVG5 SYSTEM audit artifact (artifact ID `17527307434`, workflow run `51011001303`) checked the direct ELF `DT_NEEDED` entries of three relevant binaries against the retained SYSTEM file inventory. This is a path-presence check, not a runtime loader test.

- `bin/wcnss_filter`: all seven direct dependencies (`libutils.so`, `libcutils.so`, `liblog.so`, `libc++.so`, `libdl.so`, `libc.so`, `libm.so`) are present in the image inventory.
- `lib/hw/audio.primary.universal7870.so`: all 19 direct dependencies are present in the image inventory, including `libtinyalsa.so`, `libtinycompress.so`, `libaudioroute.so`, Samsung processing libraries, `libaudio-ril.so`, and Samsung RIL client libraries.
- `lib/hw/sensors.universal7870.so`: all seven direct dependencies are present in the image inventory.

**Interpretation:** these three modules do not show a missing direct-dependency basename in the retained SYSTEM inventory. This does not prove Android 10 linker-namespace compatibility, transitive dependency closure, symbol/API compatibility, service registration, or runtime operation. Keep the full audio dependency family intact during initial integration analysis; do not remove RIL-named libraries merely because the target is Wi-Fi-only.

The latest artifact repeated the same SYSTEM image SHA-256 (`ffdc99f172d560b1fbb4c85108d1e6c74695ca07251741e89477e0149c8ebcf0`), so it adds a reproducibility check, not a different firmware image.

## 6. Remaining work after this audit

1. Map exact QCA CLD firmware and board-data request names/selection using the exact module and matching CNSS source; retain the distinction between candidate files and proven requests.
2. Map the exact Bluetooth controller's HCI attach path and selected TLV pair from the exact userspace/vendor implementation.
3. Obtain the XML/config payload contents for audio policy, effects and mixer routes; review against the RT5659 machine path.
4. Determine Android 10-compatible audio, Bluetooth, sensor, power, Health, Thermal and lights service/HAL implementations.
5. Compare module vermagic, symbol versions and dependencies against the final Android 10 kernel build before integration.

No proprietary binary was redistributed, no active product configuration was created, and no tablet-side operation or flashing was performed. This audit does not make the project build-ready or flashable.
