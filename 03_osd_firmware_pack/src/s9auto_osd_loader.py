# -*- coding: utf-8 -*-
"""Stage-1 OSD loader (S9AUTO.BIN) with warm-reboot pool liveness fix.

Target: Panasonic LUMIX DC-S9 (MC8259), Firmware 0210, State 8 boot chain:
    HOOK 0x11CA5E4C4 -> WRAPPER 0x11E5AA900 -> LOADER 0x11E5AA400 -> S9AUTO.BIN

Why this exists (warm-reboot OSD failure fix):
    On DC-S9 power-switch OFF -> ON (warm reboot without battery pull), main
    DRAM stays powered and retains POOL_GUARD (0x11E5AA840 = 'S9LP', pool_base)
    and P06 code hooks (0x11C9E6D90 / 0x11C973550), while T-Kernel's MPL memory
    pool table and task table are reset from scratch.

    The original 1,148 B S9AUTO.BIN only checked static alignment/range on
    0x11E5AA840 and blindly reused pool_base without calling cre_mpl/get_mpl.
    S9CORE.BIN then executed inside unallocated T-Kernel heap; when S9CORE's
    worker called __fb_alloc (cre_mpl/get_mpl for the 2.5 MB OSD framebuffer),
    T-Kernel returned a buffer overlapping pool_base, tripping the overlap
    guard (ST_M3_FB_POOL = 0x53396F17) and uninstalling the P06 key hook.

Fix implemented here:
    1. When 0x11E5AA840 carries a statically valid 'S9LP' pool_base H_old,
       verify live ownership before trusting the cache:
         - CB = H_old + 0x10000 has magic 'S9CB', CB.pool_base == H_old,
           CB.stage >= 2 and not in exited stages {0x0A, 0x0C, 0x14, 0x15},
           CB.tid != 0;
         - M3 = H_old + 0x18000 has saved worker priority in 1..0xFF at +0x408;
         - T-Kernel ref_tsk(CB.tid, &rtsk) @ 0x10F959E80 returns 0 AND
           rtsk.tskpri (offset +8) == saved priority.
    2. If LIVE (same-boot re-entry): do NOT overwrite H_old[0..0x10000) while
       the worker is executing; restore POINTER_SLOT = LOADER_SUB and return
       S9CORE_ST_OK (0x53396F00).
    3. If STALE (warm reboot or dead worker):
         - Scrub stale P06 key hook (0x11C9E6D90) back to stock 0x97FCC734 if
           and only if it is a BL whose decoded target lies in [H_old, H_old+0x10000);
         - Scrub stale P06 carrier hook (0x11C973550) back to stock 0xA9BD53F3
           if and only if it is a B whose decoded target lies in [H_old, H_old+0x10000);
         - Clear 0x11E5AA840 magic;
         - Allocate a fresh 0x50000-byte MPL pool via cre_mpl + get_mpl so the
           current T-Kernel genuinely owns [H_new, H_new + 0x50000);
         - Zero the CB header [H_new + 0x10000 .. H_new + 0x10010) so S9CORE
           performs clean cold-style initialization even when H_new == H_old;
         - Save ['S9LP', mpl_id, H_new], load A:\\S9CORE.BIN, verify S9A2
           header + FNV-1a32, flush I-cache, and invoke H_new + 0x40.

Safety guarantees:
    - Zero Flash / EEPROM writes; 100% RAM-only runtime.
    - Uses ONLY firmware addresses verified in production S9AUTO.BIN / S9CORE.BIN.
    - Never calls del_mpl on a cached mpl_id from a previous boot.
    - Strictly PIC (zero adrp, zero svc), body <= 2,016 B (0x7E0).
"""
from __future__ import annotations

import os
import sys
from typing import Dict, List, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STATE8_DIR = os.path.join(REPO_ROOT, "01_state8_base")
if STATE8_DIR not in sys.path:
    sys.path.insert(0, STATE8_DIR)

from kit.s9mod import card  # noqa: E402

# ---------------------------------------------------------------------------
# Verified DC-S9 FW 0210 addresses & constants (all proven in S9AUTO / S9CORE)
# ---------------------------------------------------------------------------
WITNESS = 0x11E5AA800
POOL_GUARD = 0x11E5AA840  # WITNESS + 0x40
POINTER_SLOT = 0x11F60B908
LOADER_SUB = 0x11E5AA494

CARD_INIT = 0x11CB2ABE0
CARD_READ = 0x11CB246A0
CRE_MPL = 0x10F9597A0
GET_MPL = 0x10F959C60
DEL_MPL = 0x10F9598E0
REF_TSK = 0x10F959E80

DRAM_LO = 0x10F926000
DRAM_HI = 0x120000000
POOL_SPAN = 0x4F000
POOL_REQ_SIZE = 0x50000

P06_KEY_HOOK_SITE = 0x11C9E6D90
P06_KEY_HOOK_OPCODE = 0x94000000  # ARM64 BL
P06_KEY_HOOK_STOCK = 0x97FCC734

P06_CARRIER_HOOK_SITE = 0x11C973550
P06_CARRIER_HOOK_OPCODE = 0x14000000  # ARM64 B
P06_CARRIER_HOOK_STOCK = 0xA9BD53F3

# S9AUTO status codes (unchanged from stock B_RC27 S9AUTO.BIN)
ST_OK = 0x53395B00
ST_CARD = 0x53395B01
ST_CRE_MPL = 0x53395B02
ST_BAD_PHASE = 0x53395B03
ST_GET_MPL = 0x53395B04
ST_BAD_MAGIC = 0x53395B05
ST_BAD_LEN = 0x53395B06
ST_READ = 0x53395B09
ST_BAD_FNV = 0x53395B0A
S9CORE_ST_OK = 0x53396F00

# Embedded read-only data (byte-identical to original B_RC27 S9AUTO.BIN)
# 0x28 B T-Kernel T_CMPL template: exinf='S9LE', mplatr=0x40, mplsz=0x50000, dsname='S9CODE11'
MPL_TEMPLATE = bytes.fromhex(
    "454c395300000000"
    "4000000000000500"
    "0000000000000000"
    "000000005339434f"
    "4445313100000000"
)
assert len(MPL_TEMPLATE) == 0x28

CORE_FILENAME = b"A:\\S9CORE.BIN\x00\x00\x00"
assert len(CORE_FILENAME) == 0x10

MAX_BODY_BYTES = 0x7E0  # 2,016 B hard limit in fw21-loader.bin


def _mov64(reg: str, value: int) -> List[str]:
    """Emit minimal movz/movk sequence for an unsigned 64-bit constant."""
    lo = value & 0xFFFF
    m1 = (value >> 16) & 0xFFFF
    m2 = (value >> 32) & 0xFFFF
    m3 = (value >> 48) & 0xFFFF
    lines = [f"mov {reg}, #0x{lo:x}"]
    if m1:
        lines.append(f"movk {reg}, #0x{m1:x}, lsl #16")
    if m2:
        lines.append(f"movk {reg}, #0x{m2:x}, lsl #32")
    if m3:
        lines.append(f"movk {reg}, #0x{m3:x}, lsl #48")
    return lines


def _mov32(reg: str, value: int) -> List[str]:
    """Emit mov/movk sequence for an unsigned 32-bit constant."""
    lo = value & 0xFFFF
    hi = (value >> 16) & 0xFFFF
    lines = [f"mov {reg}, #0x{lo:x}"]
    if hi:
        lines.append(f"movk {reg}, #0x{hi:x}, lsl #16")
    return lines


def _render_asm(tpl_delta: int, name_delta: int) -> str:
    """Render the complete ARM64 assembly source for S9AUTO.BIN body.

    Args:
        tpl_delta: PC-relative byte offset from `adr_tpl` to MPL_TEMPLATE.
        name_delta: PC-relative byte offset from `adr_name` to CORE_FILENAME.
    """
    lines: List[str] = [
        # ---- Prologue (256 B stack frame, 16 B aligned) ----
        # [sp+0x10..0x17]: get_mpl output pointer P
        # [sp+0x18..0x3F]: cre_mpl 0x28 B template copy
        # [sp+0x40..0x9F]: ref_tsk 0x60 B T_RTSK buffer (tskpri @ sp+0x48)
        # [sp+0xA0..0xFF]: saved x19..x30
        "sub sp, sp, #0x100",
        "stp x29, x30, [sp, #0xa0]",
        "stp x28, x27, [sp, #0xb0]",
        "stp x26, x25, [sp, #0xc0]",
        "stp x24, x23, [sp, #0xd0]",
        "stp x22, x21, [sp, #0xe0]",
        "stp x20, x19, [sp, #0xf0]",
        "mov x29, sp",
        "mov x19, x1",                      # ctx
        "mov w20, w0",                      # phase
        *_mov64("x27", WITNESS),            # x27 = 0x11E5AA800 (WITNESS)
        "add x28, x27, #0x40",              # x28 = 0x11E5AA840 (POOL_GUARD)
        *_mov32("w21", ST_OK),              # default return = ST_OK

        # ---- Record entry in WITNESS (0x11E5AA800) ----
        *_mov32("w11", 0x4F545541),         # 'AUTO'
        "str w11, [x27]",
        "str w20, [x27, #4]",
        "str wzr, [x27, #0xc]",
        "cbz x19, __leave",
        "str w19, [x27, #8]",

        # ---- Phase gate: only act on phase == 2 ----
        "cmp w20, #2",
        "b.ne __err_bad_phase",

        # ---- Card init (0x11CB2ABE0) ----
        *_mov64("x12", CARD_INIT),
        "blr x12",
        "str w0, [x27, #0xc]",
        "cmp w0, #1",
        "b.ne __err_card",

        # ---- Check cached POOL_GUARD (0x11E5AA840) ----
        "ldr w10, [x28]",
        *_mov32("w11", 0x504C3953),         # 'S9LP'
        "cmp w10, w11",
        "b.ne __alloc_pool",                # cold boot: no prior pool
        "ldr x24, [x28, #8]",               # x24 = cached H_old
        "and x10, x24, #0xfff",
        "cbnz x10, __alloc_pool",           # misaligned -> ignore
        *_mov64("x10", DRAM_LO),
        "cmp x24, x10",
        "b.lo __alloc_pool",
        *_mov32("w11", POOL_SPAN),
        "add x11, x24, w11, uxtw",
        *_mov64("x10", DRAM_HI),
        "cmp x11, x10",
        "b.hi __alloc_pool",

        # ---- Static range OK -> verify live T-Kernel worker ownership ----
        # Warm reboot retains DRAM ('S9LP' + H_old + CB + M3), while T-Kernel
        # resets its MPL pools and task table. Verify via CB + M3 + ref_tsk.
        *_mov32("w9", 0x10000),
        "add x10, x24, w9, uxtw",           # x10 = CB = H_old + 0x10000
        "ldr w11, [x10]",                   # CB.magic
        *_mov32("w12", 0x42433953),         # 'S9CB'
        "cmp w11, w12",
        "b.ne __stale_pool",
        "ldr x11, [x10, #0x30]",            # CB.pool_base
        "cmp x11, x24",
        "b.ne __stale_pool",
        "ldr w11, [x10, #4]",               # CB.stage
        "cmp w11, #2",                      # stage < 2: uninit or incomplete spawn
        "b.lo __stale_pool",
        "cmp w11, #0x0a",                   # normal exit
        "b.eq __stale_pool",
        "cmp w11, #0x0c",                   # P09/PKG/card error exit
        "b.eq __stale_pool",
        "cmp w11, #0x14",                   # M3 init error exit (e.g. FB_POOL)
        "b.eq __stale_pool",
        "cmp w11, #0x15",                   # main loop exit
        "b.eq __stale_pool",
        "ldr w0, [x10, #0x10]",             # w0 = CB.tid (wrapped T-Kernel ID)
        "cbz w0, __stale_pool",

        *_mov32("w9", 0x18000),
        "add x11, x24, w9, uxtw",           # x11 = M3 = H_old + 0x18000
        "ldr w25, [x11, #0x408]",           # w25 = saved worker prio (callee-saved)
        "sub w12, w25, #1",
        "cmp w12, #0xfe",                   # valid T-Kernel prio: 1..0xFF
        "b.hi __stale_pool",

        # Zero 0x60 B T_RTSK buffer at [sp+0x40..sp+0x9F] without clobbering w0
        "add x1, sp, #0x40",
        "add x11, x1, #0x60",
        "mov x12, x1",
        "__zero_rtsk:",
        "cmp x12, x11",
        "b.hs __call_ref_tsk",
        "str xzr, [x12]",
        "add x12, x12, #8",
        "b __zero_rtsk",

        "__call_ref_tsk:",
        *_mov64("x9", REF_TSK),
        "blr x9",                           # ref_tsk(w0=CB.tid, x1=sp+0x40)
        "cbnz w0, __stale_pool",            # task missing -> warm reboot!
        "ldr w10, [sp, #0x48]",             # rtsk.tskpri @ +0x08
        "cmp w10, w25",
        "b.ne __stale_pool",                # priority mismatch -> recycled TID

        # ---- Worker is genuinely LIVE (same-boot re-entry) ----
        # Do NOT overwrite H_old[0..0x10000) while worker executes!
        *_mov32("w22", S9CORE_ST_OK),
        "b __write_pointer",

        # ---- Stale cache (warm reboot or dead worker) ----
        # Scrub any stale P06 branch hooks pointing into [H_old, H_old+0x10000)
        # before discarding H_old and allocating a fresh T-Kernel MPL pool.
        "__stale_pool:",
        *_mov64("x0", P06_KEY_HOOK_SITE),
        *_mov32("w1", P06_KEY_HOOK_OPCODE),
        *_mov32("w2", P06_KEY_HOOK_STOCK),
        "mov x3, x24",
        "bl __scrub_branch_hook",

        *_mov64("x0", P06_CARRIER_HOOK_SITE),
        *_mov32("w1", P06_CARRIER_HOOK_OPCODE),
        *_mov32("w2", P06_CARRIER_HOOK_STOCK),
        "mov x3, x24",
        "bl __scrub_branch_hook",

        # Invalidate stale POOL_GUARD before fresh allocation
        "str wzr, [x28]",
        "dc cvac, x28",
        "dsb sy",

        # ---- Allocate fresh 0x50000 B pool from current T-Kernel ----
        "__alloc_pool:",
        "adr_tpl:",
        f"adr x1, #{tpl_delta}",
        "add x0, sp, #0x18",
        "mov w2, #0x28",
        "bl __memcpy",
        *_mov64("x9", CRE_MPL),
        "blr x9",                           # cre_mpl(x0=sp+0x18, x1=tpl, w2=0x28)
        "str w0, [x27, #0xc]",
        "sub w9, w0, #1",
        *_mov32("w10", 0x7FFFFFFE),
        "cmp w9, w10",
        "b.hi __err_cre_mpl",
        "mov w21, w0",                      # w21 = new mpl_id

        "str xzr, [sp, #0x10]",
        "add x2, sp, #0x10",
        "mov w0, w21",
        *_mov32("w1", POOL_REQ_SIZE),
        "mov w3, wzr",
        *_mov64("x9", GET_MPL),
        "blr x9",                           # get_mpl(mpl_id, 0x50000, &P, 0)
        "cbnz w0, __alloc_fail",
        "ldr x24, [sp, #0x10]",
        "cbz x24, __alloc_fail",
        "mov w11, #0xfff",
        "add x24, x24, x11",                # 4 KB align up
        "lsr x24, x24, #12",
        "lsl x24, x24, #12",
        *_mov64("x10", DRAM_LO),
        "cmp x24, x10",
        "b.lo __alloc_fail",
        *_mov32("w11", POOL_SPAN),
        "add x11, x24, w11, uxtw",
        *_mov64("x10", DRAM_HI),
        "cmp x11, x10",
        "b.hi __alloc_fail",
        "b __alloc_ok",

        "__alloc_fail:",
        "mov w0, w21",
        *_mov64("x9", DEL_MPL),
        "blr x9",
        "b __err_get_mpl",

        "__alloc_ok:",
        # Zero CB header [H_new+0x10000 .. H_new+0x10010) so S9CORE performs
        # clean fresh initialization even if T-Kernel hands back H_new == H_old.
        *_mov32("w9", 0x10000),
        "add x10, x24, w9, uxtw",
        "str xzr, [x10]",
        "str xzr, [x10, #8]",
        "dc cvac, x10",
        "dsb sy",

        # Persist POOL_GUARD = ['S9LP', mpl_id, H_new]
        *_mov32("w11", 0x504C3953),         # 'S9LP'
        "str w11, [x28]",
        "str w21, [x28, #4]",
        "str x24, [x28, #8]",
        "dc cvac, x28",
        "dsb sy",

        # ---- Load and verify A:\S9CORE.BIN (S9A2) into H_new ----
        "mov x0, x24",
        *_mov32("w1", 0x10000),
        "bl __dc_civac_range",

        "adr_name:",
        f"adr x0, #{name_delta}",
        "mov x1, x24",
        *_mov32("w2", 0x10000),
        *_mov64("x9", CARD_READ),
        "blr x9",                           # CARD_READ("A:\S9CORE.BIN", H, 0x10000)
        "mov w22, w0",
        "str w0, [x27, #0xc]",

        "mov x0, x24",
        *_mov32("w1", 0x10000),
        "bl __dc_civac_range",

        "sub w9, w22, #0x40",
        "mov w10, #0xffc0",
        "cmp w9, w10",
        "b.hi __err_read",

        "mov x23, x24",                     # x23 = H (S9A2 header base)
        "add x24, x24, #0x40",              # x24 = H + 0x40 (S9CORE entry)
        "ldr w9, [x23]",
        *_mov32("w11", 0x32413953),         # 'S9A2'
        "cmp w9, w11",
        "b.ne __err_magic",
        "ldr w9, [x23, #0xc]",
        "cmp w9, #0x210",
        "b.ne __err_magic",

        "ldr w12, [x23, #4]",               # body_len
        "and w11, w12, #3",
        "cbnz w11, __err_len",
        "mov w11, #0xffc0",
        "cmp w12, w11",
        "b.hi __err_len",
        "add w11, w12, #0x40",
        "cmp w22, w11",
        "b.ne __err_len",

        # FNV-1a 32 checksum over [H+0x40, H+0x40+body_len)
        *_mov32("w9", 0x811C9DC5),
        *_mov32("w11", 0x01000193),
        "ldr w12, [x23, #4]",
        "mov x14, x24",
        "__fnv_loop:",
        "cbz w12, __fnv_done",
        "ldrb w13, [x14], #1",
        "sub w12, w12, #1",
        "eor w9, w9, w13",
        "mul w9, w9, w11",
        "b __fnv_loop",
        "__fnv_done:",
        "ldr w13, [x23, #8]",
        "cmp w9, w13",
        "b.ne __err_fnv",

        # Clean D-cache to PoU & invalidate I-cache over [H+0x40, H+0x40+body_len)
        "ldr w9, [x23, #4]",
        "add x10, x24, x9",
        "lsr x12, x24, #6",
        "lsl x12, x12, #6",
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

        # ---- Call S9CORE.BIN entry: H+0x40(w0=phase, x1=WITNESS, x2=H) ----
        "mov w0, w20",
        "mov x1, x27",
        "mov x2, x23",
        "blr x24",
        "mov w22, w0",

        # ---- Update POINTER_SLOT = LOADER_SUB & return S9CORE status ----
        "__write_pointer:",
        *_mov64("x9", POINTER_SLOT),
        *_mov64("x10", LOADER_SUB),
        "str x10, [x9]",
        "dc cvac, x9",
        "dsb sy",
        "mov w21, w22",
        "b __leave",

        # ---- Error handlers (exact status codes of original S9AUTO.BIN) ----
        "__err_bad_phase:",
        *_mov32("w21", ST_BAD_PHASE),
        "b __leave",
        "__err_card:",
        *_mov32("w21", ST_CARD),
        "b __leave",
        "__err_cre_mpl:",
        *_mov32("w21", ST_CRE_MPL),
        "b __leave",
        "__err_get_mpl:",
        *_mov32("w21", ST_GET_MPL),
        "b __leave",
        "__err_magic:",
        *_mov32("w21", ST_BAD_MAGIC),
        "b __leave",
        "__err_len:",
        *_mov32("w21", ST_BAD_LEN),
        "b __leave",
        "__err_fnv:",
        *_mov32("w21", ST_BAD_FNV),
        "b __leave",
        "__err_read:",
        *_mov32("w21", ST_READ),
        "b __leave",

        # ---- Leaf helper: __scrub_branch_hook(x0=site, w1=opc, w2=stock, x3=H_old) ----
        # Restores stock instruction at site if [site] is an ARM64 B/BL matching
        # opcode w1 whose decoded target falls within [H_old, H_old + 0x10000).
        "__scrub_branch_hook:",
        "ldr w9, [x0]",
        "and w10, w9, #0xfc000000",
        "cmp w10, w1",
        "b.ne __scrub_done",
        "sbfiz x11, x9, #2, #26",           # signed 26-bit imm << 2
        "add x11, x0, x11",                 # target = site + delta
        "sub x11, x11, x3",                 # offset = target - H_old
        *_mov32("w12", 0x10000),            # zero-extended to x12 = 0x10000
        "cmp x11, x12",
        "b.hs __scrub_done",                # outside [H_old, H_old+0x10000)
        "str w2, [x0]",
        "lsr x12, x0, #6",
        "lsl x12, x12, #6",
        "dc cvau, x12",
        "dsb ish",
        "ic ivau, x12",
        "dsb ish",
        "isb",
        "__scrub_done:",
        "ret",

        # ---- Leaf helper: __dc_civac_range(x0=base, w1=len) ----
        "__dc_civac_range:",
        "add x10, x0, w1, uxtw",
        "lsr x11, x0, #6",
        "lsl x11, x11, #6",
        "__dc_civac_loop:",
        "cmp x11, x10",
        "b.hs __dc_civac_done",
        "dc civac, x11",
        "add x11, x11, #0x40",
        "b __dc_civac_loop",
        "__dc_civac_done:",
        "dsb sy",
        "ret",

        # ---- Leaf helper: __memcpy(x0=dst, x1=src, x2=len) ----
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

        # ---- Epilogue ----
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
    return "\n".join(lines) + "\n"


def _find_adr_offsets(code: bytes) -> Tuple[int, int]:
    """Locate the two `adr` instructions in the assembled code."""
    rows = card.disassemble(code, base=0)
    adrs = [
        int(row["address"], 16) if isinstance(row["address"], str) else int(row["address"])
        for row in rows
        if row["mnemonic"].lower() == "adr"
    ]
    if len(adrs) != 2:
        raise RuntimeError(f"Expected exactly 2 adr instructions, found {len(adrs)}")
    return adrs[0], adrs[1]


def build_s9auto() -> Tuple[bytes, Dict[str, object]]:
    """Assemble, pack, and statically validate the fixed S9AUTO.BIN.

    Returns:
        (packed_s9auto_bytes, metadata_dict)
    """
    # Pass 1: assemble with placeholder adr deltas to measure exact code layout
    code_p1 = card.assemble(_render_asm(0, 0))
    adr_tpl_off, adr_name_off = _find_adr_offsets(code_p1)
    code_len = len(code_p1)
    assert code_len % 4 == 0

    tpl_off = code_len
    name_off = code_len + len(MPL_TEMPLATE)
    tpl_delta = tpl_off - adr_tpl_off
    name_delta = name_off - adr_name_off

    # Pass 2: assemble with final PC-relative offsets and verify fixed-point stability
    code_p2 = card.assemble(_render_asm(tpl_delta, name_delta))
    assert len(code_p2) == code_len, "Code length shifted between pass 1 and pass 2"
    assert _find_adr_offsets(code_p2) == (adr_tpl_off, adr_name_off)

    # Static disassembly gates
    rows = card.disassemble(code_p2, base=0)
    mnemonics = [row["mnemonic"].lower() for row in rows]
    assert "svc" not in mnemonics, "Forbidden svc instruction found in S9AUTO"
    assert "adrp" not in mnemonics, "Forbidden adrp instruction found in S9AUTO"
    assert "ic" in mnemonics, "Missing ic ivau cache maintenance in S9AUTO"

    # Verify both adr instructions resolve to exact data offsets
    adr_rows = [row for row in rows if row["mnemonic"].lower() == "adr"]
    assert int(adr_rows[0]["op_str"].split("#")[1], 16) == tpl_off, adr_rows[0]
    assert int(adr_rows[1]["op_str"].split("#")[1], 16) == name_off, adr_rows[1]

    body = code_p2 + MPL_TEMPLATE + CORE_FILENAME
    assert len(body) % 4 == 0, f"Body not 4-byte aligned: {len(body)}"
    assert len(body) <= MAX_BODY_BYTES, (
        f"S9AUTO body {len(body)} B exceeds fw21-loader limit {MAX_BODY_BYTES} B"
    )

    module = card.build(body, kind="autorun")
    issues = card.verify(module)
    if issues:
        raise RuntimeError(f"S9C1 verify failed: {issues}")
    blob = card.pack(module)

    # Double-check parse + verify round-trip
    parsed = card.parse(blob)
    assert not card.verify(parsed)
    assert parsed.header.magic == card.MAGIC_AUTORUN
    assert parsed.header.reserved == 0x210
    assert parsed.header.length == len(body)

    meta: Dict[str, object] = {
        "file_bytes": len(blob),
        "body_bytes": len(body),
        "code_bytes": code_len,
        "data_bytes": len(MPL_TEMPLATE) + len(CORE_FILENAME),
        "headroom_bytes": MAX_BODY_BYTES - len(body),
        "fnv1a32": f"0x{parsed.header.crc:08X}",
        "tpl_off": tpl_off,
        "name_off": name_off,
        "insn_count": len(rows),
    }
    return blob, meta


if __name__ == "__main__":
    import hashlib

    blob, meta = build_s9auto()
    sha = hashlib.sha256(blob).hexdigest()
    print(f"Built S9AUTO.BIN: {meta['file_bytes']} B (body {meta['body_bytes']} B, "
          f"headroom {meta['headroom_bytes']} B, FNV={meta['fnv1a32']})")
    print(f"SHA-256: {sha}")
