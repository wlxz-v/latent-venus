# -*- coding: utf-8 -*-
"""Assemble Test2R6 (RAW external branch targets exact) CN/EN package.

Reads the proven v1.2.3-test delivery read-only. Replaces only S9CORE.BIN,
S9MOD.PKG and S9FONT.BIN; every other card file is copied unchanged.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V123 = ROOT / "v1.2.3-test_delivery"
DEL = ROOT / "vTest2R6_delivery"
OUT = HERE / "out"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main():
    DEL.mkdir(exist_ok=True)
    lines = []
    manifest = {}
    for lang in ("CN", "EN"):
        unpacked = DEL / f"unpacked_{lang}"
        unpacked.mkdir(exist_ok=True)
        for src in (V123 / f"unpacked_{lang}").iterdir():
            if src.is_file():
                shutil.copy2(src, unpacked / src.name)
        for src, dst in ((OUT / f"S9CORE_v125_{lang}.BIN", "S9CORE.BIN"),
                         (OUT / f"S9MOD_{lang}.PKG", "S9MOD.PKG"),
                         (OUT / f"S9FONT_{lang}.BIN", "S9FONT.BIN")):
            shutil.copy2(src, unpacked / dst)
        names = sorted(p.name for p in unpacked.iterdir() if p.is_file())
        assert names == ["S9AUTO.BIN", "S9CORE.BIN", "S9FONT.BIN", "S9GYRA.BIN",
                         "S9GYRO.CFG", "S9GYRO.DAT", "S9MOD.CFG", "S9MOD.PKG"]
        zpath = DEL / f"S9_0210_Test2R6_{lang}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in names:
                z.write(unpacked / name, arcname=name)
        with zipfile.ZipFile(zpath) as z:
            assert z.namelist() == names
            for name in names:
                assert z.read(name) == (unpacked / name).read_bytes()
        manifest[lang] = {}
        for p in sorted([*unpacked.iterdir(), zpath]):
            if p.is_file():
                d = p.read_bytes()
                manifest[lang][p.name] = {"bytes": len(d), "sha256": sha(d)}
                lines.append(f"{sha(d)}  {p.relative_to(DEL).as_posix()}")
    # Copy the source/audit trail into the new delivery without touching old folders.
    for name in ('build_v125_pkg.py', 'verify_state_machine.py', 'verify_pkg_runtime.py', 'verify_test2r1_fail_sync.py', 'verify_pb_shim.py', 'verify_raw_shim.py', 'assemble_test2r6_delivery.py', 'out/test2r2_fail_sync_verify.json', 'out/state_machine_matrix.json', 'out/pkg_runtime_verify.json', 'out/pkg_audit_CN.json', 'out/pkg_audit_EN.json', 'r6_test_package.log', 'r6_build.log', 'r6_state_machine.log', 'r6_fail_sync.log', 'r6_pkg_runtime.log', 'r6_verify_raw_shim.log'):
        src = HERE / name
        dst = DEL / "evidence" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    (DEL / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
    (DEL / "test2r6_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print("delivery", DEL)
    for lang in ("CN", "EN"):
        for k in ("S9CORE.BIN", "S9FONT.BIN", "S9MOD.PKG"):
            x = manifest[lang][k]
            print(lang, k, x["bytes"], x["sha256"])
        zp = DEL / f"S9_0210_Test2R6_{lang}.zip"
        print(lang, zp.name, zp.stat().st_size, sha(zp.read_bytes()))


if __name__ == "__main__":
    main()
