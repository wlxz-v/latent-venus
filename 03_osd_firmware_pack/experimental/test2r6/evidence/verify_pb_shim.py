# -*- coding: utf-8 -*-
"""Static control-flow audit for the two playback-shim generations.

R4 placed the three trampolines in one blob, but anchored the second and third
return branches on their own (now non-zero) labels.  The result jumped into the
middle of the native code at +0x1c / +0x38.  R5 anchors every return branch on
pb_stsd1 and preserves the native cbnz predicate in w0 via w16.
"""
from __future__ import annotations

import sys
from pathlib import Path

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "v120_build" / "prores_v120"))
import build as c  # noqa: E402

PB_BASE = 0x11E5B1000
PB_DELTA = PB_BASE - 0x10F000000
EXPECTED = [
    # In R5 order: entry1, native take, ok1, entry2, native take, ok2, entry3, native take, ok3
    (0x000, 0x11E5B1020), (0x01C, 0x11F03F838), (0x020, 0x11F03F5A0),
    (0x024, 0x11E5B1044), (0x040, 0x11F04197C), (0x044, 0x11F041970),
    (0x048, 0x11E5B1068), (0x064, 0x11F053894), (0x068, 0x11F053860),
]


def get_pb(path: Path) -> bytes:
    pkg = path.read_bytes()
    for ent in c.profiles(pkg):
        if ent[1] == 0xB:
            for kind, delta, a, b in ent[2]:
                if kind == 2 and delta == PB_DELTA:
                    return pkg[a:a + b]
    raise AssertionError("PB bulk not found in 0x000B")


def main() -> None:
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    new = get_pb(HERE / "out" / "S9MOD_CN.PKG")
    assert len(new) == 112
    assert len(get_pb(HERE / "out" / "S9MOD_EN.PKG")) == len(new)
    ins = list(md.disasm(new[:-4], PB_BASE))
    assert len(ins) == 27
    branches = {x.address - PB_BASE: x for x in ins if x.mnemonic in ("b", "cbz")}
    for off, want in EXPECTED:
        x = branches[off]
        assert int(x.op_str.split("#")[1], 16) == want, (hex(off), x.op_str, hex(want))
    for off in (0x04, 0x28, 0x4C):
        assert ins[off // 4].mnemonic == "mov" and ins[off // 4].op_str == "w16, w0"
    for off in (0x18, 0x3C, 0x60):
        assert ins[off // 4].mnemonic == "mov" and ins[off // 4].op_str == "w0, w16"
    assert new[0x6C:0x70] == b"apcs"
    print("R5 PB shim static control-flow audit PASS: 112 bytes, 6 original-path/ok returns exact, w0 restored via w16")

    old_path = ROOT / "vTest2R4_delivery" / "unpacked_CN" / "S9MOD.PKG"
    if old_path.exists():
        old = get_pb(old_path)
        got = {}
        for x in md.disasm(old, PB_BASE):
            if x.mnemonic == "b" and "0x11f" in x.op_str:
                got[x.address - PB_BASE] = int(x.op_str.split("#")[1], 16)
        print("R4 superseded branch evidence:", {hex(k): hex(v) for k, v in got.items()})
        assert got[0x30] == 0x11F041998 and got[0x4C] == 0x11F0538CC
        print("Confirmed R4 second/third hooks were shifted by +0x1c/+0x38; superseded by R5.")


if __name__ == "__main__":
    main()
