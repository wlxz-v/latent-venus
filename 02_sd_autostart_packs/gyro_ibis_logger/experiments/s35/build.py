import argparse
import struct
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
import layout as L


def build(name, diagnostic=False, usb_high=False):
    """Build one profile per process so cached ARM64 assemblies stay isolated."""
    L.configure_s35(name, diagnostic, usb_high)
    import camera_model as model

    files, manifest = model.FILES, model.MANIFEST
    # The camera-tested A443 had the stock autofocus row. No current build is camera-tested.
    tested = False
    manifest.update(
        camera_tested=tested,
        camera_tested_modes=[name] if tested else [],
        modes={"CHECK": 0, name: 7},
        pack="experimental_" + name,
    )
    del manifest["video_4KOG60"]
    info = manifest.pop("video_6K65")
    info.update(
        camera_tested=tested,
        camera_tested_rates_with_logger=["23.98", "47.95"] if tested else [],
        frame=L.ANA[name],
        sensor_target=L.VIDEO_SPECS[7]["sensor_target"],
        sensor_timing_measured=False,
        writes_jsonl=True,
        jsonl_only=True,
        rates=[v[0] for v in L.VIDEO.values()],
        estimated_readout_ms={v[0]: v[3] for v in L.VIDEO.values()},
        tile_rows_address=[hex(L.TILES_65 + i) for i in (8, 24, 48)],
        donor="MOV 3.3K APS-C 4:3 HEVC",
        sensor_driver="0x0D",
        adc_bits=12,
        selector_checks={hex(a): hex(v) for a, v in L.ANA_GUARDS},
        expected_vertical_pair=[535, 1544],
    )
    manifest["logger_change"]["effect"] = "Only combined JSONL. Skip unmatched or unsynchronized clips."
    manifest["video_" + name] = info
    words = L.video_words(7)
    if name in L.ALL_RATES:
        info["selector_checks"] = {hex(a): hex(v) for a, v in L.ANA_GUARDS}
        info["rates"] = [L.VIDEO[i][0] for i in range(1, 8)]
        info["estimated_readout_ms"] = {L.VIDEO[i][0]: L.VIDEO[i][3] for i in range(1, 8)}
    if name == "B465":
        info["full_height"] = {
            "frame": L.FULL_HEIGHT_65,
            "donor": "MOV 6K FULL 3:2 HEVC",
            "rates": [L.VIDEO[i][0] for i in L.FULL_PAGES.values()],
            "estimated_readout_ms": 25.0,
            "tile_columns_address": hex(L.FULL_TILES),
            "driver_word": hex(L.ACTIVE_DRIVER),
        }
    count = {"A443": 83, "A465": 84, "B443": 98, "B465": 119}[name] + 2 * usb_high
    assert len({a for a, _, _ in words}) == len(words) == count
    assert files["S9GYRO.DAT"][:4] == name.encode()
    verify(model, words, count)
    dest_name = name + ("-USB960" if usb_high else "") + ("-diag" if diagnostic else "")
    if usb_high:
        assert set(L.USB_HIGH_WORDS) <= set(words)
        manifest["pack"] = "experimental_" + dest_name
        manifest["usb_high"] = "size table 1440x1080, gives 1440x960 JPEG over USB"
    manifest["diagnostic"] = diagnostic
    dest = HERE / "dist" / dest_name
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "manifest.json").write_bytes(model.build_pack.manifest_bytes(manifest))
    with zipfile.ZipFile(dest / (dest_name + ".zip"), "w") as z:
        for filename, data in files.items():
            z.writestr(zipfile.ZipInfo(filename), data)
    print(dest_name, "passed")


def verify(model, words, count):
    assert (0x11CCC3C10, 0xF94023E0528056B4, 0xF94023E0528042F4) in words
    assert (0x11E3F5118, 0xC0B200000, 0xC0C5C0000) in words
    assert (0x11E3F5128, 0xC00020053000D, 0xC00020055000D) in words
    for a, v in L.ANA_GUARDS:
        cam = model.Camera(None)
        cam.uc.mem_write(a, struct.pack("<I", v ^ 1))
        cam.boot()
        unchanged = count - int(any(va == (a & ~7) for va, _, _ in words))
        assert cam.video(7) == (unchanged, 0) and cam.state(L.S_VID) == model.extension.V_REFUSED, hex(a)
    assert model.Camera("6K65").boot().video(7) == (count, 0)
    from unicorn import UC_HOOK_MEM_READ

    fault = model.Camera(None)
    addr = words[count // 2][0]
    reads = []

    def on_read(uc, access, address, size, value, user):
        reads.append(address)
        if len(reads) == 3:
            uc.mem_write(addr, struct.pack("<Q", 1234))

    fault.uc.hook_add(UC_HOOK_MEM_READ, on_read, begin=addr, end=addr + 7)
    fault.boot()
    assert fault.video(7) == (count, 0) and fault.state(L.S_VID) == model.extension.V_FAILED
    late = model.Camera(None, p09=False).boot()
    late.tick(10)
    assert late.video(7) == (count, 0)
    late.unpack_p09()
    late.tick(15)
    assert late.video(7) == (0, count)
    for refused in (False, True):
        cam = model.Camera(None)
        if refused:
            a, old, _ = words[-1]
            cam.uc.mem_write(a, struct.pack("<Q", old ^ 1))
        cam.boot()
        if not refused:
            cam.boot()
        cam.tick(20)
        assert ("NOT applied" if refused else f"{count} of {count}") in cam.status(), cam.status()
        for a, old, new in words:
            expected = old ^ int(a == words[-1][0]) if refused else new
            assert cam.rd(a, 8) == struct.pack("<Q", expected)
        cases = [(13, 500500, 2), (13, 1001000, 4), (13, 1000000, 3), (13, 500000, 1), (13, 400400, 0)]
        if L.S35 in L.ALL_RATES:
            cases += [(13, 960000, 5), (13, 800800, 6), (13, 480000, 7)]
        if L.S35 == "B465":
            cases += [
                (1, 800800, 11),
                (1, 960000, 10),
                (1, 1000000, 8),
                (1, 1001000, 9),
                (1, 500500, 0),
                (7, 800800, 0),
                (13, 800800, 6),
            ]
        for number, (driver, ticks, page) in enumerate(cases, 7701):
            if L.S35 == "B465":
                cam.uc.mem_write(L.ACTIVE_DRIVER, struct.pack("<I", driver))
            gyro, ibis, lag = cam.record(number, 1800, ticks)
            if L.S35 == "B465":
                # Change mode before the writer runs. It must use the queued driver.
                cam.uc.mem_write(L.ACTIVE_DRIVER, struct.pack("<I", 1 if driver == 13 else 13))
            cam.tick(20)
            filename = L.g.expected_path(103, number, "JSONL")
            outputs = {k for k in cam.out if k.startswith(filename.rsplit(".", 1)[0] + ".")}
            if refused or not page:
                assert not outputs, outputs
                continue
            fps, frame, crop, ro = L.VIDEO[page]
            assert outputs == {filename}, outputs
            assert cam.out[filename] == L.g.expected_jsonl(
                gyro, ibis[::2], 2, lag_ms=lag, fps=fps, frame=frame, crop=crop, readout_ms=ro
            ), fps
        assert cam.rd(L.TILES_65, 64) == L.TILES_65_DATA
        skipped = len(cases) if refused else sum(page == 0 for _, _, page in cases)
        assert f"not logged {skipped}," in cam.status(), cam.status()
        if L.S35 == "B465":
            assert cam.rd(L.FULL_TILES, 4) == struct.pack("<HH", 2, 75)
    if L.DIAGNOSTIC:
        assert "frame events" in cam.status() and "IBIS samples" in cam.status()
        check = model.Camera(None).boot()
        check.tick(20)
        check.record(7857, 1800, 500500)
        check.tick(20)
        assert "decision: file 7857" in check.status() and "page 2" in check.status(), check.status()
        check.record(7858, 1800, 500500, first_ms=None)
        check.tick(20)
        assert "decision: file 7858" in check.status() and "page 0" in check.status(), check.status()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    parser = argparse.ArgumentParser(description=build.__doc__)
    parser.add_argument("mode", choices=L.ANA)
    parser.add_argument("--diagnostic", action="store_true", help="add clip decision details to S9GYRO.TXT")
    parser.add_argument("--usb-high", action="store_true", help="raise USB live view High from 1280 to 1440 wide")
    args = parser.parse_args()
    build(args.mode, args.diagnostic, args.usb_high)
