# -*- coding: utf-8 -*-
"""ARM64 boot-rehearsal tests for the v1.1.0 + PR #8 warm-boot S9AUTO.BIN (issue #14).

Each scenario runs the real State 8 chain (HOOK -> wrapper -> loader -> S9AUTO.BIN)
and, where noted, the same scenario on the shipped v1.1.0 S9AUTO.BIN for comparison:

 1. Static gates: deterministic build, size limit, no svc/adrp, S9C1 round trip.
 2. Cold boot: fresh pool, ARRI writes, GYRA read/verify/call/wipe, S9CORE call.
    Matches the shipped v1.1.0 loader on every observable.
 3. GYRA guards: scheduler hook present, foreign key hook, missing / corrupt file.
 4. Warm reboot (same and shifted pool): stale hooks scrubbed, fresh pool, GYRA
    runs once its own hooks are gone; the shipped loader reuses the stale pool.
 5. Warm reboot with GYRA's scheduler hook still in place: GYRA skipped.
 6. Same-boot re-entry with a live worker: nothing reloaded or patched.
 7. Recycled task ID and exited worker stages count as stale.
 8. Every error status code.
 9. Real v1.1.0 S9CORE.BIN worker (EN and CN) after a warm reboot, with an
    allocator that reuses freed blocks: the combined loader reaches stage 0x0E with
    the key hook installed and the framebuffer clear of the pool; with the shipped
    loader every framebuffer block lands on the stale pool.
"""
from __future__ import annotations

import os
import struct
import sys
import zipfile
from typing import Any, Dict, List, Optional, Tuple

PACK_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO_ROOT = os.path.abspath(os.path.join(PACK_DIR, ".."))
for p in (os.path.join(REPO_ROOT, "01_state8_base"), os.path.join(PACK_DIR, "src"),
          os.path.dirname(os.path.abspath(__file__))):
    if p not in sys.path:
        sys.path.insert(0, p)

from kit.s9mod import a64sim, bootrehearsal, card, core  # noqa: E402
import s9auto_osd_loader as pr8  # noqa: E402
import s9auto_v110_warmboot as v3w  # noqa: E402
import test_osd_s9auto_warmboot as pr8t  # noqa: E402

WITNESS = pr8.WITNESS
POOL_GUARD = pr8.POOL_GUARD
KEY_SITE = pr8.P06_KEY_HOOK_SITE
KEY_STOCK = pr8.P06_KEY_HOOK_STOCK
CARRIER_SITE = pr8.P06_CARRIER_HOOK_SITE
CARRIER_STOCK = pr8.P06_CARRIER_HOOK_STOCK
H = 0x1195BF000
H_SHIFT = 0x119620000
V110_CORE_KEY_OFF = 0x5960  # v1.1.0 S9CORE installs BL 0x11C9E6D90 -> H + 0x5960
ZIPS = {"EN": "S9_0210_1.1.0_EN.zip", "CN": "S9_0210_1.1.0_CN.zip"}
SHIPPED_SHA = "ee5077be6df4551c0279f41d39d2534f8b533b36ca52b1a90c8f66dcac1c0208"


def _pack_file(lang: str, name: str) -> bytes:
    with zipfile.ZipFile(os.path.join(PACK_DIR, ZIPS[lang])) as zf:
        return zf.read(name)


def _shipped() -> bytes:
    blob = _pack_file("EN", "S9AUTO.BIN")
    assert pr8t._sha256(blob) == SHIPPED_SHA
    assert blob == _pack_file("CN", "S9AUTO.BIN")
    return blob


def _combined() -> bytes:
    return v3w.build_s9auto()[0]


def _gyra_blob(body_words: int = 8) -> bytes:
    body = card.assemble("mov w0, #0\nret\n" + "nop\n" * (body_words - 2))
    return card.pack(card.build(body, kind="autorun"))


def _cold_words(over: Optional[Dict[int, int]] = None) -> Dict[int, int]:
    words = {
        KEY_SITE: KEY_STOCK,
        CARRIER_SITE: CARRIER_STOCK,
        v3w.ARRI_A_SITE: v3w.ARRI_A_STOCK,
        v3w.ARRI_B_SITE: v3w.ARRI_B_STOCK,
        v3w.GYRA_SCHED_SITE: v3w.GYRA_SCHED_STOCK,
    }
    words.update(over or {})
    return words


def _run(
    s9auto: bytes,
    *,
    words: Optional[Dict[int, int]] = None,
    gyra: Optional[bytes] = None,
    s9core: Optional[bytes] = None,
    pool: int = H,
    card_init: int = 1,
    cre_mpl_ret: Optional[int] = None,
    get_mpl_ret: int = 0,
    ref_tsk_ret: int = 0xFFFFFFE5,
    ref_tsk_prio: int = 0,
) -> Tuple[bootrehearsal.Rehearsal, Dict[str, Any]]:
    """Run the State 8 chain with stub S9CORE and recording GYRA / RTOS hooks."""
    files: Dict[str, bytes] = {"S9AUTO.BIN": s9auto}
    s9core = pr8t._make_stub_s9core() if s9core is None else s9core
    if s9core:
        files["S9CORE.BIN"] = s9core
    if gyra:
        files["S9GYRA.BIN"] = gyra
    tr: Dict[str, Any] = {"cre": [], "get": [], "del": [], "ref": [], "core": [], "gyra": [],
                          "page_at_core": None, "cb_at_core": None}
    page = pool + v3w.GYRA_PAGE_OFF

    def _cre(m):
        tr["cre"].append(m.mem.read_bytes(m.get(0), 0x28))
        return 0x21 if cre_mpl_ret is None else cre_mpl_ret

    def _get(m):
        tr["get"].append((m.get(0) & 0xFFFFFFFF, m.get(1) & 0xFFFFFFFF))
        if get_mpl_ret:
            return get_mpl_ret
        m.mem.write(m.get(2), 8, pool)
        return 0

    def _del(m):
        tr["del"].append(m.get(0) & 0xFFFFFFFF)
        return 0

    def _ref(m):
        tr["ref"].append((m.get(0) & 0xFFFFFFFF, m.mem.read_bytes(m.get(1), 0x60) == bytes(0x60)))
        if ref_tsk_ret == 0:
            m.mem.write(m.get(1) + 8, 4, ref_tsk_prio)
        return ref_tsk_ret

    def _gyra(m):
        tr["gyra"].append((m.get(0) & 0xFFFFFFFF, m.get(1), m.mem.read(page, 4)))
        return 0

    def _core(m):
        tr["core"].append((m.get(0) & 0xFFFFFFFF, m.get(1), m.get(2)))
        tr["page_at_core"] = m.mem.read_bytes(page, 0x1000)
        tr["cb_at_core"] = m.mem.read_bytes(m.get(2) + 0x10000, 16)
        return pr8.S9CORE_ST_OK

    hooks = {
        pr8.CRE_MPL: ("CRE_MPL", _cre),
        pr8.GET_MPL: ("GET_MPL", _get),
        pr8.DEL_MPL: ("DEL_MPL", _del),
        pr8.REF_TSK: ("REF_TSK", _ref),
        pool + 0x40: ("S9CORE_ENTRY", _core),
        page + 0x10: ("S9GYRA_ENTRY", _gyra),
    }
    res = bootrehearsal.rehearse(files, card_init=card_init, firmware_words=words,
                                 extra_hooks=hooks, limit=600000)
    return res, tr


def _ok(res: bootrehearsal.Rehearsal, label: str = "") -> None:
    assert res.status == "tail_jump" and res.halt.get("name") == "ORIGINAL_ENTRY", (label, res.halt)
    assert not res.lr_mismatches, (label, res.lr_mismatches)


def _reads(res: bootrehearsal.Rehearsal, key: str) -> int:
    return sum(1 for r in res.card_reads if r["key"] == key)


def _assert_tail(res, tr, pool: int, label: str, gyra_runs: bool = True) -> None:
    mem = res.memory
    assert mem.read(v3w.ARRI_A_SITE, 4) == v3w.ARRI_A_NEW, label
    assert mem.read(v3w.ARRI_B_SITE, 4) == v3w.ARRI_B_NEW, label
    if gyra_runs:
        assert tr["gyra"] == [(2, 0, v3w.S9C1_MAGIC)], (label, tr["gyra"])
        assert tr["page_at_core"] == bytes(0x1000), f"{label}: GYRA page not wiped"
    else:
        assert tr["gyra"] == [] and _reads(res, "S9GYRA.BIN") == 0, (label, tr["gyra"])
    assert tr["core"] == [(2, WITNESS, pool)], (label, tr["core"])
    assert mem.read(WITNESS + 0x0C, 4) == pr8.S9CORE_ST_OK, label
    assert mem.read(pr8.POINTER_SLOT, 8) == pr8.LOADER_SUB, label


def test_01_static() -> None:
    blob, meta = v3w.build_s9auto()
    assert blob == _combined(), "build is not deterministic"
    assert meta["body_bytes"] <= pr8.MAX_BODY_BYTES and meta["headroom_bytes"] >= 0, meta
    parsed = card.parse(blob)
    assert parsed.header.magic == card.MAGIC_AUTORUN and not card.verify(parsed)
    mnem = [r["mnemonic"].lower() for r in card.disassemble(parsed.body, base=0)]
    assert "svc" not in mnem and "adrp" not in mnem and "ic" in mnem
    assert parsed.body.endswith(v3w.DATA)
    print(f"  [PASS] test_01_static ({meta['file_bytes']} B, headroom {meta['headroom_bytes']} B, "
          f"sha256 {pr8t._sha256(blob)[:16]}...)")


def test_02_cold_boot_matches_shipped() -> None:
    gyra = _gyra_blob()
    for label, blob in (("combined", _combined()), ("shipped", _shipped())):
        res, tr = _run(blob, words=_cold_words(), gyra=gyra)
        _ok(res, label)
        _assert_tail(res, tr, H, label)
        assert tr["ref"] == [] and len(tr["cre"]) == 1 and tr["get"] == [(0x21, 0x50000)], label
        assert tr["cre"][0] == pr8.MPL_TEMPLATE, label
        assert res.memory.read(POOL_GUARD, 4) == 0x504C3953, label
        assert res.memory.read(POOL_GUARD + 8, 8) == H, label
        assert res.memory.read(KEY_SITE, 4) == KEY_STOCK, label
        assert _reads(res, "S9CORE.BIN") == 1 and _reads(res, "S9GYRA.BIN") == 1, label
    print("  [PASS] test_02_cold_boot_matches_shipped (ARRI, GYRA, S9CORE identical to v1.1.0)")


def test_03_gyra_guards() -> None:
    blob = _combined()
    gyra = _gyra_blob()
    # GYRA's own scheduler hook already present -> skipped, everything else runs
    res, tr = _run(blob, words=_cold_words({v3w.GYRA_SCHED_SITE: 0x94001234}), gyra=gyra)
    _ok(res, "sched hooked")
    _assert_tail(res, tr, H, "sched hooked", gyra_runs=False)
    # A key hook that is not ours (outside any stale pool) stays and blocks GYRA
    foreign = pr8t._encode_branch(KEY_SITE, 0x11E5B0400, is_bl=True)
    res, tr = _run(blob, words=_cold_words({KEY_SITE: foreign}), gyra=gyra)
    _ok(res, "foreign key hook")
    _assert_tail(res, tr, H, "foreign key hook", gyra_runs=False)
    assert res.memory.read(KEY_SITE, 4) == foreign
    # Missing, corrupt or oversized S9GYRA.BIN: never called, page wiped, S9CORE still runs
    bad_fnv = bytearray(gyra)
    bad_fnv[8] ^= 0xFF
    bad_len = bytearray(gyra)
    bad_len[4] ^= 0x04
    for label, g in (("missing", None), ("bad fnv", bytes(bad_fnv)), ("bad len", bytes(bad_len)),
                     ("too big", _gyra_blob(0x200))):
        res, tr = _run(blob, words=_cold_words(), gyra=g)
        _ok(res, label)
        assert tr["gyra"] == [], label
        assert tr["page_at_core"] == bytes(0x1000), label
        assert tr["core"] == [(2, WITNESS, H)], label
    print("  [PASS] test_03_gyra_guards")


def _warm_words(h_old: int, over: Optional[Dict[int, int]] = None) -> Dict[int, int]:
    words = pr8t._make_seed_words(
        h_old,
        key_hook_word=pr8t._encode_branch(KEY_SITE, h_old + V110_CORE_KEY_OFF, is_bl=True),
        carrier_hook_word=pr8t._encode_branch(CARRIER_SITE, h_old + 0x1DE0, is_bl=False),
    )
    # ARRI words survive a warm reboot already patched
    words.update({v3w.ARRI_A_SITE: v3w.ARRI_A_NEW, v3w.ARRI_B_SITE: v3w.ARRI_B_NEW,
                  v3w.GYRA_SCHED_SITE: v3w.GYRA_SCHED_STOCK})
    words.update(over or {})
    return words


def test_04_warm_reboot_same_and_shifted() -> None:
    gyra = _gyra_blob()
    for pool in (H, H_SHIFT):
        res, tr = _run(_combined(), words=_warm_words(H), gyra=gyra, pool=pool)
        label = f"combined pool={pool:#x}"
        _ok(res, label)
        assert len(tr["ref"]) == 1 and tr["ref"][0] == (0x01000209, True), (label, tr["ref"])
        assert len(tr["cre"]) == 1 and len(tr["get"]) == 1 and tr["del"] == [], label
        assert res.memory.read(KEY_SITE, 4) == KEY_STOCK, f"{label}: stale key hook kept"
        assert res.memory.read(CARRIER_SITE, 4) == CARRIER_STOCK, label
        assert tr["cb_at_core"] == bytes(16), label
        assert res.memory.read(POOL_GUARD + 8, 8) == pool, label
        _assert_tail(res, tr, pool, label)

    # The shipped loader never asks the kernel for memory and reuses the stale pool
    res, tr = _run(_shipped(), words=_warm_words(H), gyra=gyra, pool=H)
    _ok(res, "shipped")
    assert tr["cre"] == [] and tr["get"] == [] and tr["ref"] == [], "shipped loader skipped cre_mpl"
    assert tr["gyra"] == [], "shipped loader skips GYRA behind the stale key hook"
    assert res.memory.read(KEY_SITE, 4) == _warm_words(H)[KEY_SITE], "shipped keeps the stale hook"
    assert tr["core"] == [(2, WITNESS, H)]
    print("  [PASS] test_04_warm_reboot_same_and_shifted (shipped v1.1.0 reuses the stale pool)")


def test_05_warm_reboot_gyra_hook_survived() -> None:
    words = _warm_words(H, {v3w.GYRA_SCHED_SITE: 0x94001234})
    res, tr = _run(_combined(), words=words, gyra=_gyra_blob())
    _ok(res)
    assert len(tr["cre"]) == 1 and res.memory.read(KEY_SITE, 4) == KEY_STOCK
    _assert_tail(res, tr, H, "warm, sched hooked", gyra_runs=False)
    print("  [PASS] test_05_warm_reboot_gyra_hook_survived")


def test_06_live_reentry() -> None:
    words = _warm_words(H, {v3w.ARRI_A_SITE: v3w.ARRI_A_STOCK, H + 0x40: 0xCAFEBABE})
    live_key = words[KEY_SITE]
    res, tr = _run(_combined(), words=words, gyra=_gyra_blob(), pool=0x119700000,
                   ref_tsk_ret=0, ref_tsk_prio=0x90)
    _ok(res)
    assert len(tr["ref"]) == 1 and tr["cre"] == [] and tr["get"] == []
    assert tr["core"] == [] and tr["gyra"] == []
    assert _reads(res, "S9CORE.BIN") == 0 and _reads(res, "S9GYRA.BIN") == 0
    assert res.memory.read(H + 0x40, 4) == 0xCAFEBABE
    assert res.memory.read(KEY_SITE, 4) == live_key
    assert res.memory.read(v3w.ARRI_A_SITE, 4) == v3w.ARRI_A_STOCK, "tail must not run on re-entry"
    assert res.memory.read(WITNESS + 0x0C, 4) == pr8.S9CORE_ST_OK
    assert res.memory.read(pr8.POINTER_SLOT, 8) == pr8.LOADER_SUB
    print("  [PASS] test_06_live_reentry")


def test_07_recycled_tid_and_exited_stages() -> None:
    res, tr = _run(_combined(), words=_warm_words(H), ref_tsk_ret=0, ref_tsk_prio=0x40)
    _ok(res)
    assert len(tr["ref"]) == 1 and len(tr["cre"]) == 1
    assert res.memory.read(KEY_SITE, 4) == KEY_STOCK
    for stage in (0x00, 0x01, 0x0A, 0x0C, 0x14, 0x15):
        res, tr = _run(_combined(), words=_warm_words(H, {H + 0x10004: stage}),
                       ref_tsk_ret=0, ref_tsk_prio=0x90)
        _ok(res, f"stage {stage:#x}")
        assert tr["ref"] == [] and len(tr["cre"]) == 1, stage
        assert res.memory.read(KEY_SITE, 4) == KEY_STOCK, stage
    print("  [PASS] test_07_recycled_tid_and_exited_stages")


def test_08_error_paths() -> None:
    blob = _combined()
    stub = pr8t._make_stub_s9core()
    bad_magic = b"NOPE" + stub[4:]
    bad_fnv = stub[:8] + bytes([stub[8] ^ 0xFF]) + stub[9:]
    bad_len = stub[:4] + struct.pack("<I", len(stub) - 0x40 + 4) + stub[8:]
    cases = [
        ("card", dict(card_init=0), pr8.ST_CARD),
        ("cre_mpl", dict(cre_mpl_ret=0), pr8.ST_CRE_MPL),
        ("get_mpl", dict(get_mpl_ret=0xFFFFFFFF), pr8.ST_GET_MPL),
        ("read", dict(s9core=b""), pr8.ST_READ),
        ("magic", dict(s9core=bad_magic), pr8.ST_BAD_MAGIC),
        ("len", dict(s9core=bad_len), pr8.ST_BAD_LEN),
        ("fnv", dict(s9core=bad_fnv), pr8.ST_BAD_FNV),
        ("pool range", dict(pool=0x100000000), pr8.ST_GET_MPL),
    ]
    for label, kw, status in cases:
        res, tr = _run(blob, words=_cold_words(), gyra=_gyra_blob(), **kw)
        assert res.memory.read(WITNESS + 0x0C, 4) == status, (label, hex(res.memory.read(WITNESS + 0x0C, 4)))
        assert tr["core"] == [] and tr["gyra"] == [], label
        if label in ("get_mpl", "pool range"):
            assert tr["del"] == [0x21], (label, tr["del"])
    print("  [PASS] test_08_error_paths")


def _real_warm(s9auto: bytes, lang: str, h_old: int, heap: int, expect_h: int) -> Dict[str, Any]:
    """Real v1.1.0 S9CORE worker after a warm reboot, allocator reuses freed blocks."""
    with zipfile.ZipFile(os.path.join(PACK_DIR, ZIPS[lang])) as zf:
        files = {n: zf.read(n) for n in zf.namelist()}
    files["S9AUTO.BIN"] = s9auto
    mem = a64sim.Memory()
    wrapper = open(os.path.join(bootrehearsal.ARCHIVE_CARD, "fw21-wrapper.bin"), "rb").read()
    loader = open(os.path.join(bootrehearsal.ARCHIVE_CARD, "fw21-loader.bin"), "rb").read()
    alloc_base = 0x11F200000
    mem.write_bytes(bootrehearsal.WRAPPER, wrapper)
    mem.write_bytes(bootrehearsal.LOADER, loader)
    mem.write_bytes(alloc_base, bytes(0x800))
    mem.write_bytes(alloc_base + 0x10, s9auto[0x10:])
    mem.write(pr8.POINTER_SLOT, 8, core.POINTER_STOCK_WORD)
    words = _warm_words(h_old)
    words.update({pr8t.P07_KEEP_SITE: pr8t.P07_KEEP_STOCK,
                  pr8.P06_SECOND_SITE: pr8t._encode_branch(pr8.P06_SECOND_SITE, h_old + 0x1E48, False),
                  pr8t.P09_ANCHOR_0: 0xA9BD53F3, pr8t.P09_ANCHOR_1: 0xA9015BF5,
                  v3w.GYRA_SCHED_SITE: 0})
    for addr, val in words.items():
        mem.write(addr, 4, val)

    st: Dict[str, Any] = {"cursor": heap, "mpls": {}, "next": 0x10, "tasks": {}, "raw": 0x209,
                          "last": None, "fb_bases": [], "ext": False}
    rows: List[Dict[str, Any]] = [{"address": bootrehearsal.HOOK_SITE, "mnemonic": "bl",
                                   "op_str": f"#0x{bootrehearsal.WRAPPER:X}"}]
    rows += card.disassemble(wrapper, base=bootrehearsal.WRAPPER)
    rows += card.disassemble(loader, base=bootrehearsal.LOADER)
    rows += card.disassemble(s9auto[0x10:], base=alloc_base + 0x10)
    rows += card.disassemble(files["S9CORE.BIN"][0x40:], base=expect_h + 0x40)
    m = bootrehearsal.RehearsalMachine(rows, mem)
    m.regs[31] = m.regs[29] = bootrehearsal.STACK_TOP

    def _read(mm):
        data = files.get(bootrehearsal._basename(bootrehearsal._cstr(mm.mem, mm.get(0))))
        if data is None:
            return 0xFFFFFFFFFFFFFFFF
        chunk = data[:mm.get(2) & 0xFFFFFFFF]
        mm.mem.write_bytes(mm.get(1), chunk)
        return len(chunk)

    def _cre(mm):
        hid = st["next"]
        st["next"] += 1
        st["mpls"][hid] = None
        return hid

    def _get(mm):
        hid, size = mm.get(0) & 0xFFFFFFFF, mm.get(1) & 0xFFFFFFFF
        if hid not in st["mpls"]:
            return 0xFFFFFFFF
        base = (st["cursor"] + 0xFFF) & ~0xFFF
        st["cursor"] = (base + size + 0xFFF) & ~0xFFF
        st["mpls"][hid] = (base, size)
        st["last"] = (hid, base)
        if size != pr8.POOL_REQ_SIZE:
            st["fb_bases"].append(base)
        mm.mem.write(mm.get(2), 8, base)
        return 0

    def _del(mm):
        hid = mm.get(0) & 0xFFFFFFFF
        st["mpls"].pop(hid, None)
        if st["last"] and st["last"][0] == hid:  # freed top block is handed out again
            st["cursor"] = st["last"][1]
        return 0

    def _ref(mm):
        t = st["tasks"].get(mm.get(0) & 0xFFFFFFFF)
        if t is None:
            return 0xFFFFFFE5
        mm.mem.write(mm.get(1) + 8, 4, t["prio"])
        return 0

    def _cre_tsk(mm):
        ctsk = mm.get(0)
        raw = st["raw"]
        st["raw"] += 1
        st["tasks"][0x01000000 | raw] = {"exinf": mm.mem.read(ctsk + 8, 8),
                                         "entry": mm.mem.read(ctsk + 0x10, 8),
                                         "prio": mm.mem.read(ctsk + 0x18, 4)}
        mm.mem.write(pr8t.TK_HANDLE_TBL + raw * 0x18, 4, 0x01000000 | raw)
        return raw

    def _ext(mm):
        st["ext"] = True
        mm.halt = {"status": "worker_ext_tsk"}
        return 0

    for addr, name, fn in (
        (bootrehearsal.CARD_INIT, "CARD_INIT", lambda mm: 1),
        (bootrehearsal.CARD_READ, "CARD_READ", _read),
        (pr8t.CARD_WRITE, "CARD_WRITE", lambda mm: mm.get(2) & 0xFFFFFFFF),
        (0x11CB23F70, "FILE_OPEN", lambda mm: 0),
        (0x11CB23F30, "FILE_CLOSE", lambda mm: 0),
        (bootrehearsal.PRINTF, "PRINTF", lambda mm: 0),
        (bootrehearsal.ALLOC, "ALLOC", lambda mm: alloc_base),
        (bootrehearsal.FREE, "FREE", lambda mm: 0),
        (bootrehearsal.ORIGINAL_ENTRY, "ORIGINAL_ENTRY", lambda mm: 0),
        (pr8.CRE_MPL, "CRE_MPL", _cre),
        (pr8.GET_MPL, "GET_MPL", _get),
        (pr8.DEL_MPL, "DEL_MPL", _del),
        (pr8.REF_TSK, "REF_TSK", _ref),
        (pr8t.TK_GET_TID, "TK_GET_TID", lambda mm: 0x01000010),
        (pr8t.TK_CRE_TSK, "TK_CRE_TSK", _cre_tsk),
        (pr8t.TK_STA_TSK, "TK_STA_TSK", lambda mm: 0),
        (pr8t.TK_DLY_TSK, "TK_DLY_TSK", lambda mm: 0),
        (pr8t.TK_EXT_TSK, "TK_EXT_TSK", _ext),
        (pr8t.P06_CACHE_SYNC, "P06_CACHE_SYNC", lambda mm: 0),
    ):
        m.add_hook(addr, name, fn, assumed=True)

    status = m.run_from(bootrehearsal.HOOK_SITE, limit=1500000)
    assert status == "tail_jump", m.halt
    assert len(st["tasks"]) == 1, st["tasks"]
    task = next(iter(st["tasks"].values()))
    assert task["entry"] == expect_h + 0x44 and task["exinf"] == expect_h + 0x10000, task
    m.halt = None
    m.regs[0] = task["exinf"]
    m.regs[31] = m.regs[29] = bootrehearsal.STACK_TOP - 0x40000
    m.regs[30] = 0x100000000
    m.run_from(task["entry"], limit=2500000)
    cb = expect_h + 0x10000
    return {
        "stage": mem.read(cb + 4, 4),
        "status": mem.read(cb + 8, 4),
        "key": mem.read(KEY_SITE, 4),
        "ext": st["ext"],
        "fb_bases": st["fb_bases"],
        "pools": {hid: v for hid, v in st["mpls"].items() if v},
    }


def test_09_real_v110_core_warm_reboot() -> None:
    for lang in ZIPS:
        for heap in (H, H_SHIFT):
            out = _real_warm(_combined(), lang, H, heap, expect_h=heap)
            label = f"combined {lang} heap={heap:#x}"
            assert out["stage"] == 0x0E and not out["ext"], (label, out)
            assert out["status"] == pr8.S9CORE_ST_OK, (label, out)
            assert out["key"] == pr8t._encode_branch(KEY_SITE, heap + V110_CORE_KEY_OFF, True), (label, out)
            assert out["fb_bases"] == [heap + pr8.POOL_REQ_SIZE], (label, out)
        # Shipped loader: the issue #14 failure exactly as seen on the camera
        bug = _real_warm(_shipped(), lang, H, H, expect_h=H)
        assert bug["fb_bases"] == [H] * 10, ("shipped", lang, bug["fb_bases"][:12])
        assert bug["stage"] == 0x14 and bug["status"] == 0x53396F17 and bug["ext"], ("shipped", lang, bug)
        assert bug["key"] == KEY_STOCK, ("shipped: key hook should be uninstalled", lang, bug)
        print(f"  [PASS] test_09_real_v110_core_warm_reboot [{lang}] (combined: stage 0x0E, FB at "
              "H+0x50000; shipped: 10 FB tries at stale H -> 0x53396F17, key hook removed)")


TESTS = [
    test_01_static,
    test_02_cold_boot_matches_shipped,
    test_03_gyra_guards,
    test_04_warm_reboot_same_and_shifted,
    test_05_warm_reboot_gyra_hook_survived,
    test_06_live_reentry,
    test_07_recycled_tid_and_exited_stages,
    test_08_error_paths,
    test_09_real_v110_core_warm_reboot,
]


def main() -> int:
    print(f"Running {len(TESTS)} v1.1.0 warm-boot S9AUTO.BIN rehearsal tests...")
    for fn in TESTS:
        fn()
    print(f"ALL {len(TESTS)}/{len(TESTS)} TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
