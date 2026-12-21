# SM-T536 Android 10 Existing-ROM Research

Date: 2026-12-21

## Purpose

Check whether an existing Android 10 ROM/device tree can be reused for Samsung Galaxy Tab 4 Advanced SM-T536 (matisse10wifikx).

## Findings

- SM-T536 is identified as matisse10wifikx and uses Exynos 7870. Its stock baseline is Android 6.0.1, Linux 3.18.14, and 32-bit userspace.
- Common Galaxy Tab 4 LineageOS 17.1 material found online targets matissewifi (e.g. SM-T530/SM-T530NU), not matisse10wifikx. The published device description identifies a Qualcomm Snapdragon 400 / Adreno 305 platform. It is not a safe donor ROM for SM-T536.
- A recent community forum discussion specifically distinguishes the Korean SM-T536 Exynos model from the Snapdragon-based global Tab 4 variants and reports no known compatible custom ROM for SM-T536 in that discussion. This is community evidence, not proof that no private or unpublished build exists.
- A public repository named pmaports-matisse10wifikx exists for the exact SM-T536 codename, but it is a postmarketOS device package, not an Android/LineageOS 17.1 device tree or ROM. It may be useful later for hardware identification only after reviewing its actual files.
- No verified, downloadable Android 10 ROM or complete LineageOS 17.1 device tree for exact SM-T536 was found in this research pass.

## Safe conclusion

Do not flash or reuse a matissewifi / SM-T530 ROM on SM-T536. Continue developing a dedicated matisse10wifikx Android 10 port using the preserved SM-T536 stock firmware and matching kernel sources. Treat any exact-model ROM claim as unverified until its device tree, build provenance, checksums, and hardware compatibility are inspected.

## Sources checked

- Historical LineageOS 17.1 guide for SM-T530-family matissewifi: https://www.getdroidtips.com/lineage-os-17-1-galaxy-tab-4-10-1/
- SM-T536 firmware identity and chipset details: https://samfrew.com/download/Galaxy__Tab__4__Advanced__/80y2/KOO/T536KXU1AQF1/T536KOO1AQF1
- Community discussion distinguishing SM-T536 Exynos from Snapdragon Tab 4 variants: https://4pda.to/forum/index.php?showtopic=597536&st=4260
- Exact-codename postmarketOS device package: https://github.com/Roynas-Android-Playground/pmaports-matisse10wifikx
- Device/codename mapping reference: https://wh.cellde.com/Cellde/OnlineCustomerDocuments/IFKZ1Y2JVW.pdf

## Work status

This was research only. No ROM was built, no tablet was connected or modified, and no partition, bootloader, recovery, or firmware was changed.
