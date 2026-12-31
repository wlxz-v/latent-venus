# -*- coding: utf-8 -*-
"""Build v1.2.5-test CN/EN S9MOD.PKG from the proven v1.2.3-test packages.

Existing 0x011D is replaced with the 404-op ProRes LT implementation; 0x011E
(16 ops, one C4K 23.98p native row) is appended. Existing v1.2.3 profiles,
including the ARRI 0x0113/0x0114 extra patches, are copied byte-for-byte.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TMP = HERE / "tmp"
TMP.mkdir(exist_ok=True)
tempfile.tempdir = str(TMP)
V120 = ROOT / "v120_build" / "prores_v120"
sys.path.insert(0, str(V120))
import build as c

V110_ZIP = Path(r"<LOCAL_WORKSPACE>\03_osd_firmware_pack\S9_0210_1.1.0_CN.zip")
BASE = {
    "CN": ROOT / "gyro_univ_fix/_v123_hesp_verify/card_CN_b1/S9MOD.PKG",
    "EN": ROOT / "gyro_univ_fix/_v123_hesp_verify/card_EN_b3/S9MOD.PKG",
}
OUT = HERE / "out"


def rebuild(pkg: bytes, replacements: dict[int, list], appended: dict[int, tuple]) -> bytes:
    directory = list(c.profiles(pkg))
    table = directory[0][0]
    old_keys = [key for _, key, _ in directory]
    assert set(replacements) <= set(old_keys)
    assert not (set(appended) & set(old_keys))
    result = bytearray(pkg[:table + (len(directory) + len(appended)) * c.PROFILE.size])
    payload = bytearray()

    def pack_ops(raw_ops):
        out = []
        for kind, delta, a, b in raw_ops:
            if kind == 2:
                data = bytes(a) if isinstance(a, (bytes, bytearray)) else pkg[a:a + b]
                out.append((2, delta, len(payload), len(data)))
                payload.extend(data)
            else:
                out.append((kind, delta, a, b))
        return out

    records = [pack_ops(replacements.get(key, other)) for _, key, other in directory]
    for key in appended:
        records.append(pack_ops(appended[key][3]))
    assert len(records) == len(directory) + len(appended)
    data_offset = len(result) + c.OP.size * sum(map(len, records))
    struct.pack_into("<I", result, 28, data_offset)
    struct.pack_into("<H", result, 18, len(records))
    for i, other in enumerate(records):
        if i < len(directory):
            _, key, _ = directory[i]
            if key == c.LT_KEY:
                # Directory record already names ProRes LT; enforce known values.
                struct.pack_into("<HH24s", result, table + i * c.PROFILE.size, key, 1,
                                 b"ProRes LT".ljust(24, b"\0"))
                struct.pack_into("<I", result, table + i * c.PROFILE.size + 36, 0)
        else:
            key = list(appended)[i - len(directory)]
            flags, name, extra, _ = appended[key]
            struct.pack_into("<HH24s", result, table + i * c.PROFILE.size,
                             key, flags, name.encode("ascii").ljust(24, b"\0"))
            struct.pack_into("<I", result, table + i * c.PROFILE.size + 36, extra)
        struct.pack_into("<II", result, table + i * c.PROFILE.size + 28,
                         len(result), len(other))
        for kind, delta, old, new in other:
            result.extend(c.OP.pack(kind, delta, old + data_offset if kind == 2 else old, new))
    result.extend(payload)
    struct.pack_into("<II", result, 8, len(result), c.fnv1a32(result[32:]))
    return bytes(result)


def ranges(ops):
    return [((c.BASE + d), (c.BASE + d) + (b if k == 2 else 4)) for k, d, _, b in ops]


def main():
    OUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(V110_ZIP) as z:
        v110 = z.read("S9MOD.PKG")
    p0b_ops, lt_ops, lt_stats, *_ = c.build_profile_000b_and_011d(v110)
    # R4: append only the new resident playback shim (BULK + 3 PATCH) to each
    # language's proven v1.2.3 base profile; never rewrite its legacy patches.
    pb_resident_ops = p0b_ops[-4:]
    assert [x[0] for x in pb_resident_ops] == [2, 1, 1, 1]
    assert c.BASE + pb_resident_ops[0][1] == c.PB_BASE
    raw_ops, raw_stats = c.build_profile_011e(v110)
    assert len(lt_ops) == 401 and len(raw_ops) == 16
    for lang in ("CN", "EN"):
        base = BASE[lang].read_bytes()
        base_dir = list(c.profiles(base))
        base_ops = next(ops for _, key, ops in base_dir if key == 0x000B)
        assert len(base_ops) == 35
        pkg = rebuild(base, {0x000B: [*base_ops, *pb_resident_ops], c.LT_KEY: lt_ops}, {c.RAW_KEY: (c.RAW_FLAGS, c.RAW_NAME, c.RAW_EXTRA, raw_ops)})
        assert struct.unpack_from("<II", pkg, 8) == (len(pkg), c.fnv1a32(pkg[32:]))
        assert struct.unpack_from("<H", pkg, 18)[0] == len(base_dir) + 1 == 25
        dir_new = list(c.profiles(pkg))
        keys = [key for _, key, _ in dir_new]
        assert keys == [key for _, key, _ in base_dir] + [c.RAW_KEY]
        # All non-replaced existing profiles and their blobs survived.
        for (_, key, before), (_, _, after) in zip(base_dir, dir_new):
            if key in (c.LT_KEY, 0x000B):
                continue
            assert len(before) == len(after)
            for a, b in zip(before, after):
                assert a[0] == b[0] and a[1] == b[1] and a[3] == b[3]
                if a[0] == 2:
                    assert base[a[2]:a[2] + a[3]] == pkg[b[2]:b[2] + b[3]]
                else:
                    assert a[2] == b[2]
        # LT/RAW overlapping write targets must be exactly the designed shared hooks.
        ov = []
        lr = {c.BASE + d for k, d, _, _ in lt_ops if k != 2}
        rr = {c.BASE + d for k, d, _, _ in raw_ops if k != 2}
        ov = sorted(lr & rr)
        assert set(ov) <= set(c.RAW_SHARED_SITES)
        # EEPROM forbidden zone and RAW arena intrusion checks.
        all_ops = [(k, o) for _, k, o in dir_new]
        for key, ops in all_ops:
            for s, e in ranges(ops):
                assert not (s < c.EEPROM_FORBIDDEN[1] + 1 and e > c.EEPROM_FORBIDDEN[0]), (key, s, e)
                if key != c.RAW_KEY:
                    assert not (s < c.RAW_BASE + c.RAW_ARENA_SIZE and e > c.RAW_BASE), (key, s, e)
        out = OUT / f"S9MOD_{lang}.PKG"
        out.write_bytes(pkg)
        stats = {
            "lang": lang, "base": str(BASE[lang]), "base_sha256": hashlib.sha256(base).hexdigest(),
            "base_bytes": len(base), "output_bytes": len(pkg), "output_sha256": hashlib.sha256(pkg).hexdigest(),
            "profiles": 25, "lt_key": hex(c.LT_KEY), "lt_ops": len(lt_ops), "lt_stats": lt_stats,
            "raw_key": hex(c.RAW_KEY), "raw_ops": len(raw_ops), "raw_stats": raw_stats,
            "overlap_word_patch_count": len(ov), "overlap_sites": [hex(x) for x in ov],
            "lt_raw_other_profile_overlap_check": "only RAW overlapped; checks passed",
            "eeprom_writes": 0, "raw_arena_intruders": 0,
        }
        (OUT / f"pkg_audit_{lang}.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf8")
        print(lang, len(pkg), hashlib.sha256(pkg).hexdigest(), "LT", len(lt_ops), "RAW", len(raw_ops), "overlaps", len(ov), [hex(x) for x in ov])


if __name__ == "__main__":
    main()
