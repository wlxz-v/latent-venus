"""12-bit 3.3K regression: native selectors, vertical registers, UHD isolation and ZIPs."""

import hashlib
import json
import struct
import zipfile
from pathlib import Path

from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, Uc
from unicorn.arm64_const import (
    UC_ARM64_REG_LR,
    UC_ARM64_REG_PC,
    UC_ARM64_REG_SP,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
    UC_ARM64_REG_X24,
)

from plan_ana import BASE, PROFILES, M, extra_rates, generate_ana

P05 = 0x10F925E00
ARG, TRACE_STOP = 0x200000, 0x210000


def trace(images, driver, words, queue):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for base, data in images:
        lo = base & ~4095
        uc.mem_map(lo, (base - lo + len(data) + 4095) & ~4095)
        uc.mem_write(base, data)
    uc.mem_map(0x1166C6000, 0x5000)
    uc.mem_map(0x116AF6000, 4096)
    uc.mem_map(ARG, 0x11000)
    for word in words:
        va = int(word["va"], 16)
        assert int.from_bytes(uc.mem_read(va, 8), "little") == int(word["stock"], 16)
        uc.mem_write(va, struct.pack("<Q", int(word["patch"], 16)))
    # Inject the mode selection and enabled queue state. No register values injected.
    uc.mem_write(ARG + 0x14, struct.pack("<I", driver))
    uc.mem_write(0x1166C66A8, b"\x01")
    uc.mem_write(0x1166C96CC, struct.pack("<I", queue))
    uc.reg_write(UC_ARM64_REG_SP, TRACE_STOP - 0x100)
    uc.reg_write(UC_ARM64_REG_LR, TRACE_STOP)
    uc.reg_write(UC_ARM64_REG_X0, ARG)
    uc.emu_start(0x11CCC3A40, TRACE_STOP, count=2000)
    assert uc.reg_read(UC_ARM64_REG_PC) == TRACE_STOP
    count = int.from_bytes(uc.mem_read(0x1166C96C8 + queue * 2, 2), "little")
    assert count == 5
    buf = 0x1166C76C8 + queue * 4096
    regs = dict(struct.iter_unpack("<HH", uc.mem_read(buf, count * 4)))
    assert list(regs) == [3, 34, 35, 36, 37]
    # Stock submitter pads the odd batch then dispatches to the async worker.
    uc.reg_write(UC_ARM64_REG_X0, queue)
    uc.emu_start(0x11CCC30B0, 0x11CA9C8E0, count=1000)
    assert uc.reg_read(UC_ARM64_REG_PC) == 0x11CA9C8E0
    assert uc.reg_read(UC_ARM64_REG_X1) == buf
    assert uc.reg_read(UC_ARM64_REG_X0) == 6
    assert dict(struct.iter_unpack("<HH", uc.mem_read(buf, 20))) == regs
    # Bridge the OS mailbox with the actual count and buffer pointer. Start at
    # the serial worker's successful peripheral-setup branch, stop before DMA.
    job = ARG + 0x200
    uc.mem_write(job, struct.pack("<I4xQ", uc.reg_read(UC_ARM64_REG_X0), buf))
    uc.reg_write(UC_ARM64_REG_X24, job)
    uc.reg_write(UC_ARM64_REG_SP, TRACE_STOP - 0x100)
    uc.emu_start(0x11CA9C1FC, 0x11CA9C2B4, count=1000)
    assert uc.reg_read(UC_ARM64_REG_PC) == 0x11CA9C2B4
    payload = uc.mem_read(uc.reg_read(UC_ARM64_REG_X0), 20)
    assert payload == b"".join(bytes((0x81, 0, k, v)) for k, v in regs.items())
    return regs


HERE = Path(__file__).resolve().parent
CTX, OUT, STOP = 0x100000, 0x101000, 0x110000
# Full-area UHD low, APS-C UHD low, APS-C UHD high. Mode constructor indices.
MODES = {"NTSC": (0x40000016, 0x40000019, 0x4000001A), "CINEMA": (0x24000000A, 0x24000000C, 0x24000000B)}


def crops(p, words, modes=MODES, aspect=2):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(M.P06_BASE, (len(p) + 4095) & ~4095)
    uc.mem_write(M.P06_BASE, p)
    uc.mem_map(CTX, 0x20000)
    uc.mem_map(0x116000000, 0x1000000)
    uc.mem_map(0x10F870000, 0x20000)
    for r in words:
        va = int(r["va"], 16)
        if M.P06_BASE <= va < M.P06_BASE + len(p):
            assert int.from_bytes(uc.mem_read(va, 8), "little") == int(r["stock"], 16)
            uc.mem_write(va, struct.pack("<Q", int(r["patch"], 16)))
    # External camera and display state queries return zero. No electronic zoom,
    # highlight crop or stabilization. Execute the real mode accessors and crop math.
    for va in (
        0x11CB9DBB0,
        0x11CC96210,
        0x11CC96440,
        0x11CC85E30,
        0x11CC95F30,
        0x11CC95E70,
        0x11CC961D0,
        0x11CC85F20,
        0x11CC7B6E0,
        0x11CC7B7B0,
    ):
        uc.mem_write(va, bytes.fromhex("00008052c0035fd6"))

    def call(pc, *args):
        for i, value in enumerate(args):
            uc.reg_write(UC_ARM64_REG_X0 + i, value)
        uc.reg_write(UC_ARM64_REG_LR, STOP)
        uc.reg_write(UC_ARM64_REG_SP, STOP - 32)
        uc.emu_start(pc, STOP, count=4000)
        assert uc.reg_read(UC_ARM64_REG_PC) == STOP
        return uc.reg_read(UC_ARM64_REG_X0)

    results = {}
    for system, indices in modes.items():
        rows = []
        for mode in indices:
            call(0x11CB9D790, mode, CTX)
            driver = call(0x11CB9F260, CTX)
            uc.mem_write(OUT, bytes(8))
            call(0x11CBE9F20, CTX, aspect, 0, 0, 0, 0, OUT)
            rows.append((driver, *struct.unpack("<II", uc.mem_read(OUT, 8))))
        results[system] = rows
    return results


ANA_MODES = {"NTSC": (0x40000006, 0x40000007), "CINEMA": (0x240000002, 0x240000001)}


def main():
    import fw_locate

    if not __debug__:
        raise RuntimeError("assertions required")
    _, p, _, q = M._load_bins()
    images = [(P05, Path(fw_locate.require_partition("p05")).read_bytes()), (M.P06_BASE, p), (M.P09_BASE, q)]
    stock_uhd = crops(p, [])
    for rows in crops(p, [], ANA_MODES, 0).values():
        assert rows == [(13, 3536, 2656)] * 2
    specs = json.loads((HERE / "plans_ana.json").read_text())
    assert [s["name"] for s in specs] == list(PROFILES)
    extra = json.loads((HERE / "extra_rates.json").read_text())
    assert extra == extra_rates(p, q)
    for original in specs.copy():
        name = original["name"]
        assert original == generate_ana(name, p, q)
        words = original["firmware_words"] + extra[name]
        if name == "A465":
            full = json.loads((HERE.parents[1] / "spec/video_6k65.json").read_text())
            (pointer,) = [r for r in full["firmware_words"] if int(r["patch"], 16) == 0x11E675FC0]
            pointer["patch"] = hex(0x11E675F80)
            words.extend(full["firmware_words"])
        specs.append({**original, "name": "B" + name[1:], "firmware_words": words})
    for spec in specs:
        name = spec["name"]
        words = spec["firmware_words"]
        w, h = spec["frame"]
        patched = bytearray(p)
        for word in words:
            a = int(word["va"], 16)
            assert not M.LUT_DRV_BASE <= a < M.LUT_DRV_BASE + 0x220
            assert not 0x11E3F5218 <= a < 0x11E3F52D8
            assert a != 0x11CCC3B88
            if M.P06_BASE <= a < M.P06_BASE + len(p):
                struct.pack_into("<Q", patched, a - M.P06_BASE, int(word["patch"], 16))

        def read(fmt, va, patched=patched):
            return struct.unpack_from("<" + fmt, patched, va - M.P06_BASE)

        assert read("II", M.LUT_DRV_BASE + 4 * 43) == (13, 13)
        assert read("I", BASE + 0x84) == (12,)
        assert read("HH", BASE + 0x3A) == (4160, 3088)
        assert read("HH", BASE + 0x30) == (4184, 3130)
        assert read("H", BASE + 0x82) == (3164,)
        assert read("3H", BASE + 0x92) == (85, 2, 12)
        for system, rows in crops(p, words, ANA_MODES, 0).items():
            assert rows == [(13, w, h)] * 2
            print(name, system, rows)
        assert crops(p, words) == stock_uhd
        if name.startswith("B"):
            additional = {"PAL": (0x140000005, 0x140000004), "NTSC": (0x40000005,)}
            for rows in crops(p, words, additional, 0).values():
                assert all(row == (13, w, h) for row in rows)
            for addr in (0x11D55AC20, 0x11D55A9E0, 0x11D55B220):
                assert read("II", addr + 4) == (w, h)
        if name == "B465":
            full_modes = {"full": (0x40000000, 0x40000001, 0x240000000, 0x140000000)}
            assert crops(p, words, full_modes, 1)["full"] == [(1, 4768, 3968)] * 4
            assert read("Q", 0x11CCC5328) == (0x10FA6DB28,)
            assert read("Q", 0x11D627E18) == (0x11E675F80,)
            assert all(read("II", addr + 4) == (4768, 3968) for addr, _ in M.OG6K_24_25_30P_DESCS)
        for queue in (0, 1):
            assert trace(images, 13, words, queue) == {3: 1, 34: 23, 35: 2, 36: 8, 37: 6}
        manifest = json.loads((HERE / "dist" / name / "manifest.json").read_text())
        video = manifest["video_" + name]
        assert video["adc_bits"] == 12 and video["sensor_driver"] == "0x0D"
        estimates = {"24": 20, "48": 20, "23.98": 19.712, "47.95": 19.712}
        if name.startswith("B"):
            estimates.update({"25": 19.2, "50": 19.2, "29.97": 19.712})
        assert video["estimated_readout_ms"] == estimates
        assert [
            (int(r["address"], 16), int(r["stock"], 16), int(r["new"], 16)) for r in video["firmware_words"]
        ] == [tuple(int(r[k], 16) for k in ("va", "stock", "patch")) for r in words]
        with zipfile.ZipFile(HERE / "dist" / name / (name + ".zip")) as archive:
            assert set(archive.namelist()) == set(manifest["sd_root_files"])
            for k, v in manifest["sd_root_files"].items():
                assert hashlib.sha256(archive.read(k)).hexdigest() == v["sha256"]
            assert archive.read("S9GYRO.CFG").startswith(("MODE=" + name + "\r\n").encode())
            assert archive.read("S9GYRO.DAT")[:4] == name.encode()
        print(name, "12-bit window, register queues, UHD regression, archive passed")

    verify_usb(p, words)


def verify_usb(p, b465_words):
    """B465-USB960: B465 plus the live view size table, run on the real firmware code."""
    manifest = json.loads((HERE / "dist/B465-USB960/manifest.json").read_text())
    with zipfile.ZipFile(HERE / "dist/B465-USB960/B465-USB960.zip") as archive:
        for k, v in manifest["sd_root_files"].items():
            assert hashlib.sha256(archive.read(k)).hexdigest() == v["sha256"]
    rows = [[int(r[k], 16) for k in ("address", "stock", "new")] for r in manifest["video_B465"]["firmware_words"]]
    assert rows[:-2] == [[int(r[k], 16) for k in ("va", "stock", "patch")] for r in b465_words]

    def sizes(words):
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        uc.mem_map(M.P06_BASE, (len(p) + 4095) & ~4095)
        uc.mem_write(M.P06_BASE, p)
        uc.mem_map(0x100000, 0x11000)
        # The function also copies one firmware variable, left at zero here.
        pointer = int.from_bytes(uc.mem_read(0x11C9C5678, 8), "little") + 0xC78
        uc.mem_map(pointer & ~4095, 4096)
        for a, old, new in words:
            assert int.from_bytes(uc.mem_read(a, 8), "little") == old
            uc.mem_write(a, struct.pack("<Q", new))
        found = []
        for code in range(9):
            uc.mem_write(OUT, bytes(16))
            uc.reg_write(UC_ARM64_REG_X0, OUT)
            uc.reg_write(UC_ARM64_REG_X1, code)
            uc.reg_write(UC_ARM64_REG_LR, STOP)
            uc.reg_write(UC_ARM64_REG_SP, STOP - 32)
            uc.emu_start(0x11C9C5510, STOP, count=200)
            assert uc.reg_read(UC_ARM64_REG_PC) == STOP
            found.append(struct.unpack("<II", uc.mem_read(OUT, 8)))
        return found

    before, after = sizes([]), sizes(rows[-2:])
    assert (before[6], after[6]) == ((1280, 960), (1440, 1080))
    assert before[:6] + before[7:] == after[:6] + after[7:]
    print("B465-USB960 word list, live view sizes, archive passed")


if __name__ == "__main__":
    main()
