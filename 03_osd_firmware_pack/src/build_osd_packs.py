# -*- coding: utf-8 -*-
"""Deterministic repacker for B_RC27 CN & EN OSD packs with warm-reboot S9AUTO.BIN fix.

Replaces ONLY `S9AUTO.BIN` inside:
    - 03_osd_firmware_pack/S9_0210_B_RC27.zip      (Chinese UI)
    - 03_osd_firmware_pack/S9_0210_B_RC27_EN.zip   (English UI)

Preserves `S9CORE.BIN`, `S9MOD.PKG`, and `S9MOD.CFG` byte-identically (asserting
their exact upstream SHA-256 digests before and after repacking), updates
`S9_0210_B_RC27.json` and `S9_0210_B_RC27_EN.json`, and leaves the legacy
`S9MOD_OSD_最新固件包.zip` untouched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import zipfile
from typing import Dict, Tuple

PACK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from s9auto_osd_loader import build_s9auto  # noqa: E402

# Upstream immutable component SHA-256 hashes (verified before & after repack)
IMMUTABLE_HASHES: Dict[str, Dict[str, str]] = {
    "S9_0210_B_RC27.zip": {
        "S9CORE.BIN": "5e90dadb32669bd5b431520a9d74fe19b7d87d454c2245dbfeb7e13407027635",
        "S9MOD.PKG": "1158bb20d25874c1e057770ae15d3235a7a623aad6d3536c71dc019436ce2d49",
        "S9MOD.CFG": "9324b33216dd675de81bf7fef6aa4f8363ae1bb068f60dcb8be8791aba75bce5",
    },
    "S9_0210_B_RC27_EN.zip": {
        "S9CORE.BIN": "1fbd50f10250950895c04a971bdc314b91e03540cb6740985ce6dd36d15d8deb",
        "S9MOD.PKG": "1158bb20d25874c1e057770ae15d3235a7a623aad6d3536c71dc019436ce2d49",
        "S9MOD.CFG": "9324b33216dd675de81bf7fef6aa4f8363ae1bb068f60dcb8be8791aba75bce5",
    },
}

MEMBER_ORDER = ("S9CORE.BIN", "S9MOD.PKG", "S9AUTO.BIN", "S9MOD.CFG")
FIXED_S9AUTO_ZIP_TIME = (2026, 12, 22, 17, 0, 0)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def repack_archive(zip_name: str, s9auto_blob: bytes, dry_run: bool = False) -> Tuple[int, Dict[str, str]]:
    """Repack one B_RC27 archive with the new S9AUTO.BIN and return (zip_size, manifest)."""
    zip_path = os.path.join(PACK_DIR, zip_name)
    json_path = os.path.join(PACK_DIR, zip_name.replace(".zip", ".json"))
    expected = IMMUTABLE_HASHES[zip_name]

    entries: Dict[str, Tuple[zipfile.ZipInfo, bytes]] = {}
    with zipfile.ZipFile(zip_path, "r") as zin:
        names = zin.namelist()
        if tuple(names) != MEMBER_ORDER:
            raise RuntimeError(f"{zip_name}: unexpected member list {names}")
        for name in MEMBER_ORDER:
            info = zin.getinfo(name)
            raw = zin.read(name)
            if name in expected:
                actual_sha = _sha256(raw)
                if actual_sha != expected[name]:
                    raise RuntimeError(
                        f"{zip_name}/{name}: SHA-256 mismatch! expected={expected[name]} actual={actual_sha}"
                    )
            entries[name] = (info, raw)

    # Rebuild deterministically in memory / temp file
    tmp_path = zip_path + ".tmp"
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name in MEMBER_ORDER:
            orig_info, orig_raw = entries[name]
            zi = zipfile.ZipInfo(filename=name)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = orig_info.external_attr
            if name == "S9AUTO.BIN":
                zi.date_time = FIXED_S9AUTO_ZIP_TIME
                payload = s9auto_blob
            else:
                zi.date_time = orig_info.date_time
                payload = orig_raw
            zout.writestr(zi, payload, compress_type=zipfile.ZIP_DEFLATED)

    with open(tmp_path, "rb") as f:
        new_zip_bytes = f.read()

    # Verify all members of the newly built archive
    manifest: Dict[str, str] = {}
    with zipfile.ZipFile(tmp_path, "r") as zchk:
        assert tuple(zchk.namelist()) == MEMBER_ORDER
        for name in MEMBER_ORDER:
            raw = zchk.read(name)
            digest = _sha256(raw)
            if name in expected:
                assert digest == expected[name], f"{zip_name}/{name} changed unexpectedly"
            else:
                assert raw == s9auto_blob
            manifest[name] = digest
    manifest[zip_name] = _sha256(new_zip_bytes)

    if dry_run:
        os.remove(tmp_path)
    else:
        os.replace(tmp_path, zip_path)
        with open(json_path, "w", encoding="utf-8", newline="\n") as jf:
            json.dump(manifest, jf, indent=2)
            jf.write("\n")

    return len(new_zip_bytes), manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Build fixed S9AUTO.BIN and repack B_RC27 CN/EN zips.")
    parser.add_argument("--dry-run", action="store_true", help="Build and validate without overwriting files.")
    parser.add_argument("--out-s9auto", default="", help="Optional path to also write standalone S9AUTO.BIN.")
    args = parser.parse_args()

    s9auto_blob, meta = build_s9auto()
    s9auto_sha = _sha256(s9auto_blob)
    print(f"[S9AUTO.BIN] size={meta['file_bytes']} B  body={meta['body_bytes']} B  "
          f"headroom={meta['headroom_bytes']} B  fnv={meta['fnv1a32']}  insns={meta['insn_count']}")
    print(f"[S9AUTO.BIN] sha256={s9auto_sha}")

    if args.out_s9auto and not args.dry_run:
        with open(args.out_s9auto, "wb") as f:
            f.write(s9auto_blob)
        print(f"[S9AUTO.BIN] wrote standalone copy -> {args.out_s9auto}")

    for zip_name in ("S9_0210_B_RC27.zip", "S9_0210_B_RC27_EN.zip"):
        zsize, manifest = repack_archive(zip_name, s9auto_blob, dry_run=args.dry_run)
        mode = "DRY-RUN" if args.dry_run else "UPDATED"
        print(f"[{mode}] {zip_name}: {zsize:,} B  sha256={manifest[zip_name]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
