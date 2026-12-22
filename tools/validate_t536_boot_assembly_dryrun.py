#!/usr/bin/env python3
"""Read-only dry-run validator for replacing the SM-T536 AVG5 DTBH block.

This tool never writes a boot image. It checks the legacy boot section layout,
the replacement DTBH length, and the opaque trailing bytes, then computes the
mkbootimg-style image ID that a future packager would need to write.
"""
import argparse
import hashlib
import pathlib
import struct
import sys


def align(value, page):
    return (value + page - 1) & ~(page - 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--boot", required=True)
    parser.add_argument("--dtbh", required=True)
    args = parser.parse_args()

    boot = pathlib.Path(args.boot).read_bytes()
    dtbh = pathlib.Path(args.dtbh).read_bytes()
    if boot[:8] != b"ANDROID!":
        raise SystemExit("FAIL: missing Android boot magic")

    u32 = lambda off: struct.unpack_from("<I", boot, off)[0]
    kernel_size, ramdisk_size, second_size = u32(8), u32(16), u32(24)
    page, stock_dt_size = u32(36), u32(40)
    if page == 0 or page & (page - 1):
        raise SystemExit(f"FAIL: invalid/non-power-of-two page size {page}")
    if len(dtbh) != stock_dt_size:
        raise SystemExit(f"FAIL: replacement DTBH length {len(dtbh)} != stock dt_size {stock_dt_size}")
    if dtbh[:4] != b"DTBH":
        raise SystemExit("FAIL: replacement payload has no DTBH magic")

    kernel_off = page
    ramdisk_off = align(kernel_off + kernel_size, page)
    second_off = align(ramdisk_off + ramdisk_size, page)
    dt_off = align(second_off + second_size, page)
    if dt_off + stock_dt_size > len(boot):
        raise SystemExit("FAIL: stock DTBH range exceeds image")
    stock_dt = boot[dt_off:dt_off + stock_dt_size]
    suffix = boot[dt_off + stock_dt_size:]
    if stock_dt[:4] != b"DTBH":
        raise SystemExit("FAIL: computed stock DTBH offset does not point to DTBH")
    if len(suffix) != 288 or suffix[:16] != b"SEANDROIDENFORCE":
        raise SystemExit("FAIL: post-DTBH suffix does not match the audited 288-byte opaque region")

    kernel = boot[kernel_off:kernel_off + kernel_size]
    ramdisk = boot[ramdisk_off:ramdisk_off + ramdisk_size]
    second = boot[second_off:second_off + second_size] if second_size else b""
    if len(kernel) != kernel_size or len(ramdisk) != ramdisk_size or len(second) != second_size:
        raise SystemExit("FAIL: one or more boot sections are truncated")

    # mkbootimg's legacy image-ID recipe: section bytes followed by LE size;
    # an absent second stage contributes four zero bytes.
    def image_id(dt_section):
        digest = hashlib.sha1()
        for section, present in ((kernel, True), (ramdisk, True), (second, bool(second_size)), (dt_section, True)):
            if present:
                digest.update(section)
                digest.update(struct.pack("<I", len(section)))
            else:
                digest.update(b"\\x00\\x00\\x00\\x00")
        return digest.digest()

    original_id = image_id(stock_dt)
    replacement_id = image_id(dtbh)
    stock_id = boot[576:596]

    print("PASS: read-only boot image layout and section bounds")
    print(f"page={page}; kernel={kernel_size}; ramdisk={ramdisk_size}; second={second_size}")
    print(f"DTBH offset={dt_off}; stock/replacement DTBH size={stock_dt_size}")
    print(f"suffix bytes={len(suffix)}; suffix SHA256={hashlib.sha256(suffix).hexdigest()}")
    print(f"replacement DTBH SHA256={hashlib.sha256(dtbh).hexdigest()}")
    print(f"stock-DTBH recomputed image ID={original_id.hex()}")
    print(f"stock header image ID={stock_id.hex()}")
    print("stock image-ID recipe match:", "yes" if stock_id == original_id else "no (investigate before repacking)")
    print(f"replacement-DTBH hypothetical image ID={replacement_id.hex()}")
    print("DRY RUN ONLY: no boot image was emitted, modified, signed, or declared bootable.")


if __name__ == "__main__":
    main()
