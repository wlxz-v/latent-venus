# -*- coding: utf-8 -*-
"""Decoder for S9TRACE.BIN (multi-boot S9T1 chunked full forensic trace)
and legacy S9LOG.BIN (S9LG 256-entry ring, including c6_layer0_diag 0x50..0x59).

v1.3.3 upgrades (backward compatible with v1.3.2 S9TRACE.BIN and legacy S9LOG.BIN):
  - H1: Split colliding boot_id sessions (different build_tag, seq reset to 0, or new TR_BOOT_START).
  - H2: Detect & report sequence gaps (and mid-stream overlaps) per session.
  - H3: Resync past corrupt/mid-truncated chunks instead of aborting the whole file.
  - M1: Count ts_regressions / kh_reorders, annotate negative-delta KH records, add --sort-ts.
  - v1.3.3 events: 0x2F L0B0_GUARD_LG, 0x87 L0B0_GUARD, 0x88 TR_SD_ERR, SNAP(12) L0B0_RECOVER.

Pure Python 3 standard library only.
"""
from __future__ import annotations
from collections import Counter
import struct
import sys
from pathlib import Path

TR_CHUNK_MAGIC = b"S9T1"
LG_MAGIC = b"S9LG"

BUILD_TAGS = {
    0x01320701: "v1.3.2 c7_full_trace CN",
    0x01320702: "v1.3.2 c7_full_trace EN",
    0x01330101: "v1.3.3 c1_l0b0_trace CN",
    0x01330102: "v1.3.3 c1_l0b0_trace EN",
    0x01340101: "v1.3.4 c1_warmunhook_l0b0 CN",
    0x01340102: "v1.3.4 c1_warmunhook_l0b0 EN",
    0x01400101: "v1.4.0 c1_single_source CN",
    0x01400102: "v1.4.0 c1_single_source EN",
}

LEGACY_TRIG_NAMES = {
    1: "STATE_CHG", 2: "POST_PB_1.4s", 3: "MANUAL_DISP", 4: "POST_PB_3.4s", 5: "BOOT_BASE",
}
SNAP_TRIG_NAMES = {
    1: "STATE_CHG", 2: "POST_PB_0.5s", 3: "POST_PB_1.4s", 4: "POST_PB_3.4s",
    5: "MANUAL_DISP", 6: "BOOT_BASE", 7: "PRE_OBS_OPEN", 8: "POST_OBS_OPEN",
    9: "POST_OBS_CLOSE", 10: "WAKE_DROP", 11: "OPEN_FAIL", 12: "L0B0_RECOVER",
}
EV_NAMES = {
    0x01: "BOOT", 0x02: "CFG", 0x05: "BG_SD_CFG", 0x06: "FONT_RETRY", 0x07: "BB_PREV",
    0x20: "WAKE_REQ", 0x21: "OBS_OPEN", 0x22: "OPEN_FAIL", 0x23: "OBS_CLOSE",
    0x24: "HOOK_HEAL", 0x25: "HOOK_FOREIGN", 0x26: "WAKE_DROP", 0x27: "DRAIN_WD",
    0x28: "REQ_WD", 0x29: "HOOK_ALIVE", 0x2A: "WAKE_GATE1", 0x2B: "WAKE_GATE_CHG",
    0x2C: "PLANE_ACT", 0x2D: "WAKE_SNAP", 0x2E: "OSD_GUARD", 0x2F: "L0B0_GUARD_LG",
    0x30: "PROF_APPLY", 0x31: "PROF_FAIL", 0x40: "REC_KEY", 0x41: "REC_EDGE",
    **{0x50 + j: f"LSNAP_{j}" for j in range(10)},
    0x60: "KH_KEY_EDGE", 0x61: "KH_BYPASS", 0x62: "KH_DBL_EVENT", 0x63: "KH_CHORD_Q1",
    0x64: "KH_DRAIN_BOOT", 0x65: "KH_FIRST_REC",
    0x70: "TR_BOOT_START", 0x71: "TR_BOOT_HW", 0x72: "TR_BOOT_CFG",
    0x73: "TR_BOOT_SUBSYS", 0x74: "TR_ENTRY_REENTER", 0x75: "TR_P07_FAIL",
    0x80: "WAKE_PLANE_STALL", 0x81: "WAKE_PLANE_END_RC", 0x82: "OPEN_STEP_FAIL",
    0x83: "RESTORE_DETAIL", 0x84: "R3_EVENT", 0x85: "MENU_ACTION", 0x86: "WORKER_HB",
    0x87: "L0B0_GUARD", 0x88: "TR_SD_ERR", 0x89: "TR_SHUTDOWN_UNHOOK",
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


def _ts_diff_signed(ts: int, ref: int) -> int:
    diff = (ts - ref) & 0xFFFFFFFF
    if diff >= 0x80000000:
        diff -= 0x100000000
    return diff


def fmt_ts(ts: int, t0: int | None, prev: int | None) -> str:
    if t0 is None:
        return f"t={ts:10d}"
    rdiff = _ts_diff_signed(ts, t0)
    rel_s = rdiff / 10000.0
    sign = "+" if rel_s >= 0 else "-"
    if prev is None:
        return f"{sign}{abs(rel_s):8.4f}s"
    dt_ms = _ts_diff_signed(ts, prev) / 10.0
    return f"{sign}{abs(rel_s):8.4f}s (Δ{dt_ms:7.1f}ms)"


def decode_detail(ev: int, a0: int, a1: int, a2: int) -> str:
    if ev == 0x2F:
        cnt = a0 & 0xFF
        post_l0 = (a0 >> 8) & 0xFF
        post_l1 = a1 & 0xFF
        post_comb0 = (a1 >> 8) & 0xFF
        arb_lo16 = (a1 >> 16) & 0xFFFF
        return (
            f"cnt={cnt} post_L0[0]=0x{post_l0:02x} post_L1[0]=0x{post_l1:02x} "
            f"comb0=0x{post_comb0:02x} arb_210_lo16=0x{arb_lo16:04x}"
        )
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
    if ev == 0x89:
        st = "STOCK" if a1 == 0x97FCC734 else "PATCHED"
        return f"hook_on={a0 & 3} KEY_SCAN_CALL=0x{a1:08x} ({st}) busy={a2}"
    if ev == 0x87:
        part = (a0 >> 8) & 0xFF
        if part == 1:
            cnt = a0 & 0xFF
            b978, b979, b97a, b97b = (a2 >> 0) & 0xFF, (a2 >> 8) & 0xFF, (a2 >> 16) & 0xFF, (a2 >> 24) & 0xFF
            return (
                f"part=1 cnt={cnt} arb_210=0x{a1:08x} "
                f"g978_97b=({b978:02x},{b979:02x},{b97a:02x},{b97b:02x})"
            )
        if part == 2:
            post_l0 = a0 & 0xFF
            b2b4, b2b5, b2b6, b1c0 = (a1 >> 0) & 0xFF, (a1 >> 8) & 0xFF, (a1 >> 16) & 0xFF, (a1 >> 24) & 0xFF
            post_l1, post_comb0, post_de0, exp_and = (a2 >> 0) & 0xFF, (a2 >> 8) & 0xFF, (a2 >> 16) & 0xFF, (a2 >> 24) & 0xFF
            return (
                f"part=2 post_L0[0]=0x{post_l0:02x} post_L1[0]=0x{post_l1:02x} "
                f"comb0=0x{post_comb0:02x} de0=0x{post_de0:02x} exp_and=0x{exp_and:02x} "
                f"g2b4_2b6=({b2b4:02x},{b2b5:02x},{b2b6:02x}) g1c0=0x{b1c0:02x}"
            )
        return f"part={part} a0=0x{a0:04x} a1=0x{a1:08x} a2=0x{a2:08x}"
    if ev == 0x88:
        short_writes = a0 & 0xFF
        sd_errs = (a0 >> 8) & 0x7F
        is_short = (a0 >> 15) & 1
        kind = "SHORT_WRITE" if is_short else "ERR"
        return f"{kind} rc=0x{a1:08x} fail_seq={a2} short_writes={short_writes} sd_errs={sd_errs}"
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


def _group_atomic_units(recs: list[tuple]) -> list[list[tuple]]:
    units: list[list[tuple]] = []
    i = 0
    n = len(recs)
    while i < n:
        ev = recs[i][1]
        if ev == 0x90 and i + 5 < n and [recs[i + j][1] for j in range(6)] == list(range(0x90, 0x96)):
            units.append(recs[i:i + 6])
            i += 6
        elif ev == 0x50 and i + 9 < n and [recs[i + j][1] for j in range(10)] == list(range(0x50, 0x5A)):
            units.append(recs[i:i + 10])
            i += 10
        else:
            units.append([recs[i]])
            i += 1
    return units


def decode_trace(buf: bytes, sort_ts: bool = False) -> tuple[str, dict]:
    off = 0
    session_list: list[dict] = []
    active_by_boot: dict[int, dict] = {}
    boot_occ: dict[int, int] = {}
    boot_id_collisions = 0
    bad_chunks = 0
    corrupt_offsets: list[tuple[int, str]] = []
    trailing_bytes = 0
    total_chunks = 0
    n_buf = len(buf)

    while off < n_buf:
        if off + 32 > n_buf:
            trailing_bytes = n_buf - off
            break
        magic, ver, rec_cnt, boot_id, seq_start, dropped, ts_flush, build_tag, chunk_xor = struct.unpack_from(
            "<4sHHIIIIII", buf, off
        )
        hdr_ok = (magic == TR_CHUNK_MAGIC and ver == 1 and 1 <= rec_cnt <= 128)
        if not hdr_ok:
            bad_chunks += 1
            corrupt_offsets.append((off, "bad_hdr"))
            next_off = buf.find(TR_CHUNK_MAGIC, off + 4)
            if next_off >= 0:
                off = next_off
                continue
            trailing_bytes = n_buf - off
            break
        clen = 32 + rec_cnt * 16
        if off + clen > n_buf:
            next_off = buf.find(TR_CHUNK_MAGIC, off + 4)
            if next_off >= 0:
                bad_chunks += 1
                corrupt_offsets.append((off, "truncated_mid"))
                off = next_off
                continue
            trailing_bytes = n_buf - off
            break
        xor_acc = 0
        for woff in range(0, clen, 4):
            if woff == 0x1C:
                continue
            xor_acc ^= struct.unpack_from("<I", buf, off + woff)[0]
        if xor_acc != chunk_xor:
            bad_chunks += 1
            corrupt_offsets.append((off, "bad_xor"))
            if off + clen == n_buf or buf[off + clen:off + clen + 4] == TR_CHUNK_MAGIC:
                off += clen
                continue
            next_off = buf.find(TR_CHUNK_MAGIC, off + 4)
            if next_off >= 0:
                off = next_off
                continue
            trailing_bytes = n_buf - off
            break

        total_chunks += 1
        chunk_recs = [
            struct.unpack_from("<BBHIII", buf, off + 32 + k * 16)
            for k in range(rec_cnt)
        ]

        sess = active_by_boot.get(boot_id)
        split_reason = None
        if sess is not None:
            if sess["build_tag"] != build_tag:
                split_reason = "build_tag"
            elif seq_start == 0 and sess["recs"]:
                split_reason = "seq_reset"
            elif chunk_recs and chunk_recs[0][0] == 0x70 and sess["recs"]:
                split_reason = "boot_start"

        if sess is None or split_reason is not None:
            occ = boot_occ.get(boot_id, 0)
            boot_occ[boot_id] = occ + 1
            if split_reason is not None:
                boot_id_collisions += 1
            s_key = f"0x{boot_id:08x}" if occ == 0 else f"0x{boot_id:08x}#{occ}"
            sess = {
                "boot_id": boot_id,
                "key": s_key,
                "build_tag": build_tag,
                "chunks": 0,
                "max_dropped": 0,
                "recs": [],
                "expected_seq": None,
                "gaps": [],
                "gap_marks": {},
                "overlaps": [],
                "collision_reason": split_reason,
            }
            session_list.append(sess)
            active_by_boot[boot_id] = sess

        if sess["expected_seq"] is not None:
            exp = sess["expected_seq"]
            if seq_start > exp:
                missing = seq_start - exp
                sess["gaps"].append((exp, seq_start, missing))
                sess["gap_marks"][len(sess["recs"])] = (exp, seq_start - 1, missing)
            elif seq_start < exp:
                sess["overlaps"].append((exp, seq_start))
            sess["expected_seq"] = max(exp, seq_start + rec_cnt)
        else:
            sess["expected_seq"] = seq_start + rec_cnt

        sess["chunks"] += 1
        sess["max_dropped"] = max(sess["max_dropped"], dropped)
        for k, (ev, fl, a0, ts, a1, a2) in enumerate(chunk_recs):
            sess["recs"].append((seq_start + k, ev, fl, a0, ts, a1, a2))
        off += clen

    top = (
        f"S9TRACE total_bytes={n_buf} valid_chunks={total_chunks} "
        f"sessions={len(session_list)} bad_chunks={bad_chunks} trailing_partial_bytes={trailing_bytes}"
    )
    if boot_id_collisions:
        top += f" boot_id_collisions={boot_id_collisions}"
    if corrupt_offsets:
        co_str = ",".join(f"0x{o:x}:{r}" for o, r in corrupt_offsets)
        top += f" corrupt_offsets=[{co_str}]"
    if sort_ts:
        top += " sorted=ts"
    out = [top]
    summary = {
        "total_bytes": n_buf,
        "valid_chunks": total_chunks,
        "bad_chunks": bad_chunks,
        "trailing_bytes": trailing_bytes,
        "corrupt_offsets": corrupt_offsets,
        "boot_id_collisions": boot_id_collisions,
        "sessions": {},
    }

    for s_idx, sess in enumerate(session_list, 1):
        boot_id = sess["boot_id"]
        recs_arrival = sess["recs"]
        bt = BUILD_TAGS.get(sess["build_tag"], f"0x{sess['build_tag']:08x}")
        missing_total = sum(m for _, _, m in sess["gaps"])
        banner = (
            f"=== Session #{s_idx} boot_id=0x{boot_id:08x} ({bt}) "
            f"chunks={sess['chunks']} records={len(recs_arrival)} max_dropped={sess['max_dropped']}"
        )
        if sess["collision_reason"]:
            banner += f" collision={sess['collision_reason']}"
        if sess["gaps"]:
            banner += f" seq_gaps={len(sess['gaps'])}(missing={missing_total})"
        if sess["overlaps"]:
            banner += f" seq_overlaps={len(sess['overlaps'])}"
        banner += " ==="
        out.append("")
        out.append(banner)

        # Arrival-order timestamp regression stats (M1)
        ts_regressions = 0
        kh_reorders = 0
        prev_arr_t = None
        arr_i = 0
        while arr_i < len(recs_arrival):
            _, ev_a, _, _, ts_a, _, _ = recs_arrival[arr_i]
            if prev_arr_t is not None and _ts_diff_signed(ts_a, prev_arr_t) < 0:
                ts_regressions += 1
                if 0x60 <= ev_a <= 0x65:
                    kh_reorders += 1
            if ev_a == 0x90 and arr_i + 5 < len(recs_arrival) and [recs_arrival[arr_i + j][1] for j in range(6)] == list(range(0x90, 0x96)):
                prev_arr_t = recs_arrival[arr_i + 5][4]
                arr_i += 6
            elif ev_a == 0x50 and arr_i + 9 < len(recs_arrival) and [recs_arrival[arr_i + j][1] for j in range(10)] == list(range(0x50, 0x5A)):
                prev_arr_t = recs_arrival[arr_i + 9][4]
                arr_i += 10
            else:
                prev_arr_t = ts_a
                arr_i += 1

        if sort_ts and recs_arrival:
            t_ref = recs_arrival[0][4]
            units = _group_atomic_units(recs_arrival)
            units_sorted = sorted(
                enumerate(units),
                key=lambda pair: (_ts_diff_signed(pair[1][0][4], t_ref), pair[0]),
            )
            recs = [r for _, u in units_sorted for r in u]
            if sess["gaps"]:
                gap_desc = ", ".join(f"{a}..{b - 1}({m})" for a, b, m in sess["gaps"])
                out.append(f"  [  GAP] missing seq ranges: {gap_desc}")
        else:
            recs = recs_arrival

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
        l0b0_recovers = 0
        sd_errs = 0
        short_writes = 0
        shutdown_unhooks = 0

        i = 0
        while i < len(recs):
            if not sort_ts and i in sess["gap_marks"]:
                ga, gb, gm = sess["gap_marks"][i]
                out.append(f"  [  GAP] missing seq {ga}..{gb} ({gm} records)")
            seq, ev, fl, a0, ts, a1, a2 = recs[i]
            is_reg = (prev_t is not None and _ts_diff_signed(ts, prev_t) < 0)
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
            elif ev == 0x87 and ((a0 >> 8) & 0xFF) == 1:
                l0b0_recovers += 1
            elif ev == 0x88:
                sd_errs += 1
                if (a0 >> 15) & 1:
                    short_writes += 1
            elif ev == 0x89:
                shutdown_unhooks += 1
            name = EV_NAMES.get(ev, f"EV_{ev:02X}")
            detail = decode_detail(ev, a0, a1, a2)
            note = " [KH-drain reorder]" if (not sort_ts and is_reg and 0x60 <= ev <= 0x65) else ""
            out.append(f"  [{seq:5d}] {tstr} fl={fmt_flags(fl):10s} {name:18s} {detail}{note}")
            i += 1

        top_byp = bypass_blockers.most_common(3)
        s_sum = {
            "build_tag": f"0x{sess['build_tag']:08x}",
            "chunks": sess["chunks"],
            "records": len(recs_arrival),
            "dropped": sess["max_dropped"],
            "seq_gaps": len(sess["gaps"]),
            "missing_records": missing_total,
            "seq_overlaps": len(sess["overlaps"]),
            "ts_regressions": ts_regressions,
            "kh_reorders": kh_reorders,
            "l0b0_recovers": l0b0_recovers,
            "sd_errs": sd_errs,
            "short_writes": short_writes,
            "shutdown_unhooks": shutdown_unhooks,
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
        summary["sessions"][sess["key"]] = s_sum
        out.append(f"  --- Summary Session #{s_idx} ---")
        out.append(
            f"  wake_reqs={s_sum['wake_reqs']} obs_opens={s_sum['obs_opens']} wake_drops={s_sum['wake_drops']} "
            f"dbl_cancels={dbl_cancels} dbl_expires={dbl_expires} dropped={sess['max_dropped']}"
        )
        out.append(
            f"  kh_bypasses={s_sum['kh_bypasses']} top_blockers={top_byp} "
            f"stalls={dict(stall_reasons)}"
        )
        out.append(
            f"  open_fails={open_fails} restore_fails={restore_fails} "
            f"snaps_L0!=L1={l0_diffs} r3_trips={r3_trips}"
        )
        out.append(
            f"  seq_gaps={s_sum['seq_gaps']} missing_records={missing_total} "
            f"ts_regressions={ts_regressions} kh_reorders={kh_reorders} "
            f"l0b0_recovers={l0b0_recovers} sd_errs={sd_errs} short_writes={short_writes} shutdown_unhooks={shutdown_unhooks}"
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
        if ev == 0x2F:
            out.append(f"  [{seq:3d}] {name:13s} (0x{ev:02x}) fl=0x{fl:02x} {decode_detail(ev, a0, a1, 0)}")
        else:
            out.append(f"  [{seq:3d}] {name:13s} (0x{ev:02x}) fl=0x{fl:02x} a0=0x{a0:04x} a1=0x{a1:08x}")
        i += 1
    return "\n".join(out)


def decode_bytes(buf: bytes, sort_ts: bool = False) -> str:
    if buf[:4] == TR_CHUNK_MAGIC:
        text, _ = decode_trace(buf, sort_ts=sort_ts)
        return text
    if buf[:4] == LG_MAGIC:
        return decode_legacy_s9log(buf)
    return f"Unknown log magic: {buf[:4]!r} (len={len(buf)})"


def main():
    args = [a for a in sys.argv[1:] if a != "--sort-ts"]
    sort_ts = "--sort-ts" in sys.argv[1:]
    if len(args) < 1:
        print("Usage: python decode_full_trace.py [--sort-ts] <S9TRACE.BIN|S9LOG.BIN>")
        sys.exit(2)
    p = Path(args[0])
    print(decode_bytes(p.read_bytes(), sort_ts=sort_ts))


if __name__ == "__main__":
    main()
