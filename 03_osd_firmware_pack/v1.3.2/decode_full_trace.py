# -*- coding: utf-8 -*-
"""Decoder for S9TRACE.BIN (multi-boot S9T1 chunked full forensic trace)
and legacy S9LOG.BIN (S9LG 256-entry ring, including c6_layer0_diag 0x50..0x59).

Pure Python 3 standard library only.
"""
from __future__ import annotations
from collections import Counter, defaultdict
import struct
import sys
from pathlib import Path

TR_CHUNK_MAGIC = b"S9T1"
LG_MAGIC = b"S9LG"

BUILD_TAGS = {
    0x01320701: "v1.3.2 c7_full_trace CN",
    0x01320702: "v1.3.2 c7_full_trace EN",
}

LEGACY_TRIG_NAMES = {
    1: "STATE_CHG", 2: "POST_PB_1.4s", 3: "MANUAL_DISP", 4: "POST_PB_3.4s", 5: "BOOT_BASE",
}
SNAP_TRIG_NAMES = {
    1: "STATE_CHG", 2: "POST_PB_0.5s", 3: "POST_PB_1.4s", 4: "POST_PB_3.4s",
    5: "MANUAL_DISP", 6: "BOOT_BASE", 7: "PRE_OBS_OPEN", 8: "POST_OBS_OPEN",
    9: "POST_OBS_CLOSE", 10: "WAKE_DROP", 11: "OPEN_FAIL",
}
EV_NAMES = {
    0x01: "BOOT", 0x02: "CFG", 0x05: "BG_SD_CFG", 0x06: "FONT_RETRY", 0x07: "BB_PREV",
    0x20: "WAKE_REQ", 0x21: "OBS_OPEN", 0x22: "OPEN_FAIL", 0x23: "OBS_CLOSE",
    0x24: "HOOK_HEAL", 0x25: "HOOK_FOREIGN", 0x26: "WAKE_DROP", 0x27: "DRAIN_WD",
    0x28: "REQ_WD", 0x29: "HOOK_ALIVE", 0x2A: "WAKE_GATE1", 0x2B: "WAKE_GATE_CHG",
    0x2C: "PLANE_ACT", 0x2D: "WAKE_SNAP", 0x2E: "OSD_GUARD",
    0x30: "PROF_APPLY", 0x31: "PROF_FAIL", 0x40: "REC_KEY", 0x41: "REC_EDGE",
    **{0x50 + j: f"LSNAP_{j}" for j in range(10)},
    0x60: "KH_KEY_EDGE", 0x61: "KH_BYPASS", 0x62: "KH_DBL_EVENT", 0x63: "KH_CHORD_Q1",
    0x64: "KH_DRAIN_BOOT", 0x65: "KH_FIRST_REC",
    0x70: "TR_BOOT_START", 0x71: "TR_BOOT_HW", 0x72: "TR_BOOT_CFG",
    0x73: "TR_BOOT_SUBSYS", 0x74: "TR_ENTRY_REENTER", 0x75: "TR_P07_FAIL",
    0x80: "WAKE_PLANE_STALL", 0x81: "WAKE_PLANE_END_RC", 0x82: "OPEN_STEP_FAIL",
    0x83: "RESTORE_DETAIL", 0x84: "R3_EVENT", 0x85: "MENU_ACTION", 0x86: "WORKER_HB",
    0xD0: "BOOT_STEP", 0xD1: "D1_OSD_FAIL", 0xD2: "D2_DEGRADE", 0xD3: "D3_HOOK_FIRST",
    0xD4: "D4_Q_BYPASS", 0xD5: "D5_ALLOC_RAW", 0xD6: "D6_ALLOC_ALIGNED",
    0xD7: "D7_ALLOC_H", 0xD8: "D8_ALLOC_CTX", 0xD9: "D9_PREOSD_RC",
}
SUBSYS_NAMES = {1: "GYRO", 2: "FONT", 3: "SDFIX", 4: "CARRIER", 5: "REPLAY"}
ENTRY_KINDS = {1: "FRESH", 2: "ALREADY_ALIVE", 3: "ALREADY_STALE"}
DBL_KINDS = {1: "ARM", 2: "HIT", 3: "CANCEL_OTHER_KEY", 4: "SWALLOW_REQ_BUSY", 5: "SKIP_OPEN", 6: "EXPIRED"}
CHORD_KINDS = {
    1: "W0_SKEW_ARM", 2: "W0_SKEW_CLR_OTHER", 3: "W0_HIT_OVERLAP", 4: "W0_HIT_SKEW",
    5: "W0_ARMED2_SWALLOW", 6: "W1_HIT", 7: "W1_ARMED2_SWALLOW", 8: "W0_SKEW_EXPIRED",
}
DRAIN_KINDS = {1: "DRAIN_SWALLOW_WAKEKEY", 2: "DRAIN_CLEARED", 3: "BOOT_LATCH", 4: "OPEN_SWALLOW_WAKEKEY"}
STALL_REASONS = {
    1: "LIVEVIEW_NOT_OK", 2: "REC_FLAG_NZ", 3: "HELD_REC_OR_SHUTTER",
    4: "PLANE_CH_NOT_IDLE6", 5: "AC28_NZ", 6: "AC45_NZ", 7: "AC30_NE_15",
    8: "TIER1_AC40_42_43_NZ", 9: "RECHECK_HDR_NZ", 10: "RECHECK_CH0_NE_6",
}
OPEN_FAIL_STEPS = {
    1: "R3_GATE", 2: "DISPLAY_GATE", 3: "LIVEVIEW_GATE", 4: "GET_ATTR",
    5: "P07_MISMATCH", 6: "LAYER_ENABLE", 7: "LAYER_CONFIG",
    8: "SET_ATTR_0A", 9: "SET_ATTR_09",
}
R3_KINDS = {1: "STATE_CHG", 2: "TRIP", 3: "DENY", 4: "TRIP_FAILOPEN"}
KEY_B0_BITS = [
    (0x0001, "LEFT"), (0x0002, "RIGHT"), (0x0004, "UP"), (0x0008, "DOWN"),
    (0x0010, "SET"), (0x0020, "PLAY"), (0x0040, "DISP"), (0x0080, "BACK"),
    (0x0100, "SHUTTER_H"), (0x0200, "SHUTTER_F"), (0x0400, "AFON"), (0x0800, "REC"),
    (0x2000, "Q"), (0x04000000, "DIAL_L"), (0x08000000, "DIAL_R"),
]


def fmt_keys(mask: int) -> str:
    if mask == 0:
        return "none"
    names = [n for b, n in KEY_B0_BITS if mask & b]
    known = sum(b for b, _ in KEY_B0_BITS)
    rem = mask & ~known
    if rem:
        names.append(f"0x{rem:x}")
    return "|".join(names)


def fmt_flags(fl: int) -> str:
    parts = []
    if fl & 1:
        parts.append("OPEN")
    if fl & 2:
        parts.append("DRN")
    ho = (fl >> 2) & 3
    if ho != 1:
        parts.append(f"HO={ho}")
    ar = (fl >> 4) & 3
    if ar != 1:
        parts.append(f"AR={ar}")
    if fl & 0x40:
        parts.append("REC")
    if fl & 0x80:
        parts.append("ACT")
    return ",".join(parts) if parts else "-"


def fmt_ts(ts: int, t0: int | None, prev: int | None) -> str:
    if t0 is None:
        return f"t={ts:10d}"
    rdiff = (ts - t0) & 0xFFFFFFFF
    if rdiff >= 0x80000000:
        rdiff -= 0x100000000
    rel_s = rdiff / 10000.0
    sign = "+" if rel_s >= 0 else "-"
    if prev is None:
        return f"{sign}{abs(rel_s):8.4f}s"
    diff = (ts - prev) & 0xFFFFFFFF
    if diff >= 0x80000000:
        diff -= 0x100000000
    dt_ms = diff / 10.0
    return f"{sign}{abs(rel_s):8.4f}s (Δ{dt_ms:7.1f}ms)"


def decode_detail(ev: int, a0: int, a1: int, a2: int) -> str:
    if ev == 0x60:
        is_rel = a0 & 1
        is_prs = (a0 >> 1) & 1
        sk = (a0 >> 2) & 1
        db = (a0 >> 3) & 1
        ar = (a0 >> 4) & 3
        rq = (a0 >> 6) & 1
        dr = (a0 >> 7) & 1
        op = (a0 >> 8) & 1
        in_d = (a0 >> 9) & 1
        ho = (a0 >> 10) & 3
        wk = (a0 >> 12) & 3
        kind = "PRS+REL" if (is_prs and is_rel) else ("PRS" if is_prs else "REL")
        return (
            f"{kind} {fmt_keys(a1)} held=[{fmt_keys(a2)}] "
            f"wk={wk} ho={ho} init={in_d} op={op} dr={dr} rq={rq} ar={ar} db={db} sk={sk}"
        )
    if ev == 0x61:
        ui0 = a2 & 0xF
        ui10 = (a2 >> 4) & 0xF
        ui1c = (a2 >> 8) & 0xF
        rec = (a2 >> 12) & 1
        in_d = (a2 >> 13) & 1
        op = (a2 >> 14) & 1
        dr = (a2 >> 15) & 1
        rq = (a2 >> 16) & 3
        ar = (a2 >> 18) & 3
        wk = (a2 >> 20) & 3
        db = (a2 >> 22) & 1
        sk = (a2 >> 23) & 1
        pl0 = (a2 >> 24) & 0xF
        ls0 = (a2 >> 28) & 0xF
        reasons = []
        if rec:
            reasons.append("REC=1")
        if a1:
            reasons.append(f"BUSY=0x{a1:x}")
        if ui0 != 1:
            reasons.append(f"ui0={ui0}")
        if ui10 != 1:
            reasons.append(f"ui10={ui10}")
        if ui1c != 0:
            reasons.append(f"ui1c={ui1c}")
        if not in_d:
            reasons.append("INIT=0")
        rs = ",".join(reasons) if reasons else "UNKNOWN"
        return (
            f"blocker=[{rs}] C512=0x{a0:04x} ui=({ui0},{ui10},{ui1c}) "
            f"pl0={pl0} ls0={ls0} wk={wk} op={op} dr={dr} rq={rq} ar={ar} db={db} sk={sk}"
        )
    if ev == 0x62:
        kn = DBL_KINDS.get(a0, str(a0))
        if a0 == 3:
            prev_t = a2 & 0xFFFF
            wk = (a2 >> 16) & 0xFF
            ar = (a2 >> 24) & 0xFF
            return f"{kn} key=[{fmt_keys(a1)}] prev_ticks={prev_t} wk={wk} ar={ar}"
        return f"{kn} a1=0x{a1:x} a2=0x{a2:x}"
    if ev == 0x63:
        kn = CHORD_KINDS.get(a0, str(a0))
        return f"{kn} edge=[{fmt_keys(a1)}] held=[{fmt_keys(a2)}]"
    if ev == 0x64:
        kn = DRAIN_KINDS.get(a0, str(a0))
        return f"{kn} a1=0x{a1:08x} a2=0x{a2:08x}"
    if ev == 0x65:
        if a0 == 1:
            return f"HOOK_FIRST calls={a1} C512=0x{a2&0xFFFF:04x} busy=0x{(a2>>16)&0xFFFF:04x}"
        return f"REC_KEY_RISE qual=0x{a1&0xFFFF:04x} carrier=0x{(a1>>16)&0xFFFF:04x} active=0x{a2:x}"
    if ev == 0x70:
        lang = {1: "CN", 2: "EN"}.get((a0 >> 12) & 0xF, str((a0 >> 12) & 0xF))
        return f"lang={lang} phase={a0&0xFF} H_lo=0x{a1:08x} build=0x{a2:08x} ({BUILD_TAGS.get(a2, 'unknown')})"
    if ev in (0x71, 0x75):
        return f"p07_retries={a0} P07=0x{a1:08x} KEY_SCAN_CALL=0x{a2:08x}"
    if ev == 0x72:
        return f"src={a0>>8} wake_key={a0&0xFF} mode=0x{a1&0xFFFF:04x} ext=0x{(a1>>16)&0xFFFF:04x} mask=0x{a2:08x}"
    if ev == 0x73:
        sn = SUBSYS_NAMES.get(a0, str(a0))
        return f"{sn} status=0x{a1:08x} detail=0x{a2:08x}"
    if ev == 0x74:
        return f"kind={ENTRY_KINDS.get(a0, str(a0))} count={a1} H_lo=0x{a2:08x}"
    if ev == 0x80:
        sr = a0 & 0xFF
        wt = (a0 >> 8) & 0xFF
        ch = [(a1 >> (i * 4)) & 0xF for i in range(4)]
        pn = [(a1 >> (16 + i)) & 1 for i in range(4)]
        ac30 = (a1 >> 20) & 0xF
        ac28 = (a1 >> 24) & 1
        ac45 = (a1 >> 25) & 1
        ac40 = (a1 >> 26) & 1
        ac42 = (a1 >> 27) & 1
        ac43 = (a1 >> 28) & 1
        c512 = a2 & 0xFFFF
        ui = ((a2 >> 16) & 0xF, (a2 >> 20) & 0xF, (a2 >> 24) & 0xF)
        bz = (a2 >> 28) & 1
        return (
            f"reason={STALL_REASONS.get(sr, sr)} wait={wt} ch={ch} pnd={pn} "
            f"ac30=0x{ac30:x} ac28={ac28} ac45={ac45} ac40/42/43={ac40}/{ac42}/{ac43} "
            f"C512=0x{c512:04x} ui={ui} busy={bz}"
        )
    if ev == 0x81:
        tier = a0 & 0xFF
        wt = (a0 >> 8) & 0xFF
        rcs = [(a1 >> (8 * i)) & 0xFF for i in range(4)]
        aft = [(a2 >> (8 * i)) & 0xFF for i in range(4)]
        return f"tier={tier} wait={wt} rc={rcs} ch_after={aft}"
    if ev == 0x82:
        st = a0 & 0xFF
        ai = (a0 >> 8) & 0xFF
        sok = a2 & 0xF
        p7 = (a2 >> 4) & 0xF
        pl0 = (a2 >> 8) & 0xF
        ls0 = (a2 >> 12) & 0xF
        c512 = (a2 >> 16) & 0xFFFF
        return (
            f"step={OPEN_FAIL_STEPS.get(st, st)} attr=0x{ai:02x} rc=0x{a1:08x} "
            f"saved={sok} p07p={p7} pl0={pl0} ls0={ls0} C512=0x{c512:04x}"
        )
    if ev == 0x83:
        cr = a0 & 0xFF
        fm = (a0 >> 8) & 0xFF
        bits = [n for b, n in ((1, "dis"), (2, "set09"), (4, "set0A"), (8, "verL0"), (16, "verL1")) if fm & b]
        l0_09, l1_09, l0_0a, l1_0a = (a2 >> 0) & 0xFF, (a2 >> 8) & 0xFF, (a2 >> 16) & 0xFF, (a2 >> 24) & 0xFF
        return (
            f"close_reason={cr} fail_mask=0x{fm:02x}({','.join(bits) if bits else 'OK'}) "
            f"err=0x{a1:x} 09={l0_09:02x}/{l1_09:02x} 0A={l0_0a:02x}/{l1_0a:02x}"
        )
    if ev == 0x84:
        kd = (a0 >> 8) & 0xFF
        st = a0 & 0xFF
        return (
            f"{R3_KINDS.get(kd, kd)} state={st} reason=0x{a1:x} "
            f"trip={a2&0xFF} trip_cnt={(a2>>8)&0xFF} open={(a2>>16)&0xFF} deny={(a2>>24)&0xFF}"
        )
    if ev == 0x85:
        ek = (a0 >> 8) & 0xFF
        cur = a0 & 0xFF
        en = {4: "SET", 7: "CLOSE"}.get(ek, str(ek))
        return f"{en} cur/rsn={cur} mode=0x{a1&0xFFFF:04x} ext=0x{(a1>>16)&0xFFFF:04x} mask=0x{a2:08x}"
    if ev == 0x86:
        ui = (a2 & 0xF, (a2 >> 4) & 0xF, (a2 >> 8) & 0xF)
        bz = (a2 >> 12) & 1
        pl0 = (a2 >> 13) & 0xF
        e00 = (a2 >> 17) & 0x3F
        df0 = (a2 >> 23) & 0x1F
        rec = (a2 >> 28) & 1
        ho = (a2 >> 29) & 3
        eq = (a2 >> 31) & 1
        return (
            f"C512=0x{a0:04x} hook_calls={a1} ui={ui} busy={bz} pl0={pl0} "
            f"e00=0x{e00:02x} df0=0x{df0:02x} rec={rec} ho={ho} L0==L1:{eq}"
        )
    return f"a0=0x{a0:04x} a1=0x{a1:08x}" + (f" a2=0x{a2:08x}" if a2 else "")


def format_snap90(block):
    r0, r1, r2, r3, r4, r5 = block
    c512 = r0[2]
    f0, f0b = r0[3], r0[4]
    trig = f0 & 0xF
    busy = (f0 >> 4) & 0xF
    ui = ((f0 >> 8) & 0xF, (f0 >> 12) & 0xF, (f0 >> 16) & 0xF)
    ls0 = (f0 >> 20) & 0xF
    v3fac = (f0 >> 24) & 3
    g2 = (f0 >> 26) & 1
    is20 = (f0 >> 27) & 1
    p07 = (f0 >> 28) & 1
    rec = (f0 >> 29) & 1
    eq = (f0 >> 30) & 1
    g1 = (f0 >> 31) & 1
    sm = (f0b & 0xFF, (f0b >> 8) & 0xFF, (f0b >> 16) & 0xFF)
    ocnt = (f0b >> 24) & 0xFF

    comb0, comb1 = r1[2] & 0xFF, (r1[2] >> 8) & 0xFF
    de0, df0, e00, v3030 = r1[3] & 0xFF, (r1[3] >> 8) & 0xFF, (r1[3] >> 16) & 0xFF, (r1[3] >> 24) & 0xFF
    p = r1[4]
    ch = [(p >> (4 * i)) & 0xF for i in range(4)]
    pn = [(p >> (16 + i)) & 1 for i in range(4)]
    ac30 = (p >> 20) & 0xF
    ac28 = (p >> 24) & 1
    ac45 = (p >> 25) & 1
    ac40, ac42, ac43 = (p >> 26) & 1, (p >> 27) & 1, (p >> 28) & 1
    r3_trip = (p >> 29) & 1
    ho = (p >> 30) & 3

    l0 = bytearray(21)
    struct.pack_into("<II", l0, 0, r2[3], r2[4])
    struct.pack_into("<II", l0, 8, r3[3], r3[4])
    l0[16] = r2[2] & 0xFF
    l0[17] = (r2[2] >> 8) & 0xFF
    l0[18] = r3[2] & 0xFF
    l0[19] = (r3[2] >> 8) & 0xFF
    l0[20] = r4[2] & 0xFF
    l1_20 = (r4[2] >> 8) & 0xFF
    l1_09 = r4[3] & 0xFF
    l1_0a = (r4[3] >> 8) & 0xFF
    l1_10 = (r4[3] >> 16) & 0xFF
    l1_12 = (r4[3] >> 24) & 0xFF
    diff_mask = r4[4]
    diff_idxs = [i for i in range(21) if diff_mask & (1 << i)]

    wk = (r5[2] >> 8) & 3
    ar = (r5[2] >> 10) & 3
    op = (r5[2] >> 12) & 1
    dr = (r5[2] >> 13) & 1
    rq = (r5[2] >> 14) & 1
    in_d = (r5[2] >> 15) & 1
    v9 = [
        (r5[3] >> 0) & 0xFF, (r5[3] >> 8) & 0xFF, (r5[3] >> 16) & 0xFF, (r5[3] >> 24) & 0xFF,
        (r5[4] >> 0) & 0xFF, (r5[4] >> 8) & 0xFF, (r5[4] >> 16) & 0xFF, (r5[4] >> 24) & 0xFF,
        r5[2] & 0xFF,
    ]
    lines = [
        f"SNAP({SNAP_TRIG_NAMES.get(trig, trig)}) obs_opens={ocnt} ho={ho} r3_trip={r3_trip} wk={wk} ar={ar} op={op} dr={dr} rq={rq} init={in_d}",
        f"      UI: C512=0x{c512:04x} busy={busy} state={ui} rec={rec} ISP_SM={sm}",
        f"      AVIO: comb=(0x{comb0:02x},0x{comb1:02x}) de0=0x{de0:02x} df0=0x{df0:02x} e00=0x{e00:02x} ch={ch} pnd={pn} ac30=0x{ac30:x} ac28/45/40/42/43={ac28}/{ac45}/{ac40}/{ac42}/{ac43}",
        f"      GFX/L0: ls0={ls0} 3FAC={v3fac} 3030=0x{v3030:02x}(is20={is20}) g1={g1} g2={g2} p07_stock={p07} L0==L1:{eq} diffs={diff_idxs} L1[09,0A,10,12,14]=({l1_09:02x},{l1_0a:02x},{l1_10:02x},{l1_12:02x},{l1_20:02x})",
        f"      L0[00..20]: {l0.hex()}",
        f"      drv_v9[0..8]: {' '.join(f'{x:02x}' for x in v9)}",
    ]
    return "\n".join(lines), diff_idxs


def format_legacy_snap50(block: list[tuple[int, int, int, int]], prefix: str) -> list[str]:
    """Format a 10-entry legacy 0x50..0x59 snapshot; items are (ev, fl, a0, a1)."""
    s50, s51, s52 = block[0], block[1], block[2]
    fl = s50[1]
    c512, f50 = s50[2], s50[3]
    trig = f50 & 0xF
    busy = (f50 >> 4) & 0xF
    ui = ((f50 >> 8) & 0xF, (f50 >> 12) & 0xF, (f50 >> 16) & 0xF)
    ls0 = (f50 >> 20) & 0xF
    v3fac = (f50 >> 24) & 3
    g2, is20, p07, rec, eq, g1 = (f50 >> 26) & 1, (f50 >> 27) & 1, (f50 >> 28) & 1, (f50 >> 29) & 1, (f50 >> 30) & 1, (f50 >> 31) & 1
    c0, c1, f51 = s51[2] & 0xFF, (s51[2] >> 8) & 0xFF, s51[3]
    de0, df0, e00, pl0 = f51 & 0xFF, (f51 >> 8) & 0xFF, (f51 >> 16) & 0xFF, (f51 >> 24) & 0xF
    pnd, ac28, ac45, ac30_f = (f51 >> 28) & 1, (f51 >> 29) & 1, (f51 >> 30) & 1, (f51 >> 31) & 1
    sm_cur, sm_nxt, f52 = s52[2] & 0xFF, (s52[2] >> 8) & 0xFF, s52[3]
    sm_req, ac30, v3030, opencnt = f52 & 0xFF, (f52 >> 8) & 0xFF, (f52 >> 16) & 0xFF, (f52 >> 24) & 0xFF
    l0 = bytearray(21)
    for j in range(5):
        struct.pack_into("<I", l0, j * 4, block[3 + j][3])
    l0[20] = block[3][2] & 0xFF
    v9 = [
        (block[8][3] >> 0) & 0xFF, (block[8][3] >> 8) & 0xFF,
        (block[8][3] >> 16) & 0xFF, (block[8][3] >> 24) & 0xFF,
        (block[9][3] >> 0) & 0xFF, (block[9][3] >> 8) & 0xFF,
        (block[9][3] >> 16) & 0xFF, (block[9][3] >> 24) & 0xFF,
        block[8][2] & 0xFF,
    ]
    return [
        f"{prefix}SNAP({LEGACY_TRIG_NAMES.get(trig, trig)}) t={block[9][2]} obs_opens={opencnt} fl={fl:#04x}",
        f"      UI: C512={c512:#06x} busy={busy} state={ui} rec={rec} ISP_SM=({sm_cur},{sm_nxt},{sm_req})",
        f"      AVIO: comb=({c0:#04x},{c1:#04x}) de0={de0:#04x} df0={df0:#04x} e00={e00:#04x} plane0={pl0} pend={pnd} sync(cb={ac28},fl={ac45},ac30={ac30:#x}/all4={ac30_f})",
        f"      GFX/L0: ls0={ls0} 3FAC={v3fac} 3030={v3030:#04x}(is20={is20}) g1={g1} g2={g2} p07_stock={p07} L0==L1:{eq}",
        f"      L0[00..20]: {l0.hex()}",
        f"      drv_v9[0..8]: {' '.join(f'{x:02x}' for x in v9)}",
    ]


def decode_trace(buf: bytes) -> tuple[str, dict]:
    off = 0
    sessions = defaultdict(list)
    session_meta = {}
    bad_chunks = 0
    trailing_bytes = 0
    total_chunks = 0
    while off < len(buf):
        if off + 32 > len(buf):
            trailing_bytes = len(buf) - off
            break
        magic, ver, rec_cnt, boot_id, seq_start, dropped, ts_flush, build_tag, chunk_xor = struct.unpack_from(
            "<4sHHIIIIII", buf, off
        )
        if magic != TR_CHUNK_MAGIC or ver != 1 or not (1 <= rec_cnt <= 128):
            bad_chunks += 1
            break
        clen = 32 + rec_cnt * 16
        if off + clen > len(buf):
            trailing_bytes = len(buf) - off
            break
        # Verify chunk XOR
        xor_acc = 0
        for woff in range(0, clen, 4):
            if woff == 0x1C:
                continue
            xor_acc ^= struct.unpack_from("<I", buf, off + woff)[0]
        if xor_acc != chunk_xor:
            bad_chunks += 1
            break
        total_chunks += 1
        meta = session_meta.setdefault(boot_id, {"build_tag": build_tag, "chunks": 0, "max_dropped": 0})
        meta["chunks"] += 1
        meta["max_dropped"] = max(meta["max_dropped"], dropped)
        for k in range(rec_cnt):
            ev, fl, a0, ts, a1, a2 = struct.unpack_from("<BBHIII", buf, off + 32 + k * 16)
            sessions[boot_id].append((seq_start + k, ev, fl, a0, ts, a1, a2))
        off += clen

    out = [
        f"S9TRACE total_bytes={len(buf)} valid_chunks={total_chunks} "
        f"sessions={len(sessions)} bad_chunks={bad_chunks} trailing_partial_bytes={trailing_bytes}"
    ]
    summary = {
        "total_bytes": len(buf),
        "valid_chunks": total_chunks,
        "bad_chunks": bad_chunks,
        "trailing_bytes": trailing_bytes,
        "sessions": {},
    }

    for s_idx, (boot_id, recs) in enumerate(sessions.items(), 1):
        meta = session_meta[boot_id]
        bt = BUILD_TAGS.get(meta["build_tag"], f"0x{meta['build_tag']:08x}")
        out.append("")
        out.append(
            f"=== Session #{s_idx} boot_id=0x{boot_id:08x} ({bt}) "
            f"chunks={meta['chunks']} records={len(recs)} max_dropped={meta['max_dropped']} ==="
        )
        t0 = recs[0][4] if recs else None
        prev_t = None
        counts = Counter()
        bypass_blockers = Counter()
        stall_reasons = Counter()
        open_fails = []
        restore_fails = []
        l0_diffs = 0
        dbl_cancels = 0
        dbl_expires = 0
        r3_trips = 0

        i = 0
        while i < len(recs):
            seq, ev, fl, a0, ts, a1, a2 = recs[i]
            tstr = fmt_ts(ts, t0, prev_t)
            prev_t = ts
            if ev == 0x90 and i + 5 < len(recs) and [recs[i + j][1] for j in range(6)] == list(range(0x90, 0x96)):
                blk = [(r[1], r[2], r[3], r[5], r[6]) for r in recs[i:i + 6]]
                text, diffs = format_snap90(blk)
                if diffs:
                    l0_diffs += 1
                counts["SNAP90"] += 1
                out.append(f"  [{seq:5d}] {tstr} fl={fmt_flags(fl):10s} {text}")
                prev_t = recs[i + 5][4]
                i += 6
                continue
            if ev == 0x50 and i + 9 < len(recs) and [recs[i + j][1] for j in range(10)] == list(range(0x50, 0x5A)):
                trig50 = recs[i][5] & 0xF
                j = i + 10
                while j < len(recs) and j < i + 40 and 0x60 <= recs[j][1] <= 0x65:
                    j += 1
                has_snap90 = (
                    j + 5 < len(recs)
                    and [recs[j + k][1] for k in range(6)] == list(range(0x90, 0x96))
                )
                counts["LEGACY_SNAP50"] += 1
                if has_snap90:
                    out.append(
                        f"  [{seq:5d}..{seq+9:5d}] {tstr} fl={fmt_flags(fl):10s} "
                        f"LEGACY_SNAP50({LEGACY_TRIG_NAMES.get(trig50, trig50)}) [mirrored; see SNAP]"
                    )
                else:
                    blk50 = [(r[1], r[2], r[3], r[5]) for r in recs[i:i + 10]]
                    out.extend(format_legacy_snap50(blk50, f"  [{seq:5d}..{seq+9:5d}] {tstr} "))
                prev_t = recs[i + 9][4]
                i += 10
                continue
            counts[EV_NAMES.get(ev, f"EV_{ev:02X}")] += 1
            if ev == 0x61:
                rec_b = (a2 >> 12) & 1
                ui0 = a2 & 0xF
                ui10 = (a2 >> 4) & 0xF
                ui1c = (a2 >> 8) & 0xF
                in_d = (a2 >> 13) & 1
                if rec_b:
                    bypass_blockers["REC=1"] += 1
                if a1:
                    bypass_blockers[f"BUSY=0x{a1:x}"] += 1
                if ui0 != 1:
                    bypass_blockers[f"ui0={ui0}"] += 1
                if ui10 != 1:
                    bypass_blockers[f"ui10={ui10}"] += 1
                if ui1c != 0:
                    bypass_blockers[f"ui1c={ui1c}"] += 1
                if not in_d:
                    bypass_blockers["INIT=0"] += 1
            elif ev == 0x62:
                if a0 == 3:
                    dbl_cancels += 1
                elif a0 == 6:
                    dbl_expires += 1
            elif ev == 0x80:
                stall_reasons[STALL_REASONS.get(a0 & 0xFF, str(a0 & 0xFF))] += 1
            elif ev == 0x82:
                open_fails.append(f"{OPEN_FAIL_STEPS.get(a0 & 0xFF, a0 & 0xFF)}:0x{a1:x}")
            elif ev == 0x83 and ((a0 >> 8) & 0xFF) != 0:
                restore_fails.append(f"mask=0x{(a0>>8)&0xFF:02x}/err=0x{a1:x}")
            elif ev == 0x84 and ((a0 >> 8) & 0xFF) == 2:
                r3_trips += 1
            name = EV_NAMES.get(ev, f"EV_{ev:02X}")
            detail = decode_detail(ev, a0, a1, a2)
            out.append(f"  [{seq:5d}] {tstr} fl={fmt_flags(fl):10s} {name:18s} {detail}")
            i += 1

        top_byp = bypass_blockers.most_common(3)
        s_sum = {
            "records": len(recs),
            "dropped": meta["max_dropped"],
            "wake_reqs": counts["WAKE_REQ"],
            "obs_opens": counts["OBS_OPEN"],
            "wake_drops": counts["WAKE_DROP"],
            "dbl_cancels": dbl_cancels,
            "dbl_expires": dbl_expires,
            "kh_bypasses": counts["KH_BYPASS"],
            "top_bypass_blockers": top_byp,
            "plane_stalls": dict(stall_reasons),
            "open_fails": open_fails,
            "restore_fails": restore_fails,
            "snaps_with_l0_ne_l1": l0_diffs,
            "r3_trips": r3_trips,
        }
        summary["sessions"][f"0x{boot_id:08x}"] = s_sum
        out.append(f"  --- Summary Session #{s_idx} ---")
        out.append(
            f"  wake_reqs={s_sum['wake_reqs']} obs_opens={s_sum['obs_opens']} wake_drops={s_sum['wake_drops']} "
            f"dbl_cancels={dbl_cancels} dbl_expires={dbl_expires} dropped={meta['max_dropped']}"
        )
        out.append(
            f"  kh_bypasses={s_sum['kh_bypasses']} top_blockers={top_byp} "
            f"stalls={dict(stall_reasons)}"
        )
        out.append(
            f"  open_fails={open_fails} restore_fails={restore_fails} "
            f"snaps_L0!=L1={l0_diffs} r3_trips={r3_trips}"
        )
    return "\n".join(out), summary


def decode_legacy_s9log(buf: bytes) -> str:
    magic, ver, cap, widx, boot_cnt = struct.unpack_from("<4sHHII", buf, 0)
    out = [f"S9LOG magic={magic!r} ver={ver} cap={cap} widx={widx} boot_cnt={boot_cnt}"]
    n = min(widx, cap if cap else 256)
    entries = []
    start = widx - n
    for k in range(n):
        idx = (start + k) & 0xFF
        ev, fl, a0, a1 = struct.unpack_from("<BBHI", buf, 16 + idx * 8)
        entries.append((start + k, ev, fl, a0, a1))
    i = 0
    while i < len(entries):
        seq, ev, fl, a0, a1 = entries[i]
        if ev == 0x50 and i + 9 < len(entries) and [entries[i + j][1] for j in range(10)] == list(range(0x50, 0x5A)):
            blk50 = [(r[1], r[2], r[3], r[4]) for r in entries[i:i + 10]]
            out.extend(format_legacy_snap50(blk50, f"  [{seq:3d}..{seq+9:3d}] "))
            i += 10
            continue
        name = EV_NAMES.get(ev, f"EV_{ev:02X}")
        out.append(f"  [{seq:3d}] {name:13s} (0x{ev:02x}) fl=0x{fl:02x} a0=0x{a0:04x} a1=0x{a1:08x}")
        i += 1
    return "\n".join(out)


def decode_bytes(buf: bytes) -> str:
    if buf[:4] == TR_CHUNK_MAGIC:
        text, _ = decode_trace(buf)
        return text
    if buf[:4] == LG_MAGIC:
        return decode_legacy_s9log(buf)
    return f"Unknown log magic: {buf[:4]!r} (len={len(buf)})"


def main():
    if len(sys.argv) < 2:
        print("Usage: python decode_full_trace.py <S9TRACE.BIN|S9LOG.BIN>")
        sys.exit(2)
    p = Path(sys.argv[1])
    print(decode_bytes(p.read_bytes()))


if __name__ == "__main__":
    main()
