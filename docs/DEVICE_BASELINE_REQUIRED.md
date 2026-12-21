# Exact SM-T536 baseline data required

Purpose: collect evidence before converting the device-tree templates into active build files.

## Identity
- Model: SM-T536
- Codename used by this project: matisse10wifikx
- Stock firmware previously recorded: T536KXU1AVG5 (must be reconfirmed)
- Public stock dump candidate: T536KXU1APF4 (must not be assumed identical)

## Data to obtain from the exact tablet
- Full build fingerprint and build ID
- `uname -a` output / kernel release
- `ro.product.cpu.abi`, `ro.product.cpu.abilist`, and vendor library ELF classes
- Boot image header version, page size, kernel/ramdisk/DTB arrangement
- Partition names, sizes, and filesystem types
- Recovery version and stock boot/recovery image hashes
- Display panel, touch controller, Wi-Fi/BT chipset, camera sensors, audio codec, sensors
- Hardware revision and matching Korean MATISSE10 WIFI device-tree includes

## Safety boundary
Do not unlock, wipe, repartition, disable security, bypass FRP, or flash anything to collect this information. Prefer read-only inspection of stock firmware and Android system properties. Any bootloader or recovery operation requires an experienced adult and a verified restore package.

## Architecture warning
The candidate kernel repository contains ARM64 kernel configuration, but that alone does not prove whether the Android userspace/vendor stack is 32-bit or 64-bit. The stock firmware and proprietary library ELF classes must decide this.

## Completion gate
Only after all required data is verified may the templates be promoted to active build files. Until then, the device tree is intentionally non-buildable.