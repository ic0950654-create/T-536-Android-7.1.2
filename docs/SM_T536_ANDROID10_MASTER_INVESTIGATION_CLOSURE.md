# SM-T536 Android 10 — Master Investigation Closure Matrix

Date: 2026-12-22
Active target: Samsung SM-T536 / `matisse10wifikx` / Exynos7870, direct Android 10 / LineageOS 17.1 candidate.
Purpose: single source of truth for investigation status. Do not repeat a closed research item unless new evidence, source revision, or hardware evidence appears.

## Status definitions

- **CLOSED (research):** available static/public evidence has been checked and recorded. This does not mean the implementation works at runtime.
- **PARTIAL:** some exact evidence exists, but a named proof item remains.
- **BLOCKED — INPUT:** cannot be resolved from retained evidence; requires a specific external binary/document or trusted source.
- **BLOCKED — DEVICE TEST:** requires controlled runtime validation. No test is authorized by this research plan.
- **NOT STARTED:** actual implementation/build has not been performed.
- **NOT APPLICABLE:** no corresponding hardware/feature is established for this Wi-Fi-only model.

A closed item must not be re-investigated just to produce another report. Re-open only if new evidence directly changes its conclusion.

## A. Device identity and baseline

| Area | Finding | Status |
|---|---|---|
| Model/codename/SoC | SM-T536, `matisse10wifikx`, Exynos7870 | CLOSED (research) |
| Stock baseline | KOO, T536KXU1AVG5 / T536KOO1AVG5, Android 6.0.1 | CLOSED (research) |
| Userspace ABI | Exact AVG5 audit reports 541/543 candidate ELF/module objects as ELF32 ARM; the two ELF64 objects are qca_cld_wlan.ko and lib64/libSecMMCodec.so (a 32-bit libSecMMCodec variant also exists) | PARTIAL — 32-bit primary is now the first-build test priority; inspect 64-bit codec usage and complete runtime/linker closure before activation |
| Target release | Direct Android 10 / LineageOS 17.1 candidate; Android 7/8/9 intermediate ports are not prerequisites | CLOSED (decision) |
| Community ROM availability | No verified prebuilt ROM for Korean Exynos SM-T536 in reviewed sources; never substitute Snapdragon/global-model builds | CLOSED (reviewed sources only) |

## B. Board revision, device tree, and hardware

| Area | Finding | Status |
|---|---|---|
| DTB revisions | AVG5 boot contains four bounded DTBs for rev00–rev03; DTBH v2 records/ranges/offsets decoded | CLOSED (static decode) |
| Current DTB report | Previously read selected-DTB property reports rev03; this is not independent PCB measurement | PARTIAL |
| Working board candidate | rev03 is preferred for further source work; physical PCB identity and bootloader selection behavior are not independently proven | BLOCKED — INPUT/DEVICE TEST |
| Rev03 node comparison | Focused 589-node / 4,044-property FDT inspection matched root identity and key touch, SM5703, fuel gauge, accelerometer nodes | PARTIAL — exhaustive semantic comparison not completed |
| DTS anomaly | Earlier plural/singular pinctrl-property concern was rechecked; the touchscreen regulator driver parser and DTS property names match. Physical wiring/regulator behavior and runtime touch remain unverified | CLOSED (source-name comparison); runtime PARTIAL |
| Touchscreen | rev03 uses STM FTS at I2C 0x49; source-level driver parser/property-name comparison found matching names; physical wiring, regulator behavior and runtime touch remain unverified | PARTIAL / DEVICE TEST |
| Display/panel | DECON/DSIM, 1280x800, panel `ili101al06`, TC358764 recorded in device source; runtime modeset/panel sequencing not proven | PARTIAL / DEVICE TEST |
| GPIO variants | Four Korean board DTS variants contain material GPIO/pinctrl differences; preserve variants until revision is independently confirmed | CLOSED (comparison); hardware selection blocked |
| Accelerometer | K2HH at I2C 0x1d and driver binding/property names checked | PARTIAL — calibration/orientation/runtime input mapping unknown |
| Camera | SR544/SR259 camera nodes/drivers exist; user priority is low, but dependencies must not be removed before closure | PARTIAL |
| USB | Kernel config/source indicates Samsung Android USB gadget/MTP support; host/device mode, charging/data behavior not validated | PARTIAL |
| Storage | eMMC, EXT4, microSD-related kernel support indicated; actual card, mount, fsck and encryption behavior not validated | PARTIAL |
| GPS/RIL | Model is Wi-Fi-only; cellular RIL/modem path is not a product requirement unless exact hardware evidence contradicts this | NOT APPLICABLE (cellular RIL) |
| Bluetooth | Exact DTS identifies QCA6174; pinned power driver matches it and GPIO order maps BT_EN GPD4_0, BT_WAKE GPA1_2, HOST_WAKE GPA1_6. AVG5 init grants `/dev/ttySAC0` and `rfkill0`, and starts `wcnss_filter` on `wc_transport.start_hci=true`. Exact firmware request names and HCI attach sequence remain unknown | PARTIAL — power/init chain mapped; firmware/attach BLOCKED — INPUT |
| Wi-Fi | Stock init loads `cnss_sdio.ko`; exact DTS/source names match for `vdd-wlan-supply`, WLAN_EN GPD3_6 and HOST_WAKE GPA2_2, using active-high `cnss_dcdc_en` on GPA0_6. QCA CLD module is ELF64 with SDIO alias `0271:0701` and 3.18.14 ARM64 vermagic. Android 10 HIDL Supplicant/Hostapd path and optional Vendor HAL/legacy shim boundary researched; exact userspace driver/HAL, firmware/NVRAM mapping, regulatory data and module load sequence remain unproven | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — EXACT VENDOR PAYLOAD/ABI/RUNTIME |

## C. Kernel and boot chain

| Area | Finding | Status |
|---|---|---|
| Kernel source | Pinned exact-device Linux 3.18.14 source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` | CLOSED (source identity) |
| Kernel baseline build | Kernel-only CI produced Image.gz; separate cgroup probe enabled CPUSETS, MEMCG, BLK_CGROUP and compiled | CLOSED (kernel-only build) |
| Android 10 kernel integration | Kernel-only build is not Android 10 boot integration; binder/cgroups, init, modules and ABI still require integration validation | NOT STARTED |
| Kernel/Android build contract audit | Exact ARM64 defconfig and output behavior reviewed: Image.gz plus separate DTBs; appended-DTB mode off; module versioning on; base defconfig lacks CPUSETS/MEMCG/BLK_CGROUP despite a separate successful probe | PARTIAL — kernel inputs mapped; Android build invocation, final cgroup config, toolchain pin and module CRC closure remain open |
| Android 10 cgroup compatibility | Generic Android 10 cgroups.json, task_profiles.json and init.rc were cross-read; T536 defconfig enables cgroups/cpu/cpuacct, disables cpuset/memory/blkio, and pinned 3.18.14 tree has no schedtune implementation | CLOSED (generic research); target-specific profile/init reconciliation and kernel config diff remain implementation work pending product inheritance audit |
| Kernel module | CNSS SDIO is modular and stock ramdisk contains matching-name module; exact module vermagic/source/firmware compatibility is not fully proven | PARTIAL |
| WLAN transplant warning | A different Exynos7870 device's newer kernel/driver is not a drop-in replacement for this 3.18.14 vendor kernel | CLOSED (do not transplant) |
| Thermal kernel | Exynos TMU, thermal framework, CPU/GPU cooling, Samsung battery, SM5703 fuel gauge/charger options and source are present | CLOSED (static source) |
| Thermal runtime | Zone enumeration, actual readings, trip/cooling mapping and control behavior unknown | BLOCKED — DEVICE TEST |
| Battery/charger | SM5703 fuel-gauge/charger drivers and battery-temperature protection are present in source | CLOSED (static source) |
| Battery Health HAL | Android 10 Health service/adapter and exact power_supply sysfs semantics not established | NOT STARTED / DEVICE TEST |
| Boot image | AVG5 legacy header, 2048-byte page, kernel/ramdisk split, gzip ramdisk, DTBH v2 and trailing Samsung footer analyzed | CLOSED (static analysis) |
| Boot packaging | Samsung bootloader acceptance of a newly packed image, signature/footer requirements and final DTBH packager behavior unproven | BLOCKED — DEVICE TEST |
| Kernel command line | Stock includes `androidboot.selinux=disabled`; Android 10 target must use enforcing policy and not blindly reuse this flag | CLOSED (finding); implementation not started |
| S-Boot | DTBH record selection algorithm and image acceptance not independently validated | BLOCKED — DEVICE TEST |

Important upstream context: Android 10 uses system-as-root with a first-stage ramdisk and first-stage init mounts. The existing legacy boot image layout cannot simply be repacked using guessed flags. The exact partition and boot strategy must be decided from real partition geometry and bootloader behavior.

## D. Stock firmware, partitions, and vendor data

| Area | Finding | Status |
|---|---|---|
| AVG5 AP | Exact KOO AP downloaded and MD5 verification completed in prior CI; boot.img extracted and SHA-256 recorded | CLOSED (provenance record) |
| Preserved boot artifact | Compact boot/kernel/ramdisk artifact inspected; system audit artifact contains metadata/inventory rather than all proprietary ELF payloads | CLOSED (artifact scope) |
| PIT | Read-only PIT parser and ZIP member-only extractor are implemented with synthetic CI tests; no actual PIT bytes are retained/parsed, and APD1 filename/archive evidence is not proof of AVG5 layout | BLOCKED — INPUT |
| Partition geometry | Names/mounts/filesystems partly known from stock fstab; exact offsets, block counts and capacities unknown | BLOCKED — INPUT |
| Restore package | Complete trusted AP/BL/CSC/PIT restore set is not assembled and verified as a permanent package | BLOCKED — INPUT |
| Proprietary blobs | Path/hash/ELF inventory exists; actual approved complete blob set and reproducible extraction manifest are incomplete | BLOCKED — INPUT |
| ELF dependencies | Seven dependency names remain candidates pending exact partition/path/symlink closure; not confirmed loader failures | BLOCKED — INPUT |
| Security/provisioning blobs | Gatekeeper/Keystore/Trustonic/MobiCore and secure-storage payloads are quarantined; do not copy into provisional vendor tree | CLOSED (scope restriction) |
| Audio XML/config | Exact AVG5 audio HAL and legacy config paths/hashes confirmed; AOSP Android 10 removes legacy `audio_policy.conf` support, so a target `audio_policy_configuration.xml` migration is mandatory. Mixer XML contents and route selection remain unavailable | PARTIAL — CONTENT/ABI INPUT |
| Wi-Fi firmware/config | Exact AVG5 QCA CLD module metadata confirms ELF64/AArch64, `depends: cnss_sdio`, SDIO alias `0271:0701`; candidate `bdwlan30/32`, `qwlan30`, `WCNSS_cfg.dat`, `qcom_cfg.ini` files/hashes inventoried. Runtime request/board-data selection and module symbol compatibility remain unproven | PARTIAL — RUNTIME/MAPPING INPUT |
| Bluetooth firmware/config | Exact AVG5 `bluetooth.default.so`, `libbt-vendor.so`, `wcnss_filter`, UART clue and TLV/NVM/OTP candidate files inventoried; selected firmware pair and HCI attach/transport sequence remain unknown | PARTIAL — RUNTIME/MAPPING INPUT |

## E. Android 10 framework integration

| Area | Finding | Status |
|---|---|---|
| LineageOS base | Official LineageOS/android lineage-17.1 manifest snapshot verified at c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56 (2026-04-08); manifest defaults still include moving refs (lineage-17.1/main/master), and no fully resolved revision lock exists | PARTIAL — manifest snapshot identified; resolved project SHAs/local target manifest remain open |
| Target local-manifest repositories | Exact-device kernel pinned at 0b788fd1dbe22efd0e6b72cceae503dae53cc92b; discovered public T536 device tree and patch manifest are explicitly LOS 22.1 and excluded from LOS 17.1; no approved vendor repo or final local manifest | PARTIAL — kernel candidate pinned; Android 10 device/vendor projects remain unapproved |
| Device tree scaffold | Six core templates exist (`AndroidProducts.mk`, `BoardConfig.mk`, `device.mk`, product makefile, fstab, init), plus proprietary-files inventory template, overlay README, SELinux README and device-tree README; exact stock ramdisk facts and product/BoardConfig evidence matrix are recorded | CLOSED (scaffold creation) |
| Device-tree scaffold review | All nine template/readme files reviewed; no active config values or services should be enabled yet. Corrected stale HWC1.5 claim: HWC1 family known, exact composer `hw_device_t.version` unknown | CLOSED (template audit); activation remains blocked by named inputs |
| LineageOS 17.1 build-system template compatibility | Inspected `android_build` branch semantics: `TARGET_ARCH` required; product discovery uses `AndroidProducts.mk`; PRODUCT_NAME/DEVICE/BRAND required; vendor output accepts vendor or system/vendor; boot packager consumes base/page-size variables | PARTIAL — syntax semantics checked against observed branch commit 71a47798ac090b81c6b7db0b5c470f1fa3e604cd; manifest-resolved SHA still not locked, device values remain unverified |
| Device/product configuration finalization | Templates intentionally remain inactive; no verified PIT, complete vendor set, final ABI/VINTF, first-stage mount or enforcing policy yet | BLOCKED — INPUT / IMPLEMENTATION |
| Vendor tree | No complete generated vendor tree or final proprietary-files manifest | NOT STARTED |
| ABI/VNDK | 32-bit vendor blobs and framework/vendor boundary require exact dependency and VNDK compatibility review | BLOCKED — INPUT |
| VINTF | HAL interface/dependency matrices and generic wrapper patterns have been reviewed and documented | CLOSED (research matrix) |
| VINTF implementation | Integration architecture and safe authoring gates documented; no target manifest/matrix or service fragments approved, and no assemble_vintf/check_vintf run | BLOCKED — EXACT HAL/SERVICE SELECTION, FCM TARGET, PINNED LOS17.1 TREE |
| Init | APF4 reference init imports/services classified; APF4 is not AVG5. No Android 10 init graph is activated | PARTIAL |
| First-stage mount | Android 10 first-stage init, system-as-root, vendor fstab and mount ordering require exact partition map and boot strategy | BLOCKED — INPUT |
| SELinux preparation | SELinux preparation README and enforcing-mode requirements exist; stock `androidboot.selinux=disabled` is documented as a setting to remove | CLOSED (requirements documented) |
| SELinux policy implementation | No target policy rules, contexts, compile or neverallow validation yet | NOT STARTED |
| Encryption | Stock `encryptable=footer` is not accepted as Android 10 FBE design; kernel crypto, metadata, vold and recovery behavior unproven | BLOCKED — INPUT/DEVICE TEST |
| Graphics | Gralloc module API 0.2 confirmed; HWC1 family confirmed. A separate older summary says HWC1.5, but the retained exact API audit does not conclusively decode opened `hw_device_t.version`; treat exact HWC device version as unknown. EGL/GLES/ION closure and composition runtime remain incomplete | PARTIAL |
| Audio | RT5659 is the best-supported machine-driver path; COD3026X is not the enabled machine-card path. All 19 direct ELF dependencies of the exact AVG5 primary HAL are present by basename. AOSP confirms Android 10 removed `audio_policy.conf` support, requiring XML policy migration; mixer XML contents, routes, effects, legacy-HAL ABI compatibility and runtime remain unverified | PARTIAL / BLOCKED — INPUT |
| Sensors | Exact AVG5 `sensors.universal7870.so` ELF32 legacy module confirmed; Android 10 HIDL 1.0 passthrough is the first candidate for this upgraded pre-Treble device. HAL 2.0 is not a drop-in replacement and requires an FMQ-based `ISensors` implementation | PARTIAL — ABI/SENSOR LIST/DEVICE TEST |
| Power | `power.exynos5.so` exists; exact API/version and hint behavior unknown | BLOCKED — INPUT |
| Thermal HAL | Kernel TMU path exists; Android 10 Thermal HAL 2.0 provider and runtime sensor/cooling mapping not implemented | NOT STARTED |
| Health HAL | Kernel battery/charger path exists; Android 10 Health HAL 2.x provider and sysfs mapping not implemented | NOT STARTED |
| Lights | Exact DTSI defines ili101al06 panel PWM on GPC0-1 and pwm0 with KTD3156B backlight driver; defconfig enables EXYNOS_LCD_PWM_BACKLIGHT, backlight class, Samsung PWM and LED class. Android 10 HIDL `android.hardware.light@2.0` is the applicable interface and AOSP offers a legacy-module wrapper pattern; only emulator `lights.goldfish.so` was found, not a target provider. Actual backlight sysfs node/max/curve and any LED mapping remain unknown | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — TARGET MODULE/SYSFS/SELINUX/RUNTIME EVIDENCE |
| Vibrator | Four Korean board DTS variants/common DTSI have no vibrator/haptic actuator node; defconfig disables DRV260X, DRV2667 and Android timed-output support | CLOSED (available source research); physical actuator presence and runtime backend remain unproven, so do not advertise vibrator capability |
| GNSS | Android 10 HIDL GNSS 2.0/1.1 framework contract confirmed. Stock location audit records FusedLocation/SLocation packages and legacy `gps.xml` Broadcom UART/GPIO/LBS references, but native GNSS HAL/module, actual receiver hardware, raw binary/API/dependencies and runtime are unproven. GPS is not a user requirement | OPTIONAL / DEFERRED — DO NOT ENABLE WITHOUT HARDWARE PROOF |
| Bluetooth HAL | Android 10 HIDL `android.hardware.bluetooth@1.0` baseline and 1.1 extension/service boundary confirmed. Exact AVG5 controller identity, HCI transport/baud/flow control, firmware/NVM selection, power/reset sequence, BD_ADDR source, vendor HAL API/dependencies and permissions remain unproven | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — CONTROLLER/TRANSPORT/FIRMWARE/VENDOR HAL EVIDENCE |
| Camera HAL | Android 10 HIDL Camera Provider path and AOSP legacy-camera-module wrapper architecture confirmed; stock camera HAL is ELF32 ARM with Exynos camera/V4L2/scaler/JPEG/ION/metadata dependencies. Exact provider/device API version, raw module exports, sensor enumeration, XML/config, dependency closure and runtime behavior remain unverified | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — RAW HAL/API/SENSOR/CONFIG/RUNTIME EVIDENCE |
| Memtrack | Android 10 HIDL `android.hardware.memtrack@1.0` and AOSP legacy passthrough pattern confirmed; `memtrack.exynos5.so` remains only a candidate. Raw ELF exports/module API, dependencies and meaningful per-process GPU/graphics accounting remain unverified | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — RAW MODULE/API/ACCOUNTING/RUNTIME EVIDENCE |
| Media codecs | Full codec OMX/C2 library, XML, firmware and dependency closure not confirmed | BLOCKED — INPUT |
| DRM/Widevine | Android 10 pre-11 DRM architecture uses the legacy HIDL plugin path (DRM HIDL 1.0–1.2 available); target TEE/Keymaster/Gatekeeper chain and matching Widevine/OEMCrypto/TA/provisioning remain unverified. No protected playback/security level may be claimed | INTERFACE RESEARCH CLOSED; IMPLEMENTATION BLOCKED — TRUST CHAIN/PROVISIONING/VENDOR PAYLOAD |
| NFC | No target NFC hardware, controller, kernel driver or provider identified in reviewed SM-T536 inventory; Android 10 NFC HAL/framework support is not a reason to add NFC to a product without hardware | NOT APPLICABLE — NO TARGET HARDWARE EVIDENCE |
| Telephony | SM-T536 is the Wi-Fi-only product variant; no modem, SIM/cellular data, RIL, IMS or carrier stack is required for the target. Preserve RIL-named audio dependencies until their role is proven; do not remove libraries based on their names | NOT APPLICABLE — CELLULAR PRODUCT STACK |


| LineageOS source manifest audit | Exact `lineage-17.1` manifest commit `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56` and `default.xml` blob verified; 652 project entries inherit moving `refs/heads/lineage-17.1` except explicit overrides. Full project SHA lock requires completed sync and resolved manifest export | PARTIAL — MANIFEST DEFINITION PINNED; PROJECT REVISION LOCK / FULL SYNC NOT STARTED |

## F. Build, validation, and release

| Area | Finding | Status |
|---|---|---|
| Build gate workflow | CI prerequisite gate exists and intentionally stops when active config/vendor prerequisites are missing | CLOSED (gate behavior) |
| Full Android source sync | Not completed with a pinned manifest/revision | NOT STARTED |
| Host build environment | Source-backed baseline mapped: isolated Ubuntu 20.04-compatible x86_64 environment, OpenJDK 9 explicitly present in pinned manifest, Python 3, 16 GB RAM and 200 GB disk planning floor | CLOSED (baseline research); immutable image/package/repo pins and actual environment provisioning NOT STARTED |
| Device/product build | No active configuration; no full ROM build. Existing research scaffold is not a buildable product | NOT STARTED |
| Kernel+DTB integration build | Kernel-only Image.gz exists; no final DTBH-aware boot output | NOT STARTED |
| Recovery | No Android 10 recovery image built; stock restore recovery package not fully verified | NOT STARTED / BLOCKED |
| OTA/package | No flashable ROM ZIP, payload metadata or update package | NOT STARTED |
| Static artifact validation | No final images exist to validate | NOT STARTED |
| Runtime test plan | Must remain deferred until a trusted full stock restore set, partition geometry and safe recovery path are proven | BLOCKED |
| Device test | No Android 10 image has been flashed or booted; no hardware functionality claim is permitted | NOT STARTED |

## G. Exact remaining inputs and what each would unlock

1. **Exact AVG5 PIT / partition map:** trusted PIT binary extracted read-only from the exact KOO AVG5 package, or authoritative Samsung service partition documentation. Unlocks exact partition sizes/offsets, safe image-size limits, first-stage mount design and restore planning.
2. **Complete exact AVG5 system/vendor payload:** a legally obtained, verified read-only stock system/vendor image or expanded audit artifact with raw target ELF files and all XML/config/firmware assets. Unlocks exact HAL API/device versions, complete ELF dependency closure, audio configuration, Wi-Fi/Bluetooth firmware mapping and reproducible vendor extraction.
3. **Physical board evidence:** service/PCB revision evidence or controlled inspection by a qualified technician. Unlocks final DTB revision selection; current selected-DTB property only says what the running DTB reports.
4. **Controlled hardware test (not authorized in this research stage):** thermal-zone and power_supply behavior, panel/touch input, Wi-Fi/BT, audio, USB, sensors, charging, suspend/resume, recovery and bootloader acceptance.
5. **Pinned Android 10 source manifest and host build environment:** unlocks actual device tree/vendor implementation and reproducible full ROM build after items 1–3 are resolved. Pin the exact LineageOS 17.1 manifest commit, OpenJDK 9, Python 3, build container/Ubuntu release, repo version and host resource limits; generic current LineageOS guidance is not a substitute for a reproducible project-specific environment.\n\n## H. Evidence corrections and precision notes\n\n- Bluetooth source/init audit has already narrowed the stock path to UART/rfkill clues (`ttySAC0`, `wcnss_filter`, `rfkill0`, BT GPIOs). The remaining gap is the exact controller/HCI sequence and which TLV NVM/rampatch files are requested; do not repeat the basic UART/rfkill discovery.\n- A fresh exact AVG5 SYSTEM artifact repeat confirmed the same SYSTEM SHA-256 and direct ELF dependency path closure for `wcnss_filter`, `audio.primary.universal7870.so`, and `sensors.universal7870.so`; every direct `DT_NEEDED` basename for these three binaries exists in the retained SYSTEM inventory. This closes only the direct path-presence check, not Android 10 linker namespace, transitive dependency, symbol/API or runtime compatibility.
- Audio source audit has already identified the RT5659 machine driver as the best-supported path. The COD3026X node/driver exists but the target defconfig does not select the COD3026X machine-card path. Do not restart codec identification; only the exact XML contents, route selection and runtime HAL compatibility remain.\n- HWC1 family is established, but the exact opened composer device API version is not conclusively decoded from retained metadata. If another summary labels it HWC1.5, treat that minor version as provisional until direct `hw_device_t.version` evidence exists.\n- The exact K2HH accelerometer path is supported by the driver and stock init sysfs clues. Do not infer gyroscope, proximity, light or other sensors from generic IIO permission entries.\n- The 2025 upstream Exynos7870 support/display patch series covers other Exynos7870 phones and tests a limited set of panels/modes; it is useful architecture/reference material only, not a drop-in driver or DTB for this SM-T536 / Linux 3.18.14 target.\n- The related SM-T580 LineageOS 17.1 tree is also reference-only: its product makefile selects `core_64_bit`, while the SM-T536 stock inventory is 32-bit ARM. A newer SM-T580 mainline port uses a custom loader and partition-table conversion; neither its ABI nor boot/repartition instructions may be copied to the T536.\n- Android 10 Health integration also affects recovery: AOSP Health 2.0 documentation notes that non-A/B recovery battery checks use a Health implementation; without it, `is_battery_ok()` may always return true. Recovery Health must therefore be included in the future implementation/validation plan, not just the normal-boot service.\n\n## I. No-repeat policy and final gate

Do not ask the user to upload a 1.4 GB firmware archive unless a specific missing binary cannot be recovered from an existing artifact/source and is genuinely needed. Prefer the smallest targeted evidence (PIT or selected HAL ELF/config files) and explain why.

## I. No-repeat policy and final gate

- Do not repeat completed static investigations in sections A–C or the completed wrapper/source audits in section E.
- When an item is **BLOCKED — INPUT**, record the exact missing input and move on; do not keep searching the same public sources without a new lead.
- When an item is **BLOCKED — DEVICE TEST**, do not pretend more static research can close it.
- Re-open an item only if a new binary, source commit, hardware observation, or authoritative document becomes available.
- The project is **not build-ready and not flashable** until all hard gates are passed.
- No tablet-side commands, unlocks, wipes, repartitioning, recovery changes or flashing are part of this research plan.
- Never disable SELinux, thermal protections, battery safeguards, or required hardware drivers to force a boot.


- Android 10 audio-policy compatibility was checked against AOSP documentation: legacy `audio_policy.conf` support and the `USE_XML_AUDIO_POLICY_CONF` flag were removed in Android 10. Do not copy the AVG5 CONF file as active configuration; migrate only from verified topology into XML and validate against the Android 10 schema. AOSP's default HIDL Core HAL wrapper can wrap legacy shared-library HALs, but this does not prove the specific Samsung audio HAL ABI/runtime compatibility.


- Sensors HAL version boundary checked against AOSP Android 10 documentation: HAL 2.0 uses FMQs and is not backward-compatible with 1.0; legacy HIDL passthrough wrappers are documented for upgraded devices. Retain the stock legacy module as a candidate and validate its exact exported legacy symbols and sensor inventory before selecting a wrapper. This is not a runtime compatibility claim.


- Power HAL compatibility research: Android 10-era FCM level 4 allows HIDL Power 1.0–1.3 as optional; AOSP's default HIDL Power 1.0 service wraps a legacy `power_module_t`. Retain AVG5 `power.exynos5.so` as a candidate for this wrapper, but its exported module symbol/API, sysfs writes and hint behavior are not available in the retained artifact. No Power HAL implementation or runtime compatibility is claimed.


- Android 10 Thermal HAL compatibility research: AOSP requires the HIDL Thermal HAL 2.0 contract to expose current temperatures, thresholds, throttling-change callbacks and cooling-device information. The stock kernel TMU/cooling source path is known, but exact runtime thermal zones, sensor mapping, trip thresholds, cooling-device states and sysfs semantics are not retained. No target Thermal HAL provider was found. Keep implementation NOT STARTED / BLOCKED ON INPUT; do not fabricate values or bypass thermal safeguards.


- Android 10 Health HAL compatibility research: HIDL Health 2.0 (IHealth) is the Android 10 target; Health 2.1 is Android 11-era and is not the selected baseline. The AOSP 2.0 implementation depends on exact /sys/class/power_supply/* semantics and serves framework, off-mode charger and recovery. SM5703 driver source exists, but exact runtime power_supply names/attributes/units/state mapping are not established. Keep Health HAL NOT STARTED until those inputs are verified; recovery battery checks must not be stubbed as always healthy.


- Android 10 Memtrack HAL compatibility research: AOSP provides HIDL Memtrack 1.0 and a default passthrough service that can expose a legacy libhardware module. AVG5 inventory identifies `memtrack.exynos5.so` only as a candidate; raw binary, `memtrack_module_t` exports/API, dependencies and actual per-process GPU/graphics accounting are unverified. Keep product/service/VINTF/SELinux configuration inactive until the module contract and meaningful memory records are proven. Do not substitute fake zero-valued accounting.


- Android 10 Lights HAL compatibility research: HIDL `android.hardware.light@2.0` is the selected Android 10 interface; AOSP's default HIDL implementation can wrap a legacy libhardware lights module. The only retained inventory hit is emulator-specific `lights.goldfish.so`; no T536 provider or verified LCD backlight sysfs node/max-brightness mapping is established. Do not use the goldfish module or invent backlight/LED paths. Keep service/VINTF/ueventd/SELinux configuration inactive until exact target sysfs and module evidence is available.


- Android 10 Bluetooth/Wi-Fi compatibility research: Bluetooth uses the HIDL HCI interface family (`android.hardware.bluetooth@1.0`, with 1.1 extension available); target controller, transport, firmware/NVM, reset/power sequence and vendor HAL are unverified. Wi-Fi uses HIDL Vendor/Supplicant/Hostapd surfaces in Android 10; ordinary STA/SoftAP does not require the optional vendor Wi-Fi HAL, and AOSP retains a legacy shim path. Retained SM-T536 evidence identifies kernel `qca_cld_wlan` only; it does not prove the matching userspace HAL, firmware/config payload, regulatory data or full feature set. Do not infer Bluetooth silicon from WLAN, transplant another Qualcomm device's firmware, or enable packages/services/VINTF/SELinux before exact AVG5 evidence is available. Interface research only; no implementation/runtime validation claimed.


- Android 10 DRM/Widevine compatibility research: Android 10's pre-Android-11 DRM stack uses MediaDrm plus binderized HIDL DRM plugin services. AOSP Android 10 `sunfish` packages HIDL DRM 1.0 implementation/service and separate HIDL DRM 1.2 ClearKey and Widevine services; these are architecture examples only, not SM-T536 donors. AVG5 inventory contains quarantined security/DRM candidates (25 app/TEE items and Widevine/DRM/McClient/McRegistry references), but raw payload versions, ABI/dependencies, TEE pairing and provisioning are unverified. Do not copy/publish/alter credentials or trustlet payloads, infer Widevine level from filenames, or claim protected streaming. Keep target DRM packages/service/VINTF/SELinux inactive pending authorized exact provenance and matched TEE chain. Research boundary only; implementation/runtime compatibility not established.


- Android 10 Media Codec compatibility research: CDD permits OMX and/or Codec2 and strongly recommends Codec2; OMX-only remains a valid architecture when corresponding AOSP software codecs are included. AOSP Android 10 `sunfish` declares both HIDL `android.hardware.media.omx@1.0` and `android.hardware.media.c2@1.0`; its generic OMX service is 32-bit, consistent with (but not proof of) the T536 ARM32-first hypothesis. Existing SM-T536 evidence already identifies Exynos OMX candidates and MFC support. Still missing: exact module bytes/core/component registry, codec XML/capability map, firmware, MFC ioctl/driver pairing, buffer/gralloc interoperability, dependency closure and proof of any vendor C2 store. Do not import another device's codec files or assume `libSecMMCodec.so` is a codec. Keep service/VINTF/SELinux inactive; hardware codec capability/runtime support unproven.


- Android 10 USB compatibility research: AOSP Android 10-era interfaces include HIDL `android.hardware.usb@1.0` for port roles/status and `android.hardware.usb.gadget@1.0` for gadget functions. AOSP retains a legacy framework USB path when no gadget HAL is present, so a HIDL gadget service is not automatically mandatory. Existing T536 matrix already records Samsung Android USB gadget/MTP kernel support; this pass did not repeat that discovery. Exact legacy `android_usb` versus ConfigFS mode, controller/UDC driver, enabled MTP/PTP/ADB/RNDIS functions, FunctionFS endpoints, USB descriptors, OTG host/role behavior and charging/data negotiation remain unproven. Do not copy Pixel ConfigFS recipes or assume ConfigFS nodes exist. Keep HAL/VINTF/SELinux inactive pending exact AVG5 init/kernel evidence and later controlled validation.


- Android 10 storage compatibility research: existing evidence already records eMMC/EXT4/microSD kernel support, AVG5 fstab mount labels, and missing exact PIT geometry; this pass did not repeat those discoveries. Android 10 fs_mgr skips vold-managed entries in ordinary mount processing; CDD requires shared app storage mounted by default at `/sdcard` or linked there. Portable SD and optional adoptable storage are distinct; adoption repartitions/encrypts and requires ext4/f2fs-compatible support. Exact eMMC block symlinks/by-name map, userdata fs/flags, SD discovery path, filesystem checkers, vold/FUSE arrangement, adoption support and encryption behavior remain unproven. Do not guess mmcblk paths, format/repartition, or enable adoptable storage/FBE without exact AVG5 fstab, PIT and kernel evidence. No runtime mount/hotplug/fsck/encryption test performed.


- Android 10 linker namespace review: existing 543-object ELF inventory, direct `DT_NEEDED` pass, three direct path closures and seven candidate missing names were already documented and were not repeated. AOSP distinguishes legacy linker config for non-Treble devices, VNDK Lite, and full VNDK isolation; full VNDK isolation is associated with devices launched Android 9+, VNDK Lite with Android 8.x launches, and legacy with non-Treble devices. SM-T536 originated on Android 6.0.1; no Treble vendor interface/VNDK snapshot is established in this project. Do not set `BOARD_VNDK_VERSION := current` or enable full namespaces merely because the framework target is Android 10. Keep legacy/non-Treble as provisional baseline unless a deliberate Treble conversion is evidenced. The seven already-recorded names (`libloc_core.so`, `libgps.utils.so`, `liblbs_core.so`, `libfrsdk.so`, `libGLESv3.so`, `libseckeyprov.so`, `libloc_api_v02.so`) remain candidate gaps, not confirmed loader failures. Exact raw SYSTEM/VENDOR ELF payload, transitive/dlopen edges, symbols, SONAME/symlink and runtime closure are missing. Do not invent linker overrides, widen paths, or copy foreign blobs. Actual vendor linker compatibility remains blocked.


## 2026-12-22 remaining-work sweep — no-repeat disposition

This sweep re-read the current master closure matrix and BUILD_READINESS before selecting work. It intentionally did not repeat closed research (including Wi-Fi board wiring/module identity, kernel-only compilation, boot header/DTB static analysis, cgroup/APEX/ART, audio-policy framework requirements, and the completed HAL/source audits).

### Work that can proceed only after a named input exists

1. **Exact partition map / PIT:** BLOCKED — INPUT. Required input is a trusted, exact KOO AVG5 PIT binary or authoritative Samsung service partition map. Existing public filename/index clues are not sufficient. Do not use an unverified PIT or enable repartitioning.
2. **Complete exact AVG5 proprietary payloads:** BLOCKED — INPUT. Required input is a legally obtained, checksum-verified system/vendor payload or a complete raw-ELF/config/firmware audit artifact. Current metadata/path inventories cannot establish transitive dependencies, exported symbols, firmware requests, mixer XML contents, or HAL ABI compatibility.
3. **Board revision selection:** BLOCKED — INPUT/DEVICE TEST. Four DTB variants remain preserved; rev03 is only a candidate. No revision may be selected as final without independent board evidence.
4. **Pinned LOS 17.1 source graph:** NOT STARTED. The root manifest snapshot is identified, but a resolved per-project SHA lock requires a full repo manifest resolution/source sync in a suitable x86_64 Linux environment. Do not treat a branch name or root manifest commit as a complete lockfile.
5. **Target implementation:** NOT STARTED. Device/product activation, final BoardConfig/fstab, vendor extraction, VINTF, init, enforcing SELinux, HAL adapters, kernel/DTB packaging, and first-stage mount remain implementation tasks. They depend on the partition, board, and vendor evidence above.
6. **Build and validation:** NOT STARTED/BLOCKED. The existing successful artifact is a kernel-only Image.gz, not an Android 10 ROM. Full build, boot/recovery images, CTS/VTS and hardware validation cannot be claimed until implementation and a safe restore path exist.

### Execution order

- First obtain the minimum trusted evidence: exact AVG5 PIT/partition map and complete AVG5 system/vendor payload or equivalent raw audit data; independently resolve board revision.
- Then pin the full LineageOS 17.1 project SHA manifest and provision the documented x86_64 Linux build host.
- Only then activate target product/device/vendor configuration and integrate kernel/DTB, HAL, VINTF, init and SELinux.
- Build and run offline artifact checks before any controlled device validation. Device operations remain outside this research-only plan until an adult-supervised, verified restore/recovery plan exists.

No new hardware test, ADB command, flash, wipe, repartition, proprietary blob copy, or ROM build was performed in this sweep. This entry is a disposition of existing evidence, not a claim that blocked implementation gates are complete.


## LineageOS 17.1 manifest structure and lock procedure — 2026-12-22

- Re-opened the immutable manifest snapshot at root commit `c7b3d4b65b79e2e0d6a891547ad138e1fcdafb56`; fetched and inspected both root `default.xml` and its included `snippets/lineage.xml`.
- Root manifest declares 652 projects; the included LineageOS snippet declares 149; total 801 project declarations.
- Root default revision is moving `refs/heads/lineage-17.1`; snippet adds moving refs including `main`, `master`, CAF branch names and other branch overrides. AOSP remote default is `refs/tags/android-10.0.0_r41`. Only a small subset of projects carry explicit fixed revisions in the source manifest. Therefore the root commit is not a complete source lock.
- Added `docs/LINEAGEOS_17_1_SOURCE_PINNING.md` and `tools/resolve-los17-manifest.sh`. The script runs `repo manifest -r` and rejects any project revision that is not a full 40-character SHA before writing the resolved XML.
- Script and procedure are committed, but the actual 801-project resolved lock is **not generated**: no full source checkout has been synced, and the documented x86_64 Linux host is not provisioned. Do not mark source pinning CLOSED until the script passes and the resolved XML is committed.
- This is a meaningful closure of manifest structure analysis and lock-generation tooling only. It does not sync sources, build Android, or change the tablet. Exact PIT, vendor payload, board revision, target implementation and safe restore gates remain open.


## Three-button navigation overlay preparation — 2026-12-22

- Corrected the overlay documentation to match the user's confirmed preference: persistent on-screen Back/Home/Overview three-button navigation, not gesture navigation.
- Checked Android 10 AOSP `frameworks/base/core/res/res/values/config.xml` at tag `android-10.0.0_r33`: `config_showNavigationBar=true` enables the software navigation bar; `config_navBarInteractionMode=0` selects three-button mode (1=two-button, 2=gestural).
- Added inactive `device/samsung/matisse10wifikx/overlay/frameworks/base/core/res/res/values/config.xml.template` and updated overlay/device README files. The template is intentionally not renamed to active `config.xml`, not added to DEVICE_PACKAGE_OVERLAYS, and not wired into product configuration.
- Portrait-first remains a preference; no global orientation lock, density, panel, or dimension values were guessed. No build, flash, or device operation occurred. This closes the UI resource-name research and preparation only; product activation remains NOT STARTED until the full device/product gate is satisfied.


## AVG5 location audit completion — 2026-12-22

- Previously pending workflow `51024384512` is now confirmed completed/successful; artifact `17533206080` contains the read-only location APK manifest/config report (artifact SHA-256 `47b0e8ea71a20f0dc68a7233ad896152481eecaa13ddd43553bbafd533c32d8c`).
- The exact stock FusedLocation package declares `com.android.location.fused.FusedLocationService` with action `com.android.location.service.FusedLocationProvider`; Samsung SLocation package metadata is also recorded. Exact `gps.xml` has legacy Broadcom UART/GPIO/LBS settings, including `/dev/ttySAC1` and `/sys/class/sec/gps/GPS_PWR_EN/value`.
- This closes the pending static APK-manifest/config inventory only. It does not prove native GPS HAL/gpsd shim loading or runtime operation. GNSS remains deferred/low priority because the user does not use GPS; no packages/services are activated.


## Navigation overlay template CI guard — 2026-12-22

- Added `.github/workflows/validate-navigation-overlay-template.yml` to parse the inactive navigation resource template with Python's standard XML parser and assert the two intended resource values: `config_showNavigationBar=true` and `config_navBarInteractionMode=0`.
- Workflow is scoped to changes in the template/workflow and can also be started manually. Its checks validate XML well-formedness and expected resource names/values only; they do not compile Android resources or activate the overlay.
- Workflow definition was reviewed, but no matching Actions run was returned for its creation commit at documentation time. Treat automated execution as pending. No product wiring, build, flash or device operation occurred.


## ROM preflight reporting correction — 2026-12-22

- Reviewed GitHub Actions run 51067295010 for the ROM build gate. It correctly stopped before any source sync/build, but its output labeled all seven inactive scaffold files as simply MISSING even though corresponding `.template` files are intentionally present.
- Updated `.github/workflows/android10-rom-build-gate.yml` to distinguish ACTIVE files, TEMPLATE ONLY files, and genuinely MISSING files. The gate still fails safely while templates are inactive or approved vendor payload files are absent; it does not activate templates, copy blobs, or start a ROM build.
- The separate three-button template validation workflow run 51067648634 completed successfully. This validates XML syntax and the requested resource values only; it is not Android resource compilation or device runtime proof.
- Workflow correction commits: 3670fed2fa76d0c9ba3955473160e15d572ccd66 and follow-up loop fix 5ec19c045359325548d8f02f41be150bf488fc50. A new run of the corrected ROM preflight is pending; do not report it as passed until Actions confirms the result.
- Project remains NOT BUILDABLE / NOT FLASHABLE. No product activation, source sync, full build, flashing, ADB, or device operation occurred.


## Corrected ROM preflight execution result — 2026-12-22

- Corrected workflow run 51067877179 completed with the expected blocking exit code. Its logs now correctly identify all seven scaffold files as `TEMPLATE ONLY (not active)`, rather than falsely reporting them as absent; it also reports zero approved vendor payload files.
- This is a successful diagnostic correction, not a passed ROM preflight. The gate must continue to block until the product files are properly implemented/activated after evidence gates and approved vendor payloads are available.
- Three-button XML template workflow run 51067648634 remains successful. No product activation, full source sync, ROM build, flashing, ADB, or tablet operation occurred.


## Parallel static-scaffold validation track — 2026-12-22

- Added `.github/workflows/validate-device-scaffold.yml` to independently check that all seven inactive device-tree templates exist and are non-empty, parse the navigation overlay XML and assert the requested three-button values, and run `bash -n` on the LineageOS manifest resolver.
- Workflow commit: `f024fc8074729f79a3d96794883163339ec0398b`; Actions run `51068170807` was queued when this note was written. Do not claim pass until its completed result is inspected.
- This adds static guard coverage alongside the separate navigation overlay test. It does not activate templates, resolve the 801-project manifest, create vendor blobs, compile Android resources, or build a ROM.
- The ROM preflight remains correctly blocked: seven device files exist only as inactive templates and there are zero approved proprietary vendor payload files. PIT/partition map, exact vendor payload, physical board evidence, source host/sync, product/HAL implementation, and runtime validation remain open.


## Parallel static-scaffold validation result — 2026-12-22

- Actions run `51068170807` for `.github/workflows/validate-device-scaffold.yml` completed successfully.
- Verified: all seven inactive device-tree template files are present and non-empty; navigation overlay XML parses and asserts `config_showNavigationBar=true` and `config_navBarInteractionMode=0`; `tools/resolve-los17-manifest.sh` passes Bash syntax validation.
- This is static scaffold validation only. No product templates were activated, no Android source sync or resolved manifest lock was produced, and no ROM build or device test occurred. The separate ROM preflight remains blocked on missing active product implementation and approved vendor payloads.


## Thermal HAL / Health HAL Android 10 boundary — 2026-12-23

- Thermal: Android 10 uses the HIDL Thermal HAL 2.0 contract for device thermal reporting. The target kernel TMU path exists, but a target-specific provider, verified thermal-zone mapping, units, thresholds, cooling-device mapping and runtime behavior do not. Thermal mitigation must remain enabled.
- Health: evaluate the Android 10 Health HIDL 2.0 contract. The SM5703 battery/charger kernel path exists, but exact power_supply sysfs nodes, units, property mapping, charger detection and charger/recovery integration are not verified.
- Neither HAL is implemented or enabled. No VINTF/init/SELinux/product configuration was added. Exact stock payload/sysfs evidence and controlled runtime tests remain blockers. No build, flash, ADB or device operation occurred.


| HAL integration priority | A staged, evidence-based order is documented in `docs/SM_T536_ANDROID10_HAL_INTEGRATION_PRIORITY.md`; priority is a project execution order, not a claim that every listed HAL is a VINTF-mandated interface. | CLOSED (prioritization); implementation remains gated by exact payload/source/build inputs |


## LineageOS 17.1 build-host requirements audit — 2026-12-23

This audit fills the next open build-environment gate only. The already-completed manifest commit/default.xml analysis (652 project entries, moving LineageOS branch refs, no resolved SHA lock) is not repeated.

### Version-specific host baseline
- The LineageOS build wiki's emulator/build guidance states that builds through `lineage-17.1` are workable with approximately 16 GB RAM and 200 GB storage; it recommends a recent x86_64 computer and Ubuntu 20.04 LTS as a tested baseline. These are practical project-era guidance figures, not guarantees for this custom SM-T536 tree.
- The LineageOS package list includes the expected build dependencies (including multilib, git-lfs, protobuf, lz4/lzop, rsync, squashfs tools, XML utilities and related packages). Exact package compatibility must be tested against the pinned LOS 17.1 tree, not copied from a current newer-branch guide without review.
- Current generic AOSP requirements pages describe newer platform branches and quote substantially larger resources (400 GB free / 64 GB RAM). Those figures are not silently substituted as exact LOS 17.1 minimums; retain them as conservative modern AOSP context only.
- Build filesystem must support case-sensitive paths; use a native Linux filesystem such as ext4 rather than a case-insensitive host filesystem. Keep source and output on fast local storage where possible.

### Host-specific result
- No actual build host OS, CPU architecture/core count, RAM, free disk, filesystem/case-sensitivity, swap, or network capacity is recorded in this repository.
- Therefore host readiness is **NOT VERIFIED**. No host was provisioned, no packages installed, no repo sync attempted, and no full source tree downloaded.
- Before source sync, record the actual host facts and verify at least x86_64 Linux, sufficient free storage (plan at least 200 GB for LOS 17.1 source/build workspace), workable memory (16 GB practical baseline; more improves build reliability), case-sensitive filesystem and stable network. If the only available computer is unsuitable, use a suitable Linux build host rather than attempting an unreliable sync/build on it.
- This gate does not resolve the moving manifest refs. After the host is validated, sync from the already-pinned manifest-definition commit, export `repo manifest -r`, review all resolved project SHAs, and retain the lockfile and tool versions.

### Result
**Build host: BLOCKED — HOST FACTS NOT PROVIDED/VERIFIED.** Manifest definition analysis remains complete; full sync and resolved revision lock remain not started. No device operation or flash is involved.

References:
- LineageOS build environment guidance: https://lineageos.github.io/lineage_wiki/emulator.html
- Android Open Source Project host requirements (newer branches; conservative context, not LOS 17.1-specific minimum): https://source.android.com/docs/setup/start/requirements


## Actual available computer assessment — 2026-12-23

The user has now supplied the actual available computer specifications:
- CPU: Intel Pentium (exact generation/model and 64-bit CPU capability not supplied).
- OS: Windows 10 **32-bit**.
- RAM: **2 GB**.
- SSD: **200 GB capacity** (free space and filesystem not supplied).

Assessment against the previously documented LineageOS 17.1 build-host baseline:
- This machine is **not a suitable native Android 10/LineageOS 17.1 full-build host**. The 32-bit Windows installation is not the required x86_64 Linux build environment, and 2 GB RAM is far below the approximately 16 GB practical baseline.
- The SSD's 200 GB total capacity does not establish 200 GB free; even if fully free, it does not remedy the OS/architecture and memory blockers.
- Do not attempt a full source sync or full ROM build on this machine. Do not assume that installing a Linux virtual machine or WSL will solve the 2 GB RAM limitation.
- It remains useful for lightweight tasks: viewing/editing project documentation, managing small files, browsing GitHub, and preparing/checking small scripts. Keep large source sync/build work off this computer.
- Practical next route: use a separate x86_64 Linux host with at least about 16 GB RAM and 200 GB free case-sensitive storage, or a properly provisioned remote Linux build host. No remote host has been provisioned or tested, and no cloud service, payment, account, or build is being assumed.
- Exact Pentium model, free SSD space, and filesystem remain unknown; they are not needed to conclude that the current 32-bit Windows / 2 GB configuration is unsuitable for a native full build.

### Result
**Local full-build host: NOT SUITABLE (confirmed from supplied OS/RAM).**  
**Remote/alternate Linux host: NOT YET AVAILABLE OR VERIFIED.**  
The LineageOS manifest resolution/source sync and full ROM build remain NOT STARTED. Kernel-only CI evidence remains a separate, already-completed result and is not upgraded by this host assessment. No tablet-side operation, flash, wipe, or repartition occurred.


## Remote Linux build-host options assessment — 2026-12-23

The repository's existing GitHub Actions workflows were inspected. They use standard `ubuntu-22.04` runners for lightweight static checks and prerequisite preflight only; neither workflow performs a full Android source sync or ROM build.

### Option A — standard GitHub-hosted Actions runner
- Current GitHub documentation lists standard public-repository Ubuntu runners as x64, 4 vCPU, 16 GB RAM and 14 GB SSD. Standard runners are free and unlimited for public repositories under the documented policy.
- RAM and CPU are potentially adequate for some build tasks, but 14 GB SSD is far below the project's approximately 200 GB LOS 17.1 workspace baseline. Therefore the standard runner is **NOT SUITABLE for a full LOS 17.1 source checkout plus build** without a separately provisioned persistent/expanded storage solution.
- Existing workflows should remain limited to metadata, static validation, small artifact generation and diagnostics. Do not add a full source sync/build job to the current standard runner and assume it will fit.

### Option B — GitHub larger runner
- Official GitHub documentation lists Ubuntu larger-runner configurations including 4 vCPU / 16 GB RAM / 150 GB SSD and 8 vCPU / 32 GB RAM / 300 GB SSD.
- Larger runners are available only to organizations and enterprises on GitHub Team or GitHub Enterprise Cloud, not as an assumed feature of an ordinary personal Free account. They are a managed paid/plan-dependent path and require organization-owner setup.
- The 8-vCPU / 32-GB / 300-GB configuration is the first listed Ubuntu larger-runner size that clears the project's rough 16-GB RAM / 200-GB storage baseline, but actual free disk, build overhead, workflow duration, cost and source compatibility still need validation. Do not select or start it without explicit plan/account access and adult approval of any cost.

### Option C — separate remote x86_64 Linux machine
- A dedicated x86_64 Linux host with at least about 16 GB RAM and at least 200 GB free case-sensitive storage remains the technically straightforward target; more disk/RAM is preferable.
- No provider, account, VM, payment method, budget, SSH key or remote host has been selected or provisioned. Do not create a paid cloud resource or expose credentials in repository files.
- A remote host would still need toolchain/package validation, immutable source manifest resolution, sufficient persistent storage, artifact retention and safe access controls.

### Decision
- Current local PC: NOT SUITABLE for full build (32-bit Windows, 2 GB RAM).
- Standard GitHub-hosted Ubuntu runner: NOT SUITABLE for full build (14 GB SSD).
- GitHub larger runner: technically plausible at 8 vCPU / 32 GB / 300 GB, but plan/account eligibility and cost are unverified; no provisioning authorized.
- Separate remote Linux host: preferred technical route, but not yet available or verified.

No runner configuration was changed, no new workflow was created or launched, no cloud account/resource was created, and no source sync or ROM build was attempted. The manifest SHA lock and full ROM build remain NOT STARTED.


## No-cost remote build-host options assessment — 2026-12-23

The following official provider limits were checked to avoid assuming that a nominally free notebook/VM can host a complete Android build.

- **Oracle Cloud Always Free:** official Always Free quota is up to 2 OCPUs and 12 GB RAM on the Ampere A1 ARM shape, plus 200 GB total block-volume storage shared across boot and data volumes. This is below the project's practical LOS 17.1 baseline of about 16 GB RAM and 200 GB free workspace; the compute host is ARM rather than x86_64, so compatibility with this legacy Android build/toolchain is not established. Capacity availability can also prevent provisioning. **Not selected.**
- **Kaggle Notebooks:** official notebook documentation lists 4 CPU cores, 30 GB RAM, 12-hour CPU/GPU session limit and about 20 GB saved working-disk space (scratch space is not persistent). The short session and small persistent workspace make it unsuitable for full source sync/build.
- **Google Colab Free:** Google states that free-tier resources and usage limits are dynamic and not guaranteed; free sessions can run for at most 12 hours depending on availability and usage. This is not a reliable persistent full-build host.
- **GitHub Codespaces Free:** personal Free accounts include a monthly quota of 120 compute hours and 15 GB-month storage. The documented machine choices start at 2 cores / 8 GB RAM / 32 GB storage, with larger machines available as selectable configurations but billed usage constrained by the included quota. The quota/storage is not enough for a long-lived full Android source/build workspace.
- **Google Cloud free tier:** the published always-free Compute Engine allowance is one e2-micro VM and up to 30 GB standard persistent disk; this is far below the required memory and workspace. The separate $300 trial credit is temporary and is not treated as a no-cost long-term solution.

### Requirements cross-check and decision
- Current generic AOSP documentation (for newer Android branches, not a LOS 17.1-specific minimum) specifies 64-bit x86, 64-bit Linux, at least 400 GB free disk and 64 GB RAM. These modern figures are not substituted as the exact LOS 17.1 minimum; the already-recorded LOS 17.1 practical baseline remains approximately 16 GB RAM / 200 GB storage. They reinforce that a small free notebook/VM is not an appropriate substitute for a real build host.
- No fully free, stable, suitable x86_64 Linux host with sufficient persistent storage and memory was verified in this sweep.
- No account was created, no payment method entered, no cloud resource provisioned, and no notebook/session started. No workflow, source sync, or ROM build was run.

**Disposition:** free notebook/VM options reviewed are NOT SUITABLE or NOT VERIFIED for a full LOS 17.1 build. The project remains blocked on obtaining a suitable build host; manifest SHA resolution and full source sync remain NOT STARTED. Lightweight GitHub documentation and static checks may continue on the existing free infrastructure.

References (official provider documentation):
- Oracle Cloud Always Free resources: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- Kaggle Notebooks: https://www.kaggle.com/docs/notebooks
- Google Colab FAQ: https://research.google.com/colaboratory/faq.html
- GitHub Codespaces included usage: https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage
- Google Cloud Compute Engine free tier: https://cloud.google.com/products/compute
- AOSP host requirements (newer branches; context only): https://source.android.com/docs/setup/start/requirements


## Kernel build integration follow-up — 2026-12-23

- Re-opened the exact observed LineageOS `android_build` commit `71a47798ac090b81c6b7db0b5c470f1fa3e604cd`. Its generic `core/Makefile` sets `$(PRODUCT_OUT)/kernel` as the installed kernel artifact and passes it to `mkbootimg`; separate DTB/DT-image inputs are conditional.
- The inspected generic makefile packages a kernel artifact but does not itself provide a T536 kernel compilation recipe. `core/tasks/kernel.mk` is absent at this commit. Therefore the T536 product must supply the kernel artifact through a separately verified build step/integration; the common `TARGET_KERNEL_SOURCE` / `TARGET_KERNEL_CONFIG` names are not accepted as proof of an invocation.
- This closes one narrow source-level packaging-consumer check only. The actual reproducible kernel build invocation/toolchain pin, final kernel config, DTB/DTBH packager, product integration and ROM build remain open. No source tree sync, kernel/ROM build or device operation occurred.
- Detailed evidence: `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.


## Proven kernel-only build command and compiler — 2026-12-23

- Existing GitHub Actions run `51007507259` completed successfully for pinned kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`; artifact `17525856072` was present and unexpired at review time.
- Run logs prove Android AArch64 GCC `4.9.x 20150123 (prerelease)`; the workflow fetched the LineageOS GCC 4.9 toolchain from branch `lineage-19.1`. Its branch head inspected now is `5e030eafe024784a73cdf47e6936ac0dbfc763dc`, a candidate immutable pin; historical workflow did not itself pin this SHA.
- The successful target was `Image.gz` only, with SHA-256 `73f4654d6981772ae57d7078cb889f87eca6ad5ae6350b333c0cca5e8d2b46a3`. This was a cgroup/TIMA compatibility probe: starting from the exact defconfig, it enabled CPUSETS/MEMCG/BLK_CGROUP and retained TIMA_RKP. It is not a final Android 10 kernel config.
- The exact tested make form is `make -C kernel O="$GITHUB_WORKSPACE/out" ARCH=arm64 CROSS_COMPILE="$GITHUB_WORKSPACE/toolchain/bin/aarch64-linux-android-" -j2 Image.gz`. The command-line CROSS_COMPILE override is required because the source Makefile contains a hardcoded developer-local path.
- The source supports a separate `dtbs` target, but the successful run did not build DTBs. Baseline-only compile, DTB output, final config, modules, boot packaging and ROM remain open. Detailed command sequence and caveats: `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.
- No workflow edit/re-run, no source/defconfig change, no Android ROM build and no device operation occurred.


## Exact SM-T536 DTB target audit — 2026-12-23

- At kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`, the device-tree directory contains four board-specific source files: `exynos7870-matisse10wifi_kor_open_00.dts` (MATISSE10 WIFI KOR rev00; hw_rev 0), `_01.dts` (rev01; hw_rev 1), `_02.dts` (rev02; hw_rev 2), and `_03.dts` (rev03; hw_rev 3 through 255).
- Each includes `exynos7870-matisse10wifi_common.dtsi` and revision-specific GPIO data. The common DTSI has a generic Samsung J7XELTE model string, while the four top-level board files identify MATISSE10 WIFI KOR. This is board-specific source evidence but does not establish the user's physical hardware revision.
- `arch/arm64/boot/dts/Makefile` only adds generic `exynos7870-smdk7870.dtb`, `exynos7870-universal7870.dtb`, and `exynos7870-universal7870_rev01.dtb` under `CONFIG_SOC_EXYNOS7870`; it does **not** register the four MATISSE10 WIFI KOR DTS files in the default `dtbs` list. A generic `make dtbs` therefore does not prove T536 board DTS compilation.
- `arch/arm64/Makefile` provides an explicit `%.dtb: scripts` target delegating to `arch/arm64/boot/dts`; direct named targets are the appropriate compile probe.
- Updated `.github/workflows/kernel-build-probe.yml` to pin the observed GCC 4.9 toolchain branch head SHA `5e030eafe024784a73cdf47e6936ac0dbfc763dc` and build all four exact board-revision targets in the same out-of-tree configuration. It checks each output, records SHA-256 and uploads DTBs/build log. This does not choose a revision or package a boot image.
- GitHub Actions run `51195119920` was queued when this note was written; its compile result was not yet established.
- No DTS source, device-tree Makefile, defconfig or kernel source was modified. No device operation or flashable package was produced.

**Status:** board-specific DTS sources and explicit target names identified. Four-revision DTB compile pending CI result; physical board-revision selection and Samsung DTBH v2 packaging remain unresolved.


## Verified kernel probe and four board-revision DTB build — 2026-12-23

GitHub Actions run `51195119920` completed successfully. It used the exact pinned SM-T536 kernel source commit `0b788fd1dbe22efd0e6b72cceae503dae53cc92b` and verified the AArch64 GCC 4.9 toolchain commit `5e030eafe024784a73cdf47e6936ac0dbfc763dc`. The workflow retained `CONFIG_TIMA_RKP=y`, enabled `CPUSETS`, `MEMCG`, and `BLK_CGROUP` for a compile probe, and successfully generated `Image.gz` plus all four explicitly named T536 Korean board DTBs (rev00–rev03). Image SHA-256: `bd5c5c25efcf487c4398ddc2e29f6b36bc2ad8be3ba9a28a7edc73acd93e4f28`. Full hashes, generated config, run and artifact identifiers are recorded in `docs/SM_T536_ANDROID10_KERNEL_ANDROID_BUILD_INTEGRATION_AUDIT.md`.

This closes only compile-time kernel-probe and DTB-target checks. It does not select the user's physical board revision, approve a final kernel config, prove runtime cgroup/TIMA behavior, establish module ABI, package Samsung DTBH/boot.img, or build Android 10. The artifact `sm-t536-kernel-build-probe` (ID `17606265541`) contains the kernel image, four DTBs, config and logs; it expires 2027-01-05 UTC.

**Project release disposition remains NOT BUILDABLE / NOT FLASHABLE.** Exact AVG5 vendor payload, trusted PIT/partition map, board revision, final product/kernel config, boot packaging, HAL/init/SELinux integration, resolved LOS 17.1 manifest, suitable full-build host, complete source sync and full ROM build remain open. No ROM/flashable ZIP/OTA was created and no tablet-side operation was performed.

Evidence: https://github.com/ic0950654-create/T-536-Android-7.1.2/actions/runs/51195119920


## Samsung DTBH v2 packaging family identified — 2026-12-23

Source inspection of the exact T536 DTB metadata and a T536-aware Exynos7870 DTB-generation script identifies Samsung DTBH v2 as the best-supported boot packaging candidate: four Korean `matisse10wifi` board revisions, chip 7870, platform/subtype codes `0x50a6` / `0x217584da`, and 2048-byte page size. Samsung's tool source describes a legacy boot header with a custom `dt_size` section; this must not be confused with AOSP Android boot header version 2. Exact AVG5 stock boot image/ramdisk, S-BOOT compatibility, partition size/PIT, physical board revision and Android 10 build integration are still unverified. No boot image or flashable package was produced. See `docs/SM_T536_ANDROID10_DTBH_BOOT_IMAGE_PACKAGING_AUDIT.md`.

**Release status remains NOT BUILDABLE / NOT FLASHABLE.**


## Exact Korean AVG5 stock firmware package located — 2026-12-23

A public listing identifies the project's exact stock baseline package (SM-T536, KOO, `T536KXU1AVG5` / `T536KOO1AVG5`, Android 6.0.1); Samsung's update record corroborates the build. Reported package size and MD5 are documented in the DTBH packaging audit. The package has not been downloaded or hash-verified, and no stock boot.img/DTBH/ramdisk/boot-header data has been extracted. This is a source lead only, not closure of the boot-image compatibility gate. Project remains NOT BUILDABLE / NOT FLASHABLE.


## AVG5 AP extraction plan and repository handling — 2026-12-23

To avoid uploading the 1.31 GB AP archive, the next proposed evidence-gathering step is to extract only `boot.img` locally: extract the AP ZIP to its TAR.MD5 container, open the TAR.MD5 with a compatible archive manager, and select only the `boot.img` member. Stop on any archive error. The full-package MD5 reported by the firmware index must not be treated as the AP or boot.img hash. Do not publish the proprietary stock boot image in the public GitHub repository absent redistribution rights; store metadata, hashes and analysis notes instead. No package download, extraction, image inspection or upload has been confirmed. All boot-image/DTBH/ramdisk/header compatibility gates remain OPEN; release status remains NOT BUILDABLE / NOT FLASHABLE.


## Uploaded boot.img structural inspection — 2026-12-23 (supersedes earlier pending-extraction note)

The uploaded repository object `boot.img` (blob `4ecc53e01fd2405e80d5f79fd9750a9fd3231b64`, 17,348,896 bytes) was parsed read-only. Legacy Android boot header: page size 2048, kernel 14,176,944 bytes, ramdisk 2,706,141 bytes, second stage 0, `dt_size=460800`; DTBH section offset 16,887,808 and end 17,348,608, within the file. Exactly one DTBH marker occurs at the computed section start.

DTBH v2 contains four chip-7870 records with platform `0x50a6`, subtype `0x217584da`, 2048-byte alignment and revision ranges 0–0, 1–1, 2–2, 3–255 (REV03 covers 3–255). Each DTB payload is 114,688 bytes. The structure matches the source-derived T536 Korean DTB family.

This is structural evidence only. Exact AVG5 KOO AP provenance, stock package hash chain, ramdisk provenance, S-BOOT acceptance, boot partition size/PIT and physical board revision are unverified. The four DTBs are revision alternatives; they do not identify the user's actual board revision. The audit workflow file exists but no successful Actions run has been observed. The user is currently phone-only and cannot install archive apps; previous local extraction instructions are superseded.

**Disposition:** DTBH structural inspection PASS; exact-stock provenance and bootloader compatibility remain OPEN. No image was repacked or flashed; no ROM/flashable ZIP/OTA exists. Overall project remains NOT BUILDABLE / NOT FLASHABLE.


## Windows laptop / WSL2 host suitability check — 2026-12-23

The user's available Samsung Notebook 9 NT900X5N was assessed using the configuration reported during setup:
- Windows 10 Home 22H2, 64-bit; RAM 4 GB.
- C: had approximately 26 GB free at the latest check.
- D: is a removable SDXC card, exFAT, approximately 477.44 GB total with 418.91 GB free; the user created `D:\\T536_Linux`.
- WSL reports default version 2; Windows Subsystem for Linux and Virtual Machine Platform were enabled and the machine rebooted successfully.
- `wsl --list --verbose` reported that no Linux distribution is installed. Ubuntu is visible in Microsoft Store, but installation has not started.
- Existing laptop and SDXC contents are to be preserved. No formatting, repartitioning, moving or deleting files is authorized.

**Decision:** This laptop is not a suitable full LineageOS 17.1 build host: 4 GB RAM is below the project's approximately 16 GB planning floor, and 26 GB free on the internal system drive is far below the approximately 200 GB storage planning baseline. The removable exFAT SDXC card is not approved as the active WSL2/build workspace because accidental removal and removable-media reliability make it unsuitable for a persistent build environment. Do not install Ubuntu to C: or place the active distro on this SDXC card as a workaround.

WSL2 feature setup is confirmed at the reported level, but Ubuntu provisioning, source sync and Android build have not occurred. Ubuntu may be reconsidered for small host-side analysis only if a safe storage arrangement is available; it will not make this machine capable of a full ROM build.

No files were deleted/moved/formatted, no cloud account or paid resource was created, and no tablet operation occurred.

**Disposition:** host suitability check CLOSED — NOT SUITABLE for full ROM build. Project remains NOT BUILDABLE / NOT FLASHABLE pending a suitable persistent x86_64 Linux host and all device/vendor integration gates.


## Repository implementation readiness recheck — 2026-12-23

The current repository was inspected read-only. `device/samsung/matisse10wifikx` contains only inactive research templates for AndroidProducts, BoardConfig, device/product makefiles, fstab, init and proprietary-file list; the active files required by the ROM preflight are absent. `vendor/samsung/matisse10wifikx` contains only its README and no approved proprietary payload. The existing preflight correctly blocks source sync/build in this state. Do not rename templates to active files, fabricate placeholders, or copy blobs from another model.

This confirms the immediate implementation blockers: exact AVG5 vendor payload/dependency closure, PIT/partition map, physical board revision, evidence-backed Android 10 product/VINTF/init/SELinux configuration, complete manifest SHA lock/source sync, and a suitable persistent x86_64 Linux host. Previously completed kernel/DTB and static investigations were not repeated. Detailed audit: `docs/SM_T536_ANDROID10_REPOSITORY_IMPLEMENTATION_READINESS_RECHECK.md`.

**Release state unchanged: NOT BUILDABLE / NOT FLASHABLE.** No ROM, recovery, flashable ZIP or OTA exists; no tablet operation was performed.


## Read-only Samsung PIT parser implementation — 2026-12-25

- Implemented `tools/inspect_samsung_pit.py` for the standard 28-byte header and 132-byte partition entries; raw metadata/geometry fields, file SHA-256, duplicate-name checks, and malformed-input checks are reported as JSON.
- Four synthetic unit tests passed. This closes parser-code creation and basic parser test coverage only.
- The parser's computed `block_size * block_count` is explicitly a candidate, not accepted partition geometry. The exact AVG5 `MATISSE10WIFI_KOR_OPEN.pit` binary was not available to this run and remains **BLOCKED — INPUT**.
- No actual partition capacities/offsets are newly confirmed; no device or flashing operation occurred.
- Implementation report: `docs/SM_T536_ANDROID10_PIT_PARSER_IMPLEMENTATION.md`.
