"""Extend the Latent Venus 1.3.1 QUALITY menu for DC-S9 firmware 0210."""

import struct
import subprocess as sp
import tempfile
from pathlib import Path

from kit.s9mod.card import fnv1a32 as fnv

root = Path(__file__).resolve().parent
pins = {
    "EN": "f9d068a809a88109bdd97d0fe3cfe336a485dfc622267e5347238d12fff698b6",
    "CN": "8b5ce12edbda0817c6fe0d1d526cb25b6fa15d1bbd7c1957a76e7c3ace1727e0",
}


def require(test):
    if not test:
        raise ValueError("unexpected release or image layout")


def word(b, i):
    return struct.unpack_from("<I", b, i)[0]


def put(b, i, v):
    struct.pack_into("<I", b, i, v)


def package(data):
    # Append one zero-op QUALITY row. Shift all operation and blob offsets
    # by exactly one directory record. Existing setting bits keep their IDs.
    require(word(data, 12) == fnv(data[32:]) and word(data, 16) == 0x190004 and word(data, 24) == 80)
    b = bytearray(data)
    payload = word(b, 28)
    for i in range(25):
        at = 80 + i * 40 + 28
        put(b, at, word(b, at) + 40)
    for op in range(1080, payload, 16):
        if b[op] == 2:
            put(b, op + 8, word(b, op + 8) + 40)
    b[1080:1080] = struct.pack("<HH24sIII", 0x11F, 1, b"ProRes LTC 24p", payload + 40, 0, 0)
    put(b, 16, 0x1A0004)
    put(b, 28, payload + 40)
    struct.pack_into("<II", b, 8, len(b), fnv(b[32:]))
    return b


LINK = """ENTRY(tick)
quality_mask = 0x18320;
installer = 0x1F8C;
remove = 0x203C;
stock_cleanup = 0x6FB4;
append_index = 0x1440;
resume_rows = 0x13F8;
row_error = 0x142C;
toggle_body = 0x2C2C;
active_body = 0x3550;
mask_body = 0x384C;
save_settings = 0x39F0;
SECTIONS {
 . = 0xBA00;
 .text : { *(.tick) *(.text*) *(.rodata*) }
 .data : { *(.data*) }
 /DISCARD/ : { *(.comment*) *(.eh_frame*) }
}
"""


def compile_worker(qualities):
    # Format 9 in the pinned 59.94 Hz and 24 Hz lists. Check live TC rate too.
    rows = list(struct.iter_unpack("<III", qualities))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        cases = []
        for hz, count, samples in [(0, 28, 2002), (2, 11, 2000)]:
            ids = [q for q, fmt, freq in rows if fmt == 9 and freq == hz]
            require(len(set(ids)) == count)
            cases.extend(f"case {q:#x}:\n" for q in ids)
            cases.append(f"  return R(0x116702eb4) == {hz} ? {samples} : 0;\n")
        (work / "quality.inc").write_text("".join(cases))
        (work / "menu.ld").write_text(LINK)
        flags = (
            "--target=aarch64-none-elf -I. -Os -mgeneral-regs-only -ffixed-x18 -ffreestanding "
            "-fno-stack-protector -Wall -Werror -nostdlib -fuse-ld=lld -Wl,-T,menu.ld"
        )
        sp.run(
            ["clang", *flags.split(), root / "ltc.c", root / "hooks.S", "-o", "menu.elf"],
            cwd=work,
            check=True,
        )
        lines = sp.check_output(["llvm-nm", work / "menu.elf"], text=True).splitlines()
        symbols = {name: int(addr, 16) for addr, _, name in map(str.split, lines)}
        blob = sp.check_output(["llvm-objcopy", "-O", "binary", work / "menu.elf", "-"])
    return blob, symbols


def core(data, blob, syms):
    b = bytearray(data)
    require(struct.unpack_from("<4I", b) == (0x32413953, len(b) - 64, fnv(b[64:]), 0x210))
    require(len(b) <= 0xBA00 and 0xBA00 + len(blob) <= 65536)
    b.extend(bytes(0xBA00 - len(b)) + blob)
    for site, name, original in [
        (0x13F4, "append_row", 0xB9432789),
        (0x2C28, "toggle", 0xD10083FF),
        (0x354C, "active", 0x14000001),
        (0x3848, "mask", 0xD10083FF),
        (0x8454, "tick", 0x52800100),
        (0x84F4, "shutdown", 0x97FFFAB0),
    ]:
        require(word(b, site) == original)
        put(b, site, (0x94000000 if site >= 0x8100 else 0x14000000) | ((syms[name] - site) // 4))
    struct.pack_into("<II", b, 4, len(b) - 64, fnv(b[64:]))
    return b


def apply(packs):
    # Both translations share the same format-9 table and worker.
    tables = {files["S9MOD.PKG"][0x15E08:0x160A8] for files in packs}
    require(len(tables) == 1)
    blob, symbols = compile_worker(tables.pop())
    for files in packs:
        require(word(files["S9MOD.CFG"], 8) == 0)
        files["S9CORE.BIN"] = core(files["S9CORE.BIN"], blob, symbols)
        files["S9MOD.PKG"] = package(files["S9MOD.PKG"])
    return symbols
