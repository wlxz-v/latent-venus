# s9-fw-v140 — Panasonic LUMIX DC-S9 (FW 0210) Modular Firmware Build

Isolated, clean source tree for the **v1.4.0** systematic rebuild of the DC-S9 FW 0210 RAM-only mod firmware.
Zero runtime dependency on `<local-build>\` or frozen legacy directories under `<local-build>\`.

> **Release status**: Offline verification green (`14/14`, `808 PASS, 0 FAIL`) and Hesperus v0.8.1 full-camera E2E green (`HESPERUS_EMU_PASS`, including consecutive video-mode switching and wedged-state recovery). **Real-camera regression is pending** — do NOT push or publish a GitHub Release until hardware regression passes.

## Hard Constraints
- Target: Panasonic LUMIX DC-S9, Firmware **0210**
- Execution model: **100% RAM-only**; runtime patches strictly **4-byte function entries**
- EEPROM guard window `0x10F810000..0x10F9163FF` is strictly untouched
- Independent CN & EN `S9CORE.BIN` builds from a single source tree (`S9_BUILD_LANG=CN|EN`)
- Budgets: `S9CORE.BIN <= 60,000 B` (soft) / `<= 65,536 B` (hard), `osd_code <= 0xFFFF`, `S9AUTO.BIN` body `<= 0x7E0`
- Zero post-index stores in new/modified assembly (`a64sim` compatibility)

## Directory Layout
```text
s9-fw-v140/
├── assets/                     # 5 frozen upstream binaries + SHA256SUMS.txt
├── sdk/                        # Verbatim unmodified closure (kit/s9mod/*, data/*)
├── firmware/
│   ├── prores_v120/            # ProRes / RAW helper sources
│   ├── s9auto/build_s9auto.py  # Defense-in-depth S9AUTO.BIN pre-DMA unhook builder
│   └── s9core/
│       ├── core.py             # Slim facade (293 lines)
│       ├── addresses.py        # FW 0210 VAs, stock words, key masks, PKG/CB/UI constants
│       ├── layout.py           # Declarative M3/TR/STATE_SNAP tables + import-time validate_layout()
│       ├── asm_utils.py        # Fixed-length _mov/_mov_add/_mov_u32_fixed & label solver
│       ├── ui_context.py       # Per-language UI table, string pool, and emitter context builder
│       ├── features.py         # Feature flags & budget assertions
│       ├── i18n/               # Deduplicated font/ext + cn/en strings & UI JSON + osd_compiler.py
│       └── asm/                # 10 ordered ARM64 emitter modules (zero-drift split)
├── tools/
│   ├── build.py                # Unified build & delivery CLI (--all | --core-only | --package)
│   ├── decode_full_trace.py    # S9TRACE.BIN offline forensic decoder
│   └── doc_sync_check.py       # Manifest/budget/verify/doc consistency guard
├── tests/                      # 14 verification suites + verify_all.py + hesperus_e2e.py + harness.py
├── docs/25_V140_REFACTOR.md    # Authoritative v1.4.0 refactor & audit record
└── out/                        # Generated artifacts, logs, reports, and delivery/
```

## Quick Start (Windows PowerShell 5.1)
Use `"C:\Program Files\Python314\python.exe"` (has `keystone-engine`, `capstone`, and `unicorn`):

```powershell
$py = "C:\Program Files\Python314\python.exe"

# 1. Verify assets, build all binaries, write budget_report.json, assemble & verify out/delivery/ (19/19)
& $py -X utf8 tools/build.py --all

# 2. Run all 14 offline Unicorn/static/replay/budget suites
& $py -X utf8 tests/verify_all.py --full --jobs 4

# 3. Run full-camera Hesperus v0.8.1 E2E simulation (CN multi-boot + CN mode switch/recovery + EN smoke)
& $py -X utf8 tests/hesperus_e2e.py

# 4. Verify docs/25_V140_REFACTOR.md and synced copies match generated manifests
& $py -X utf8 tools/doc_sync_check.py
```

Other build modes:
- `tools/build.py --core-only`: verify `assets/` and build CN/EN `S9CORE_*.BIN` + `out/budget_report.json`
- `tools/build.py --package`: verify `assets/` and re-assemble `out/delivery/` from existing `out/` binaries

## Key Outputs
- `out/S9CORE_CN.BIN` (`57,988 B`, `osd_off=0xD618`, tag `0x01400101`)
- `out/S9CORE_EN.BIN` (`58,032 B`, `osd_off=0xD644`, tag `0x01400102`)
- `out/S9AUTO.BIN` (`1,912 B`, body `0x768 <= 0x7E0`, 3-site pre-DMA unhook)
- `out/S9FONT.BIN` (`20,088 B`)
- `out/S9MOD.CFG` (`28 B`)
- `out/delivery/S9_0210_1.4.0_{CN,EN}.zip`, `unpacked_{CN,EN}/`, `decode_full_trace.py`, `SHA256SUMS.txt` (19/19), `v140_manifest.json`
