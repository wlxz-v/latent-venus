# latent-venus — LUMIX DC-S9 · FW 0210 Firmware Research

**State 8 persistence base · SD-card autostart packs · Universal 5-tab multilingual OSD**

> **Current release: `v1.3.2` (`FULL_TRACE` / c7_full_trace)** — Builds on the c6_layer0_fix Layer0 deterministic repairs and adds an always-on, cross-boot forensic log at `A:\S9TRACE.BIN` alongside the original 2 KB `S9LOG.BIN`. It is designed to capture multi-cycle sleep/wake, 2×Q OBS toggling, and playback/half-shutter transitions in a single card session. CN and EN builds are separate 8-file SD packs; everything runs 100% RAM-only.

[中文](README.md) · [v1.3.2 full release notes (CN)](03_osd_firmware_pack/v1.3.2/README_1.3.2.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) · [Machine-readable evidence summary](03_osd_firmware_pack/v1.3.2/evidence/v132_evidence_summary.json)

> **Read the verification status first**: `v1.3.2` passed offline Unicorn verification (**70 PASS / 0 FAIL**), Hesperus 0.8.1 runs of the actual CN and EN ZIPs (including a CN two-boot append test), and `sha256sum -c` (**19 / 19 OK**). **There is no recorded real-camera flash of v1.3.2.** Its inherited Layer0 repair was previously tested on hardware as c6_layer0_fix: logs confirmed `mode=0, mask=0` and clean `OBS_OPEN / OSD_GUARD / OBS_CLOSE(restore_err=0)`, yet the playback → half-shutter black screen **still reproduced**. **v1.3.2 therefore does NOT claim to cure the black screen** — it ships the repair plus full forensic tracing to locate the remaining root cause. Hesperus does not encode video; long soak, recording concurrency, and full RAW/LT encode compatibility remain unverified.

---

**Latent Venus** is a firmware research project for the Panasonic LUMIX DC-S9 (FW 0210) / Venus Engine, named after the photographic *latent image* — capability already present in the camera, waiting to be developed.

> **Sibling project**: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) focuses on 100% RAM-only runtime firmware modification. This repository (**latent-venus**) hosts the **State 8 Flash persistence base, SD-card autostart packs, and the universal 5-tab multilingual OSD firmware packs**.

> **Before flashing the base**: use a full-featured Type-C or USB 3.0 port and cable; incomplete wiring can prevent flashing.

## Current release: `v1.3.2`

| Item | File | Size | SHA-256 |
| --- | --- | ---: | --- |
| **Chinese UI (`v1.3.2`)** | [`S9_0210_1.3.2_CN.zip`](03_osd_firmware_pack/v1.3.2/S9_0210_1.3.2_CN.zip) (8 files) | ZIP `83,195 B` / `S9CORE.BIN` `56,944 B` | `3a296e40a2457973eb529406d82b17e4b6fd77357e8dfb5156594c2b64725b91` |
| **English UI (`v1.3.2`)** | [`S9_0210_1.3.2_EN.zip`](03_osd_firmware_pack/v1.3.2/S9_0210_1.3.2_EN.zip) (8 files) | ZIP `83,302 B` / `S9CORE.BIN` `56,988 B` | `bbd24163cb22f4e27cbf1c16d8a8e87c50ce7def03e05b710e8e242aa7d91223` |
| **Release notes / checksums** | [`README_1.3.2.md`](03_osd_firmware_pack/v1.3.2/README_1.3.2.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.2/SHA256SUMS.txt) · [`v132_manifest.json`](03_osd_firmware_pack/v1.3.2/v132_manifest.json) | 19 package checks | — |
| **Trace decoder** | [`decode_full_trace.py`](03_osd_firmware_pack/v1.3.2/decode_full_trace.py) (supports both `S9TRACE.BIN` and legacy `S9LOG.BIN`) | `24,256 B` | `731615c74d19bedc2a1ade6a977968b76c4aeb7d5d2d58f7a1ef569e93073b66` |
| **Android base flasher `v2.2.1` (bilingual)** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B` | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

`S9CORE.BIN` SHA-256: CN `233ec1c68211cd681d040f516c1c6a9642c78c31f0f839cd0098f4fd678b9acd`, EN `999b7b298286985df5d85e3d7f017aa20163fbd9c29f3c5e72134197331bd9dc`. `S9MOD.PKG` (115,336 B, SHA-256 `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`, regenerated for this build — differs from v1.3.1/T2R6 `cfd70eb4…` 115,344 B) and `S9AUTO.BIN` (1,636 B, SHA-256 `91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318`) are byte-identical across CN and EN; relative to v1.3.1, only `S9CORE.BIN` and this regenerated `S9MOD.PKG` change inside each ZIP.

### Runtime screens (Hesperus 0.8.1 simulation, not real-camera photos)

| CN build | EN build |
| :---: | :---: |
| ![v1.3.2 CN runtime screen](03_osd_firmware_pack/previews/v132_hesperus_menu_zh.png) | ![v1.3.2 EN runtime screen](03_osd_firmware_pack/previews/v132_hesperus_menu_en.png) |

### What v1.3.2 adds

- **`A:\S9TRACE.BIN` forensic black box**: lock-free SPSC KeyHook ring (`0x60..0x65`) plus main ring (`M3+0x3200`) with separate overflow counters. Logs full boot chain (`TR_BOOT_START/HW/CFG/SUBSYS`, `BOOT_STEP D1..D9`), wake and OBS lifecycle (`WAKE_REQ/GATE/OPEN`, step/plane failures, `CLOSE`, `HOOK_HEAL`, `RESTORE_DETAIL`, `OSD_GUARD`), 5-second idle `WORKER_HB`, and six enhanced `SNAP 0x90..0x95` records per snapshot group: trigger reason, `C512`, `UI_MODE_BUSY`, AVIO `comb/mute_cache/hw_mute/hw_effective`, plane ch0..3 and AC, ISP state, `obs_opens/hook_on`, all 21 Layer-0 mirrors plus key L1 mirrors, exact 21-bit `L0 != L1` diff masks, GFX and `drv_v9` summaries. Every record carries a `cntvct_el0` monotonic timestamp.
- **Append-only across power cycles**: written via native `__tfc_write` (`CARD_APPEND 0x11CB24620`) in `S9T1` chunks (32 B header + up to 128 × 16 B records). Existing `S9T1` files are never truncated; a read-probe guard checks the first 4 bytes before writing if an APPEND length looks wrong. Every boot gets a fresh `boot_id` and appears as its own session in the decoder.
- **Flush policy and limits**: liveview backlog ≥64 every 25 ticks, <64 every 125 ticks; non-liveview idle flush after 180 ticks (~2.6–3 s) without requiring `liveview_ok`; deferred while `REC==1`; per-boot write cap of 4 MiB.
- **Layer0 deterministic repair (inherited from c6_layer0_fix)**: official paired voter entry `0x11C759BF0` keeps L0/L1 symmetric; on OBS close it clears the OBS framebuffer, calls `LAYER_ENABLE(0,0)` (up to 3 retries), restores `P07_ATTR9_VA` (`0x11E7F341C`) to stock `0x2A1303E2` with cache sync, then restores only `0x09` (DBG) and `0x0A` (WGFX) via the paired entry and verifies L0 + L1. Replaces direct private calls to `0x11D354530` with official queue entry `P06_PLANE_END_QUEUE 0x11D354460(ch,0,0)`, uses true elapsed ticks (`HW_PLANE_RETRY_TICKS=32`, ~192 ms), and gates log flushes by liveview state.
- **Carries forward v1.3.1 / v1.3.0 / T2R6**: SINGLE_POOL_V1 cold-boot AF stabilization + CN localization, `S9 1.3.2` title, R1/R2 menu handling, R3V2.2 watchdog fail-open, five full-height ProRes LT ratios with native vector tiles and `apcs` playback pass-through, experimental ProRes RAW unlock (mutually exclusive with LT), ARRI LogC3 Log View Assist, `UNIV` gyro/IBIS logging, HFR 100/120p, UHS-I SDR104, `1/16000s` electronic shutter, external `S9FONT.BIN`, and T43 preview ratio fix.

## Verification and boundaries

| Test | Result |
| --- | --- |
| Offline Unicorn `verify_full_trace.py` | **70 PASS / 0 FAIL** (CN + EN): static Capstone checks for paired voter `0x11C759BF0`, queue entry `0x11D354460`, `CARD_APPEND 0x11CB24620` and absence of retired addresses `0x11C7598C0` / `0x11D354530`; zero firmware-RAM writes by trace routines; KeyHook ring preservation and 12-bypass test; failure return values preserved; append-only read-probe guard under simulated write errors; REC deferral and non-LV 180-tick fallback; multi-chunk and 4 MiB cap; decoder round-trip with 0 bad / 0 trailing |
| Checksums | `sha256sum -c SHA256SUMS.txt` → **19 / 19 OK** |
| Hesperus CN ZIP · Boot#1 | `S9TRACE.BIN` **9,984 B / 90 chunks / 1 session**, `boot_id=0x0100cca0`, 444 records, `dropped=0`, `wake_reqs=1`, `obs_opens=1`; complete `TR_BOOT_START → OBS_OPEN → POST_OBS_CLOSE → RESTORE_DETAIL → MANUAL_DISP` chain |
| Hesperus CN ZIP · Boot#2 (same card directory, cold boot from flash) | Pure append to **15,216 B (+5,232 B) / 135 chunks / 2 sessions** (`0x0100cca0` and `0x0100ae7f`); Boot#1 prefix byte-identical; `bad_chunks=0 trailing=0 dropped=0` |
| Layer0 audit (CN and EN) | `L0==L1 True`, `diffs=[]`, `L0[09]=0xFB`, `L0[0A]=0xFF`, `P07=0x2A1303E2` (stock) |
| Hesperus EN ZIP | `S9TRACE.BIN` **6,032 B / 49 chunks / 1 session**, `build=0x01320702` (`v1.3.2 c7_full_trace EN`), `bad_chunks=0 trailing=0 dropped=0` |
| Decoder | Decodes both new `S9T1` (`S9TRACE.BIN`) and legacy `S9LOG.BIN` (including `0x50..0x59` snapshots); suppresses legacy `0x50` mirrors when paired with new `0x90` mirrors |
| **Real hardware** | **No v1.3.2 real-camera flash recorded.** Earlier real-camera run of **c6_layer0_fix** (`mode=0, mask=0`) had clean OBS open/close records (`restore_err=0`) yet still reproduced playback → half-shutter black screen. Root cause is still open; this build is for capturing the decisive `S9TRACE.BIN` evidence |

### Non-negotiable boundaries

- DC-S9 FW 0210 only. 100% RAM-only; never writes Flash, eMMC or EEPROM. EEPROM forbidden range `0x10F810000..0x10F9163FF` is off-limits.
- Do not mix CN and EN files, or combine v1.3.2 with v1.3.1/v1.3.0/other autostart packs.
- Normal ProRes 422 5.7K 30p recording is unavailable; ProRes RAW is experimental and does not support in-camera RAW playback. ProRes LT and ProRes RAW are mutually exclusive.
- R3 `tick` is a worker tick, not wall-clock milliseconds; state/CRC fields are sampled images.
- Historical packs (`v1.3.1`, `v1.3.0`, `Test2R6`, `1.1.0` and earlier) are preserved unchanged as read-only archives.

## Quick start (`v1.3.2`)

1. Confirm **FW 0210** and a working **State 8** base (PC: [`01_state8_base/`](01_state8_base/README.md) or [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat); Android: [`05_android_base_flasher/`](05_android_base_flasher/README.md)).
2. Back up and remove old SD-root mod files. Move old `S9LOG.BIN`, `S9TRACE.BIN` and `S9LOG_PREV.BIN` off the card (keep them if you want history). Extract **one** archive — `S9_0210_1.3.2_CN.zip` **or** `S9_0210_1.3.2_EN.zip` — and copy all **8 files** to the SD root: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`, `S9MOD.CFG`, `S9MOD.PKG`.
3. Verify root `S9CORE.BIN` size/hash (CN 56,944 B `233ec1c6…`; EN 56,988 B `999b7b29…`). The bundled `S9MOD.CFG` defaults to `mode=0, mask=0, ext=0xB0`, wake `2×Q`.
4. Unplug USB → power off → **remove the battery for at least 30 seconds** → reinstall and power on normally.
5. Once the camera settles, double-press **`2×Q`** to wake OBS. Reproduce your problem sequence (power/sleep cycles, 2×Q OBS toggles with half-shutter exit, playback → half-shutter with and without OBS awake). **Do not wipe the card between runs** — `S9TRACE.BIN` appends across boots.
6. **When a black screen or wake failure happens**: leave the camera untouched on the failed screen and **wait 5–6 seconds** so the 5-second heartbeat and non-liveview idle flush land. Optionally press `DISP` once for a manual snapshot and wait ≥2 seconds more, then power off normally. Do not pull the battery immediately; do not delete `S9TRACE.BIN` before the next boot. Bring back **`S9TRACE.BIN` + `S9LOG.BIN`** (and `S9LOG_PREV.BIN` if present) plus a short timeline of boot count and actions.
7. **Decode locally**: `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` (legacy: `python -X utf8 decode_full_trace.py S9LOG.BIN > S9LOG.txt`). Output is grouped by `=== Session #k boot_id=... ===` and ends with per-session counters; a healthy file has `bad_chunks=0`, `trailing_partial_bytes=0` and `max_dropped=0`.
8. **ProRes LT**: enable both `PRORES与ALL-I菜单解锁` and `PRORES LT 解锁` in 画质解锁 (half-press to commit), then choose `Rec. File Format → ProRes LT`. Keep ProRes RAW off when using LT.
9. **Rollback**: delete the 8 SD-root files → remove battery for 30 seconds → power on (or restore a complete previous 8-file set without mixing). Remove the Flash State 8 base via PC tool menu option `[6]`.

## Repository layout

```text
latent-venus/
├── README.md / README_EN.md
├── 01_state8_base/                 State 8 Flash persistence base (separate backup)
├── 02_sd_autostart_packs/          Standalone SD autostart packs
├── 03_osd_firmware_pack/
│   ├── README.md                   OSD pack index (current v1.3.2 + archives)
│   ├── v1.3.2/                     Current release: ZIPs, unpacked, checksums, manifest, decoder, README, evidence/
│   ├── v1.3.1/  v1.3.0/            Historical release directories
│   ├── previews/                   Current and historical screenshots
│   ├── experimental/test2r6/       Frozen T2R6 baseline (1.2.5test)
│   ├── RELEASE_NOTES_*.md          Historical release notes
│   └── S9_0210_<older>_*.zip       Immutable historical archives
├── 04_osd_developer_docs/          Historical upstream OSD docs mirror
├── 05_android_base_flasher/        Android base flasher app v2.2.1 (CN/EN)
└── docs/                           Technical notes
```

## Credits

- [`PR #9`](https://github.com/wlxz-v/latent-venus/pull/9) (`@vetmiker`): full-height ProRes LT (five ratios) and test suite.
- [`PR #11`](https://github.com/wlxz-v/latent-venus/pull/11) (`@andrewkng`): ARRI LogC3 live Log View Assist and playback MakerNote `0x89` analysis.
- [`PR #5`](https://github.com/wlxz-v/latent-venus/pull/5) / [`PR #12`](https://github.com/wlxz-v/latent-venus/pull/12) (`@yshui1`): `gyro_ibis_logger` v1.7, `UNIV` all-format logging and `12-bit S35`.
- [`PR #8`](https://github.com/wlxz-v/latent-venus/pull/8) (`@YlmfGo`): warm-reboot OSD wake improvements; [`PR #2`](https://github.com/wlxz-v/latent-venus/pull/2) (`@JimiZhou`): `sd_playback_fix`; [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4) (`@blink1xxxx1`): true 14-bit RAW still readout.
- [`hesperus-emulator`](https://github.com/hesperus-project/hesperus-emulator) (GPL-3.0-or-later, v0.8.1): four-core DC-S9 emulator used for cold-boot, UI, wake and hook verification.
- Maintainer: **`@wlxz-v`** — State 8 base, `prores_alli`, OSD releases, CN/EN packages, Android Base Flasher v2.2.1, and v1.3.0–v1.3.2 releases.