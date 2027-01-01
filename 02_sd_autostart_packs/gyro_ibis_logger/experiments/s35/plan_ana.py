"""3.3K anamorphic MOV donor for both S35 crops, FW 0210."""

import json
import struct
import sys
from pathlib import Path

# Optional regeneration uses local firmware and the sibling project's mode helpers.
sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "lumix-s9-mod" / "tools"))
import mlmode_s9 as M

COLS = 0x11E675FC0

BASE = 0x11E3F5098  # native 12-bit driver 0x0D
# First autofocus row in the readout and its pitch. Stock 1x1 drivers 12, 13 and 14 keep
# (vertical start + first row) % 12 == 8. Otherwise a 12-row line pattern is recorded.
AF_ROW, AF_ROW_STOCK, AF_PITCH = 0x92, 83, 12
# Read 8 rows beyond each side of the centered 3072-row crop. Without them the image
# processor runs off the end of the readout and the last 6 rows are wrong.
SPARE = 16
ACTIVE = 3072 + SPARE
START_STOCK, START = 693, 693 - (ACTIVE - 2772) // 2
AF_ROW_NEW = 85
assert (START + AF_ROW_NEW - START_STOCK - AF_ROW_STOCK) % AF_PITCH == 0

HEIGHTS = {0x16: 2800, 0x32: 2814, 0x3C: 2772, 0x82: 2848}

TWO = ((0x11D627F08, 0x11D630168, 0x11D632920), (0x11D628A48, 0x11D630028, 0x11D6328E0))
ONE = (
    (0x11D6284F8, 0x11D62F4E8, 0x11D632F00),
    (0x11D6289A8, 0x11D62F9E8, 0x11D632F00),
    (0x11D628F48, 0x11D62FA88, 0x11D632F00),
)
DESCS = {0x11D55A560: 22, 0x11D55A7A0: 21, 0x11D55AE00: 17, 0x11D55AF80: 16}
PROFILES = {"A443": (4096, 2016), "A465": (3680, 1824)}


def generate_ana(name, p, q):
    w, left = PROFILES[name]
    h = 3072

    def read(fmt, va):
        return struct.unpack_from("<" + fmt, p, va - M.P06_BASE)

    # Keep the native selector, 12-bit ADC field and both timing tables intact.
    ops = []
    assert read("II", M.LUT_DRV_BASE + 43 * 4) == (13, 13)
    assert read("I", BASE + 0x84) == (12,)
    timings = {}
    for i in range(96):
        driver, rate, ptr = read("IIQ", 0x11E3F58C0 + i * 16)
        if driver == 13 and rate in (4795, 4800):
            clock, _, h1, h2, vmax, _, ws5 = read("IIHHIII", ptr)
            assert clock == 96000 and h1 == h2 and ws5 == 220
            timings[rate] = (h1, vmax)
    assert timings == {4795: (616, 3250), 4800: (625, 3200)}
    for addr, slot, fps in (
        (0x11E3CEB28, 43, 24),
        (0x11E3CEB40, 43, 48),
        (0x11E3CE4E0, 44, 48),
        (0x11E3CE4F8, 44, 24),
    ):
        assert read("II", addr + 8) == (slot, fps)
    assert read("QQ", 0x11E3F52D8 + 13 * 16) == (13, BASE)
    assert read("HH", BASE + 0x3A) == (4160, 2772)
    ops += [("u16", BASE + off, old + ACTIVE - 2772, old) for off, old in HEIGHTS.items()]

    def mov(va, reg, before, after):
        ops.append(("u32", va, M._enc_movz(reg, after), M._enc_movz(reg, before)))

    mov(0x11CCC3C10, 20, START_STOCK, START)
    assert read("3H", BASE + AF_ROW) == (AF_ROW_STOCK, 2, AF_PITCH)
    ops.append(("u16", BASE + AF_ROW, AF_ROW_NEW, AF_ROW_STOCK))
    # 4:3 column of the APS-C crop blocks. No shared 16:9 rows.
    for va in (0x11E3D7950, 0x11E3D79F8):
        assert read("II", va) == (3536, 2656)
        ops += M._crop_ops([va], w, h)
    for va in (0x11C784444, 0x11CA8DF94, 0x11CA8E0F4, 0x11CBEA5AC):
        mov(va, 0, 3328, w)
        mov(va + 8, 0, 2496, h)
    mov(0x11CBEA9F4, 24, 2496, h)
    mov(0x11CBEA9F8, 23, 3328, w)
    mov(0x11CBECD14, 0, 3536, w)
    mov(0x11CBECD1C, 0, 3328, w)
    mov(0x11CA8E104, 0, 1440, 1440 if w == 4096 else 1296)
    mov(0x11EE174B8, 6, 3328, w)
    mov(0x11EE174C4, 5, 2496, h)
    # P09 resolution classifiers. Compare both dimensions before returning ID 5.
    for va, reg in ((0x11EE40AB4, 0), (0x11F081B9C, 1)):

        def cmp(width, reg=reg):
            imm = (1 << 12) | 1 if width == 4096 else width
            return 0x7100001F | (reg << 5) | (imm << 10)

        ops.append(("u32", va, cmp(w), cmp(3328)))
        mov(va + 4, 3, 2496, h)

    for va, rate in DESCS.items():
        assert read("5I", va + 4) == (3328, 2496, rate, 2, 4)
        assert read("I", va + 60) == (2,)
        ops += M._desc_ops([(va, 2)], w, h)
        ops.append(("u32", va + 24, 60, 52 if rate < 20 else 51))
    for entry, rect, wh in TWO + ONE:
        assert read("QQ", entry + 64) == (rect, wh)
        assert read("II", rect + 32) == (3328, 2496)
    assert left % 96 == 0 and (w - left) % 32 == 0
    for entry in TWO:
        ops += M._tile2_ops(entry, w, h, left, w - left, M.SCR_4K_COLS_VA, M.SCR_4K_ROWS4_VA)
    ops += M._tile1_1sl_ops(ONE[0], w, h, 4, M.SCR_4K_ROWS4_VA)
    ops += M._tile1_2sl_ops(ONE[1], w, h, M.SCR_4K_ROWS8_VA, n_rows=8)
    ops += M._tile1_3sl_ops(ONE[2], w, h, M.SCR_4K_ROWS6_VA)
    offsets = {M.SCR_4K_COLS_VA: 0, M.SCR_4K_ROWS4_VA: 8, M.SCR_4K_ROWS8_VA: 24, M.SCR_4K_ROWS6_VA: 48}
    tiles = bytearray(64)
    words = []
    for a, old, new, scratch in M._compile_qwords(ops, p, q):
        if scratch:
            struct.pack_into("<Q", tiles, offsets[a & ~63] + (a & 63), new)
        elif old != new:
            assert M._read_stock_qword(p, q, a) == old
            if M.SCR_CTU_BASE <= new < M.SCR_CTU_BASE + 4096:
                new = COLS + offsets[new]
            words.append({"va": hex(a), "stock": hex(old), "patch": hex(new)})
    assert {COLS + off for off in offsets.values()} <= {int(r["patch"], 16) for r in words}
    return {
        "name": name,
        "frame": [w, h],
        "sensor_target": [4160, ACTIVE],
        "scratch_hex": tiles.hex(),
        "scratch_va": hex(COLS),
        "firmware_words": words,
    }


def extra_rates(p, q):
    """Additional native 3.3K descriptors, without altering 6K or sensor clocks."""
    assert struct.unpack_from("<II", p, M.LUT_DRV_BASE + 41 * 4 - M.P06_BASE) == (13, 13)
    records = [(0x11D55AC20, 19), (0x11D55A9E0, 20), (0x11D55B220, 15)]
    tables = {}
    for name, (width, _) in PROFILES.items():
        ops = []
        for addr, rate in records:
            assert struct.unpack_from("<5I", p, addr + 4 - M.P06_BASE) == (3328, 2496, rate, 2, 4)
            assert struct.unpack_from("<I", p, addr + 60 - M.P06_BASE) == (2,)
            ops += M._desc_ops([(addr, 2)], width, 3072)
            ops.append(("u32", addr + 24, 60, 52 if rate == 15 else 51))
        tables[name] = [
            {"va": hex(a), "stock": hex(old), "patch": hex(new)}
            for a, old, new, scratch in M._compile_qwords(ops, p, q)
            if old != new and not scratch
        ]
    return tables


if __name__ == "__main__":
    if "--extra" in sys.argv:
        _, p, _, q = M._load_bins()
        print(json.dumps(extra_rates(p, q), indent=2))
        sys.exit(0)
    _, p, _, q = M._load_bins()
    print(json.dumps([generate_ana(n, p, q) for n in PROFILES], indent=2))
