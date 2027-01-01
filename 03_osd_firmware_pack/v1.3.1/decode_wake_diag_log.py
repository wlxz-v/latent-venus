#!/usr/bin/env python3
"""Decode LUMIX DC-S9 binary S9LOG ring log (stock plus WAKE-DIAG-V1 / V2 events).

Reads the 2,064-byte A:\\S9LOG.BIN ring. V2 adds D5 raw pointer, D6 aligned
pointer, D7 module-pool base H, and D8 allocator mplid + raw return status.

Usage:
    python -X utf8 decode_wake_diag_log.py S9LOG.BIN
"""
from __future__ import annotations

import pathlib
import struct
import sys

MAGIC = b"S9LG"
HDR_FMT = "<4sHHII"
ENT_FMT = "<BBHI"

EVENT_NAMES = {
    0x01: "BOOT",
    0x02: "PERSIST_STATUS",
    0x05: "SD_BG_OK",
    0x06: "FONT_RETRY",
    0x07: "BLACKBOX_PREV",
    0x10: "REPLAY_WARM_OK",
    0x11: "REPLAY_BUSY",
    0x12: "REPLAY_24HZ_DROP",
    0x13: "REPLAY_ERR",
    0x20: "WAKE_REQ",
    0x21: "WAKE_OPEN_OK",
    0x22: "WAKE_OPEN_FAIL",
    0x23: "WAKE_CLOSE",
    0x24: "HOOK_RETRY",
    0x25: "HOOK_FOREIGN",
    0x26: "WAKE_PIN_DROP",
    0x27: "WAKE_DRAIN_WD",
    0x28: "WAKE_REQ_WD",
    0x29: "HOOK_ALIVE",
    0x2A: "WAKE_GATE_SAMPLE",
    0x2B: "WAKE_GATE_CHG",
    0x2C: "WAKE_PLANE_ACT",
    0x2D: "WAKE_DROP_SNAP",
    0x2E: "OSD_GUARD",
    0x30: "SWITCH",
    0x31: "SWITCH_OK",
    0x40: "REC_EDGE",
    0x41: "REC_FLAG_CHG",
    0xD0: "D0_PHASE",
    0xD1: "D1_OSD_FAIL",
    0xD2: "D2_DEGRADE",
   0xD3: "D3_HOOK_FIRST",
   0xD4: "D4_Q_BYPASS",
    0xD5: "D5_ALLOC_RAW",
    0xD6: "D6_ALLOC_ALIGNED",
    0xD7: "D7_ALLOC_H",
    0xD8: "D8_ALLOC_CTX",
    0xD9: "D9_PREOSD",
    0xDB: "DB_PP_FREE_RC",
    0xDC: "DC_PP_TRY",
}

RAW_STATUS = {
    0x53396F11: "ST_M3_ROWS",
    0x53396F12: "ST_M3_NO_OSD",
    0x53396F13: "ST_M3_NO_EVQ",
    0x53396F14: "ST_M3_FB_ALLOC",
    0x53396F15: "ST_M3_FB_ALIGN",
    0x53396F16: "ST_M3_FB_RANGE",
    0x53396F17: "ST_M3_FB_POOL",
    0x53396F18: "ST_M3_FB_SMALL",
    0x53396F1A: "ST_M3_RESTORE",
    0x53396F1B: "ST_M3_SCRATCH",
    0x53396F1C: "ST_M3_STOCK",
    0x53396F1D: "ST_M3_PRECHECK",
    0x53396F1E: "ST_M3_APPLY",
    0x53396F1F: "ST_M3_ROW",
    0x53396F20: "ST_M3_CLOSED",
    0x53396F21: "ST_M3_BUSY",
}

PHASES = {
    0x10: "AFTER_LOG_INIT",
    0x11: "AFTER_GYRO_LOAD",
    0x12: "AFTER_PREPARE rc=arg1",
    0x13: "BEFORE_BOOT_REPLAY",
    0x14: "AFTER_SYNC_INDEP_MASK",
    0x15: "AFTER_OSD_ACQUIRE_OK fb_lo=arg1",
    0x16: "BEFORE_MAIN packed=arg1",
}


def fmt_snapshot(snap: int) -> str:
    """Decode the WAKE-DIAG-V1 snapshot; every name below is a RAW condition bit."""
    names = (
        (0, "REC_NONZERO"), (1, "UI_MODE_BUSY_NONZERO"),
        (2, "UI_STATE0_EQ1"), (3, "UI_STATE10_EQ1"), (4, "UI_STATE1C_NONZERO"),
        (5, "INIT_DONE"), (8, "OPEN"), (13, "REQ"), (14, "DBL_TICKS"),
        (15, "DRAIN"), (16, "ACT_BUSY"),
    )
    parts = [f"{name}={1 if snap & (1 << bit) else 0}" for bit, name in names]
    parts += [
        f"HOOK_ON={(snap >> 6) & 3}", f"WAKE_ARMED={(snap >> 9) & 3}",
        f"WAKE_KEY={(snap >> 11) & 3}", f"D4_SEQ={(snap >> 24) & 0xF}",
    ]
    return f"snap=0x{snap:08X}(" + " ".join(parts) + ")"


def fmt_phase(arg0: int, arg1: int) -> str:
    phase = arg0 & 0xFFFF
    tail = PHASES.get(phase, "UNKNOWN_PHASE")
    extra = ""
    if phase == 0x16:
        extra = " init_done=%d hook_on=%d wake_key=%d" % (
            arg1 & 0xFF, (arg1 >> 8) & 0xFF, (arg1 >> 16) & 0xFF)
    return f"phase=0x{phase:02X} {tail} detail=0x{arg1:08X}{extra}"


def fmt_flags(f: int) -> str:
    bits = []
    if f & 0x01:
        bits.append("OPEN")
    if f & 0x02:
        bits.append("DRAIN")
    bits.append(f"HK={((f >> 2) & 3)}")
    bits.append(f"WA={((f >> 4) & 3)}")
    if f & 0x40:
        bits.append("REC")
    if f & 0x80:
        bits.append("BUSY")
    return ",".join(bits)


def fmt_detail(ev: int, arg0: int, arg1: int) -> str:
    lo, hi = arg1 & 0xFFFF, (arg1 >> 16) & 0xFFFF
    if ev == 0x01:
        return f"wake_or_mode=0x{arg0:04X} boot_or_qual=0x{arg1:08X}"
    if ev == 0x02:
        src = arg1 & 0xFF
        sdr = (arg1 >> 8) & 0xFF
        ext = (arg1 >> 16) & 0xFFFF
        return f"cfg_mode=0x{arg0:04X} cfg_src={src} sd_retry={sdr} ext=0x{ext:04X}"
    if ev == 0x05:
        return f"cfg_mode=0x{arg0:04X} wake={lo} ext=0x{hi:04X}"
    if ev == 0x06:
        return f"font_status={arg0} retries={lo} glyphs={hi}"
    if ev == 0x07:
        return f"archived prev_boot={arg0} prev_seq={arg1}"
    if ev == 0x10:
        return f"active=0x{arg0:04X} C5928=0x{lo:04X} target=0x{hi:04X}"
    if ev == 0x11:
        return f"cfg_mode=0x{arg0:04X} mov_kind={lo} replay_pend={hi}"
    if ev == 0x12:
        return f"cfg_mode=0x{arg0:04X} sys_freq={arg1}"
    if ev == 0x13:
        return f"cfg_mode=0x{arg0:04X} err=0x{arg1:08X}"
    if ev == 0x20:
        wk = arg0 & 0xFF
        hc = (arg0 >> 8) & 1
        ho = (arg0 >> 9) & 1
        return f"wake={wk} hook_seen={hc} open={ho} boot_gest=0x{lo:04X} armed={hi}"
    if ev == 0x21:
        return f"active=0x{arg0:04X} diag={arg1}"
    if ev == 0x22:
        return f"open={arg0} saved_ok={lo} wait_ticks={hi}"
    if ev == 0x23:
        return f"close_reason={arg0} restore_err={arg1}"
    if ev in (0x24, 0x25):
        return f"retry_cnt={arg0} insn=0x{arg1:08X}"
    if ev == 0x26:
        return f"diag={arg0} plane_last={lo} wait_ticks={hi}"
    if ev == 0x27:
        return f"drain0=0x{arg0:04X} drain1=0x{lo:04X} drain2=0x{hi:04X}"
    if ev == 0x28:
        return f"wait_key={arg0} req_tick={arg1}"
    if ev == 0x29:
        dr = arg1 & 0xFF
        wa = (arg1 >> 8) & 0xFF
        hk = (arg1 >> 16) & 0xFF
        idn = (arg1 >> 24) & 0xFF
        return f"hook_calls={arg0} drain={dr} armed={wa} hook_on={hk} init_done={idn}"
    if ev == 0x2A:
        dg = arg0 & 0xFF
        pl = (arg0 >> 8) & 0xFF
        u0 = arg1 & 0xFF
        u10 = (arg1 >> 8) & 0xFF
        u1c = (arg1 >> 16) & 0xFF
        mb = (arg1 >> 24) & 1
        return f"diag={dg} plane_last={pl} ui0={u0} ui10={u10} ui1c={u1c} mode_busy={mb}"
    if ev == 0x2B:
        dg = arg0 & 0xFF
        pl = (arg0 >> 8) & 0xFF
        return f"diag={dg} plane_last={pl} wait_ticks={lo} plane_sent={hi}"
    if ev == 0x2C:
        _acts = {1: "OSD_REFRESH", 2: "P06_PLANE_END", 3: "OSD_REFRESH_UNCOND", 4: "P06_PLANE_END_T2"}
        act = _acts.get(arg0, str(arg0))
        return f"act={act} wait_ticks={lo} sent_at={hi}"
    if ev == 0x2D:
        ac30 = arg1 & 0xF
        dirty = [n for b, n in ((4, "AC40"), (5, "AC42"), (6, "AC43"), (7, "AC45"), (8, "AC28")) if arg1 & (1 << b)]
        flg = [n for b, n in ((9, "1CCE"), (10, "1706=4"), (11, "1223"), (12, "1269"), (13, "BB6F"), (14, "BB70"), (15, "REC")) if arg1 & (1 << b)]
        raw0 = (arg1 >> 16) & 0xFFFF
        return f"C512=0x{arg0:04X} ac30=0x{ac30:X} dirty=[{','.join(dirty)}] flags=[{','.join(flg)}] raw0=0x{raw0:04X}"
    if ev == 0x2E:
        kind = arg0 & 0xFF
        plane = (arg0 >> 8) & 0xFF
        b0 = arg1 & 0xFF
        b1 = (arg1 >> 8) & 0xFF
        b2 = (arg1 >> 16) & 0xFF
        b3 = (arg1 >> 24) & 0xFF
        names = {0: "HB", 1: "REASSERT", 2: "SETTLE_DROP", 3: "WARM_RELOAD", 4: "GUARD_CLOSE"}
        kn = names.get(kind, str(kind))
        if kind == 0:
            return f"kind=HB plane={plane} attr0A={b0} attr9=0x{b1:02X} present_err={b2} recover={b3}"
        if kind in (1, 4):
            return f"kind={kn} plane={plane} attr0A={b0} attr9=0x{b1:02X} loss_checks={b2} recover={b3}"
        if kind == 2:
            return f"kind=SETTLE_DROP plane={plane} attr0A={b0} present_err={b2} b2_retry={b3}"
        if kind == 3:
            return f"kind=WARM_RELOAD mode_ret=0x{arg1:08X}"
        return f"kind={kind} plane={plane} arg1=0x{arg1:08X}"
    if ev == 0x30:
        return f"active=0x{arg0:04X} ret=0x{lo:04X} target=0x{hi:04X}"
    if ev == 0x31:
        return f"active=0x{arg0:04X} C5928=0x{lo:04X} target=0x{hi:04X}"
    if ev == 0x40:
        return f"active=0x{arg0:04X} C5928=0x{lo:04X} target=0x{hi:04X}"
    if ev == 0x41:
        return f"rec_flag={arg0} C5928=0x{lo:04X} active=0x{hi:04X}"
    if ev == 0xD0:
        return fmt_phase(arg0, arg1)
    if ev == 0xD1:
        return f"osd_acquire_failed remaining_before_decrement={arg0} rc=0x{arg1:08X}"
    if ev == 0xD2:
        raw = arg1
        return f"raw_degrade_status=0x{raw:08X} {RAW_STATUS.get(raw, 'RAW_STATUS')}"
    if ev == 0xD3:
        return f"hook_calls={arg0} {fmt_snapshot(arg1)}"
    if ev == 0xD4:
        return f"raw_UI_MODE_BUSY_lo16=0x{arg0:04X} {fmt_snapshot(arg1)}"
    if ev in (0xD5, 0xD6, 0xD7):
        value48 = (arg0 << 32) | arg1
        name = {0xD5: "raw", 0xD6: "aligned", 0xD7: "H"}[ev]
        return f"{name}=0x{value48:012X} (bits47..32=0x{arg0:04X}, low32=0x{arg1:08X})"
    if ev == 0xD8:
        status = "OK" if arg1 == 0 else RAW_STATUS.get(arg1, f"RAW_STATUS_0x{arg1:08X}")
        return f"mplid=0x{arg0:04X} alloc_status={status}"
    if ev == 0xD9:
        status = "OK" if arg1 == 0 else RAW_STATUS.get(arg1, f"RAW_STATUS_0x{arg1:08X}")
        return f"preosd_stage={arg0} early_acquire_rc=0x{arg1:08X} ({status})"
    if ev == 0xDB:
        return f"pool_probe del_rc=0x{arg1:08X} rel_called=0 (v1b: unverified rel_mpl removed)"
    if ev == 0xDC:
        return f"pool_probe try={arg0} cre_mpl_pool_size=0x{arg1:08X}"
    return f"arg0=0x{arg0:04X} arg1=0x{arg1:08X}"


def decode(data: bytes) -> str:
    if len(data) < 16:
        raise ValueError(f"file too short: {len(data)} bytes")
    magic, ver, cap, seq, boot_cnt = struct.unpack_from(HDR_FMT, data, 0)
    if magic != MAGIC:
        raise ValueError(f"bad magic: {magic!r}")
    lines = [
        f"S9LOG v{ver} | capacity={cap} | total_seq={seq} | boot_cnt={boot_cnt} | bytes={len(data)}",
        "-" * 88,
    ]
    count = min(seq, cap)
    start_seq = seq - count
    for i in range(count):
        s = start_seq + i
        idx = s % cap
        off = 16 + idx * 8
        if off + 8 > len(data):
            break
        ev, flags, arg0, arg1 = struct.unpack_from(ENT_FMT, data, off)
        name = EVENT_NAMES.get(ev, f"EV_0x{ev:02X}")
        lines.append(f"#{s:05d} [{fmt_flags(flags):30s}] {name:14s} {fmt_detail(ev, arg0, arg1)}")
    return "\n".join(lines) + "\n"


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -X utf8 decode_s9log.py <S9LOG.BIN>", file=sys.stderr)
        return 2
    path = pathlib.Path(sys.argv[1])
    print(decode(path.read_bytes()), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
