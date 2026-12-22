#!/usr/bin/env python3
"""Summarize text-only ELF metadata from the SM-T536 AVG5 system audit artifact."""
from __future__ import annotations

import argparse
import collections
import pathlib
import re


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("elf_metadata", type=pathlib.Path)
    parser.add_argument("system_files", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()

    metadata = args.elf_metadata.read_text(errors="replace")
    system_paths = set(args.system_files.read_text(errors="replace").splitlines())
    available = {path.rsplit("/", 1)[-1] for path in system_paths}
    blocks = re.split(r"(?=^===== )", metadata, flags=re.M)

    arch_counts: collections.Counter[tuple[str, str]] = collections.Counter()
    objects: list[tuple[str, str, str, list[str]]] = []
    missing: dict[str, set[str]] = collections.defaultdict(set)

    for block in blocks:
        header = re.match(r"===== (.+?) =====", block)
        if not header:
            continue
        path = header.group(1)
        elf_class = re.search(r"Class:\s+(ELF\\d+)", block)
        machine = re.search(r"Machine:\s+(.+)", block)
        if not elf_class:
            continue
        cls = elf_class.group(1)
        arch = machine.group(1).strip() if machine else "unknown"
        arch_counts[(cls, arch)] += 1
        needed = re.findall(r"Shared library: \\[(.*?)\\]", block)
        objects.append((path, cls, arch, needed))
        for library in needed:
            if library not in available:
                missing[library].add(path)

    lines = [
        "# AVG5 ELF audit summary",
        "",
        f"Audited ELF/module objects: **{len(objects)}**",
        "",
        "## ELF class / machine counts",
        "",
        "| Class | Machine | Count |",
        "|---|---|---:|",
    ]
    for (cls, arch), count in sorted(arch_counts.items()):
        lines.append(f"| {cls} | {arch} | {count} |")

    lines += [
        "",
        "## Missing DT_NEEDED basenames in SYSTEM inventory",
        "",
        "These are candidate closure gaps, not confirmed runtime loader failures.",
        "",
        "| Library | Referring ELF count | Referring paths |",
        "|---|---:|---|",
    ]
    for library, refs in sorted(missing.items(), key=lambda item: (-len(item[1]), item[0])):
        lines.append(
            f"| `{library}` | {len(refs)} | {', '.join(sorted(refs))} |"
        )

    lines += [
        "",
        "## Selected hardware modules",
        "",
        "| Path | ELF class | Machine | Direct dependencies |",
        "|---|---|---|---|",
    ]
    selected = (
        "audio.primary.universal7870.so",
        "camera.universal7870.so",
        "gralloc.exynos5.so",
        "hwcomposer.exynos5.so",
        "sensors.universal7870.so",
        "power.exynos5.so",
        "qca_cld_wlan.ko",
        "libGLES_mali.so",
    )
    for path, cls, arch, needed in objects:
        if any(path.endswith(name) for name in selected):
            deps = ", ".join(f"`{name}`" for name in needed)
            lines.append(f"| `{path}` | {cls} | {arch} | {deps} |")

    lines += [
        "",
        "## Notes",
        "",
        "- This summarizes retained text audit output only; it does not inspect or redistribute proprietary binaries.",
        "- The inventory is limited to ELF/module files selected by the original audit workflow's dependency-path filter.",
        "- A missing basename may be optional, dynamically loaded, supplied by another firmware partition/package, or unused on this Wi-Fi-only model.",
        "- Do not treat this report as proof of Android 10 linker/VNDK/HAL runtime compatibility.",
        "",
    ]
    args.output.write_text("\\n".join(lines))
    print(f"Wrote {args.output}: {len(objects)} objects, {len(missing)} candidate missing dependencies.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
