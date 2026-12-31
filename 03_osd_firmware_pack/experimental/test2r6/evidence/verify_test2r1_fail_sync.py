# -*- coding: utf-8 -*-
"""Unicorn tests on REAL compiled S9CORE code for Test2-R1 failure-exit mask/SD reconciliation.

Runs both the delivered Test2 binary (must reproduce B1/B2/B5/B3 mask desync) and the
patched binary (must reconcile M3_INDEP_MASK and S9MOD.CFG to live hardware).
"""
from __future__ import annotations
import importlib.util, json, struct, sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UcError
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parent
KIT_ROOT = r"<LOCAL_S9_WORKSPACE>"
if KIT_ROOT not in sys.path:
    sys.path.insert(0, KIT_ROOT)

CODE_BASE = 0x11F200000
VA_BASE = 0x10F000000
END_PC = CODE_BASE + 0x3FF00
SP_INIT = CODE_BASE + 0x3D000
CARD_READ = 0x11CB246A0
CARD_WRITE = 0x11CB245C0
IC_IALLU = 0x11C339188
DLY_TSK = 0x10F959F40
RET_INSN = struct.pack("<I", 0xD65F03C0)


LABELS = ("__m3_build_rows", "__m3_pair_toggle", "__m3_toggle_standalone", "__m3_restore_all")

def get_offsets(lang, path, mod_name):
    import importlib.machinery, importlib
    lang_dir = str(ROOT / lang)
    sys.path[:] = [x for x in sys.path if x not in (str(ROOT / "CN"), str(ROOT / "EN"))]
    sys.path.insert(0, lang_dir)
    for k in ("s9font_ext", "osd_rc9"):
        sys.modules.pop(k, None)
    m = load_mod(mod_name, path)
    offs = {l: m.label_offset(l) for l in LABELS}
    return m, offs

def load_mod(suffix, path):
    import importlib.machinery, importlib
    lang_pkg = "kit.s9mod.arm.src"
    importlib.import_module(lang_pkg)
    name = f"{lang_pkg}._cb_{suffix}"
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    m = importlib.util.module_from_spec(spec)
    m.__package__ = lang_pkg
    sys.modules[name] = m
    loader.exec_module(m)
    return m


class Sim:
    def __init__(self, blob, mod, pkg, offs):
        self.mod = mod
        self.offs = offs
        self.pkg = pkg
        self.uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.pages = set()
        self.map_region(CODE_BASE, 0x60000)
        self.uc.mem_write(CODE_BASE, blob)
        self.map_region(VA_BASE, 0x100000)
        self.uc.mem_write(VA_BASE, pkg)
        self.M3 = CODE_BASE + mod.M3_AREA_OFF
        self.CB = self.M3 - (mod.M3_AREA_OFF - mod.CB_OFF)
        self.fake_sd = bytearray(0x1C)  # initial zero record (valid CFG not required)
        self.sd_writes = 0

        # Populate stock bytes at every op target (patch -> val_a, bulk -> zeros).
        for idx in range(25):
            for off, _k, _vb in self.ops_of(idx):
                va = VA_BASE + off
                self.map_region(va & ~0xFFFF, 0x10000)
        # Bulk targets must start at 0 and patches at val_a; write patches after bulk zero-init is default 0.
        for idx in range(25):
            for off, k, val in self.ops_of(idx):
                if k == 1:
                    self.uc.mem_write(VA_BASE + off, struct.pack("<I", val))

        for addr in (CARD_READ, CARD_WRITE, IC_IALLU, DLY_TSK):
            self.map_region(addr & ~0xFFF, 0x1000)
            self.uc.mem_write(addr, RET_INSN)
        self.uc.hook_add(UC_HOOK_CODE, self._ext_hook, begin=CARD_READ, end=CARD_READ)
        self.uc.hook_add(UC_HOOK_CODE, self._ext_hook, begin=CARD_WRITE, end=CARD_WRITE)
        self.uc.hook_add(UC_HOOK_CODE, self._ext_hook, begin=IC_IALLU, end=IC_IALLU)
        self.uc.hook_add(UC_HOOK_CODE, self._ext_hook, begin=DLY_TSK, end=DLY_TSK)

        # Globals as in __m3_worker_auto
        u = self.uc
        u.reg_write(UC_ARM64_REG_X28, self.M3)
        u.reg_write(UC_ARM64_REG_X21, self.M3 - mod.M3_AREA_OFF)
        u.reg_write(UC_ARM64_REG_X19, self.CB)
        u.reg_write(UC_ARM64_REG_X22, VA_BASE)
        # Build M3_ROWT with real code.
        rc, err = self.call("__m3_build_rows", 0)
        assert err is None and rc == 0, (err, hex(rc))
        # Persist record active_mode_id = 0
        u.mem_write(self.CB + 0x70, struct.pack("<I", 0))

    def map_region(self, addr, size):
        a = addr & ~0xFFFF
        end = (addr + size + 0xFFFF) & ~0xFFFF
        while a < end:
            if a not in self.pages:
                self.uc.mem_map(a, 0x10000)
                self.pages.add(a)
            a += 0x10000

    def _ext_hook(self, u, addr, size, user):
        lr = u.reg_read(UC_ARM64_REG_X30)
        if addr == CARD_WRITE:
            p = u.reg_read(UC_ARM64_REG_X1)
            n = u.reg_read(UC_ARM64_REG_W2)
            self.fake_sd[:] = bytes(u.mem_read(p, n))
            self.sd_writes += 1
            u.reg_write(UC_ARM64_REG_W0, n)
        elif addr == CARD_READ:
            p = u.reg_read(UC_ARM64_REG_X1)
            n = u.reg_read(UC_ARM64_REG_W2)
            u.mem_write(p, bytes(self.fake_sd[:n]).ljust(n, b"\0"))
            u.reg_write(UC_ARM64_REG_W0, n)
        else:
            u.reg_write(UC_ARM64_REG_W0, 0)
        u.reg_write(UC_ARM64_REG_PC, lr)

    def ops_of(self, idx):
        pkg = self.pkg
        pbase = 0x50 + 40 * idx
        op_off, op_cnt = struct.unpack_from("<II", pkg, pbase + 28)
        out = []
        for j in range(op_cnt):
            o = op_off + 16 * j
            kind = pkg[o]
            delta, a, b = struct.unpack_from("<III", pkg, o + 4)
            out.append((delta, kind, a))
        return out

    def first_patch_site(self, idx, exclude_idx=None):
        ex = set()
        if exclude_idx is not None:
            ex = {VA_BASE + off for off, k, _a in self.ops_of(exclude_idx) if k == 1}
        for off, k, _val in self.ops_of(idx):
            if k == 1 and (VA_BASE + off) not in ex:
                return VA_BASE + off
        raise RuntimeError("no suitable patch op")

    def call(self, label, w0):
        u = self.uc
        addr = CODE_BASE + 0x40 + self.offs[label]
        u.reg_write(UC_ARM64_REG_X0, w0)
        u.reg_write(UC_ARM64_REG_SP, SP_INIT)
        u.reg_write(UC_ARM64_REG_X30, END_PC)
        # Re-assert persistent private-ABI globals before every external call.
        u.reg_write(UC_ARM64_REG_X28, self.M3)
        u.reg_write(UC_ARM64_REG_X21, self.M3 - self.mod.M3_AREA_OFF)
        u.reg_write(UC_ARM64_REG_X19, self.CB)
        u.reg_write(UC_ARM64_REG_X22, VA_BASE)
        try:
            u.emu_start(addr, END_PC, count=50_000_000)
            err = None
        except UcError as e:
            err = f"{e} pc={hex(u.reg_read(UC_ARM64_REG_PC))}"
        return u.reg_read(UC_ARM64_REG_W0), err

    def mask(self):
        return struct.unpack("<I", self.uc.mem_read(self.M3 + self.mod.M3_INDEP_MASK, 4))[0]

    def sd_mask(self):
        return struct.unpack_from("<I", self.fake_sd, 8)[0]

    def idx_by_pid(self, pid):
        for i in range(25):
            p = struct.unpack_from("<H", self.pkg, 0x50 + 40 * i)[0]
            if p == pid:
                return i
        raise KeyError(hex(pid))


def run_scenarios(blob, mod, pkg, offs, lang_current):
    S0B, LT, RAW, K1, SOFT = 0x000B, 0x011D, 0x011E, 0x0113, 0x0114
    out = {}
    st_stock, st_restore = mod.ST_M3_STOCK, mod.ST_M3_RESTORE

    # B1 (R2): S0B+LT on, RAW corrupted, open RAW -> LT fully restored, dirty RAW stock-cleared, RAW applied.
    s = Sim(blob, mod, pkg, offs)
    i_s0b, i_lt, i_raw = s.idx_by_pid(S0B), s.idx_by_pid(LT), s.idx_by_pid(RAW)
    r1, e1 = s.call("__m3_toggle_standalone", i_s0b)
    r2, e2 = s.call("__m3_toggle_standalone", i_lt)
    assert (r1, e1, r2, e2) == (0, None, 0, None), (hex(r1), e1, hex(r2), e2)
    pre_mask, pre_sd = s.mask(), s.sd_mask()
    site = s.first_patch_site(i_raw, exclude_idx=i_lt)
    cur = struct.unpack("<I", s.uc.mem_read(site, 4))[0]
    s.uc.mem_write(site, struct.pack("<I", cur ^ 0x80000000))
    rc, err = s.call("__m3_toggle_standalone", i_raw)
    lt_site = s.first_patch_site(i_lt)
    # find val_a of that lt_site
    lt_val_a = next(a for off, k, a in s.ops_of(i_lt) if k == 1 and VA_BASE + off == lt_site)
    lt_now_stock = struct.unpack("<I", s.uc.mem_read(lt_site, 4))[0] == lt_val_a
    out["B1"] = {"rc_ok": rc == 0 and err is None, "err": err, "lt_now_stock": lt_now_stock,
                 "pre_mask": pre_mask, "pre_sd": pre_sd, "mask": s.mask(), "sd_mask": s.sd_mask()}

    # B2 (R2): S0B+RAW on, LT dirty(off), toggle S0B off -> cleanup restores RAW and dirty LT, then S0B off.
    s = Sim(blob, mod, pkg, offs)
    i_s0b, i_lt, i_raw = s.idx_by_pid(S0B), s.idx_by_pid(LT), s.idx_by_pid(RAW)
    s.call("__m3_toggle_standalone", i_s0b)
    r2, e2 = s.call("__m3_toggle_standalone", i_raw)
    assert r2 == 0 and e2 is None, (hex(r2), e2)
    pre_mask = s.mask()
    lsite = s.first_patch_site(i_lt, exclude_idx=i_raw)
    lcur = struct.unpack("<I", s.uc.mem_read(lsite, 4))[0]
    s.uc.mem_write(lsite, struct.pack("<I", lcur ^ 0x80000000))
    rc, err = s.call("__m3_toggle_standalone", i_s0b)
    raw_site = s.first_patch_site(i_raw, exclude_idx=i_lt)
    raw_val_a = next(a for off, k, a in s.ops_of(i_raw) if k == 1 and VA_BASE + off == raw_site)
    raw_off = struct.unpack("<I", s.uc.mem_read(raw_site, 4))[0] == raw_val_a
    out["B2"] = {"rc_ok": rc == 0 and err is None, "err": err, "raw_turned_off": raw_off,
                 "pre_mask": pre_mask, "mask": s.mask(), "sd_mask": s.sd_mask()}

    # B5: K1 on, SOFT dirty(off), toggle SOFT on -> legacy ARRI swap restores K1 then target stock fails.
    s = Sim(blob, mod, pkg, offs)
    i_k1, i_soft = s.idx_by_pid(K1), s.idx_by_pid(SOFT)
    r1, e1 = s.call("__m3_toggle_standalone", i_k1)
    assert r1 == 0 and e1 is None, (hex(r1), e1)
    pre_mask = s.mask()
    ksite = s.first_patch_site(i_soft)
    rp_addr = CODE_BASE + 0x40 + mod.label_offset("__m3_restore_profile") if "__m3_restore_profile" in getattr(mod, "_cache", {}) else None
    # Compute __m3_restore_profile offset via mod.label_offset using CN/EN sys.path already set by get_offsets.
    sys.path.insert(0, str(ROOT / lang_current))
    rp_addr = CODE_BASE + 0x40 + mod.label_offset("__m3_restore_profile")
    state = {"done": False}
    h2 = [None]
    def on_ret(u, addr, size, user):
        if not state["done"]:
            state["done"] = True
            kcur = struct.unpack("<I", u.mem_read(ksite, 4))[0]
            u.mem_write(ksite, struct.pack("<I", kcur ^ 0x80000000))
            u.hook_del(h2[0])
    def on_rp(u, addr, size, user):
        lr = u.reg_read(UC_ARM64_REG_X30)
        h2[0] = u.hook_add(UC_HOOK_CODE, on_ret, begin=lr, end=lr)
        u.hook_del(h1)
    h1 = s.uc.hook_add(UC_HOOK_CODE, on_rp, begin=rp_addr, end=rp_addr)
    rc, err = s.call("__m3_toggle_standalone", i_soft)
    assert state["done"], "restore_profile was not reached in B5"
    k1_site, k1_val_a = next((VA_BASE + off, a) for off, k, a in s.ops_of(i_k1) if k == 1 and VA_BASE + off != ksite)
    k1_now_stock = struct.unpack("<I", s.uc.mem_read(k1_site, 4))[0] == k1_val_a
    out["B5"] = {"rc_ok": rc in (st_stock, mod.ST_M3_PRECHECK) and err is None, "rc": hex(rc), "k1_now_stock": k1_now_stock, "err": err,
                 "pre_mask": pre_mask, "mask": s.mask(), "sd_mask": s.sd_mask()}

    # B3: active_mode_id bogus -> restore_all early __ra_fail with stale mask; reconcile.
    s = Sim(blob, mod, pkg, offs)
    i_s0b = s.idx_by_pid(S0B)
    s.call("__m3_toggle_standalone", i_s0b)
    s.uc.mem_write(s.M3 + mod.M3_INDEP_MASK, struct.pack("<I", 0x81))
    s.uc.mem_write(s.CB + 0x70, struct.pack("<I", 0xDEAD))
    rc, err = s.call("__m3_restore_all", 0)
    out["B3"] = {"rc_ok": rc != 0 and err is None, "rc": hex(rc), "err": err, "mask": s.mask(), "sd_mask": s.sd_mask()}

    # Normal sanity: S0B -> LT -> RAW mutual exclusion on real binary still clean (fresh Sim).
    s = Sim(blob, mod, pkg, offs)
    seq = []
    for pid in (S0B, LT, RAW, LT):
        rc, err = s.call("__m3_toggle_standalone", s.idx_by_pid(pid))
        seq.append((hex(pid), hex(rc), err, hex(s.mask()), hex(s.sd_mask())))
    out["normal_seq"] = seq
    return out


def main():
    results = {"old_reproduces_bugs": {}, "new_all_pass": {}}
    all_new_ok = True
    for lang in ("CN", "EN"):
        pkg = (ROOT / "out" / f"S9MOD_{lang}.PKG").read_bytes()
        mod_new, off_new = get_offsets(lang, ROOT / lang / "candidate_b.py", f"{lang}_t2r1_new")
        mod_old, off_old = get_offsets(lang, ROOT / lang / "candidate_b.py.test2_delivered", f"{lang}_t2r1_old")
        old_blob = (ROOT.parent / "vTest2_delivery" / f"unpacked_{lang}" / "S9CORE.BIN").read_bytes()
        new_blob = (ROOT / "out" / f"S9CORE_v125_{lang}.BIN").read_bytes()
        ro = run_scenarios(old_blob, mod_old, pkg, off_old, lang)
        rn = run_scenarios(new_blob, mod_new, pkg, off_new, lang)
        old_repro = (ro["B1"]["mask"] == 0x3 and ro["B1"]["sd_mask"] == 0x3
                     and ro["B2"]["mask"] == 0x81 and ro["B2"]["sd_mask"] == 0x81
                     and ro["B5"]["k1_now_stock"] and ro["B5"]["mask"] == 0x10 and ro["B5"]["sd_mask"] == 0x10
                     and ro["B3"]["mask"] == 0x81)
        new_ok = (rn["B1"]["rc_ok"] and rn["B1"]["lt_now_stock"] and rn["B1"]["mask"] == 0x81 and rn["B1"]["sd_mask"] == 0x81
                  and rn["B2"]["rc_ok"] and rn["B2"]["raw_turned_off"] and rn["B2"]["mask"] == 0x0 and rn["B2"]["sd_mask"] == 0x0
                  and rn["B5"]["rc_ok"] and rn["B5"]["k1_now_stock"] and rn["B5"]["mask"] == 0x0 and rn["B5"]["sd_mask"] == 0x0
                  and rn["B3"]["rc_ok"] and rn["B3"]["mask"] == 0x1 and rn["B3"]["sd_mask"] == 0x1
                  and [x[3] for x in rn["normal_seq"]] == ["0x1", "0x3", "0x81", "0x3"])
        results["old_reproduces_bugs"][lang] = {"ok": old_repro, "detail": ro}
        results["new_all_pass"][lang] = {"ok": new_ok, "detail": rn}
        all_new_ok &= old_repro and new_ok
        print(lang, "OLD reproduces B1/B2/B3/B5 desync:", old_repro, "| NEW all reconciled + normal seq ok:", new_ok)
        for k in ("B1", "B2", "B5", "B3"):
            print("  OLD", k, {x: ro[k][x] for x in ("mask", "sd_mask", "rc_ok", "err")})
            print("  NEW", k, {x: rn[k][x] for x in ("mask", "sd_mask", "rc_ok", "err")})
        print("  NEW normal_seq:", rn["normal_seq"])
    (ROOT / "out" / "test2r2_fail_sync_verify.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    raise SystemExit(0 if all_new_ok else 1)


if __name__ == "__main__":
    main()
