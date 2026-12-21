# Exynos7870 Android porting reference sources

These repositories are collected to study shared SoC support and Android 7-era integration. **None is the SM-T536 device tree**, and no file may be copied into the SM-T536 build unchanged without board-level validation.

## Pinned references

| Repository | Branch / era | Pinned commit | Intended research use |
|---|---|---|---|
| [Mohi1117/android_device_samsung_j7y17lte](https://github.com/Mohi1117/android_device_samsung_j7y17lte) | cm-14.1-alpha | `0301d2c904e3ec90d2b6618978bdeda5896b0b31` | Android 7.1.2-era Exynos7870 device configuration, boot-image variables, partition examples |
| [Exynos7870/android_device_samsung_exynos7870-common](https://github.com/Exynos7870/android_device_samsung_exynos7870-common) | lineage-15.1 | `744ba56c07f338d6fc95bae3c906e09d7fb09cde` | Shared Exynos7870 device integration reference |
| [Exynos7870/android_kernel_samsung_exynos7870](https://github.com/Exynos7870/android_kernel_samsung_exynos7870) | lineage-15.1 | `e51583ae735eb2f6501d50a4fb17ade5999bc2ca` | Cross-device kernel implementation reference; exact-device kernel candidate remains moooonje/matisse10wifikx_kernel |
| [Exynos7870/android_hardware_samsung_slsi-cm_exynos7870](https://github.com/Exynos7870/android_hardware_samsung_slsi-cm_exynos7870) | cm-14.1 | `b30c32b874b275a7c7c6c9284799164b74d2137a` | SoC hardware modules from Android 7.1.2 generation |
| [Exynos7870/android_hardware_samsung_slsi-cm_exynos](https://github.com/Exynos7870/android_hardware_samsung_slsi-cm_exynos) | lineage-15.1 | `c41f4a835eebfbcfc0c5e30659f6459e6795daf8` | Shared Exynos hardware integration reference |
| [Exynos7870/android_hardware_samsung-new](https://github.com/Exynos7870/android_hardware_samsung-new) | lineage-15.1 | `8783821c45e63c1cbcadee4bfd45f7b0e3391886` | Samsung-specific hardware helper modules reference |

## Critical compatibility warnings

- J7 2017 (j7y17lte) is a phone, not the SM-T536 tablet. Its display, camera, battery, storage layout, modem, touch panel, sensors, and board DTS are not transferable by assumption.
- The J7 cm-14.1 BoardConfig reference reports 32-bit userspace, ARM64 kernel, 2 KiB page size, separate DTB, and SELinux permissive settings. These are observations about that J7 configuration only. Do not copy these values into SM-T536; in particular, do not weaken SELinux.
- The SM-T536 exact-device candidate kernel remains the pinned matisse10wifikx kernel documented in `docs/KERNEL_AUDIT.md`. The Exynos7870 generic kernel is for comparison only.
- Shared SoC hardware source is not equivalent to proprietary vendor blobs. Do not treat a source tree as proof that camera/audio/graphics/RIL will work on T536.
- No repository in this list proves that an SM-T536 Android 7.1.2 ROM already exists.

## Automated collection

Workflow: `.github/workflows/collect-exynos7870-references.yml`

The workflow downloads exact pinned public source archives, writes source metadata and SHA-256 checksums, and uploads a temporary artifact. Artifact retention is 14 days. It does not commit large source archives or proprietary binaries into the repository.
