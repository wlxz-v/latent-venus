# -*- coding: utf-8 -*-
"""v1.1.0 S9AUTO.BIN with the PR #8 warm-reboot fix (issue #14).

The shipped v1.1.0 S9AUTO.BIN (sha256 ee5077be...) is the v1.0.9 loader plus an
ARRI (PR #11) / GYRA (PR #12) tail. It lacks the PR #8 warm-reboot fix, so after a
power-switch restart it reuses the cached pool H without cre_mpl/get_mpl. S9CORE's
framebuffer allocation then overlaps H (ST_M3_FB_POOL 0x53396F17), the P06 key hook
is uninstalled and the menu never wakes (issue #14, confirmed on a DC-S9).

This loader is PR #8's loader (src/s9auto_osd_loader.py: liveness check, stale-hook
scrub, fresh MPL pool, CB header zeroed) followed by the v1.1.0 tail, unchanged in
behaviour:

  1. ARRI LogC3 View Assist: two guarded writes (stock word checked first).
  2. GYRA: if the scheduler site 0x11CAABE30 and the P06 key site 0x11C9E6D90 hold
     stock words, read A:\\S9GYRA.BIN (<= 0x800 B) into the unused S9PL tail page
     [H + 0x4E000, H + 0x4F000), verify S9C1 + FNV-1a32, call it with (2, 0), then
     zero the page. The key-site check now runs after the PR #8 scrub, so a stale
     key hook from the previous boot no longer blocks GYRA on its own; the
     scheduler-site check still skips GYRA when its hooks survived a warm boot.
  3. Call S9CORE at H + 0x40 with (phase, WITNESS, H).

To fit the 0x7E0-byte body limit, the FNV, I-cache and range checks are shared
subroutines, the ARRI writes reuse the scrub helper's store tail, and error codes
share one movk.
"""
from __future__ import annotations

import os
import sys
from typing import Dict, List, Tuple

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

import s9auto_osd_loader as pr8  # noqa: E402  (also puts kit on sys.path)
from kit.s9mod import card  # noqa: E402

# PR #11 ARRI guarded writes (from the v1.1.0 S9AUTO.BIN tail)
ARRI_A_SITE = 0x11C56AC84
ARRI_A_STOCK = 0x540001C1
ARRI_A_NEW = 0xD503201F  # nop
ARRI_B_SITE = 0x11C8D8EC0
ARRI_B_STOCK = 0x51002800
ARRI_B_NEW = 0x14000008  # b +0x20

# PR #12 GYRA warm-boot guard and scratch page (from the v1.1.0 S9AUTO.BIN tail)
GYRA_SCHED_SITE = 0x11CAABE30
GYRA_SCHED_STOCK = 0xA9BB53F3
GYRA_PAGE_OFF = 0x4E000
GYRA_READ_MAX = 0x800
GYRA_MIN_LEN = 0x14
S9C1_MAGIC = 0x31433953

GYRA_FILENAME = b"A:\\S9GYRA.BIN\x00\x00\x00"
assert len(GYRA_FILENAME) == 0x10

DATA = pr8.MPL_TEMPLATE + pr8.CORE_FILENAME + GYRA_FILENAME
ADR_COUNT = 3

m64 = pr8._mov64
m32 = pr8._mov32


def _prologue() -> List[str]:
    return [
        "sub sp, sp, #0x100",
        "stp x29, x30, [sp, #0xa0]",
        "stp x28, x27, [sp, #0xb0]",
        "stp x26, x25, [sp, #0xc0]",
        "stp x24, x23, [sp, #0xd0]",
        "stp x22, x21, [sp, #0xe0]",
        "stp x20, x19, [sp, #0xf0]",
        "mov x29, sp",
        "mov x19, x1",
        "mov w20, w0",
        *m64("x27", pr8.WITNESS),
        "add x28, x27, #0x40",
        *m32("w21", pr8.ST_OK),
        *m32("w11", 0x4F545541),            # 'AUTO'
        "str w11, [x27]",
        "str w20, [x27, #4]",
        "str wzr, [x27, #0xc]",
        "cbz x19, __leave",
        "str w19, [x27, #8]",
        "cmp w20, #2",
        "b.ne __err_bad_phase",
        *m64("x12", pr8.CARD_INIT),
        "blr x12",
        "str w0, [x27, #0xc]",
        "cmp w0, #1",
        "b.ne __err_card",
    ]


def _pool_check() -> List[str]:
    """PR #8: trust the cached pool only if its S9CORE worker is genuinely alive."""
    return [
        "ldr w10, [x28]",
        *m32("w11", 0x504C3953),            # 'S9LP'
        "cmp w10, w11",
        "b.ne __alloc_pool",
        "ldr x24, [x28, #8]",
        "bl __range_check",
        "cbnz w9, __alloc_pool",
        *m32("w9", 0x10000),
        "add x10, x24, w9, uxtw",           # CB = H_old + 0x10000
        "ldr w11, [x10]",
        *m32("w12", 0x42433953),            # 'S9CB'
        "cmp w11, w12",
        "b.ne __stale_pool",
        "ldr x11, [x10, #0x30]",
        "cmp x11, x24",
        "b.ne __stale_pool",
        "ldr w11, [x10, #4]",               # CB.stage
        "cmp w11, #2",
        "b.lo __stale_pool",
        "cmp w11, #0x0a",
        "b.eq __stale_pool",
        "cmp w11, #0x0c",
        "b.eq __stale_pool",
        "cmp w11, #0x14",
        "b.eq __stale_pool",
        "cmp w11, #0x15",
        "b.eq __stale_pool",
        "ldr w0, [x10, #0x10]",             # CB.tid
        "cbz w0, __stale_pool",
        *m32("w9", 0x18000),
        "add x11, x24, w9, uxtw",           # M3 = H_old + 0x18000
        "ldr w25, [x11, #0x408]",           # saved worker priority
        "sub w12, w25, #1",
        "cmp w12, #0xfe",
        "b.hi __stale_pool",
        "add x1, sp, #0x40",
        "stp xzr, xzr, [x1]",
        "stp xzr, xzr, [x1, #0x10]",
        "stp xzr, xzr, [x1, #0x20]",
        "stp xzr, xzr, [x1, #0x30]",
        "stp xzr, xzr, [x1, #0x40]",
        "stp xzr, xzr, [x1, #0x50]",
        *m64("x9", pr8.REF_TSK),
        "blr x9",                           # ref_tsk(CB.tid, sp+0x40)
        "cbnz w0, __stale_pool",
        "ldr w10, [sp, #0x48]",             # rtsk.tskpri
        "cmp w10, w25",
        "b.ne __stale_pool",
        *m32("w22", pr8.S9CORE_ST_OK),      # live same-boot worker: leave it alone
        "b __write_pointer",

        "__stale_pool:",
        *m64("x0", pr8.P06_KEY_HOOK_SITE),
        *m32("w1", pr8.P06_KEY_HOOK_OPCODE),
        *m32("w2", pr8.P06_KEY_HOOK_STOCK),
        "bl __scrub_branch_hook",
        *m64("x0", pr8.P06_CARRIER_HOOK_SITE),
        *m32("w1", pr8.P06_CARRIER_HOOK_OPCODE),
        *m32("w2", pr8.P06_CARRIER_HOOK_STOCK),
        "bl __scrub_branch_hook",
        *m64("x0", pr8.P06_SECOND_SITE),
        *m32("w2", pr8.P06_SECOND_STOCK),   # w1 (B opcode) unchanged
        "bl __scrub_branch_hook",
        "str wzr, [x28]",
        "dc cvac, x28",
        "dsb sy",
    ]


def _alloc_and_load() -> List[str]:
    """PR #8 fresh pool + v1.0.9 S9CORE load/verify."""
    return [
        "__alloc_pool:",
        "adr_tpl:",
        "adr x1, #{tpl}",
        "add x0, sp, #0x18",
        "mov w2, #0x28",
        "bl __memcpy",
        *m64("x9", pr8.CRE_MPL),
        "blr x9",
        "str w0, [x27, #0xc]",
        "sub w9, w0, #1",
        *m32("w10", 0x7FFFFFFE),
        "cmp w9, w10",
        "b.hi __err_cre_mpl",
        "mov w21, w0",                      # mpl_id
        "str xzr, [sp, #0x10]",
        "add x2, sp, #0x10",
        "mov w0, w21",
        *m32("w1", pr8.POOL_REQ_SIZE),
        "mov w3, wzr",
        *m64("x9", pr8.GET_MPL),
        "blr x9",
        "cbnz w0, __alloc_fail",
        "ldr x24, [sp, #0x10]",
        "cbz x24, __alloc_fail",
        "mov w11, #0xfff",
        "add x24, x24, x11",
        "and x24, x24, #0xfffffffffffff000",
        "bl __range_check",
        "cbz w9, __alloc_ok",
        "__alloc_fail:",
        "mov w0, w21",
        *m64("x9", pr8.DEL_MPL),
        "blr x9",
        "mov w21, #0x5b04",
        "b __err_tail",

        "__alloc_ok:",
        *m32("w9", 0x10000),
        "add x10, x24, w9, uxtw",           # zero CB header
        "stp xzr, xzr, [x10]",
        "dc cvac, x10",
        "dsb sy",
        *m32("w11", 0x504C3953),            # POOL_GUARD = ['S9LP', mpl_id, H]
        "str w11, [x28]",
        "str w21, [x28, #4]",
        "str x24, [x28, #8]",
        "dc cvac, x28",
        "dsb sy",

        "mov x0, x24",
        *m32("w1", 0x10000),
        "bl __dc_civac_range",
        "adr_core:",
        "adr x0, #{core}",
        "mov x1, x24",
        *m32("w2", 0x10000),
        *m64("x9", pr8.CARD_READ),
        "blr x9",
        "mov w22, w0",
        "str w0, [x27, #0xc]",
        "mov x0, x24",
        *m32("w1", 0x10000),
        "bl __dc_civac_range",
        "sub w9, w22, #0x40",
        "mov w10, #0xffc0",
        "cmp w9, w10",
        "b.hi __err_read",
        "mov x23, x24",                     # x23 = H
        "add x24, x24, #0x40",              # x24 = S9CORE entry
        "ldr w9, [x23]",
        *m32("w11", 0x32413953),            # 'S9A2'
        "cmp w9, w11",
        "b.ne __err_magic",
        "ldr w9, [x23, #0xc]",
        "cmp w9, #0x210",
        "b.ne __err_magic",
        "ldr w12, [x23, #4]",
        "tst w12, #3",
        "b.ne __err_len",
        "mov w11, #0xffc0",
        "cmp w12, w11",
        "b.hi __err_len",
        "add w11, w12, #0x40",
        "cmp w22, w11",
        "b.ne __err_len",
        "mov x14, x24",
        "bl __fnv",                         # w9 = FNV(x14, w12)
        "ldr w13, [x23, #8]",
        "cmp w9, w13",
        "b.ne __err_fnv",
        "ldr w9, [x23, #4]",
        "mov x11, x24",
        "add x10, x24, x9",
        "bl __sync_icache",
    ]


def _tail() -> List[str]:
    """v1.1.0 tail: ARRI guarded writes, GYRA one-shot installer, then S9CORE."""
    return [
        *m64("x0", ARRI_A_SITE),
        *m32("w1", ARRI_A_STOCK),
        *m32("w2", ARRI_A_NEW),
        "bl __patch_if_equal",
        *m64("x0", ARRI_B_SITE),
        *m32("w1", ARRI_B_STOCK),
        *m32("w2", ARRI_B_NEW),
        "bl __patch_if_equal",

        *m64("x9", GYRA_SCHED_SITE),
        "ldr w10, [x9]",
        *m32("w11", GYRA_SCHED_STOCK),
        "cmp w10, w11",
        "b.ne __gyra_done",
        *m64("x9", pr8.P06_KEY_HOOK_SITE),
        "ldr w10, [x9]",
        *m32("w11", pr8.P06_KEY_HOOK_STOCK),
        "cmp w10, w11",
        "b.ne __gyra_done",
        f"add x26, x23, #0x{GYRA_PAGE_OFF >> 12:x}, lsl #12",
        "add x10, x26, #1, lsl #12",
        "cmp sp, x26",
        "b.lo __gyra_go",
        "cmp sp, x10",
        "b.lo __gyra_done",                 # never read over our own stack
        "__gyra_go:",
        "bl __gyra_civac",
        "adr_gyra:",
        "adr x0, #{gyra}",
        "mov x1, x26",
        f"mov w2, #0x{GYRA_READ_MAX:x}",
        *m64("x9", pr8.CARD_READ),
        "blr x9",
        "mov w25, w0",
        "bl __gyra_civac",
        f"cmp w25, #0x{GYRA_MIN_LEN:x}",
        "b.lt __gyra_wipe",
        f"cmp w25, #0x{GYRA_READ_MAX:x}",
        "b.gt __gyra_wipe",
        "ldr w10, [x26]",
        *m32("w12", S9C1_MAGIC),
        "cmp w10, w12",
        "b.ne __gyra_wipe",
        "ldr w10, [x26, #0xc]",
        "cmp w10, #0x210",
        "b.ne __gyra_wipe",
        "ldr w12, [x26, #4]",
        "cbz w12, __gyra_wipe",
        "tst w12, #3",
        "b.ne __gyra_wipe",
        f"cmp w12, #0x{pr8.MAX_BODY_BYTES:x}",
        "b.hi __gyra_wipe",
        "add w14, w12, #0x10",
        "cmp w14, w25",
        "b.ne __gyra_wipe",
        "add x14, x26, #0x10",
        "bl __fnv",
        "ldr w10, [x26, #8]",
        "cmp w9, w10",
        "b.ne __gyra_wipe",
        "mov x11, x26",
        f"add x10, x26, #0x{GYRA_READ_MAX:x}",
        "bl __sync_icache",
        "mov w0, #2",
        "mov x1, xzr",
        "add x9, x26, #0x10",
        "blr x9",
        "__gyra_wipe:",
        "mov x11, x26",
        "add x12, x26, #1, lsl #12",
        "__gyra_wipe_loop:",
        "stp xzr, xzr, [x11], #0x10",
        "cmp x11, x12",
        "b.lo __gyra_wipe_loop",
        "bl __gyra_civac",
        "__gyra_done:",

        "mov w0, w20",
        "mov x1, x27",
        "mov x2, x23",
        "blr x24",
        "mov w22, w0",
        "__write_pointer:",
        *m64("x9", pr8.POINTER_SLOT),
        *m64("x10", pr8.LOADER_SUB),
        "str x10, [x9]",
        "dc cvac, x9",
        "dsb sy",
        "mov w21, w22",
        "b __leave",
    ]


def _errors_and_epilogue() -> List[str]:
    """Status codes 0x53395Bxx as in every earlier S9AUTO.BIN; one shared movk."""
    return [
        "__err_bad_phase:",
        "mov w21, #0x5b03",
        "b __err_tail",
        "__err_card:",
        "mov w21, #0x5b01",
        "b __err_tail",
        "__err_cre_mpl:",
        "mov w21, #0x5b02",
        "b __err_tail",
        "__err_magic:",
        "mov w21, #0x5b05",
        "b __err_tail",
        "__err_len:",
        "mov w21, #0x5b06",
        "b __err_tail",
        "__err_fnv:",
        "mov w21, #0x5b0a",
        "b __err_tail",
        "__err_read:",
        "mov w21, #0x5b09",
        "__err_tail:",
        "movk w21, #0x5339, lsl #16",
        "__leave:",
        "mov w0, w21",
        "str w0, [x27, #0xc]",
        "dc cvac, x27",
        "dsb sy",
        "ldp x20, x19, [sp, #0xf0]",
        "ldp x22, x21, [sp, #0xe0]",
        "ldp x24, x23, [sp, #0xd0]",
        "ldp x26, x25, [sp, #0xc0]",
        "ldp x28, x27, [sp, #0xb0]",
        "ldp x29, x30, [sp, #0xa0]",
        "add sp, sp, #0x100",
        "ret",
    ]


def _helpers() -> List[str]:
    return [
        # w9 = 0 if x24 is a 4 KB aligned pool base with [x24, x24+POOL_SPAN) in DRAM
        "__range_check:",
        "mov w9, #1",
        "tst x24, #0xfff",
        "b.ne __range_ret",
        *m64("x10", pr8.DRAM_LO),
        "cmp x24, x10",
        "b.lo __range_ret",
        *m32("w11", pr8.POOL_SPAN),
        "add x11, x24, w11, uxtw",
        *m64("x10", pr8.DRAM_HI),
        "cmp x11, x10",
        "b.hi __range_ret",
        "mov w9, wzr",
        "__range_ret:",
        "ret",

        # PR #8: restore stock word at x0 if it is a B/BL (opcode w1) into [x24, x24+0x10000)
        "__scrub_branch_hook:",
        "ldr w9, [x0]",
        "and w10, w9, #0xfc000000",
        "cmp w10, w1",
        "b.ne __patch_done",
        "sbfiz x11, x9, #2, #26",
        "add x11, x0, x11",
        "sub x11, x11, x24",
        *m32("w12", 0x10000),
        "cmp x11, x12",
        "b.hs __patch_done",
        "b __patch_store",
        # PR #11: write w2 at x0 only if x0 holds the stock word w1
        "__patch_if_equal:",
        "ldr w9, [x0]",
        "cmp w9, w1",
        "b.ne __patch_done",
        "__patch_store:",
        "str w2, [x0]",
        "dc cvac, x0",
        "dsb sy",
        "ic ivau, x0",
        "dsb sy",
        "isb",
        "__patch_done:",
        "ret",

        # w9 = FNV-1a32 over [x14, x14+w12); clobbers w11..w14
        "__fnv:",
        *m32("w9", 0x811C9DC5),
        *m32("w11", 0x01000193),
        "__fnv_loop:",
        "cbz w12, __fnv_done",
        "ldrb w13, [x14], #1",
        "sub w12, w12, #1",
        "eor w9, w9, w13",
        "mul w9, w9, w11",
        "b __fnv_loop",
        "__fnv_done:",
        "ret",

        # clean D-cache to PoU and invalidate I-cache over [x11, x10); clobbers x11, x12
        "__sync_icache:",
        "and x12, x11, #0xffffffffffffffc0",
        "mov x11, x12",
        "__dc_cvau_loop:",
        "cmp x11, x10",
        "b.hs __dc_cvau_done",
        "dc cvau, x11",
        "add x11, x11, #0x40",
        "b __dc_cvau_loop",
        "__dc_cvau_done:",
        "dsb ish",
        "mov x11, x12",
        "__ic_ivau_loop:",
        "cmp x11, x10",
        "b.hs __ic_ivau_done",
        "ic ivau, x11",
        "add x11, x11, #0x40",
        "b __ic_ivau_loop",
        "__ic_ivau_done:",
        "dsb ish",
        "isb",
        "ret",

        "__gyra_civac:",
        "mov x0, x26",
        "mov w1, #0x1000",
        # clean+invalidate D-cache over [x0, x0+w1); clobbers x10, x11
        "__dc_civac_range:",
        "add x10, x0, w1, uxtw",
        "and x11, x0, #0xffffffffffffffc0",
        "__dc_civac_loop:",
        "cmp x11, x10",
        "b.hs __dc_civac_done",
        "dc civac, x11",
        "add x11, x11, #0x40",
        "b __dc_civac_loop",
        "__dc_civac_done:",
        "dsb sy",
        "ret",

        "__memcpy:",
        "mov x8, xzr",
        "__memcpy_loop:",
        "cmp x2, x8",
        "b.eq __memcpy_done",
        "ldrb w9, [x1, x8]",
        "strb w9, [x0, x8]",
        "add x8, x8, #1",
        "b __memcpy_loop",
        "__memcpy_done:",
        "ret",
    ]


def render_asm(tpl: int, core: int, gyra: int) -> str:
    """Return the full loader source with the three PC-relative data offsets."""
    lines = (
        _prologue() + _pool_check() + _alloc_and_load() + _tail()
        + _errors_and_epilogue() + _helpers()
    )
    text = "\n".join(lines) + "\n"
    return text.replace("{tpl}", str(tpl)).replace("{core}", str(core)).replace("{gyra}", str(gyra))


def _adr_offsets(code: bytes) -> List[int]:
    rows = card.disassemble(code, base=0)
    offs = [int(str(r["address"]), 16) if isinstance(r["address"], str) else int(r["address"])
            for r in rows if r["mnemonic"].lower() == "adr"]
    if len(offs) != ADR_COUNT:
        raise RuntimeError(f"expected {ADR_COUNT} adr, found {len(offs)}")
    return offs


def build_s9auto() -> Tuple[bytes, Dict[str, object]]:
    """Assemble, pack and statically check the loader. Returns (blob, meta)."""
    code1 = card.assemble(render_asm(0, 0, 0))
    adrs = _adr_offsets(code1)
    n = len(code1)
    targets = [n, n + len(pr8.MPL_TEMPLATE), n + len(pr8.MPL_TEMPLATE) + len(pr8.CORE_FILENAME)]
    deltas = [t - a for t, a in zip(targets, adrs)]
    code = card.assemble(render_asm(*deltas))
    if len(code) != n or _adr_offsets(code) != adrs:
        raise RuntimeError("code layout shifted between passes")

    rows = card.disassemble(code, base=0)
    mnemonics = [r["mnemonic"].lower() for r in rows]
    for bad in ("svc", "adrp"):
        if bad in mnemonics:
            raise RuntimeError(f"forbidden {bad} in loader")
    adr_rows = [r for r in rows if r["mnemonic"].lower() == "adr"]
    for row, target in zip(adr_rows, targets):
        if int(row["op_str"].split("#")[1], 16) != target:
            raise RuntimeError(f"adr does not resolve to data: {row}")

    body = code + DATA
    if len(body) % 4 or len(body) > pr8.MAX_BODY_BYTES:
        raise RuntimeError(f"body {len(body)} B does not fit {pr8.MAX_BODY_BYTES} B")
    module = card.build(body, kind="autorun")
    issues = card.verify(module)
    if issues:
        raise RuntimeError(f"S9C1 verify failed: {issues}")
    blob = card.pack(module)
    parsed = card.parse(blob)
    if card.verify(parsed) or parsed.header.reserved != 0x210 or parsed.header.length != len(body):
        raise RuntimeError("S9C1 round trip failed")
    meta: Dict[str, object] = {
        "file_bytes": len(blob),
        "body_bytes": len(body),
        "code_bytes": n,
        "headroom_bytes": pr8.MAX_BODY_BYTES - len(body),
        "fnv1a32": f"0x{parsed.header.crc:08X}",
        "data_offsets": targets,
    }
    return blob, meta


if __name__ == "__main__":
    import hashlib

    blob, meta = build_s9auto()
    print(f"S9AUTO.BIN {meta['file_bytes']} B (body {meta['body_bytes']} B, "
          f"headroom {meta['headroom_bytes']} B, FNV {meta['fnv1a32']})")
    print("SHA-256", hashlib.sha256(blob).hexdigest())
    if len(sys.argv) > 1:
        with open(sys.argv[1], "wb") as fh:
            fh.write(blob)
        print("wrote", sys.argv[1])
