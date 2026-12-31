# -*- coding: utf-8 -*-
"""Offline Unicorn unit matrix for the v1.2.5test LT/RAW pair dispatcher.

The real assembled toggle / pair / cleanup instructions execute. Only hardware-
facing helpers (patch apply/restore, stock verify, cache flush, mask sync and
persist) are replaced by a deterministic abstract model.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UcError
from unicorn.arm64_const import *

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import build_core  # noqa: E402

CODE = 0x10000000
STACK = 0x20000000
STACK_TOP = STACK + 0xF000
SENTINEL = 0x20010000
CTX = 0x30000000
STATE = 0x30002000
IC = 0x11C339188
EV_NONE = 0xFFFFFFFF
S0B, LT, RAW, K1, SOFT = range(5)
NAMES = {S0B: 'S0B', LT: 'LT', RAW: 'RAW', K1: 'K1', SOFT: 'SOFT'}

STUBS = [
    '__m3_profile_id', '__m3_find_profile', '__indep_applied', '__indep_patch_applied',
    '__m3_verify_stock', '__m3_restore_profile', '__m3_precheck_profile',
    '__m3_apply_profile', '__m3_sync_indep_mask', '__m3_persist_save',
]


class Model:
    def __init__(self, active=(), residual=(), real=False):
        self.active = set(active)
        self.residual = set(residual)
        self.real = real
        # Symbolic indices used by the pair matrix vs the real runtime row order of S9MOD.PKG kind=1:
        # 0:0x000B 1:0x011D 2:0x001A 3:0x0112 4:0x0113 5:0x0114 6:0x011C 7:0x011E
        self.id_by_idx = ({0: 0x000B, 1: 0x011D, 2: 0x001A, 3: 0x0112, 4: 0x0113, 5: 0x0114, 6: 0x011C, 7: 0x011E}
                          if real else {0: 0x000B, 1: 0x011D, 2: 0x011E, 3: 0x0113, 4: 0x0114})
        self.idx_by_id = {v: k for k, v in self.id_by_idx.items()}
        self.sib = ({1: 7, 7: 1, 4: 5, 5: 4} if real else {1: 2, 2: 1, 3: 4, 4: 3})
        self.fail_pre = set()
        self.fail_apply = set()
        self.partial_apply = set()
        self.noop_apply = set()
        self.lose_s0b_on_pair_apply = False
        self.fail_restore = set()
        self.calls = []
        self.stages = []
        self.synced_masks = []
        self.persists = 0

    def stock(self, idx):
        if idx in self.active or idx in self.residual:
            return 1
        sib = self.sib.get(idx)
        if sib is not None and (sib in self.active or sib in self.residual):
            return 1
        return 0

    def mask(self):
        return sum(1 << i for i in self.active)

    def stub(self, name, w0):
        self.calls.append((name, w0))
        if name == '__m3_profile_id':
            return self.id_by_idx.get(w0, EV_NONE)
        if name == '__m3_find_profile':
            return self.idx_by_id.get(w0, EV_NONE)
        if name == '__indep_applied':
            return int(w0 in self.active)
        if name == '__indep_patch_applied':
            return int(w0 in self.active)
        if name == '__m3_verify_stock':
            return self.stock(w0)
        if name == '__m3_precheck_profile':
            return 1 if w0 in self.fail_pre else 0
        if name == '__m3_apply_profile':
            if w0 in self.partial_apply:
                # Mid-sequence readback failure: earlier ops are already written.
                self.residual.add(w0)
                return 1
            if w0 in self.fail_apply:
                return 1
            if w0 not in self.noop_apply:
                self.active.add(w0)
            if self.lose_s0b_on_pair_apply and w0 in (LT, RAW):
                self.active.discard(S0B)
            return 0
        if name == '__m3_restore_profile':
            if w0 in self.fail_restore:
                return 1
            self.active.discard(w0)
            self.residual.discard(w0)
            return 0
        if name == '__m3_sync_indep_mask':
            self.synced_masks.append(self.mask())
            return 0
        if name == '__m3_persist_save':
            self.persists += 1
            return 1
        raise AssertionError(name)


class Machine:
    def __init__(self, lang, blob, mod):
        self.lang = lang
        self.off = {s: mod.label_offset(s) for s in STUBS + [
            '__m3_toggle_standalone', '__m3_pair_toggle', '__m3_pair_cleanup']}
        self.emu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        for base, size in ((CODE, 0x20000), (STACK, 0x20000), (CTX & ~0xfff, 0x4000)):
            self.emu.mem_map(base, size)
        self.emu.mem_map(IC & ~0xfff, 0x1000)
        self.emu.mem_write(IC, bytes.fromhex('c0035fd6'))
        self.emu.mem_write(CODE, blob)
        self.stub_at = {CODE + 0x40 + self.off[s]: s for s in STUBS}
        self.emu.hook_add(UC_HOOK_CODE, self.on_code)
        self.jump = None

    def addr(self, label):
        return CODE + 0x40 + self.off[label]

    def on_code(self, uc, address, size, user_data):
        if address == SENTINEL:
            uc.emu_stop()
            return
        name = self.stub_at.get(address)
        if name:
            w0 = uc.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF
            val = self.model.stub(name, w0) & 0xFFFFFFFF
            lr = uc.reg_read(UC_ARM64_REG_X30)
            uc.reg_write(UC_ARM64_REG_X0, val)
            # End this translation run at the stub boundary, then resume at LR.
            # (Changing PC alone can continue in Unicorn's already-translated block.)
            self.jump = lr
            uc.emu_stop()
            return
        if address == self.addr('__m3_toggle_standalone'):
            self.model.stages.append(('enter_toggle', uc.reg_read(UC_ARM64_REG_X0) & 0xFFFFFFFF))
        if address in (self.addr('__m3_pair_toggle'), self.addr('__m3_pair_cleanup')):
            self.model.calls.append(('ENTER_' + ('PAIR' if address == self.addr('__m3_pair_toggle') else 'CLEANUP'), 0))

    def run(self, entry, arg, model):
        self.model = model
        uc = self.emu
        uc.reg_write(UC_ARM64_REG_SP, STACK_TOP)
        uc.reg_write(UC_ARM64_REG_X30, SENTINEL)
        uc.reg_write(UC_ARM64_REG_X19, CTX)
        uc.reg_write(UC_ARM64_REG_X28, STATE)
        uc.reg_write(UC_ARM64_REG_X0, arg)
        for r in (UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6, UC_ARM64_REG_X7):
            uc.reg_write(r, 0)
        pc = self.addr(entry)
        self.jump = None
        try:
            for _ in range(256):
                uc.emu_start(pc, SENTINEL, count=20000)
                if self.jump is None:
                    break
                pc, self.jump = self.jump, None
        except UcError as exc:
            raise RuntimeError(f'{self.lang} {entry} pc={uc.reg_read(UC_ARM64_REG_PC):08x} {exc}') from exc
        assert uc.reg_read(UC_ARM64_REG_PC) == SENTINEL, 'entry did not return'
        assert uc.reg_read(UC_ARM64_REG_SP) == STACK_TOP, 'stack imbalance'
        return uc.reg_read(UC_ARM64_REG_X0)


# statuses are read from the module in main; scenarios name them symbolically.
def run_lang(lang):
    blob = build_core.build(lang)
    mod = sys.modules[f'kit.s9mod.arm.src._cb_{lang}_v125']
    st = {k: getattr(mod, k) for k in ('ST_M3_PRECHECK', 'ST_M3_APPLY', 'ST_M3_RESTORE', 'ST_M3_STOCK')}
    m = Machine(lang, blob, mod)
    rows = []

    def case(name, start, target, want, status='ok', residual=(), setup=None, expected_calls=None, expected_mask=None, expect_clean_residual=False, real=False, expected_args=None):
        model = Model(start, residual, real=real)
        if setup:
            setup(model)
        rc = m.run('__m3_toggle_standalone', target, model)
        want_status = 0 if status == 'ok' else st['ST_M3_' + status]
        nm = (lambda i: f'idx{i}(0x{model.id_by_idx[i]:04X})' if model.real and i in model.id_by_idx else NAMES.get(i, f'IDX{i}'))
        ok = rc == want_status and {nm(i) for i in model.active} == {(w if isinstance(w, str) else nm(w)) for w in want}
        if ok and expected_calls is not None:
            seq = [c[0] for c in model.calls if c[0] not in ('__m3_profile_id', '__m3_find_profile', '__indep_applied', '__indep_patch_applied', '__m3_verify_stock')]
            ok = all(x in seq for x in expected_calls)
        if ok and expected_mask is not None:
            ok = model.synced_masks[-1:] == [expected_mask]
        if ok and expect_clean_residual:
            ok = not model.residual
        if ok and expected_args is not None:
            for cname, wanted in expected_args.items():
                got = [v for n, v in model.calls if n == cname]
                # verify_stock is called more than once on the off path; every call must carry the same row index.
                good = (bool(got) and len(wanted) == 1 and all(g == wanted[0] for g in got)) if cname == '__m3_verify_stock' else (got == wanted)
                if not good:
                    ok = False
                    print(f' ARG MISMATCH {lang} {name} {cname}: got {[hex(x) for x in got]} want {[hex(x) for x in wanted]}')
        if ok and status == 'ok':
            ok = model.persists >= 1 and model.synced_masks and model.synced_masks[-1] == model.mask()
        rows.append(dict(lang=lang, case=name, start=list(start), target=nm(target), expected=want,
                         status_hex=f'{rc:08X}', active=sorted(nm(i) for i in model.active),
                         synced_masks=model.synced_masks, persists=model.persists,
                         ok=ok, trace=[c[0] for c in model.calls]))
        print(lang, 'PASS' if ok else 'FAIL', name, 'rc', hex(rc), 'active', rows[-1]['active'])
        if not ok:
            print(' trace', rows[-1]['trace'])
        return ok

    all_ok = True
    # -- opening/closing and mutual exclusion --
    all_ok &= case('no-base / LT refused', [], LT, [], 'PRECHECK', expected_calls=['ENTER_PAIR'])
    all_ok &= case('no-base / RAW refused', [], RAW, [], 'PRECHECK', expected_calls=['ENTER_PAIR'])
    all_ok &= case('S0B / LT on', [S0B], LT, ['S0B', 'LT'], expected_calls=['ENTER_PAIR', '__m3_precheck_profile', '__m3_apply_profile'], expected_mask=(1 << S0B) | (1 << LT))
    all_ok &= case('S0B / RAW on', [S0B], RAW, ['S0B', 'RAW'], expected_calls=['ENTER_PAIR', '__m3_precheck_profile', '__m3_apply_profile'], expected_mask=(1 << S0B) | (1 << RAW))
    all_ok &= case('S0B+LT / LT off -> S0B', [S0B, LT], LT, ['S0B'], expected_calls=['ENTER_PAIR', '__m3_restore_profile'], expected_mask=1 << S0B)
    all_ok &= case('S0B+RAW / RAW off -> S0B', [S0B, RAW], RAW, ['S0B'], expected_calls=['ENTER_PAIR', '__m3_restore_profile'], expected_mask=1 << S0B)
    all_ok &= case('S0B+LT / RAW swaps', [S0B, LT], RAW, ['S0B', 'RAW'], expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_apply_profile'], expected_mask=(1 << S0B) | (1 << RAW))
    all_ok &= case('S0B+RAW / LT swaps', [S0B, RAW], LT, ['S0B', 'LT'], expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_apply_profile'], expected_mask=(1 << S0B) | (1 << LT))
    # -- S0B toggle off cleans the pair first --
    all_ok &= case('S0B+LT / S0B off cleans LT', [S0B, LT], S0B, [], expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'])
    all_ok &= case('S0B+RAW / S0B off cleans RAW', [S0B, RAW], S0B, [], expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'])
    all_ok &= case('S0B alone / S0B off', [S0B], S0B, [], expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'])
    all_ok &= case('stock / S0B on unchanged', [], S0B, ['S0B'], expected_calls=['ENTER_CLEANUP', '__m3_apply_profile'])
    # -- R2: stale scratch is stock-cleared and the requested transition completes --
    all_ok &= case('R2 S0B / LT residual: cleaned then LT on', [S0B], LT, [S0B, LT], residual=[LT],
                  expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_precheck_profile', '__m3_apply_profile'],
                  expected_mask=(1 << S0B) | (1 << LT), expect_clean_residual=True)
    all_ok &= case('R2 S0B / RAW residual: cleaned then RAW on', [S0B], RAW, [S0B, RAW], residual=[RAW],
                  expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_precheck_profile', '__m3_apply_profile'],
                  expected_mask=(1 << S0B) | (1 << RAW), expect_clean_residual=True)
    all_ok &= case('R2 S0B+LT / RAW residual: LT off, RAW cleaned and on', [S0B, LT], RAW, [S0B, RAW], residual=[RAW],
                  expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_precheck_profile', '__m3_apply_profile'],
                  expected_mask=(1 << S0B) | (1 << RAW), expect_clean_residual=True)
    all_ok &= case('R2 S0B+LT / RAW residual: base off clears both pair', [S0B, LT], S0B, [], residual=[RAW],
                  expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'], expect_clean_residual=True)
    all_ok &= case('R2 S0B+RAW / LT residual: base off clears both pair', [S0B, RAW], S0B, [], residual=[LT],
                  expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'], expect_clean_residual=True)
    all_ok &= case('R2 S0B+LT / RAW residual: repeated RAW toggle replaces LT', [S0B, LT], RAW, [S0B, RAW], residual=[RAW],
                  expected_calls=['ENTER_PAIR', '__m3_restore_profile', '__m3_apply_profile'], expect_clean_residual=True)
    all_ok &= case('R2 S0B+RAW / LT residual: base off with both residuals', [S0B, RAW], S0B, [], residual=[RAW, LT],
                  expected_calls=['ENTER_CLEANUP', '__m3_restore_profile'], expect_clean_residual=True)
    # -- error injection: precheck/apply failure does not change logical profile --
    all_ok &= case('precheck fail / LT not applied', [S0B], LT, ['S0B'], 'PRECHECK', setup=lambda x: x.fail_pre.add(LT))
    all_ok &= case('apply fail / LT not applied', [S0B], LT, ['S0B'], 'APPLY', setup=lambda x: x.fail_apply.add(LT))
    all_ok &= case('apply no-op / LT not applied', [S0B], LT, ['S0B'], 'APPLY', setup=lambda x: x.noop_apply.add(LT))
    # -- partial mid-sequence apply failure must roll back partial writes to stock --
    def partial(idx): return lambda x: x.partial_apply.add(idx)
    all_ok &= case('partial apply fail / LT rolled back clean', [S0B], LT, ['S0B'], 'APPLY', setup=partial(LT),
                  expected_calls=['__m3_apply_profile', '__m3_restore_profile', '__m3_sync_indep_mask', '__m3_persist_save'], expect_clean_residual=True)
    all_ok &= case('partial apply fail / RAW rolled back clean', [S0B], RAW, ['S0B'], 'APPLY', setup=partial(RAW),
                  expected_calls=['__m3_apply_profile', '__m3_restore_profile', '__m3_sync_indep_mask', '__m3_persist_save'], expect_clean_residual=True)
    all_ok &= case('swap partial apply fail / RAW clean, sibling stays off', [S0B, LT], RAW, ['S0B'], 'APPLY', setup=partial(RAW),
                  expected_calls=['__m3_restore_profile', '__m3_apply_profile', '__m3_restore_profile'], expect_clean_residual=True)
    def partial_and_no_restore(x): x.partial_apply.add(LT); x.fail_restore.add(LT)
    all_ok &= case('partial apply fail + rollback restore fail -> RESTORE status', [S0B], LT, ['S0B'], 'RESTORE', setup=partial_and_no_restore)
    # -- post-apply integrity failure rolls back target and reports failure --
    def lose(x): x.lose_s0b_on_pair_apply = True
    all_ok &= case('S0B lost after apply / rollback target', [S0B], LT, [], 'PRECHECK', setup=lose, expected_calls=['__m3_restore_profile', '__m3_sync_indep_mask', '__m3_persist_save'])
    all_ok &= case('restore fail on LT off', [S0B, LT], LT, ['S0B', 'LT'], 'RESTORE', setup=lambda x: x.fail_restore.add(LT))
    # -- Test2 regression: real PKG kind=1 row indices must reach verify/apply as indices, not profile IDs --
    # CN/EN v1.2.5test dispatched non-pair rows with w0=profile_id (e.g. 0x001A instead of 2), breaking every legacy mode.
    all_ok &= case('Test2 w0fix idx2=0x001A legacy on receives idx', [], 2, [2], real=True,
                   expected_calls=['__m3_precheck_profile', '__m3_apply_profile'], expected_mask=1 << 2,
                   expected_args={'__m3_verify_stock': [2], '__m3_precheck_profile': [2], '__m3_apply_profile': [2]})
    all_ok &= case('Test2 w0fix idx2=0x001A legacy off receives idx', [2], 2, [], real=True,
                   expected_calls=['__m3_restore_profile'],
                   expected_args={'__m3_verify_stock': [2], '__indep_applied': [2], '__m3_restore_profile': [2]})
    all_ok &= case('Test2 w0fix idx3=0x0112 14bit photo on', [], 3, [3], real=True,
                   expected_args={'__m3_verify_stock': [3], '__m3_apply_profile': [3]})
    all_ok &= case('Test2 w0fix idx3=0x0112 14bit photo off', [3], 3, [], real=True,
                   expected_args={'__m3_verify_stock': [3], '__m3_restore_profile': [3]})
    all_ok &= case('Test2 w0fix idx4=0x0113 ARRI K1 on', [], 4, [4], real=True,
                   expected_args={'__m3_verify_stock': [4], '__m3_apply_profile': [4]})
    all_ok &= case('Test2 w0fix idx4=0x0113 K1 -> idx5=0x0114 SOFT swap', [4], 5, [5], real=True,
                   expected_calls=['__m3_restore_profile', '__m3_apply_profile'],
                   expected_args={'__m3_restore_profile': [4], '__m3_apply_profile': [5]})
    all_ok &= case('Test2 w0fix idx5=0x0114 SOFT -> idx4=0x0113 K1 swap', [5], 4, [4], real=True,
                   expected_calls=['__m3_restore_profile', '__m3_apply_profile'],
                   expected_args={'__m3_restore_profile': [5], '__m3_apply_profile': [4]})
    all_ok &= case('Test2 w0fix idx6=0x011C 1/16000 on', [], 6, [6], real=True,
                   expected_args={'__m3_verify_stock': [6], '__m3_apply_profile': [6]})
    all_ok &= case('Test2 w0fix idx6=0x011C 1/16000 off', [6], 6, [], real=True,
                   expected_args={'__m3_verify_stock': [6], '__m3_restore_profile': [6]})
    # real-index pair sanity: S0B=0, LT=1, RAW=7; no other legacy row belongs to the pair path
    all_ok &= case('Test2 real idx7 RAW on with S0B', [0], 7, [0, 7], real=True,
                   expected_calls=['ENTER_PAIR', '__m3_apply_profile'], expected_mask=(1 << 0) | (1 << 7))
    all_ok &= case('Test2 real idx7 RAW off', [0, 7], 7, [0], real=True, expected_calls=['ENTER_PAIR', '__m3_restore_profile'])
    all_ok &= case('Test2 real idx2 0x001A is not routed to pair', [0], 2, [0, 2], real=True,
                   expected_args={'__m3_apply_profile': [2]})
    return all_ok, rows


if __name__ == '__main__':
    ok = True
    rows = []
    for lang in ('CN', 'EN'):
        a, b = run_lang(lang)
        ok &= a
        rows += b
    out = ROOT / 'out' / 'state_machine_matrix.json'
    out.write_text(json.dumps({'method': 'Unicorn ARM64 real dispatcher instructions + abstract hardware-facing helper stubs', 'rows': rows}, ensure_ascii=False, indent=2), encoding='utf-8')
    print('TOTAL', len(rows), 'PASS', sum(r['ok'] for r in rows), 'FAIL', sum(not r['ok'] for r in rows))
    raise SystemExit(0 if ok else 1)
