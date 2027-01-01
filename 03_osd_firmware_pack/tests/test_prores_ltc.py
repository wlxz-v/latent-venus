"""Run the packaged AArch64 code against synthetic 48 kHz stereo pages."""

import json
import struct
import sys
import tempfile
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, Uc
from unicorn.arm64_const import UC_ARM64_REG_LR as LR
from unicorn.arm64_const import UC_ARM64_REG_PC as PC
from unicorn.arm64_const import UC_ARM64_REG_SP as SP
from unicorn.arm64_const import UC_ARM64_REG_X0 as X

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_osd_packs as packer


@lru_cache(maxsize=2)
def signal(samples):
    raw = bytearray()
    amplitude = 8000 << 16
    for frame in range(48):
        sec, f = divmod(frame, 24)
        bits = (0xBFFC << 64) | (1 << 48) | (sec << 16) | ((f // 10) << 8) | f % 10
        for i in range(160):
            if i % 2 == 0 or bits >> (i // 2) & 1:
                amplitude = -amplitude
            count = round((i + 1) * samples / 160) - round(i * samples / 160)
            raw += struct.pack("<ii", 123 << 16, amplitude) * count
    return bytes(raw)


# Both 0210 recorder callbacks and the two observed DMA allocations.
RECORDERS = (
    (0x11F110CE0, 0x11F118564, 0x1216893A0, 0x11F10F870, 0x476523E00),
    (0x11F11A150, 0x11F11B008, 0x12168ECBC, 0x11F11A1F0, 0x476AC0400),
)


def exercise(files, syms, quality, flags, recorder, case, hz):
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    base = 0x1195BE000 if recorder == RECORDERS[0] else 0x1195BF000
    stack, ui, pkg = 0x20010000, base + 0x18000, 0x30000000
    owner, site, length, completion, src = recorder
    samples = 2000 if hz == 2 else 2002
    if case == "relocated":
        src = 0x471980400
    if case == "retry":
        src = 0x481980400
    pa, dst = 0x42297F000, src - 0x180000
    assert base + syms["quality_mask"] == ui + 0x320
    state = base + syms["state"]
    rec_flag = 0x1165528EE
    slot, live = 0x1162F7188, 0x116AF3E10
    page = 8192
    mapped = set()

    def write(addr, data):
        for start in range(addr & ~4095, addr + len(data), 4096):
            if start not in mapped:
                u.mem_map(start, 4096)
                mapped.add(start)
        u.mem_write(addr, bytes(data))

    def get(addr):
        return int.from_bytes(u.mem_read(addr, 4), "little")

    def put(addr, value, size=4):
        write(addr, value.to_bytes(size, "little"))

    def call(offset, *args, stop=stack):
        for reg, value in [
            (SP, stack),
            (LR, stack),
            (X + 28, ui),
            (X + 22, pkg),
            (X + 21, base),
            (X + 19, ui + 4096),
        ]:
            u.reg_write(reg, value)
        for i, value in enumerate(args):
            u.reg_write(X + i, value)
        u.emu_start(base + offset, stop, count=500000)
        assert u.reg_read(PC) == stop
        return u.reg_read(X)

    def poll():
        call(0x8454, stop=base + 0x8458)

    write(base, files["S9CORE.BIN"])
    write(pkg, files["S9MOD.PKG"])
    write(ui, bytes(8192))
    write(stack - 65536, bytes(69632))
    call(0xCEC, pkg, len(files["S9MOD.PKG"]))
    assert u.reg_read(X + 16) == 0
    assert call(0x1270) == 0 and get(ui + 0x328) == 9
    assert not call(0x354C, 25)
    # Replay a saved LTC bit through the stock settings loader, then disable it.
    put(ui + 0x418, 0x100)
    put(ui + 0x410, 1)
    call(0x4B70, stop=base + 0x4C44)
    assert get(ui + 0x320) == 0x100 and call(0x354C, 25) == 1
    put(ui + 0x410, 1)  # suppress storage I/O after the loader clears this flag
    assert call(0x2C28, 25) == 0 and not get(ui + 0x320)
    put(ui + 0x320, flags)
    put(ui + 0x410, 1)  # suppress settings I/O
    # Firmware 0210 idle monitor, FREE RUN and original recorder calls.
    for addr, value in [
        (rec_flag, 0),
        (0x116527E42, 6 if case == "hevc" else 9),
        (0x11652892A, quality),
        (0x11652999A, 0),
        (0x116702EB4, hz),
        (0x10FA6D1E0, 1),
        (0x10FA6D1E4, 24),
        (0x10FA6D1E8, 1),
        (0x1163384D8, 12 * page),
        (0x116338570, page),
        (0x12169305C, 0),
        (0x11F118564, 0x9757F11F),
        (0x11F11B008, 0x9757E676),
    ]:
        put(addr, value)
    for addr, value in [
        (slot, 0x11C780C30),
        (0x1163384F0, pa),
        (0x117B24400, 0x11C745220),
        (0x11775B228, 0x200000000),
        (0x11775B230, 0x400000000),
        (0x11775B238, 0x100000000),
        (0x12161E290, 0x116000000),
        (0x116000018, 0x116000010),
        (0x116000020, 0x116000010),
        (0x121606810, 0),
    ]:
        put(addr, value, 8)

    pos = 0

    def feed(raw, start=0, wait_for_preset=None):
        nonlocal pos
        for i in range(90):
            if i:
                write(pa - 0x300000000 + (i - 1) % 12 * page, raw[(i - 1) * page : i * page])
            put(0x116338480, pa + i % 12 * page, 8)
            sec, f = divmod(start + (i * 1024 + 192) // samples, 24)
            minute, sec = divmod(sec, 60)
            hour, minute = divmod(minute, 60)
            put(live, hour | (minute << 8) | (sec << 16) | (f << 24))
            poll()
            pos = i
            if get(state) and (wait_for_preset is None or get(preset) == wait_for_preset):
                return True
        return False

    raw = signal(samples)
    assert not feed(raw) and not get(state + 4)
    assert call(0x2C28, 25) == 0 and call(0x354C, 25) == 1
    assert not feed(bytes(len(raw))) and not feed(signal(4002 - samples)) and not get(state + 4)
    preset = 0x116AF3D28
    if case in ("hevc", "wrong_system", "wrong_count"):
        if case == "wrong_count":
            put(0x10FA6D1E4, 30)
        assert not feed(raw) and not get(state + 4) and not get(preset)
        return
    if case == "busy":
        put(rec_flag, 1, 1)
        assert not feed(raw) and not get(state + 4) and not get(preset)
        return
    if case == "conflict":
        put(site, 0xDEADBEEF)
        assert not feed(raw) and not get(state + 4) and not get(preset)
        assert get(site) == 0xDEADBEEF
        return
    if case in ("tick", "cursor"):
        installs = []

        def advance(*_):
            installs.append(get(live))
            if case == "tick":
                put(live, get(live) ^ (1 << 24))
            else:
                put(0x116338480, pa + (get(0x116338480) - (pa & 0xFFFFFFFF) + page) % (12 * page), 8)

        u.hook_add(UC_HOOK_MEM_WRITE, advance, begin=0x11F11B008, end=0x11F11B00B)
        assert not feed(raw) and len(installs) == 1 and not get(preset)
        assert feed(raw) and len(installs) == 1 and get(preset) == 1
        return
    if case == "preset":
        for invalid in (30 << 24, 60 << 16, 60 << 8, 24):
            put(preset, invalid)
            assert not feed(raw) and not get(state + 4) and get(preset) == invalid
        put(preset, 29 << 24)
        assert feed(raw) and get(preset) == (23 << 24) | 1
        return
    assert feed(raw) and get(state + 8) and get(live) & 255 == 1
    assert get(preset) == 1  # exactly one hour added to the zero preset
    clocks = get(live), get(preset)

    if case in ("backlog", "edge", "overrun", "wrap", "bad_page"):
        # Continue the original acquisition across the twelve-page ring boundary.
        cursor = 0x116338480
        va = pa - 0x300000000
        def advance_monitor(count, during_read=False):
            nonlocal pos
            first = va + pos % 12 * page
            for k in range(pos, pos + count):
                data = raw[k * page:(k + 1) * page]
                write(va + k % 12 * page, bytes(page) if case == "bad_page" and k == pos else data)
            pos += count
            put(cursor, pa + pos % 12 * page, 8)
            sec, f = divmod((pos * 1024 + 192) // samples, 24)
            put(live, 1 | (sec << 16) | (f << 24))
            if during_read:
                def move(*_):
                    put(cursor, pa + (pos + 1) % 12 * page, 8)
                handle = u.hook_add(UC_HOOK_MEM_READ, move, begin=first + 4, end=first + 7)
                u.ctl_remove_cache(base, base + 65536)
            poll()
            if during_read:
                u.hook_del(handle)
                assert get(cursor) == (pa + (pos + 1) % 12 * page) & 0xFFFFFFFF
            assert get(preset) == 1

        if case in ("overrun", "wrap", "bad_page"):
            advance_monitor({"overrun": 5, "wrap": 13, "bad_page": 3}[case])
            assert not get(state)
            return
        advance_monitor(1 if case == "edge" else 4, case == "edge")
        assert get(state)
        for _ in range(12):
            advance_monitor(1)
            assert get(state)
        clocks = get(live), get(preset)

    delayed = ("late", "late_expiry", "resumed")
    if case in delayed or case in ("null", "stalled", "idle_gap", "expired", "poll_limit", "unknown", "disconnect"):
        put(rec_flag, int(case != "idle_gap" and case not in delayed), 1)
        if case != "stalled":
            put(slot, 0xBAD if case == "unknown" else 0, 8)
        h, m, sec, frame = clocks[0].to_bytes(4, "little")
        for k in range(201 if case == "poll_limit" else 32):
            if k == 27 and case in delayed:
                assert not get(state)
                if case == "resumed":
                    put(slot, 0x11C780C30, 8)
                    put(0x116338480, pa + 10 * page, 8)
                    poll()
                put(rec_flag, 1, 1)
            elapsed = 37 if case == "expired" or (case == "late_expiry" and k >= 27) else min(k // 5, 6)
            carry, f = divmod(frame + elapsed, 24)
            put(live, int.from_bytes(bytes([h, m, sec + carry, f]), "little"))
            poll()
        assert get(preset) == clocks[1]
        clocks = get(live), get(preset)
        assert bool(get(state)) == (case in ("null", "stalled", "disconnect", "late"))
    put(slot, owner, 8)
    # Last 0210 descriptor slot. Both allocator sizes, with and without padding.
    desc = 0x11259A488 + 999 * 648
    handle = desc | (3 << 56)
    retry = case == "retry"
    pad = 0 if retry else 512
    put(0x116AC5C1C, 1)
    put(0x116AD6DB0, 0, 8)
    put(0x116AD6DC0 + 999 * 4, 1)
    put(0x121680318, handle, 8)
    put(desc + 8, dst - retry * 0xE00000, 8)
    put(desc + 16, (1 + retry) * 0xE00000 + pad, 8)
    put(desc + 32, 7)
    put(desc + 37, 3, 1)
    put(desc + 40, pad)
    for addr, value in [(0x12167E9D0, src), (0x12167E9D8, dst), (0x12167E950, src), (0x12167E988, dst)]:
        put(addr, value, 8)
    put(0x12167E9B0, 0x18000)
    put(0x12167E9B4, 0x80000)
    put(length, page)

    index = 0

    def submit(block, skip=0):
        nonlocal index
        index += skip
        source = src + index * page % 0x18000
        dest = dst + index * page % 0x80000
        index += 1
        put(0x12167E950, source, 8)
        put(0x12167E988, dest, 8)
        addr = source - 0x300000000
        write(addr, block)
        # Execute the original return instruction with the patched BL's real LR.
        converter = 0x11C7149E0
        put(converter, 0xD65F03C0)
        u.reg_write(X + 18, 0x1234ABCD)
        call(site - base, source, dest, page, completion, stop=converter)
        assert u.reg_read(LR) == site + 4 and u.reg_read(SP) == stack
        assert u.reg_read(X + 18) == 0x1234ABCD
        u.emu_start(converter, site + 4, count=1)
        assert u.reg_read(PC) == site + 4
        u.ctl_remove_cache(converter, converter + 4)  # next call stops before RET
        assert [u.reg_read(X + i) for i in range(4)] == [source, dest, page, completion]
        assert (get(live), get(preset)) == clocks
        return u.mem_read(addr, page)

    tone = raw[page : 2 * page]
    mono = struct.pack("<i", 123 << 16) * 2048
    stereo = struct.pack("<ii", 123 << 16, -456 << 16) * 1024
    if case in ("switch_codec", "switch_rate"):
        assert submit(tone) == mono
        if case == "switch_codec":
            put(0x116527E42, 6, 1)
        else:
            put(0x116702EB4, 2)
            put(0x11652892A, 0x1EE, 2)
        assert submit(tone) == tone and not get(state)
        return
    corrupt = {
        "stale": (desc + 37, 4, 1), "dead": (0x116AD6DC0 + 999 * 4, 0, 4),
        "foreign": (desc + 32, 6, 4), "short": (desc + 16, 0x80000, 8),
        "pad": (desc + 40, 1, 4), "base": (desc + 8, dst + 512, 8),
        "invalid": (0x121680318, 0xDEADBEEF, 8), "unaligned": (0x121680318, handle - 1, 8),
    }
    if case in corrupt or case == "reuse":
        reads = []
        def inspect(*_):
            if not reads and case == "reuse":
                put(desc + 37, 4, 1)
                put(0x121680318, desc | (4 << 56), 8)
            reads.append(1)
        if case in corrupt:
            put(*corrupt[case])
        va = src - 0x300000000
        u.hook_add(UC_HOOK_MEM_READ, inspect, begin=va, end=va + page - 1)
        assert submit(tone) == tone and bool(reads) == (case == "reuse")
        return
    if case in ("idle_gap", "expired", "poll_limit", "unknown", "late_expiry", "resumed"):
        assert submit(tone) == tone
        return
    if case == "disconnect":
        assert submit(stereo) == stereo and submit(tone) == tone
        return
    for _ in range(20 if case == "timeout" else 1):
        assert submit(bytes(page)) == bytes(page) and get(state)
    if case in ("relock", "lost_hook", "ahead"):
        poll()
        assert submit(tone) == mono
        put(slot, 0x11C780C30, 8)
        poll()
        other = 0x11F11B008 if site == 0x11F118564 else 0x11F118564
        if case == "lost_hook":
            put(other, 0xDEADBEEF)
            assert not feed(raw, 86400 - 19)
            assert get(other) == 0xDEADBEEF and get(preset) == 1
            return
        hooks = get(site), get(other)
        delta = 19 if case == "relock" else -13
        target = (19 << 24) | 1 if delta > 0 else 0x0B3B3B00
        assert feed(raw, 86400 - delta, target)
        assert get(preset) == target
        assert hooks == (get(site), get(other))
        clocks = get(live), get(preset)
        assert not feed(bytes(len(raw)))
        assert feed(raw, 86400 - delta) and get(preset) == clocks[1]
        assert not feed(bytes(len(raw)))
        assert feed(raw, 86400)
        clocks = get(live), get(preset)
        put(slot, owner, 8)
        assert submit(tone) == mono
        return
    if case == "right_padding":
        left_only = struct.pack("<ii", 123 << 16, 0) * 1024
        assert submit(left_only) == left_only
    if case in ("normal", "relocated", "retry", "null", "stalled", "late", "edge", "backlog", "right_padding"):
        assert submit(tone) == mono
        assert call(0x2C28, 25) == 0 and submit(tone) == tone
    else:
        block = tone
        if case == "ambiguous":
            block = raw[:page]  # all-zero data bits resemble a steady tone
        elif case == "timeout":
            block = bytes(page)
        elif case == "unplug":
            assert submit(tone) == mono
            block = stereo
        elif case == "stereo":
            block = stereo
        elif case == "bounds":
            put(0x12167E9B0, page // 2)
        elif case == "owner":
            put(slot, 0x11C780C30, 8)
        else:
            raise AssertionError(case)
        assert submit(block) == block
        put(slot, owner, 8)
        put(0x12167E9B0, 0x18000)
        assert submit(tone) == tone  # a carrier alone cannot restore a lost lock
        if case == "owner":
            assert not get(state)
        else:
            assert get(state)
            assert submit(stereo) == stereo
            # Repeated short fragments and mismatched rates must stay stereo.
            for _ in range(30):
                assert submit(tone) == tone
            wrong = signal(4002 - samples)
            for i in range(32):
                chunk = wrong[i * page:(i + 1) * page]
                assert submit(chunk) == chunk
            for i in range(55):
                chunk = raw[i * page:(i + 1) * page]
                out = submit(chunk, skip=int(i == 15))
                if i < 37:
                    assert out == chunk
                if i >= 43:
                    assert out == mono
            assert submit(stereo) == stereo
            assert call(0x2C28, 25) == 0 and not get(state)
    # Disarmed calls must reach the converter without reading UI or DMA memory.
    u.mem_unmap(ui, 8192)
    u.mem_unmap((src - 0x300000000) & ~4095, 4096)
    frozen = bytes(u.mem_read(state, 512))
    call(site - base, src, dst, page, completion, stop=0x11C7149E0)
    assert u.reg_read(LR) == site + 4 and u.reg_read(SP) == stack
    assert bytes(u.mem_read(state, 512)) == frozen
    call(0x84F4, stop=base + 0x6FB4)
    assert get(0x11F118564) == 0x9757F11F and get(0x11F11B008) == 0x9757E676


def profiles(pkg):
    # Compare the original 25 profiles by value since inserting a row moves blobs.
    for i in range(25):
        key, group, title, at, count, flags = struct.unpack_from("<HH24sIII", pkg, 80 + 40 * i)
        ops = []
        for j in range(count):
            kind, addr, old, new = struct.unpack_from("<4I", pkg, at + 16 * j)
            ops.append((kind, addr, pkg[old:old + new] if kind == 2 else old, new))
        yield key, group, title, flags, ops


def cases(pkg):
    # Independent of the generated switch, exercise the packaged lists.
    for hz, count in [(0, 28), (2, 11)]:
        rows = struct.iter_unpack("<III", pkg[0x15E30:0x160D0])
        ids = {q for q, fmt, freq in rows if fmt == 9 and freq == hz}
        assert len(ids) == count
        for quality in sorted(ids):
            yield quality, 3, "normal", hz
    yield 0x1F1, 1, "relocated", 0
    yield 0x172, 1, "retry", 0
    yield 0x1EE, 1, "wrong_system", 0
    yield 0x1EE, 1, "unplug", 2
    for case in ("ambiguous", "timeout", "stereo", "unplug", "bounds", "owner", "conflict",
                 "relock", "ahead", "lost_hook", "preset", "tick", "cursor",
                 "null", "stalled", "idle_gap", "expired", "poll_limit", "unknown",
                 "disconnect", "busy", "late", "late_expiry", "resumed",
                 "backlog", "edge", "overrun", "wrap", "bad_page", "right_padding",
                 "stale", "dead", "foreign", "short", "pad", "base", "invalid",
                 "unaligned", "reuse", "hevc", "wrong_count", "switch_codec", "switch_rate"):
        yield 0x1D7, 3, case, 0


def test_prores_ltc():
    if not __debug__:
        raise RuntimeError("tests require assertions")
    with tempfile.TemporaryDirectory() as tmp:
        packs = packer.build_ltc(Path(tmp))
        assert len(packs) == 2
        for target, symbols in packs.items():
            with ZipFile(target) as archive:
                files = {name: archive.read(name) for name in archive.namelist()}
            manifest = json.loads(target.with_suffix(".json").read_text())
            assert manifest.pop(target.name) == packer.digest(target.read_bytes())
            assert manifest == {name: packer.digest(data) for name, data in files.items()}
            original = packer.ROOT / "v1.3.1" / target.name.replace("_ltc.zip", ".zip")
            with ZipFile(original) as source:
                assert list(profiles(source.read("S9MOD.PKG"))) == list(profiles(files["S9MOD.PKG"]))
                assert source.namelist() == list(files)
                assert {n for n in files if source.read(n) != files[n]} == {"S9CORE.BIN", "S9MOD.PKG"}
            for recorder in RECORDERS:
                for quality, flags, case, hz in cases(files["S9MOD.PKG"]):
                    try:
                        exercise(files, symbols, quality, flags, recorder, case, hz)
                    except Exception as error:
                        raise AssertionError((target.name, hex(recorder[0]), hex(quality), case, hz)) from error
                print(target.name, hex(recorder[0]), "ProRes 23.98/24.00 and guard cases passed")


if __name__ == "__main__":
    test_prores_ltc()
