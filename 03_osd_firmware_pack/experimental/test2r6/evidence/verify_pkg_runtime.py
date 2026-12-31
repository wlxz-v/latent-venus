# -*- coding: utf-8 -*-
"""Run real __pkg_structure_guard and __m3_build_rows on final CORE/PKG in Unicorn."""
from __future__ import annotations
import hashlib
import json
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_MEM_UNMAPPED, UcError
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_core  # noqa: E402

BASE = 0x11F200000
PKG_VA = BASE + 0x20000
M3 = BASE + 0x18000


def run_entry(blob, mod, pkg, label, setup):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(BASE, 0x60000)
    uc.mem_write(BASE, blob)
    uc.mem_write(PKG_VA, pkg)
    faults = []
    uc.hook_add(UC_HOOK_MEM_UNMAPPED, lambda u, a, addr, s, v, _: faults.append((a, hex(addr))) or False)
    uc.reg_write(UC_ARM64_REG_SP, BASE + 0x3E000)
    uc.reg_write(UC_ARM64_REG_X30, BASE + 0x3FF00)
    setup(uc)
    try:
        uc.emu_start(BASE + 0x40 + mod.label_offset(label), BASE + 0x3FF00)
        return uc, None
    except UcError as e:
        return uc, f"{e} {faults}"


def main():
    report = {}
    ok = True
    for lang in ("CN", "EN"):
        blob = build_core.build(lang)
        mod = sys.modules[f"kit.s9mod.arm.src._cb_{lang}_v125"]
        pkg_path = ROOT / "out" / f"S9MOD_{lang}.PKG"
        pkg = pkg_path.read_bytes()
        ucg, eg = run_entry(blob, mod, pkg, "__pkg_structure_guard",
                            lambda u: (u.reg_write(UC_ARM64_REG_X0, PKG_VA),
                                       u.reg_write(UC_ARM64_REG_X1, len(pkg)),
                                       u.reg_write(UC_ARM64_REG_X16, 0xDEADBEEF)))
        guard_x16 = ucg.reg_read(UC_ARM64_REG_X16)
        ucr, er = run_entry(blob, mod, pkg, "__m3_build_rows",
                            lambda u: (u.reg_write(UC_ARM64_REG_X22, PKG_VA),
                                       u.reg_write(UC_ARM64_REG_X28, M3)))
        mc = struct.unpack("<I", ucr.mem_read(M3 + mod.M3_MODE_COUNT, 4))[0]
        ic = struct.unpack("<I", ucr.mem_read(M3 + mod.M3_INDEP_COUNT, 4))[0]
        rc = struct.unpack("<I", ucr.mem_read(M3 + mod.M3_ROWCOUNT, 4))[0]
        rows = [struct.unpack("<I", ucr.mem_read(M3 + mod.M3_ROWT + 4 * i, 4))[0] for i in range(rc)]
        dir_ids = [struct.unpack("<H", ucr.mem_read(PKG_VA + 0x50 + 40 * i, 2))[0] for i in range(25)]
        tab1_ids = [f"0x{dir_ids[r]:04X}" for r in rows[mc:mc + ic]]
        expected_tab1 = ["0x000B", "0x011D", "0x001A", "0x0112", "0x0113", "0x0114", "0x011C", "0x011E"]
        passed = (eg is None and er is None and guard_x16 == 0 and ucr.reg_read(UC_ARM64_REG_X0) == 0
                  and mc == 16 and ic == 8 and rc == 25 and tab1_ids == expected_tab1 and rows[-1] == 0xFFFFFFFF)
        ok &= passed
        report[lang] = {
            "pkg_bytes": len(pkg), "pkg_sha256": hashlib.sha256(pkg).hexdigest(),
            "core_sha256": hashlib.sha256(blob).hexdigest(),
            "guard_x16": guard_x16, "guard_err": eg, "build_rows_err": er,
            "M3_MODE_COUNT": mc, "M3_INDEP_COUNT": ic, "M3_ROWCOUNT": rc,
            "tab1_profile_ids_in_row_order": tab1_ids, "ok": passed,
        }
        print(lang, "PASS" if passed else "FAIL", "guard_x16", guard_x16, "mc/ic/rc", mc, ic, rc, tab1_ids)
    (ROOT / "out" / "pkg_runtime_verify.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
