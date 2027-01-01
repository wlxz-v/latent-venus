import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from s9auto_osd_loader import build_s9auto

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "warmboot"
ORIGINALS = {
    "CN": "e8d76d582876654195210681957b5dc578fcbacbaed68fcf11c01851d1fd6f77",
    "EN": "28440e9f7c5f20e3899c7db02333869a574422563a82cfea8a41af73d0354751",
}
MEMBER_ORDER = ("S9CORE.BIN", "S9MOD.PKG", "S9AUTO.BIN", "S9MOD.CFG",
                "S9GYRO.DAT", "S9GYRO.CFG", "S9FONT.BIN")
PACKS = {f"S9_0210_1.0.6_{lang}_warmboot.zip": ROOT / f"S9_0210_1.0.6_{lang}.zip"
         for lang in ORIGINALS}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_pack(members, target, files):
    with ZipFile(target, "w") as archive:
        for member in members:
            archive.writestr(member, files[member.filename])
    manifest = {member: digest(data) for member, data in files.items()}
    manifest[target.name] = digest(target.read_bytes())
    target.with_suffix(".json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def build_ltc(output):
    # 1.3.1 has its own loader and gyro module. Never mix with the 1.0.6 packs.
    import prores_ltc

    packs = {}
    for lang, expected in prores_ltc.pins.items():
        original = ROOT / "v1.3.1" / f"S9_0210_1.3.1_{lang}.zip"
        data = original.read_bytes()
        if digest(data) != expected:
            raise ValueError(original)
        with ZipFile(BytesIO(data)) as source:
            files = {name: source.read(name) for name in source.namelist()}
            target = output / f"{original.stem}_ltc.zip"
            packs[target] = (source.infolist(), files)
    symbols = prores_ltc.apply([files for _, files in packs.values()])
    output.mkdir(parents=True, exist_ok=True)
    for target, (members, files) in packs.items():
        write_pack(members, target, files)
    return dict.fromkeys(packs, symbols)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prores-ltc", action="store_true", help="build 1.3.1 EN/CN with optional LTC")
    if parser.parse_args().prores_ltc:
        for target in build_ltc(ROOT / "dist" / "ltc131"):
            print(target)
        return

    loader, metadata = build_s9auto()
    print(len(loader), digest(loader), metadata["headroom_bytes"])
    OUTPUT.mkdir(exist_ok=True)
    for name, original in PACKS.items():
        if digest(original.read_bytes()) != ORIGINALS[original.stem.split("_")[-1]]:
            raise ValueError(original)
        target = OUTPUT / name
        with ZipFile(original) as source:
            if tuple(source.namelist()) != MEMBER_ORDER:
                raise ValueError(source.namelist())
            files = {member: source.read(member) for member in MEMBER_ORDER}
            files["S9AUTO.BIN"] = loader
            write_pack(source.infolist(), target, files)
    (OUTPUT / "S9AUTO.BIN").write_bytes(loader)


if __name__ == "__main__":
    main()
