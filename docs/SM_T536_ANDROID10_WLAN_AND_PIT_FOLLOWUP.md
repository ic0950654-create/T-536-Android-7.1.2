# SM-T536 Android 10 WLAN CLD Source and PIT Retrieval Follow-up

Date: 2026-12-21

## 1. New Exynos7870 Qualcomm CLD source lead

A public kernel repository for Samsung Galaxy Tab A6 / Exynos7870 was located:
- Repository: `MrR0b0X/Nethunter_kernel_samsung_exynos7870`
- Branch inspected: `oneui`
- Driver path: `drivers/net/wireless/qcacld-2.0`
- The tree contains a full qcacld-2.0 directory, Kbuild, Kconfig, Android.mk, firmware_bin directory and SDIO-specific build logic.
- Its Kbuild explicitly selects the Qualcomm ROME SDIO transport (`CONFIG_CLD_HL_SDIO_CORE=y`, `CONFIG_QCA_WIFI_SDIO=1`, `CONFIG_ROME_IF=sdio`) and identifies Tab A6 Exynos7870 as SDIO-connected.
- The kernel Makefile in that repository reports Linux 3.18.140. Its qcacld Makefile sets `CONFIG_QCA_CLD_WLAN=m`, `CONFIG_CNSS_SDIO=y`, and `CONFIG_CLD_HL_SDIO_CORE=y`.
- The inspected `wlan_hdd_main.c` carries a Linux Foundation copyright header and ISC-style permission text, but also notes that the file was previously distributed under proprietary terms. This single file's header is not a blanket license audit for the entire driver tree.

## 2. Why it is not yet a drop-in solution

The pinned SM-T536 source is Samsung Linux 3.18.14 with device-specific Samsung modifications, while this external Exynos7870 tree is Linux 3.18.140 and targets the different Tab A6 (gtaxllte).

Consequences:
- Similar SoC and SDIO transport make it a credible porting lead, not a binary/source drop-in.
- Kernel APIs, Samsung CNSS hooks, cfg80211/wext interfaces, firmware protocol, board GPIO/regulator setup, module symbol versions and Kbuild assumptions must be diffed and reconciled.
- The stock SM-T536 module has vermagic `3.18.14-11698733 SMP preempt mod_unload modversions aarch64`; the new candidate's module has not been built or compared.
- Firmware/NVRAM/calibration files and the exact Qualcomm chipset revision must be matched to SM-T536 before the driver can be considered.
- Do not copy the Tab A6 firmware or board configuration into SM-T536 without exact evidence.

Decision: retain this repository as the strongest public qcacld-2.0/Exynos7870 SDIO source lead for a controlled source-port investigation. Do not import it wholesale or claim WLAN fixed.

## 3. SM-T536 PIT acquisition status

Public evidence reconfirms the exact Korean PIT filename:
`MATISSE10WIFI_KOR_OPEN.pit`.

A Service GSM directory lists a dedicated 1.1 KB archive named `SM-T536_MATISSE10WIFI_KOR_OPEN.pit.zip`, containing that PIT filename, dated 2016-05-03. The page states that downloading requires a registered account and active paid membership. A separate APD1 KOO firmware archive listing also names the same PIT inside its 1.28 GB package.

This establishes provenance clues and archive membership claims, not the PIT bytes. The archive could not be retrieved in this session; no PIT binary was parsed. The APD1 PIT's equivalence to AVG5 remains unverified.

No partition capacities, offsets, block counts, or flash instructions are derived from the filename.

## 4. Safe next actions and blockers

1. Obtain the PIT from a trusted, authorized source or the exact original KOO APD1 archive. Verify archive hash and provenance.
2. Extract only the PIT on a host computer and parse it offline. Record model identity, entry names, partition IDs, block sizes/counts and capacities. Do not open Odin, do not select Re-Partition, and do not write anything to the tablet.
3. Compare APD1 PIT entries with the AVG5 boot/recovery/system images and stock by-name paths. Treat any difference as unresolved until explained.
4. For WLAN, compare the qcacld-2.0 source against the exact pinned T536 3.18.14 tree and inspect all relevant licenses, Kconfig dependencies, CNSS interface, firmware requests and SDIO IDs. Build only as a host-side CI experiment after the source port is reviewed.
5. Keep the exact stock module and existing CNSS SDIO evidence separate; do not rename modules or fake vermagic.

## 5. Project status

- Kernel baseline and cgroup probe: compile-tested in CI.
- WLAN CLD: public Exynos7870 source lead found; port not done, no module built.
- PIT: exact filename and archive lead found; bytes unavailable, geometry unknown.
- Active Android 10 device tree and vendor set: still incomplete.
- Full ROM build and runtime validation: not started.

No tablet operation, unlock, wipe, repartition, recovery change, or flash was performed.


## Additional source revision and packaging checks

- The inspected qcacld branch commit is `89a279d8cd8d2a1e6a9bfd984de059a5aa2d8055`; its commit message identifies the imported driver as CodeLinaro `4.0.11.213V`.
- Its parent kernel Makefile reports Linux `3.18.140`, versus the T536 pinned `3.18.14` Samsung kernel. The qcacld Android.mk supports kernel-version labels 3.18/4.4, but its platform-selection logic lists Qualcomm MSM/APQ platforms; the Exynos SDIO build path in Kbuild is a separate explicit configuration. Therefore an Android product integration file cannot simply be copied as-is.
- The repository's firmware_bin directory contains `WCNSS_qcom_cfg.ini` and a USB-specific variant. The inspected generic config includes hard-coded example MAC addresses and is not approved for T536. No matching T536 firmware/calibration equivalence has been established.
- The candidate source provides a real path to begin source-level diff/porting, but its imported revision is newer and kernel APIs/vendor hooks may differ. The complete tree license status still requires review; one file header cannot establish the license of every file.


## 6. Direct CNSS interface comparison against pinned SM-T536 kernel

Additional read-only inspection of the exact pinned T536 kernel established:

- `include/net/cnss.h` declares the Samsung/Qualcomm CNSS interface, including `cnss_wlan_register_driver`, `cnss_wlan_unregister_driver`, `cnss_set_driver_status`, OOB IRQ registration/unregistration, pending IRQ/status queries, boarddata cache/update and monotonic boot-time helper.
- The pinned T536 `drivers/net/wireless/cnss/cnss_sdio.c` includes this header and implements/exports corresponding CNSS operations; the wireless Makefile builds it through `CONFIG_CNSS_SDIO`.
- The external qcacld source Kbuild explicitly selects the SDIO HIF path (`CONFIG_CLD_HL_SDIO_CORE=y`, `CONFIG_QCA_WIFI_SDIO=1`, `CONFIG_ROME_IF=sdio`). Its HDD code includes `<net/cnss.h>` in the relevant CNSS-enabled path.
- This is a useful compatibility signal: both trees use a CNSS SDIO integration concept and the same header/API family, so the external qcacld source is more promising than an unrelated generic WLAN driver.

However, this is not yet proof of ABI/source compatibility. The exact candidate qcacld commit is built for a 3.18.140 Tab A6 tree; T536 is 3.18.14 with Samsung modifications. The complete set of referenced CNSS symbols, signatures, struct layouts, conditional compilation paths and exported symbol CRCs has not yet been diffed. The candidate Kbuild/Makefile has not been integrated into the T536 wireless build system, and no module compile was attempted.

Decision remains: source-port candidate only. Before a build probe, diff every CNSS reference and header, verify all symbols against T536 exports, inspect cfg80211/wext and MMC/SDIO API changes, review the full source license notices, and identify exact T536 firmware/NVRAM/calibration. Do not copy candidate firmware configuration (it contains hard-coded example MAC addresses) or firmware blobs.


## 7. CNSS header/API comparison: concrete mismatch found

The candidate Tab A6 qcacld tree has its own `include/net/cnss.h`. A direct comparison with the pinned SM-T536 header shows a largely shared base API, but the candidate header declares two additional platform functions:
- `cnss_wlan_force_ldo_reset(void)`
- `cnss_wlan_irq_poll(void)`

The pinned SM-T536 `include/net/cnss.h` does not declare either function, and its inspected `cnss_sdio.c` implementation/export list does not expose either symbol. This is a concrete integration gap if candidate build paths reference these functions. It must be resolved by tracing all call sites and deciding whether the calls are compiled for this SDIO configuration, whether safe T536 equivalents exist, or whether a guarded adaptation is needed. Do not add empty stub implementations merely to satisfy linking.

Other candidate-only CNSS dependencies include a bus-bandwidth voting enum/helper path (`cnss_bus_width_type`) and WLAN MAC buffer retrieval helper in `CORE/VOSS/inc/vos_cnss.h`; these need comparison with the T536 platform and may depend on platform-specific interfaces not present in the T536 header.

The candidate `wlan_hdd_main.c` also references `cnss_diag_activate_service()`, `vos_get_cnss_wlan_mac_buff()`, and CNSS bus-bandwidth voting. The T536 CNSS interface is a smaller Samsung SDIO platform API, so the two implementations must not be described as interchangeable simply because both are named CNSS.

The candidate repository's own `cnss_sdio.c` is not identical to the T536 one: regulator names/voltages, GPIO/pinctrl assumptions, boarddata handling and power sequencing are board-specific. Never transplant its CNSS platform driver into T536 without exact schematic/DT/regulator evidence.

Updated conclusion: the source is a plausible code reference, but API and board integration work is definitely required. A qcacld compile probe should not begin until every candidate CNSS symbol is classified as (a) provided by T536, (b) unused under selected SDIO build flags, or (c) requiring a reviewed adaptation.


## 8. Reclassification of CNSS symbol differences after call-site/config tracing

The earlier section 7 correctly identified header differences, but the mere absence of a declaration in T536 does not mean each symbol blocks an SDIO build. Follow-up search of the complete candidate source tree and its Kbuild paths refines the assessment:

### Not currently shown as qcacld SDIO call-site dependencies
- `cnss_wlan_force_ldo_reset()`: found in the candidate CNSS header and candidate's own `cnss_sdio.c` implementation. A full candidate qcacld source search found no call site. It is a board power-control hook in the candidate platform driver, not yet a proven requirement of the qcacld module itself.
- `cnss_wlan_irq_poll()`: found only as a declaration in the candidate CNSS header in the inspected source search; no implementation or qcacld call site was found. Treat as unused/unresolved rather than a confirmed T536 blocker.
- `cnss_diag_activate_service()`: declared and implemented inside qcacld's own `CORE/UTILS/FWLOG/dbglog_host.c`; it is not a missing T536 CNSS platform export.
- `cnss_bus_width_type`: this enum is declared in qcacld's VOSS compatibility header in the `WLAN_OPEN_SOURCE && !CONFIG_CNSS` branch; it is not itself an external CNSS kernel symbol.

### Open-source SDIO build-path behavior
- Candidate qcacld Kbuild sets `WLAN_OPEN_SOURCE := 1` for an in-kernel build. Its Kbuild selects the SDIO HIF path (`CONFIG_CLD_HL_SDIO_CORE=y`, `CONFIG_QCA_WIFI_SDIO=1`, `CONFIG_ROME_IF=sdio`).
- In the `WLAN_OPEN_SOURCE && !CONFIG_CNSS` branch, `vos_get_cnss_wlan_mac_buff()` is an inline stub that returns NULL and sets the number of platform MAC addresses to zero. Candidate HDD code explicitly handles this and falls back to `wlan_mac.bin` or the hardware-reported MAC address. This means the T536 platform does not need to export the candidate's newer `cnss_common_get_wlan_mac_address()` API for this build path, but the correct T536 MAC configuration/file and fallback behavior still need validation.
- In that same open-source/non-CONFIG_CNSS branch, `vos_request_bus_bandwidth()` is a no-op stub returning success. The alternate CNSS common bus-bandwidth API is compiled only under `FEATURE_BUS_BANDWIDTH` in the other branch. Do not count the bus-bandwidth enum/helper as a required T536 kernel export for the proposed open-source SDIO path.
- Candidate qcacld Makefile passes `CONFIG_CNSS_SDIO=y` and the wireless Makefile builds `cnss/cnss_sdio.o` under that symbol. This is distinct from the separate `CONFIG_CNSS` macro tested by VOSS compatibility code. The T536 defconfig has `CONFIG_CNSS_SDIO=m` and no evidence so far of `CONFIG_CNSS` being enabled. The actual generated module compile must confirm preprocessor definitions; do not infer them from Kconfig names alone.

### Important remaining platform boundary
The candidate's `cnss_sdio.c` contains board-specific regulator/GPIO/pinctrl/power sequencing and boarddata behavior. Even if qcacld's open-source SDIO path avoids some newer CNSS helper APIs, the candidate CNSS platform driver must not be copied to T536. The existing T536 CNSS SDIO implementation and device-tree wiring should remain the platform layer unless a symbol-level and hardware-level review proves a specific change is required.

### Revised classification
- Confirmed missing symbols that are proven to be called by the selected qcacld SDIO path: **none established yet**.
- Candidate header-only / not found in qcacld call sites: `cnss_wlan_irq_poll`.
- Candidate platform-driver-only power hook, no qcacld call site found: `cnss_wlan_force_ldo_reset`.
- Internal qcacld implementation: `cnss_diag_activate_service`.
- Open-source compatibility stubs/fallbacks: platform MAC buffer and bus-bandwidth helper.
- Still required before any module compile: inspect all `#ifdef CONFIG_CNSS` and `HIF_SDIO` branches with the exact T536-generated config, reconcile native SDIO host APIs and device IDs, confirm WLAN firmware/MAC/NVRAM files, then run a controlled CI compile-only experiment. No module was built in this audit.


## 9. Native SDIO HIF versus T536 CNSS registration API

A source-level comparison of the candidate's SDIO HIF registration path against the pinned T536 kernel found an important build-mode boundary:

### T536 platform API (pinned kernel)
- T536 `include/net/cnss.h` declares the legacy no-argument `cnss_wlan_register_driver(void)` and `cnss_wlan_unregister_driver(void)`.
- T536 `drivers/net/wireless/cnss/cnss_sdio.c` implements and exports the legacy platform functions for driver status, registration, unregister, OOB IRQ registration/query/pending state, boarddata cache/update, and monotonic boottime.
- The T536 header does not declare `struct cnss_sdio_wlan_driver` or the candidate's newer two-argument registration contract.

### Candidate qcacld build modes
- Candidate `CORE/SERVICES/HIF/sdio/linux/native_sdio/src/hif.c` has two distinct registration paths:
  - With `CONFIG_CNSS && HIF_SDIO`, it builds a `struct cnss_sdio_wlan_driver` and expects the newer CNSS registration interface.
  - Otherwise, it builds a normal Linux `struct sdio_driver` and registers through the MMC/SDIO core.
- Candidate qcacld `Kbuild` sets `WLAN_OPEN_SOURCE=1` for an in-kernel build. With `WLAN_OPEN_SOURCE && !CONFIG_CNSS`, `vos_cnss.h` supplies local no-op/fallback wrappers for newer CNSS-only helpers (including PM QoS and platform MAC-buffer lookup). This is the plausible compatibility route for T536, not the CONFIG_CNSS route.
- Candidate qcacld `Makefile` also passes `CONFIG_CNSS_SDIO=y`; this symbol is not the same as `CONFIG_CNSS`. The T536 defconfig has `CONFIG_CNSS_SDIO=m`, `CONFIG_WCNSS_MEM_PRE_ALLOC=y`, and no `CONFIG_CNSS` setting. The generated config should still be checked during the actual CI module compile.
- Candidate HIF's SDIO ID table includes QCA9377-family IDs, but the exact preprocessor expansion of `MANUFACTURER_CODE` and `MANUFACTURER_ID_QCA9377_BASE` must be compared with T536's observed `0271:0701` device ID before accepting a match.

### Revised integration decision
- Do not enable candidate `CONFIG_CNSS` path against the T536 legacy CNSS header: the registration structure and function signature are incompatible.
- First test the candidate open-source/native Linux SDIO path with `CONFIG_CNSS` absent, preserving the existing T536 CNSS platform driver and its board-specific power sequencing. Confirm the MMC enumeration/power-on relationship before considering runtime use.
- This is a plausible source-build route, not a validated driver port. No source was imported, no module compiled, and no device test performed.
- Remaining checks: exact SDIO ID macro expansion, T536 MMC/SDIO host configuration and DMA constraints, module Kbuild inclusion and symbol closure, firmware/boarddata/MAC files, and runtime power/suspend behavior.


## 10. Exact QCA9377 SDIO ID match confirmed

The candidate's native SDIO ID table has now been resolved against its macro definitions:
- `MANUFACTURER_CODE = 0x0271`
- `MANUFACTURER_ID_QCA9377_BASE = 0x0700`
- The table includes `MANUFACTURER_ID_QCA9377_BASE | 0x1`, which expands to product ID `0x0701`.
- This exactly matches the previously observed T536 SDIO ID `0271:0701`.

This closes the static SDIO vendor/product-ID matching question for this candidate revision. It does not prove the firmware, board data, power sequence, probe, suspend/resume, or Wi-Fi operation is compatible.


## 11. Firmware/config and chipset identity cross-check

Additional exact-device and candidate-source checks:

### Candidate config is not safe to reuse
- Candidate `firmware_bin/WCNSS_qcom_cfg.ini` contains fixed example addresses:
  - `Intf0MacAddress=000AF58989FF`
  - `Intf1MacAddress=000AF58989FE`
  - `Intf2MacAddress=000AF58989FD`
  - `Intf3MacAddress=000AF58989FC`
  - and a fixed `gAPMacAddr`.
- These are not established as this tablet's provisioned addresses. Do not ship this file unchanged or use those addresses as a substitute for EFS/OTP/provisioned MAC data.
- The exact-device newer reference tree `ancalina/android_device_samsung_matisse10wifikx` also includes a `configs/wifi/qcom_cfg.ini` with the same sample address values. This is a reference configuration, not proof that those values are valid per-device values.
- Candidate Android.mk uses platform-conditional copy logic for `WCNSS_cfg.dat` and `WCNSS_qcom_cfg.ini`; exact target platform path selection must be reviewed. Candidate Android.mk also symlinks `/persist/wlan_mac.bin`, so the Android10 product must deliberately define the correct MAC source and permissions rather than assume /persist exists or is provisioned.

### Exact-device firmware inventory reference
- The exact-device newer tree's proprietary manifest lists `lib/modules/qca_cld/qca_cld_wlan.ko` and Qualcomm WLAN firmware/data including `bdwlan30.bin`, `bdwlan32.bin`, `nvm_tlv*.bin`, `otp30.bin`, `qwlan30.bin`, `rampatch_tlv*.tlv`, `utf*.bin`, `WCNSS_cfg.dat`, and `qcom_cfg.ini`.
- Its newer init file leaves direct `insmod /modules/qca_cld/qca_cld_wlan.ko` commented out, sets `wifi.interface=wlan0`, configures `/sys/module/wlan/parameters/fwpath`, and starts a `macloader` service. These are useful exact-device integration clues, but the tree is Android 15 and not a verified Android10 recipe.
- The preserved AVG5 boot artifact independently confirms `cnss_sdio.ko` and its old init integration. It does not include the full AVG5 system.img, so it cannot by itself identify all stock CLD firmware/NVRAM files.

### Chipset naming correction / confidence
- The static SDIO ID `0271:0701` is identified by independent device-ID references as QCA9377. This supports QCA9377 as the leading chipset identification for the observed SDIO function.
- Earlier readiness notes called the stock CLD stack “QCA6174” without a verified system.img/module identity basis. Treat that label as unconfirmed and superseded by the observed ID mapping; do not assert QCA6174 as established.
- The exact-device newer tree's QCA CLD module and firmware inventory supports the family of integration assets but does not prove its binary blobs match the AVG5 build or the candidate Tab A6 qcacld revision.
- Final hardware/firmware identity still requires a direct stock AVG5 system/vendor/firmware extraction or authoritative board-level evidence. The candidate source is a QCA9377 SDIO match at the ID-table level, not yet a proven complete port.
