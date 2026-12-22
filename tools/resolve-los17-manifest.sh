#!/usr/bin/env bash
set -euo pipefail

# Run from the Android source checkout root after a successful full repo sync.
# This does not download sources or modify the device; it records checked-out SHAs.
OUT="${1:-docs/lineage-17.1-resolved-manifest.xml}"
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

if ! command -v repo >/dev/null 2>&1; then
  echo "ERROR: repo tool not found." >&2
  exit 2
fi
if [[ ! -d .repo ]]; then
  echo "ERROR: run this from the root of an initialized Android repo checkout." >&2
  exit 2
fi

repo manifest -r -o "$TMP"

python3 - "$TMP" "$OUT" <<'PY'
import re, sys, xml.etree.ElementTree as ET
src, out = sys.argv[1:]
root = ET.parse(src).getroot()
projects = root.findall("project")
if not projects:
    raise SystemExit("ERROR: resolved manifest contains no projects")
bad = []
for p in projects:
    name = p.get("name", "(unnamed)")
    rev = p.get("revision", "")
    if not re.fullmatch(r"[0-9a-fA-F]{40}", rev):
        bad.append((name, rev or "(missing)"))
if bad:
    print(f"ERROR: {len(bad)} project revisions are not full 40-character SHAs:", file=sys.stderr)
    for name, rev in bad[:30]:
        print(f"  {name}: {rev}", file=sys.stderr)
    if len(bad) > 30:
        print(f"  ... and {len(bad)-30} more", file=sys.stderr)
    raise SystemExit(3)
ET.indent(root, space="  ")
ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
print(f"OK: wrote {out}; {len(projects)} projects; all revisions are full commit SHAs.")
PY
