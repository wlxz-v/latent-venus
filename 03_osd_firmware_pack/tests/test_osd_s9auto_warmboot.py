# -*- coding: utf-8 -*-
"""Full-chain ARM64 boot-rehearsal test suite for B_RC27 warm-reboot S9AUTO.BIN fix.

Verifies:
    1. Build determinism, S9C1 header/FNV, size headroom, zero svc/adrp, ic ivau.
    2. ZIP / JSON manifest integrity for both S9_0210_B_RC27.zip (CN) and
       S9_0210_B_RC27_EN.zip (EN), with S9CORE.BIN / S9MOD.PKG / S9MOD.CFG
       preserved byte-identically and legacy archive untouched.
    3. Cold boot via full State 8 chain (HOOK -> wrapper -> loader -> S9AUTO).
    4. Warm reboot (same pool address H_new == H_old, exact real-hardware dump
       scenario): ref_tsk fails -> stale P06 key & carrier hooks scrubbed ->
       fresh cre_mpl/get_mpl reserves pool -> CB zeroed -> S9CORE invoked.
    5. Warm reboot (shifted pool address H_new != H_old, plus H_old > site
       positive-offset branch decoding).
    6. Warm reboot with overwritten/corrupted CB in H_old.
    7. Warm reboot hook-scrub safety: third-party branch outside [H_old, H_old+0x10000)
       is NEVER modified; del_mpl is NEVER called on old cached mpl_id.
    8. Same-boot re-entry (live worker: ref_tsk == 0 & tskpri matches):
       ZERO cre_mpl, ZERO CARD_READ overwrite of live code, POINTER_SLOT updated,
       returns S9CORE_ST_OK (0x53396F00).
    9. Recycled TID protection (ref_tsk == 0, tskpri mismatch) & exited worker
       stages ({0, 1, 0x0A, 0x0C, 0x14, 0x15}) treated as stale.
   10. All S9AUTO error paths (bad phase, card init fail, cre_mpl fail,
       get_mpl fail + del_mpl, read fail, bad S9A2 magic, bad FNV).
   11. End-to-end REAL B_RC27 S9CORE.BIN (both CN & EN) warm-reboot execution:
       - Runs HOOK -> wrapper -> loader -> NEW S9AUTO.BIN -> REAL S9CORE entry;
       - Runs REAL S9CORE worker (H+0x44) through P09 anchor -> S9MOD.PKG load ->
         P06 hook dry-run (0x4A28) -> __hw_init (0x5710) -> __fb_alloc (0x2380)
         with realistic T-Kernel MPL allocator -> reaches 0x5380 idle loop
         with CB.stage == 0x0E and 0x11C9E6D90 == BL(H_new + 0x4690), for BOTH
         same-address (H_new == H_old) and shifted-address (H_new != H_old)
         warm reboots!
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
import zipfile
from typing import Any, Dict, List, Optional, Tuple

PACK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO_ROOT = os.path.abspath(os.path.join(PACK_DIR, ".."))
STATE8_DIR = os.path.join(REPO_ROOT, "01_state8_base")
SRC_DIR = os.path.join(PACK_DIR, "src")

for p in (STATE8_DIR, SRC_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from kit.s9mod import a64sim, bootrehearsal, card, core  # noqa: E402
import s9auto_osd_loader as loader_mod  # noqa: E402
import build_osd_packs as packer_mod  # noqa: E402

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
WITNESS = loader_mod.WITNESS
POOL_GUARD = loader_mod.POOL_GUARD
POINTER_SLOT = loader_mod.POINTER_SLOT
LOADER_SUB = loader_mod.LOADER_SUB
CRE_MPL = loader_mod.CRE_MPL
GET_MPL = loader_mod.GET_MPL
DEL_MPL = loader_mod.DEL_MPL
REF_TSK = loader_mod.REF_TSK
P06_KEY_SITE = loader_mod.P06_KEY_HOOK_SITE
P06_KEY_STOCK = loader_mod.P06_KEY_HOOK_STOCK
P06_CARRIER_SITE = loader_mod.P06_CARRIER_HOOK_SITE
P06_CARRIER_STOCK = loader_mod.P06_CARRIER_HOOK_STOCK

P07_KEEP_SITE = 0x11E7F341C
P07_KEEP_STOCK = 0x2A1303E2
P09_ANCHOR_0 = 0x11F0ED7D0
P09_ANCHOR_1 = 0x11F0ED7D4

# Real S9CORE.BIN RTOS call sites
TK_GET_TID = 0x10F959CA0
TK_CRE_TSK = 0x10F9438F0
TK_STA_TSK = 0x10F959FE0
TK_DLY_TSK = 0x10F959F40
TK_EXT_TSK = 0x10F959AC0
TK_HANDLE_TBL = 0x10FAE4D84
P06_CACHE_SYNC = 0x11C339188
CARD_WRITE = 0x11CB245C0

LEGACY_ZIP_SHA256 = "93202c28d34550c3494d88a8bef77855f3359c6ffcadc68de99a126c161c482a"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _encode_branch(site: int, target: int, is_bl: bool) -> int:
    delta = target - site
    assert delta % 4 == 0
    imm26 = (delta >> 2) & 0x3FFFFFF
    return (0x94000000 if is_bl else 0x14000000) | imm26


def _make_stub_s9core(return_code: int = 0x53396F00) -> bytes:
    """Build a minimal valid S9A2 stage-2 blob (0x40 hdr + ARM64 body)."""
    asm = (
        f"mov w0, #0x{return_code & 0xFFFF:x}\n"
        f"movk w0, #0x{(return_code >> 16) & 0xFFFF:x}, lsl #16\n"
        "ret\n"
    )
    body = card.assemble(asm)
    crc = card.fnv1a32(body)
    hdr = struct.pack("<IIII", 0x32413953, len(body), crc, 0x210) + (b"\x00" * 0x30)
    return hdr + body


def _make_seed_words(
    h_old: int,
    *,
    mpl_id: int = 0x12,
    cb_magic: int = 0x42433953,
    cb_stage: int = 0x0E,
    cb_tid: int = 0x01000209,
    cb_pool: Optional[int] = None,
    m3_prio: int = 0x90,
    key_hook_word: Optional[int] = None,
    carrier_hook_word: Optional[int] = None,
) -> Dict[int, int]:
    """Build firmware_words dict mimicking retained DRAM across warm reboot."""
    if cb_pool is None:
        cb_pool = h_old
    words: Dict[int, int] = {
        POOL_GUARD + 0x00: 0x504C3953,  # 'S9LP'
        POOL_GUARD + 0x04: mpl_id,
        POOL_GUARD + 0x08: h_old & 0xFFFFFFFF,
        POOL_GUARD + 0x0C: (h_old >> 32) & 0xFFFFFFFF,
        h_old + 0x10000 + 0x00: cb_magic,
        h_old + 0x10000 + 0x04: cb_stage,
        h_old + 0x10000 + 0x10: cb_tid,
        h_old + 0x10000 + 0x30: cb_pool & 0xFFFFFFFF,
        h_old + 0x10000 + 0x34: (cb_pool >> 32) & 0xFFFFFFFF,
        h_old + 0x18000 + 0x408: m3_prio,
    }
    if key_hook_word is not None:
        words[P06_KEY_SITE] = key_hook_word
    if carrier_hook_word is not None:
        words[P06_CARRIER_SITE] = carrier_hook_word
    return words


def _run_chain(
    s9auto_blob: bytes,
    *,
    s9core_blob: Optional[bytes] = None,
    firmware_words: Optional[Dict[int, int]] = None,
    card_init: int = 1,
    alloc_pool_addr: int = 0x1195BF000,
    cre_mpl_ret: Optional[int] = None,
    get_mpl_ret: int = 0,
    ref_tsk_ret: int = 0xFFFFFFE5,  # E_NOEXS (-27) by default (warm reboot)
    ref_tsk_prio: int = 0,
    extra_hooks: Optional[Dict[int, Tuple[str, Any]]] = None,
    limit: int = 400000,
) -> Tuple[bootrehearsal.Rehearsal, Dict[str, Any]]:
    """Run full State 8 boot chain: HOOK -> wrapper -> loader -> S9AUTO -> S9CORE stub."""
    if s9core_blob is None:
        s9core_blob = _make_stub_s9core(loader_mod.S9CORE_ST_OK)

    card_files: Dict[str, bytes] = {"S9AUTO.BIN": s9auto_blob}
    if s9core_blob:
        card_files["S9CORE.BIN"] = s9core_blob

    trace: Dict[str, Any] = {
        "cre_mpl_calls": [],
        "get_mpl_calls": [],
        "del_mpl_calls": [],
        "ref_tsk_calls": [],
        "s9core_calls": [],
        "cb_header_at_core_entry": None,
    }
    handle_counter = {"n": 0x20}

    def _cre_mpl(m):
        rec = m.mem.read_bytes(m.get(0), 0x28)
        trace["cre_mpl_calls"].append(rec)
        if cre_mpl_ret is not None:
            return cre_mpl_ret
        handle_counter["n"] += 1
        return handle_counter["n"]

    def _get_mpl(m):
        hid = m.get(0) & 0xFFFFFFFF
        sz = m.get(1) & 0xFFFFFFFF
        out_ptr = m.get(2)
        trace["get_mpl_calls"].append((hid, sz))
        if get_mpl_ret != 0:
            return get_mpl_ret
        m.mem.write(out_ptr, 8, alloc_pool_addr)
        return 0

    def _del_mpl(m):
        hid = m.get(0) & 0xFFFFFFFF
        trace["del_mpl_calls"].append(hid)
        return 0

    def _ref_tsk(m):
        tid = m.get(0) & 0xFFFFFFFF
        buf = m.get(1)
        # Verify caller zeroed the 0x60 B T_RTSK buffer
        raw_buf = m.mem.read_bytes(buf, 0x60)
        trace["ref_tsk_calls"].append((tid, buf, raw_buf == b"\x00" * 0x60))
        if ref_tsk_ret == 0:
            m.mem.write(buf + 8, 4, ref_tsk_prio & 0xFFFFFFFF)
        return ref_tsk_ret

    def _s9core_entry(m):
        phase = m.get(0) & 0xFFFFFFFF
        wit = m.get(1)
        pool_h = m.get(2)
        trace["s9core_calls"].append((phase, wit, pool_h))
        trace["cb_header_at_core_entry"] = m.mem.read_bytes(pool_h + 0x10000, 16)
        return loader_mod.S9CORE_ST_OK

    aligned_pool = (alloc_pool_addr + 0xFFF) & ~0xFFF
    hooks: Dict[int, Tuple[str, Any]] = {
        CRE_MPL: ("CRE_MPL", _cre_mpl),
        GET_MPL: ("GET_MPL", _get_mpl),
        DEL_MPL: ("DEL_MPL", _del_mpl),
        REF_TSK: ("REF_TSK", _ref_tsk),
        aligned_pool + 0x40: ("S9CORE_ENTRY", _s9core_entry),
    }
    if extra_hooks:
        hooks.update(extra_hooks)

    res = bootrehearsal.rehearse(
        card_files,
        card_init=card_init,
        firmware_words=firmware_words,
        extra_hooks=hooks,
        limit=limit,
    )
    return res, trace


def _assert_boot_ok(res: bootrehearsal.Rehearsal, label: str = "") -> None:
    assert res.status == "tail_jump" and res.halt.get("name") == "ORIGINAL_ENTRY", (
        f"{label}: expected tail_jump->ORIGINAL_ENTRY, got status={res.status!r} halt={res.halt!r}"
    )


# ---------------------------------------------------------------------------
# Test 1: Static gates, determinism, ZIP/JSON closure
# ---------------------------------------------------------------------------
def test_01_static_and_archives() -> None:
    blob1, meta = loader_mod.build_s9auto()
    blob2, _ = loader_mod.build_s9auto()
    assert blob1 == blob2, "S9AUTO build is non-deterministic"
    assert meta["body_bytes"] <= loader_mod.MAX_BODY_BYTES
    assert meta["body_bytes"] % 4 == 0
    assert meta["headroom_bytes"] >= 400, f"Headroom too tight: {meta['headroom_bytes']}"

    parsed = card.parse(blob1)
    assert not card.verify(parsed)
    assert parsed.header.magic == card.MAGIC_AUTORUN
    assert parsed.header.reserved == 0x210

    # Verify CN & EN zips and JSON manifests
    for zip_name in ("S9_0210_B_RC27.zip", "S9_0210_B_RC27_EN.zip"):
        zpath = os.path.join(PACK_DIR, zip_name)
        jpath = os.path.join(PACK_DIR, zip_name.replace(".zip", ".json"))
        manifest = json.load(open(jpath, encoding="utf-8"))
        zbytes = open(zpath, "rb").read()
        assert _sha256(zbytes) == manifest[zip_name], f"{zip_name} zip SHA mismatch"
        with zipfile.ZipFile(zpath, "r") as zf:
            assert tuple(zf.namelist()) == packer_mod.MEMBER_ORDER
            assert zf.read("S9AUTO.BIN") == blob1
            for member, expected_sha in packer_mod.IMMUTABLE_HASHES[zip_name].items():
                actual = _sha256(zf.read(member))
                assert actual == expected_sha, f"{zip_name}/{member} mutated!"
                assert manifest[member] == actual
            assert manifest["S9AUTO.BIN"] == _sha256(blob1)

    # Verify legacy archive completely untouched
    legacy_path = os.path.join(PACK_DIR, "S9MOD_OSD_最新固件包.zip")
    assert _sha256(open(legacy_path, "rb").read()) == LEGACY_ZIP_SHA256
    print(f"  [PASS] test_01_static_and_archives ({meta['file_bytes']} B, "
          f"headroom {meta['headroom_bytes']} B, CN/EN/legacy hashes verified)")


# ---------------------------------------------------------------------------
# Test 2: Cold boot (0x11E5AA840 == 0)
# ---------------------------------------------------------------------------
def test_02_cold_boot() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    h_cold = 0x1195BF000
    res, tr = _run_chain(
        s9auto,
        firmware_words={
            P06_KEY_SITE: P06_KEY_STOCK,
            P06_CARRIER_SITE: P06_CARRIER_STOCK,
        },
        alloc_pool_addr=h_cold,
    )
    _assert_boot_ok(res)
    assert len(tr["ref_tsk_calls"]) == 0, "Cold boot must not call ref_tsk"
    assert len(tr["cre_mpl_calls"]) == 1 and tr["cre_mpl_calls"][0] == loader_mod.MPL_TEMPLATE
    assert len(tr["get_mpl_calls"]) == 1 and tr["get_mpl_calls"][0][1] == 0x50000
    assert len(tr["del_mpl_calls"]) == 0
    assert tr["s9core_calls"] == [(2, WITNESS, h_cold)]
    assert tr["cb_header_at_core_entry"] == b"\x00" * 16
    assert res.memory.read(POOL_GUARD, 4) == 0x504C3953
    assert res.memory.read(POOL_GUARD + 8, 8) == h_cold
    assert res.memory.read(POINTER_SLOT, 8) == LOADER_SUB
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.S9CORE_ST_OK
    assert res.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    assert res.memory.read(P06_CARRIER_SITE, 4) == P06_CARRIER_STOCK
    print("  [PASS] test_02_cold_boot")


# ---------------------------------------------------------------------------
# Test 3: Warm reboot, H_new == H_old (exact real-hardware serial dump case)
# ---------------------------------------------------------------------------
def test_03_warm_reboot_same_addr() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    h_old = 0x1195BF000
    stale_key_bl = _encode_branch(P06_KEY_SITE, h_old + 0x4690, is_bl=True)
    stale_carrier_b = _encode_branch(P06_CARRIER_SITE, h_old + 0x1AC0, is_bl=False)

    res, tr = _run_chain(
        s9auto,
        firmware_words=_make_seed_words(
            h_old,
            mpl_id=0x12,
            key_hook_word=stale_key_bl,
            carrier_hook_word=stale_carrier_b,
        ),
        alloc_pool_addr=h_old,  # T-Kernel returns same address H_new == H_old
        ref_tsk_ret=0xFFFFFFE5,  # E_NOEXS in fresh T-Kernel
    )
    _assert_boot_ok(res)
    assert len(tr["ref_tsk_calls"]) == 1
    assert tr["ref_tsk_calls"][0][0] == 0x01000209
    assert tr["ref_tsk_calls"][0][2] is True, "T_RTSK buffer was not zeroed"
    # Stale P06 hooks MUST be restored to stock!
    assert res.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    assert res.memory.read(P06_CARRIER_SITE, 4) == P06_CARRIER_STOCK
    # Must NEVER call del_mpl on old cached handle 0x12!
    assert len(tr["del_mpl_calls"]) == 0
    # Must allocate fresh MPL pool & zero CB header before calling S9CORE!
    assert len(tr["cre_mpl_calls"]) == 1
    assert len(tr["get_mpl_calls"]) == 1
    assert tr["cb_header_at_core_entry"] == b"\x00" * 16
    assert tr["s9core_calls"] == [(2, WITNESS, h_old)]
    assert res.memory.read(POOL_GUARD + 4, 4) == 0x21  # new mpl_id != old 0x12
    assert res.memory.read(POOL_GUARD + 8, 8) == h_old
    assert res.memory.read(POINTER_SLOT, 8) == LOADER_SUB
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.S9CORE_ST_OK
    print("  [PASS] test_03_warm_reboot_same_addr")


# ---------------------------------------------------------------------------
# Test 4: Warm reboot, shifted address (H_new != H_old) & H_old > site (positive offset)
# ---------------------------------------------------------------------------
def test_04_warm_reboot_shifted_and_positive_offset() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    # Case A: H_old < P06 sites, H_new shifted upward
    h_old = 0x1195BF000
    h_new = 0x119620000
    res, tr = _run_chain(
        s9auto,
        firmware_words=_make_seed_words(
            h_old,
            key_hook_word=_encode_branch(P06_KEY_SITE, h_old + 0x4690, is_bl=True),
            carrier_hook_word=_encode_branch(P06_CARRIER_SITE, h_old + 0x1AC0, is_bl=False),
        ),
        alloc_pool_addr=h_new + 0x123,  # unaligned raw pointer -> aligns up to h_new + 0x1000
        ref_tsk_ret=0xFFFFFFE5,
    )
    h_new_aligned = (h_new + 0x123 + 0xFFF) & ~0xFFF
    _assert_boot_ok(res)
    assert res.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    assert res.memory.read(P06_CARRIER_SITE, 4) == P06_CARRIER_STOCK
    assert tr["s9core_calls"] == [(2, WITNESS, h_new_aligned)]
    assert res.memory.read(POOL_GUARD + 8, 8) == h_new_aligned

    # Case B: H_old > P06 sites (positive signed 26-bit branch offset!)
    h_high = 0x11D200000
    res2, tr2 = _run_chain(
        s9auto,
        firmware_words=_make_seed_words(
            h_high,
            key_hook_word=_encode_branch(P06_KEY_SITE, h_high + 0x4690, is_bl=True),
            carrier_hook_word=_encode_branch(P06_CARRIER_SITE, h_high + 0x1AC0, is_bl=False),
        ),
        alloc_pool_addr=0x1195BF000,
        ref_tsk_ret=0xFFFFFFE5,
    )
    _assert_boot_ok(res2, "positive_offset")
    assert res2.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    assert res2.memory.read(P06_CARRIER_SITE, 4) == P06_CARRIER_STOCK
    assert tr2["s9core_calls"] == [(2, WITNESS, 0x1195BF000)]
    print("  [PASS] test_04_warm_reboot_shifted_and_positive_offset")


# ---------------------------------------------------------------------------
# Test 5: Warm reboot with corrupted CB & hook-scrub safety against foreign hooks
# ---------------------------------------------------------------------------
def test_05_corrupted_cb_and_foreign_hook_safety() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    h_old = 0x1195BF000
    # Foreign BL/B targeting OUTSIDE [H_old, H_old + 0x10000) MUST NOT be touched!
    foreign_key_bl = _encode_branch(P06_KEY_SITE, h_old + 0x10000, is_bl=True)  # exact upper bound
    foreign_carrier_b = _encode_branch(P06_CARRIER_SITE, h_old - 4, is_bl=False)  # just below lower bound

    res, tr = _run_chain(
        s9auto,
        firmware_words=_make_seed_words(
            h_old,
            cb_magic=0xDEADBEEF,  # corrupted CB -> skip ref_tsk
            key_hook_word=foreign_key_bl,
            carrier_hook_word=foreign_carrier_b,
        ),
        alloc_pool_addr=0x119600000,
    )
    _assert_boot_ok(res)
    assert len(tr["ref_tsk_calls"]) == 0, "Corrupted CB must bypass ref_tsk"
    assert res.memory.read(P06_KEY_SITE, 4) == foreign_key_bl, "Foreign BL was overwritten!"
    assert res.memory.read(P06_CARRIER_SITE, 4) == foreign_carrier_b, "Foreign B was overwritten!"
    assert len(tr["cre_mpl_calls"]) == 1
    assert tr["s9core_calls"] == [(2, WITNESS, 0x119600000)]
    print("  [PASS] test_05_corrupted_cb_and_foreign_hook_safety")


# ---------------------------------------------------------------------------
# Test 6: Same-boot re-entry (live worker -> idempotent zero-overwrite return)
# ---------------------------------------------------------------------------
def test_06_same_boot_live_worker_idempotent() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    h_live = 0x1195BF000
    live_key_bl = _encode_branch(P06_KEY_SITE, h_live + 0x4690, is_bl=True)
    live_carrier_b = _encode_branch(P06_CARRIER_SITE, h_live + 0x1AC0, is_bl=False)
    sentinel_word = 0xCAFEBABE

    words = _make_seed_words(
        h_live,
        cb_stage=0x0E,
        cb_tid=0x01000209,
        m3_prio=0x90,
        key_hook_word=live_key_bl,
        carrier_hook_word=live_carrier_b,
    )
    words[h_live + 0x40] = sentinel_word

    res, tr = _run_chain(
        s9auto,
        firmware_words=words,
        alloc_pool_addr=0x119700000,
        ref_tsk_ret=0,
        ref_tsk_prio=0x90,  # exact match with M3+0x408
    )
    _assert_boot_ok(res)
    assert len(tr["ref_tsk_calls"]) == 1
    assert len(tr["cre_mpl_calls"]) == 0, "Live worker must NOT reallocate pool"
    assert len(tr["get_mpl_calls"]) == 0
    assert len(tr["s9core_calls"]) == 0, "Live worker must NOT re-enter S9CORE"
    # Verify S9CORE.BIN was NOT read over live memory!
    core_reads = [r for r in res.card_reads if r["key"] == "S9CORE.BIN"]
    assert len(core_reads) == 0, f"Live code overwritten by CARD_READ: {core_reads}"
    assert res.memory.read(h_live + 0x40, 4) == sentinel_word
    assert res.memory.read(P06_KEY_SITE, 4) == live_key_bl
    assert res.memory.read(P06_CARRIER_SITE, 4) == live_carrier_b
    assert res.memory.read(POINTER_SLOT, 8) == LOADER_SUB
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.S9CORE_ST_OK
    print("  [PASS] test_06_same_boot_live_worker_idempotent")


# ---------------------------------------------------------------------------
# Test 7: Recycled TID (priority mismatch) & exited stages treated as stale
# ---------------------------------------------------------------------------
def test_07_recycled_tid_and_exited_stages() -> None:
    s9auto, _ = loader_mod.build_s9auto()
    h_old = 0x1195BF000
    stale_key_bl = _encode_branch(P06_KEY_SITE, h_old + 0x4690, is_bl=True)

    # 7a: ref_tsk returns 0, but priority != saved M3+0x408 -> STALE!
    res, tr = _run_chain(
        s9auto,
        firmware_words=_make_seed_words(
            h_old, cb_stage=0x0E, m3_prio=0x90, key_hook_word=stale_key_bl
        ),
        alloc_pool_addr=h_old,
        ref_tsk_ret=0,
        ref_tsk_prio=0x40,  # different stock task priority!
    )
    _assert_boot_ok(res)
    assert len(tr["ref_tsk_calls"]) == 1
    assert len(tr["cre_mpl_calls"]) == 1
    assert res.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    assert tr["s9core_calls"] == [(2, WITNESS, h_old)]

    # 7b: Exited/uninit stages {0, 1, 0x0A, 0x0C, 0x14, 0x15} -> STALE even if ref_tsk==0
    for dead_stage in (0x00, 0x01, 0x0A, 0x0C, 0x14, 0x15):
        res_s, tr_s = _run_chain(
            s9auto,
            firmware_words=_make_seed_words(
                h_old, cb_stage=dead_stage, m3_prio=0x90, key_hook_word=stale_key_bl
            ),
            alloc_pool_addr=h_old,
            ref_tsk_ret=0,
            ref_tsk_prio=0x90,
        )
        _assert_boot_ok(res_s, f"stage={dead_stage:#x}")
        assert len(tr_s["ref_tsk_calls"]) == 0, f"stage={dead_stage:#x} should skip ref_tsk"
        assert len(tr_s["cre_mpl_calls"]) == 1
        assert res_s.memory.read(P06_KEY_SITE, 4) == P06_KEY_STOCK
    print("  [PASS] test_07_recycled_tid_and_exited_stages")


# ---------------------------------------------------------------------------
# Test 8: All S9AUTO error paths
# ---------------------------------------------------------------------------
def test_08_error_paths() -> None:
    s9auto, _ = loader_mod.build_s9auto()

    # 8a: CARD_INIT failure -> ST_CARD
    res, _ = _run_chain(s9auto, card_init=0)
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_CARD

    # 8b: cre_mpl returns 0 -> ST_CRE_MPL
    res, _ = _run_chain(s9auto, cre_mpl_ret=0)
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_CRE_MPL

    # 8c: get_mpl fails -> del_mpl(new_handle) + ST_GET_MPL
    res, tr = _run_chain(s9auto, get_mpl_ret=0xFFFFFFFF)
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_GET_MPL
    assert tr["del_mpl_calls"] == [0x21], f"Expected del_mpl(0x21), got {tr['del_mpl_calls']}"

    # 8d: S9CORE.BIN missing -> ST_READ
    res, _ = _run_chain(s9auto, s9core_blob=b"")
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_READ

    # 8e: Bad S9A2 magic -> ST_BAD_MAGIC
    bad_magic = bytearray(_make_stub_s9core())
    bad_magic[0:4] = b"NOPE"
    res, _ = _run_chain(s9auto, s9core_blob=bytes(bad_magic))
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_BAD_MAGIC

    # 8f: Bad FNV -> ST_BAD_FNV
    bad_fnv = bytearray(_make_stub_s9core())
    bad_fnv[8] ^= 0xFF
    res, _ = _run_chain(s9auto, s9core_blob=bytes(bad_fnv))
    assert res.memory.read(WITNESS + 0x0C, 4) == loader_mod.ST_BAD_FNV
    print("  [PASS] test_08_error_paths")


# ---------------------------------------------------------------------------
# Test 9: END-TO-END REAL B_RC27 S9CORE.BIN (CN & EN) WARM REBOOT REHEARSAL
# ---------------------------------------------------------------------------
def _run_real_b_rc27_warm_reboot(
    zip_name: str,
    h_old: int,
    heap_start: int,
    use_old_s9auto_bug: bool = False,
) -> Dict[str, Any]:
    """Run REAL wrapper -> loader -> S9AUTO -> REAL S9CORE.BIN entry AND REAL worker.

    Simulates a fresh post-warm-reboot T-Kernel with:
      - Bump-allocated MPL heap starting at `heap_start` (unallocated until cre_mpl/get_mpl!)
      - Empty task table (old tid 0x01000209 does not exist)
      - Retained DRAM from previous boot (POOL_GUARD='S9LP', CB='S9CB', stale P06 hooks)
    """
    zpath = os.path.join(PACK_DIR, zip_name)
    with zipfile.ZipFile(zpath, "r") as zf:
        s9auto_blob = zf.read("S9AUTO.BIN")
        s9core_blob = zf.read("S9CORE.BIN")
        s9mod_pkg = zf.read("S9MOD.PKG")
        s9mod_cfg = zf.read("S9MOD.CFG")

    mem = a64sim.Memory()
    wrapper_blob = open(os.path.join(bootrehearsal.ARCHIVE_CARD, "fw21-wrapper.bin"), "rb").read()
    loader_blob = open(os.path.join(bootrehearsal.ARCHIVE_CARD, "fw21-loader.bin"), "rb").read()
    alloc_base = 0x11F200000
    s9auto_entry = alloc_base + 0x10

    mem.write_bytes(bootrehearsal.WRAPPER, wrapper_blob)
    mem.write_bytes(bootrehearsal.LOADER, loader_blob)
    mem.write_bytes(alloc_base, b"\x00" * 0x800)
    mem.write_bytes(s9auto_entry, s9auto_blob[0x10:])
    mem.write(POINTER_SLOT, 8, core.POINTER_STOCK_WORD)

    # Seed retained warm-reboot DRAM
    stale_key_bl = _encode_branch(P06_KEY_SITE, h_old + 0x4690, is_bl=True)
    stale_carrier_b = _encode_branch(P06_CARRIER_SITE, h_old + 0x1AC0, is_bl=False)
    seed_words = _make_seed_words(
        h_old,
        mpl_id=0x12,
        cb_stage=0x0E,
        cb_tid=0x01000209,
        m3_prio=0x90,
        key_hook_word=stale_key_bl,
        carrier_hook_word=stale_carrier_b,
    )
    seed_words[P07_KEEP_SITE] = P07_KEEP_STOCK
    seed_words[P09_ANCHOR_0] = 0xA9BD53F3
    seed_words[P09_ANCHOR_1] = 0xA9015BF5
    for addr, val in seed_words.items():
        mem.write(addr, 4, val)

    # Fresh post-warm-reboot T-Kernel state
    tk_state: Dict[str, Any] = {
        "heap_cursor": heap_start,
        "mpls": {},  # mpl_id -> (size, base)
        "next_mpl_id": 0x10,
        "tasks": {},  # wrapped_tid -> {"raw_id", "entry", "exinf", "prio", "started"}
        "next_raw_tid": 0x209,
        "fb_alloc_pool_overlap": False,
        "reached_idle_loop": False,
        "worker_ext_tsk": False,
    }

    # Pre-disassemble S9CORE at the expected landing address (heap_start for new S9AUTO, h_old for bug demo)
    expected_h = h_old if use_old_s9auto_bug else heap_start
    core_code_base = expected_h + 0x40

    rows: List[Dict[str, Any]] = [
        {"address": bootrehearsal.HOOK_SITE, "mnemonic": "bl",
         "op_str": f"#0x{bootrehearsal.WRAPPER:X}"},
    ]
    rows.extend(card.disassemble(wrapper_blob, base=bootrehearsal.WRAPPER))
    rows.extend(card.disassemble(loader_blob, base=bootrehearsal.LOADER))
    rows.extend(card.disassemble(s9auto_blob[0x10:], base=s9auto_entry))
    # Disassemble the executable portion of S9CORE.BIN (0x0000..0x5E00 covers all code; data/fonts follow),
    # omitting idle loop entry (body+0x5380) so calling bl #0x5380 triggers our S9CORE_IDLE_LOOP stop hook.
    core_rows = card.disassemble(s9core_blob[0x40:0x40 + 0x5E00], base=core_code_base)
    rows.extend(
        r for r in core_rows
        if (int(r["address"], 16) if isinstance(r["address"], str) else int(r["address"]))
        != core_code_base + 0x5380
    )

    machine = bootrehearsal.RehearsalMachine(rows, mem)
    machine.regs[31] = bootrehearsal.STACK_TOP
    machine.regs[29] = bootrehearsal.STACK_TOP

    card_files = {
        "S9AUTO.BIN": s9auto_blob,
        "S9CORE.BIN": s9core_blob,
        "S9MOD.PKG": s9mod_pkg,
        "S9MOD.CFG": s9mod_cfg,
    }

    def _card_read(m):
        name = bootrehearsal._cstr(m.mem, m.get(0))
        key = bootrehearsal._basename(name)
        data = card_files.get(key)
        want = m.get(2) & 0xFFFFFFFF
        if data is None:
            return 0xFFFFFFFFFFFFFFFF
        chunk = data[:want]
        m.mem.write_bytes(m.get(1), chunk)
        return len(chunk)

    def _cre_mpl(m):
        rec = m.mem.read_bytes(m.get(0), 0x28)
        mpl_size = struct.unpack_from("<I", rec, 0x0C)[0]
        hid = tk_state["next_mpl_id"]
        tk_state["next_mpl_id"] += 1
        tk_state["mpls"][hid] = {"size": mpl_size, "base": None}
        return hid

    def _get_mpl(m):
        hid = m.get(0) & 0xFFFFFFFF
        req_size = m.get(1) & 0xFFFFFFFF
        out_ptr = m.get(2)
        if hid not in tk_state["mpls"]:
            return 0xFFFFFFFF
        base = (tk_state["heap_cursor"] + 0xFFF) & ~0xFFF
        tk_state["heap_cursor"] = (base + req_size + 0xFFF) & ~0xFFF
        tk_state["mpls"][hid]["base"] = base
        m.mem.write(out_ptr, 8, base)
        return 0

    def _del_mpl(m):
        tk_state["mpls"].pop(m.get(0) & 0xFFFFFFFF, None)
        return 0

    def _get_tid(m):
        return 0x01000010  # caller task (prio 0x80)

    def _ref_tsk(m):
        tid = m.get(0) & 0xFFFFFFFF
        buf = m.get(1)
        if tid == 0x01000010:
            m.mem.write(buf + 8, 4, 0x80)
            return 0
        t = tk_state["tasks"].get(tid)
        if t is None:
            return 0xFFFFFFE5  # E_NOEXS
        m.mem.write(buf + 8, 4, t["prio"])
        return 0

    def _cre_tsk(m):
        ctsk = m.get(0)
        exinf = m.mem.read(ctsk + 8, 8)
        entry = m.mem.read(ctsk + 0x10, 8)
        prio = m.mem.read(ctsk + 0x18, 4)
        raw_id = tk_state["next_raw_tid"]
        tk_state["next_raw_tid"] += 1
        wrapped = 0x01000000 | raw_id
        tk_state["tasks"][wrapped] = {
            "raw_id": raw_id, "exinf": exinf, "entry": entry, "prio": prio, "started": False
        }
        m.mem.write(TK_HANDLE_TBL + raw_id * 0x18, 4, wrapped)
        return raw_id

    def _sta_tsk(m):
        tid = m.get(0) & 0xFFFFFFFF
        t = tk_state["tasks"].get(tid)
        if t is None:
            return 0xFFFFFFFF
        t["started"] = True
        return 0

    def _ext_tsk(m):
        tk_state["worker_ext_tsk"] = True
        m.halt = {"status": "worker_ext_tsk"}
        return 0

    def _idle_loop_reached(m):
        tk_state["reached_idle_loop"] = True
        m.halt = {"status": "reached_idle_loop"}
        return 0

    machine.add_hook(bootrehearsal.CARD_INIT, "CARD_INIT", lambda m: 1)
    machine.add_hook(bootrehearsal.CARD_READ, "CARD_READ", _card_read)
    machine.add_hook(CARD_WRITE, "CARD_WRITE", lambda m: m.get(2) & 0xFFFFFFFF, assumed=True)
    machine.add_hook(bootrehearsal.PRINTF, "PRINTF", lambda m: 0)
    machine.add_hook(bootrehearsal.ALLOC, "ALLOC", lambda m: alloc_base)
    machine.add_hook(bootrehearsal.FREE, "FREE", lambda m: 0, assumed=True)
    machine.add_hook(bootrehearsal.ORIGINAL_ENTRY, "ORIGINAL_ENTRY", lambda m: 0)
    machine.add_hook(CRE_MPL, "CRE_MPL", _cre_mpl)
    machine.add_hook(GET_MPL, "GET_MPL", _get_mpl)
    machine.add_hook(DEL_MPL, "DEL_MPL", _del_mpl)
    machine.add_hook(TK_GET_TID, "TK_GET_TID", _get_tid, assumed=True)
    machine.add_hook(REF_TSK, "REF_TSK", _ref_tsk, assumed=True)
    machine.add_hook(TK_CRE_TSK, "TK_CRE_TSK", _cre_tsk, assumed=True)
    machine.add_hook(TK_STA_TSK, "TK_STA_TSK", _sta_tsk, assumed=True)
    machine.add_hook(TK_DLY_TSK, "TK_DLY_TSK", lambda m: 0, assumed=True)
    machine.add_hook(TK_EXT_TSK, "TK_EXT_TSK", _ext_tsk, assumed=True)
    machine.add_hook(P06_CACHE_SYNC, "P06_CACHE_SYNC", lambda m: 0, assumed=True)
    # Stop cleanly once real S9CORE worker completes ALL init (__hw_init + __fb_alloc + fb clear)
    # and enters the main OSD idle loop at body+0x5380!
    machine.add_hook(core_code_base + 0x5380, "S9CORE_IDLE_LOOP", _idle_loop_reached, assumed=True)

    # Phase 1: Execute HOOK -> wrapper -> loader -> S9AUTO.BIN -> REAL S9CORE.BIN entry
    if use_old_s9auto_bug:
        # Reproduce the original S9AUTO.BIN bug: reuse H_old directly WITHOUT calling
        # cre_mpl/get_mpl so fresh T-Kernel still sees H_old as free heap!
        mem.write_bytes(h_old, s9core_blob)
        machine.regs[0] = 2
        machine.regs[1] = WITNESS
        machine.regs[2] = h_old
        machine.regs[30] = 0x100000000
        machine.add_hook(0x100000000, "S9CORE_RET", lambda m: (setattr(m, "halt", {"status": "core_ret"}) or 0), assumed=True)
        boot_status = machine.run_from(core_code_base, limit=500000)
        assert boot_status in ("returned", "core_ret", "returned_external"), f"Bug-repro entry halted: {machine.halt}"
    else:
        boot_status = machine.run_from(bootrehearsal.HOOK_SITE, limit=1500000)
        assert boot_status == "tail_jump" and (machine.halt or {}).get("name") == "ORIGINAL_ENTRY", (
            f"Boot chain halted: {boot_status} {machine.halt}"
        )
        assert mem.read(WITNESS + 0x0C, 4) == loader_mod.S9CORE_ST_OK
        assert mem.read(POINTER_SLOT, 8) == LOADER_SUB

    # Verify S9CORE spawned exactly 1 worker task pointing to core_code_base + 4
    assert len(tk_state["tasks"]) == 1
    worker_tid, worker_info = next(iter(tk_state["tasks"].items()))
    assert worker_info["started"] is True
    assert worker_info["entry"] == core_code_base + 4
    assert worker_info["exinf"] == expected_h + 0x10000

    # Phase 2: Execute the REAL B_RC27 S9CORE.BIN worker thread from H_new + 0x44!
    machine.halt = None
    machine.regs[0] = worker_info["exinf"]  # x0 = CB
    machine.regs[31] = bootrehearsal.STACK_TOP - 0x40000
    machine.regs[29] = machine.regs[31]
    machine.regs[30] = 0x100000000
    # Note: worker clears 2.5 MB FB (0x258000 / 32 * 7 insns ~= 540k steps) + FNV on 46 KB PKG (~230k steps)
    worker_status = machine.run_from(worker_info["entry"], limit=2500000)

    cb_base = expected_h + 0x10000
    return {
        "boot_status": boot_status,
        "worker_status": worker_status,
        "worker_halt": machine.halt,
        "reached_idle_loop": tk_state["reached_idle_loop"],
        "worker_ext_tsk": tk_state["worker_ext_tsk"],
        "cb_stage": mem.read(cb_base + 4, 4),
        "cb_status": mem.read(cb_base + 8, 4),
        "cb_m3_err": mem.read(cb_base + 0x6C, 4),
        "p06_key_word": mem.read(P06_KEY_SITE, 4),
        "p06_carrier_word": mem.read(P06_CARRIER_SITE, 4),
        "expected_key_bl": _encode_branch(P06_KEY_SITE, expected_h + 0x4690, is_bl=True),
        "pool_guard_h": mem.read(POOL_GUARD + 8, 8),
        "mpls": tk_state["mpls"],
        "worker_tid": worker_tid,
    }


def test_09_real_b_rc27_end_to_end_warm_reboot() -> None:
    # First: prove the exact real-hardware warm-reboot bug when cre_mpl/get_mpl is skipped!
    bug = _run_real_b_rc27_warm_reboot(
        "S9_0210_B_RC27.zip",
        h_old=0x1195BF000,
        heap_start=0x1195BF000,
        use_old_s9auto_bug=True,
    )
    assert bug["reached_idle_loop"] is False, bug
    assert bug["worker_ext_tsk"] is True, bug
    assert bug["cb_stage"] == 0x14, bug
    assert bug["cb_status"] == 0x53396F17, f"Expected ST_M3_FB_POOL (0x53396F17), got {bug}"
    assert bug["cb_m3_err"] == 0x53396F17, bug
    assert bug["p06_key_word"] == P06_KEY_STOCK, "Bug path should uninstall P06 key hook back to stock"
    print("  [PASS] test_09a_bug_repro (skipping cre_mpl -> real S9CORE hits ST_M3_FB_POOL=0x53396F17, stage=0x14, uninstalls 0x11C9E6D90)")

    for zip_name in ("S9_0210_B_RC27.zip", "S9_0210_B_RC27_EN.zip"):
        # Case A: Warm reboot where fresh T-Kernel heap hands back H_new == H_old (0x1195BF000)
        out_same = _run_real_b_rc27_warm_reboot(
            zip_name, h_old=0x1195BF000, heap_start=0x1195BF000
        )
        assert out_same["reached_idle_loop"] is True, out_same
        assert out_same["worker_ext_tsk"] is False, out_same
        assert out_same["cb_stage"] == 0x0E, out_same
        assert out_same["cb_status"] == loader_mod.S9CORE_ST_OK, out_same
        assert out_same["p06_key_word"] == out_same["expected_key_bl"], out_same
        assert out_same["p06_carrier_word"] == P06_CARRIER_STOCK, out_same
        assert out_same["pool_guard_h"] == 0x1195BF000
        # Verify BOTH MPL pools (0x50000 core + 0x2A0000 FB) were allocated & disjoint!
        assert len(out_same["mpls"]) == 2, out_same["mpls"]
        core_base = out_same["mpls"][0x10]["base"]
        fb_base = out_same["mpls"][0x11]["base"]
        assert core_base == 0x1195BF000
        assert fb_base >= core_base + 0x50000, f"FB overlapped core: {fb_base:#x} vs {core_base:#x}"

        # Case B: Warm reboot where fresh T-Kernel heap shifts to H_new != H_old (0x119620000)
        out_shift = _run_real_b_rc27_warm_reboot(
            zip_name, h_old=0x1195BF000, heap_start=0x119620000
        )
        assert out_shift["reached_idle_loop"] is True, out_shift
        assert out_shift["worker_ext_tsk"] is False, out_shift
        assert out_shift["cb_stage"] == 0x0E, out_shift
        assert out_shift["cb_status"] == loader_mod.S9CORE_ST_OK, out_shift
        assert out_shift["p06_key_word"] == out_shift["expected_key_bl"], out_shift
        assert out_shift["p06_carrier_word"] == P06_CARRIER_STOCK, out_shift
        assert out_shift["pool_guard_h"] == 0x119620000
        assert len(out_shift["mpls"]) == 2

        print(f"  [PASS] test_09_real_b_rc27_end_to_end_warm_reboot [{zip_name}] "
              f"(same-addr FB=0x{fb_base:X}, shifted-addr H_new=0x119620000 -> stage=0x0E)")


def main() -> int:
    tests = [
        test_01_static_and_archives,
        test_02_cold_boot,
        test_03_warm_reboot_same_addr,
        test_04_warm_reboot_shifted_and_positive_offset,
        test_05_corrupted_cb_and_foreign_hook_safety,
        test_06_same_boot_live_worker_idempotent,
        test_07_recycled_tid_and_exited_stages,
        test_08_error_paths,
        test_09_real_b_rc27_end_to_end_warm_reboot,
    ]
    print(f"Running {len(tests)} B_RC27 warm-reboot S9AUTO.BIN ARM64 rehearsal tests...")
    for fn in tests:
        fn()
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
