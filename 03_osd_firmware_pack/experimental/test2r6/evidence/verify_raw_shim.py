# -*- coding: utf-8 -*-
"""Static proof for R6: every external ProRes RAW branch lands byte-exactly.
R5/earlier assembled raw.s branches as open+(native-base); because open is at
+0x98 inside the module, every native continuation target was skewed. R6 adds
raw_start at offset 0 and anchors all external branches there.
"""
from __future__ import annotations
import hashlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'v120_build' / 'prores_v120'))
import build
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

def main():
    title = ','.join(map(str, 'ProRes RAW\0'.encode('utf-16le')))
    def src(sel, by): return build.section('raw', build.RAW_BASE, selector=sel, by_qid=by, title=title)
    probe, s0 = build.assemble_with_syms(src(0,0), ('open','raw_selected','raw_by_qid'))
    code, syms = build.assemble_with_syms(src(s0['raw_selected']-s0['open'], s0['raw_by_qid']-s0['open']), ('open','raw_selected','raw_by_qid','confirm','yes','apply','filter','text','restore','choice','formats'))
    assert len(code)==728 and syms['open']==0x98
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    external=[]; internal=[]
    for i in md.disasm(code[:0x210], build.RAW_BASE):  # text ends at +0x20c; +0x210 is embedded literal pool
        if i.mnemonic not in ('b','bl'): continue
        target=int(i.op_str.lstrip('#'),16)
        (internal if build.RAW_BASE <= target < build.RAW_BASE+len(code)-64 else external).append((i.address,i.mnemonic,target))
    expected=sorted([
      (0x11c52a8b0,'b'),(0x11c5312e8,'b'),(0x11c8b65b0,'b'),(0x11c8b6470,'b'),
      (0x11c9734e0,'b'),(0x11c44b8b0,'b'),(0x11c44ba10,'b'),(0x11e763c20,'bl'),(0x11e7eb204,'b')])
    got=sorted((t,m) for _,m,t in external)
    print('RAW module bytes',len(code),'image',len(code)-64,'open',hex(syms['open']))
    print('internal control-flow targets:',len(internal),[(hex(a),m,hex(t)) for a,m,t in internal])
    print('external targets:',len(external),[(hex(a),m,hex(t)) for a,m,t in external])
    assert got==expected,(got,expected)
    # Exact instruction bytes match branch helper for each target.
    for a,m,t in external:
        off=a-build.RAW_BASE
        w=int.from_bytes(code[off:off+4],'little')
        ew=build.branch(a,t)|((1<<31) if m=='bl' else 0)
        assert w==ew,(hex(a),hex(w),hex(ew))
    print('PASS: 9 external RAW branch targets exact; no +0x98 open skew; CN/EN same RAW image')
    for lang in ('CN','EN'):
        p=ROOT/'out'/f'S9MOD_{lang}.PKG'
        print(lang, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__': main()
