# SM-T536 Android 10 kernel configuration gap audit

Date: 2026-12-22
Source: `moooonje/matisse10wifikx_kernel` branch `primary`,
`arch/arm64/configs/matisse10wifi_00_defconfig`
Target: SM-T536 / Exynos7870 / ARM64 Linux 3.18.14
Scope: read-only defconfig inspection plus comparison with the already recorded
kernel-only CI cgroup candidate (run 50819696740).

## Confirmed baseline settings

The source defconfig explicitly enables:
- `CONFIG_ARM64=y`
- `CONFIG_COMPAT=y` and `CONFIG_COMPAT_BINFMT_ELF=y`
- `CONFIG_ANDROID_BINDER_IPC=y`,
  `CONFIG_ANDROID_BINDER_IPC_32BIT=y`, `CONFIG_ASHMEM=y`
- `CONFIG_ION=y`, `CONFIG_EXYNOS_IOMMU=y`
- `CONFIG_CNSS_SDIO=m`, `CONFIG_WLAN=y`
- `CONFIG_TOUCHSCREEN_FTS7=y`
- `CONFIG_EXYNOS_MFC_V10=y`
- Mali T83x / r7p0 configuration
- `CONFIG_SENSORS_K2HH=y`
- `CONFIG_SECURITY_SELINUX=y`

These settings support the architecture/hardware direction already recorded:
ARM64 kernel, 32-bit compat userspace, legacy Samsung Binder ABI, ION/IOMMU,
CNSS SDIO, FTS7 touchscreen, K2HH accelerometer, Exynos MFC and Mali.

## Android 10 kernel integration gaps in the source defconfig

The stock-era defconfig does **not** enable:
- `CONFIG_CPUSETS`
- `CONFIG_MEMCG`
- `CONFIG_BLK_CGROUP`
- `CONFIG_USB_CONFIGFS`

It does enable `CONFIG_CGROUPS`, `CONFIG_CGROUP_CPUACCT`,
`CONFIG_CGROUP_SCHED`, and legacy Samsung USB composite/MTP
(`CONFIG_USB_ANDROID_SAMSUNG_COMPOSITE`,
`CONFIG_USB_ANDROID_SAMSUNG_MTP`).

Implications:
1. Android 10's init/task profiles and cgroup mounts need cpuset and memory
   controller support. The previously built kernel-only cgroup candidate
   enabled CPUSETS, MEMCG and BLK_CGROUP; this is a targeted delta, not proof
   of a complete Android 10 scheduler/cgroup implementation.
2. The baseline uses Samsung's legacy USB gadget stack and has no CONFIGFS.
   Do not write Android 10 USB init rules assuming configfs gadget functions
   are available. Preserve and test the legacy gadget path or separately port
   configfs support with controller/UDC validation.
3. No `CONFIG_SCHEDTUNE` support was found in the reviewed source config;
   do not add schedtune profile mount/actions just because generic Android
   init scripts expect them. Use a target-specific profile strategy.
4. Keep the 32-bit Binder setting enabled for the first 32-bit userspace test.
   Re-evaluate only if the final Android source branch's binder driver contract
   requires a different configuration.

## SELinux and boot arguments

The kernel config has `CONFIG_SECURITY_SELINUX=y`, while
`CONFIG_SECURITY_SELINUX_BOOTPARAM` and
`CONFIG_SECURITY_SELINUX_DISABLE` are not enabled. SELinux development mode
is enabled. The inherited common DTSI nevertheless includes
`androidboot.selinux=disabled`; this boot argument must be removed from the
Android 10 DTB/boot command line and the policy must be brought up enforcing.
A kernel SELinux config alone does not make the userspace policy complete.

## Kernel CI probe safety limitation and follow-up

The initial successful cgroup-only probe (run `50819696740`) disabled
`CONFIG_TIMA_RKP`, so it was not an acceptable security-preserving result.

The pinned source contains tracked `init/vmm.elf`. The later RKP-enabled
probe exposed two legacy build quirks: `make mrproper` removes tracked
generated inputs from the working tree, and the assembler resolves the
`.incbin` path relative to the out-of-tree output directory. The workflow
now restores the tracked VMM and GNSS firmware inputs and stages the VMM
payload under the output directory.

**Verified result (2026-12-22):** CI run `51007507259` completed
successfully. The generated config confirms:
- `CONFIG_TIMA_RKP=y`
- `CONFIG_CPUSETS=y`
- `CONFIG_MEMCG=y`
- `CONFIG_BLK_CGROUP=y`

The run produced `Image.gz` (SHA-256
`73f4654d6981772ae57d7078cb889f87eca6ad5ae6350b333c0cca5e8d2b46a3`)
and uploaded artifact `17525856072`. This resolves the kernel compile
probe's TIMA/RKP and cgroup configuration issue. It does **not** prove
bootloader acceptance, Android 10 integration, module compatibility,
hardware operation, or production readiness. Do not flash this probe output.

## RKP-enabled kernel probe result

The corrected host-side probe completed successfully:

- Workflow run: `51007507259` (all steps successful).
- Source commit: `0b788fd1dbe22efd0e6b72cceae503dae53cc92b`.
- Target: `Image.gz` only; this is not an Android boot image or ROM.
- `CONFIG_TIMA=y` and `CONFIG_TIMA_RKP=y` remained enabled.
- `CONFIG_CPUSETS=y`, `CONFIG_MEMCG=y`, and `CONFIG_BLK_CGROUP=y`
  are present in the generated config.
- `Image.gz` SHA-256:
  `73f4654d6981772ae57d7078cb889f87eca6ad5ae6350b333c0cca5e8d2b46a3`.
- Artifact ID: `17525856072`; expires 2027-01-05.

This verifies that the pinned kernel source can compile a gzip-compressed ARM64
kernel image with TIMA/RKP and the three tested cgroup controllers enabled in
this CI environment. It does not validate S-Boot acceptance, a boot image
repack, Android 10 framework/HAL integration, or any runtime behavior. The
artifact must not be treated as a flashable kernel/ROM.

## Exact CNSS SDIO DTS/source property cross-check (2026-12-22)

The exact-device `cnss_sdio.c` source was compared with all four Korean DTS
variants. The required property names match:
- `vdd-wlan` supply via `vdd-wlan-supply`
- `wlan-en-gpio`
- `wlan-host-wake`

All variants use WLAN_EN GPIO GPD3_6, HOST_WAKE GPA2_2, and the fixed
`cnss_dcdc_en` regulator on GPA0_6 (active-high, 4000-us startup delay).
The driver requires the main supply and both GPIOs, optionally supports
additional I/O/XTAL/SP2T/SOC supplies, raises WLAN_EN, waits 10 ms and then
enumerates SDIO. This is source-level wiring consistency only; physical
revision, runtime power behavior, and QCA CLD module registration/loading
remain unverified.

## WLAN coupling remains unresolved

The kernel source enables CNSS SDIO as a module. The stock ramdisk audit
records `cnss_sdio.ko` being inserted before Wi-Fi service startup, while
the system image contains an AArch64 QCA CLD WLAN module. Both modules,
board-data/calibration files, firmware names, regulators, GPIOs, host-wake,
and Android Wi-Fi HAL must be treated as one dependency chain. Their
independent presence does not prove module ABI compatibility or a successful
association. Do not change vermagic or rename firmware to force loading.

## What can be tested next on the host

- Rebuild the kernel from the exact defconfig plus the already tested
  CPUSETS/MEMCG/BLK_CGROUP delta and compare the resulting .config.
- Verify all required Android 10 kernel options after `olddefconfig`, not
  merely the defconfig text.
- Check that no init/fstab fragment mounts schedtune or configfs features
  absent from the kernel.
- Run module `modinfo`/ELF ABI/vermagic checks against the exact kernel build
  and only the matching firmware payload.
- Keep the SELinux enforcing policy and removal of the disabled bootarg as
  mandatory integration gates.

## Status

Completed: exact source defconfig settings and key Android 10 gaps documented.
Not completed: full Android 10 kernel defconfig generation, source compile
with the final product config, module compatibility validation, Wi-Fi runtime,
USB runtime, cgroup runtime, SELinux policy/runtime.

No kernel source, active defconfig, boot image, or tablet setting was changed
by this audit.
