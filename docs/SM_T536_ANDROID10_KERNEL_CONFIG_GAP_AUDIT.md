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

## Kernel CI probe safety limitation

The successful kernel CI probe is a compile diagnostic only, not a production-ready
kernel configuration. Its workflow disables `CONFIG_TIMA_RKP` because the public
kernel checkout does not contain Samsung's proprietary `init/vmm.elf` input
required by that legacy build path. The workflow also adds CPUSETS, MEMCG, and
BLK_CGROUP only in the CI output configuration; it does not change the tracked
device defconfig.

Consequences:
- The CI result proves that the tested source can compile an `Image.gz` with
  those cgroup options under the probe conditions.
- It does not prove that the unmodified production security chain builds,
  that TIMA/RKP can be safely enabled, or that S-Boot accepts a modified image.
- Do not use the probe kernel for flashing or normal device operation.
- A production kernel path must resolve the proprietary TIMA/RKP build dependency
  or establish a reviewed, device-appropriate security configuration before
  any boot-image integration. No security feature should be silently disabled
  merely to make a compile pass.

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
