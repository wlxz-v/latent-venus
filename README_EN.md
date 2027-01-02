# latent-venus — LUMIX DC-S9 · FW 0210 Firmware Research

**State 8 persistence base · SD-card autostart packs · Universal 5-tab multilingual OSD**

> **Current release: `v1.3.4` (`WARMUNHOOK_L0B0` / c1_warmunhook_l0b0)** — Based on v1.3.3 real-camera logs, it fixes four issues: automatic hook removal on shutdown plus a fallback unhook in `S9AUTO` before the DMA path (fixes warm-boot key reboot), a corrected gating condition for the `L0[00]` black-screen guard, a full clear of non-persisted runtime state at boot, and `S9LOG_PREV.BIN` black-box archive protection. It keeps the c6_layer0_fix Layer0 deterministic repairs and the always-on, cross-boot forensic log at `A:\S9TRACE.BIN` alongside the original 2 KB `S9LOG.BIN`. CN and EN builds are separate 8-file SD packs; everything runs 100% RAM-only.

[中文](README.md) · [v1.3.4 full release notes (CN)](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) · [v1.3.2 archive](03_osd_firmware_pack/v1.3.2/README_1.3.2.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) · [Verification rerun log](03_osd_firmware_pack/v1.3.4/evidence/verify_v134_rerun.log)

> **Read the verification status first**: `v1.3.4` passed offline Unicorn verification across ten suites (**665 PASS / 0 FAIL**), Hesperus 0.8.1 runs of the actual CN and EN ZIPs (including a CN two-boot append test), and `sha256sum -c` (**19 / 19 OK**). **There is no recorded real-camera flash of v1.3.4.** Its four fixes are derived from the v1.3.3 real-camera `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN` (archived under evidence). On v1.3.3 hardware the permanent playback → half-shutter black screen no longer reproduced; what remains is the stock ~0.6–0.9 s black frame while switching modes (not a fault). **v1.3.4 does not equate simulation passes with hardware acceptance.** Hesperus does not encode video; long soak, recording concurrency, and full RAW/LT encode compatibility remain unverified.

---

**Latent Venus** is a firmware research project for the Panasonic LUMIX DC-S9 (FW 0210) / Venus Engine, named after the photographic *latent image* — capability already present in the camera, waiting to be developed.

> **Sibling project**: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) focuses on 100% RAM-only runtime firmware modification. This repository (**latent-venus**) hosts the **State 8 Flash persistence base, SD-card autostart packs, and the universal 5-tab multilingual OSD firmware packs**.

> **Before flashing the base**: use a full-featured Type-C or USB 3.0 port and cable; incomplete wiring can prevent flashing.

## Current release: `v1.3.4`

| Item | File | Size | SHA-256 |
| --- | --- | ---: | --- |
| **Chinese UI (`v1.3.4`)** | [`S9_0210_1.3.4_CN.zip`](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_CN.zip) (8 files) | ZIP `84,152 B` / `S9CORE.BIN` `58,524 B` | `74fd419f74dffb58918c174eb252218436b3e3c95247dff8abf2f5d1a4fc75be` |
| **English UI (`v1.3.4`)** | [`S9_0210_1.3.4_EN.zip`](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_EN.zip) (8 files) | ZIP `84,266 B` / `S9CORE.BIN` `58,568 B` | `b8f85d44c5857d11277727e42f39cb61714575397fede3ace45e5b67de392767` |
| **Release notes / checksums** | [`README_1.3.4.md`](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.4/SHA256SUMS.txt) · [`v134_manifest.json`](03_osd_firmware_pack/v1.3.4/v134_manifest.json) | 19 package checks | — |
| **Trace decoder** | [`decode_full_trace.py`](03_osd_firmware_pack/v1.3.4/decode_full_trace.py) (supports both `S9TRACE.BIN` and legacy `S9LOG.BIN`) | `34,453 B` | `20fef4c8439d4ae2bb31334807553c7f4c24c8ff33acda3b85b99df40b122455` |
| **Android base flasher `v2.2.1` (bilingual)** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B` | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

`S9CORE.BIN` SHA-256: CN `16b09b20d401eb5e231f62ec5f98fd070a3a46bf339a42e506e8495e4f75b37b`, EN `8737a0ca91e1661e05c1939bd3bc64018226f835b07bf1ef0bd84979fc9e14a5`. `S9MOD.PKG` (115,336 B, SHA-256 `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`, identical to v1.3.2) and `S9AUTO.BIN` (1,848 B, SHA-256 `2ab2b9d35e05e596693a164bbed6f5deeca18f6bad371383bcd994ed5f53a7dd`, now with the pre-DMA fallback unhook) are byte-identical across CN and EN; relative to v1.3.2, only `S9CORE.BIN` and `S9AUTO.BIN` change inside each ZIP.

### Runtime screens (Hesperus 0.8.1 simulation, not real-camera photos)

| CN build | EN build |
| :---: | :---: |
| ![v1.3.4 CN runtime screen](03_osd_firmware_pack/previews/v134_hesperus_menu_zh.png) | ![v1.3.4 EN runtime screen](03_osd_firmware_pack/previews/v134_hesperus_menu_en.png) |

![v1.3.4 CN playback screen](03_osd_firmware_pack/previews/v134_hesperus_playback_zh.png) |

### What v1.3.4 adds

- **Automatic unhook on shutdown + pre-DMA fallback unhook in `S9AUTO`**: S9CORE removes every runtime hook and restores patched function entries on the shutdown path; the new `S9AUTO.BIN` adds a fallback unhook before the DMA copy. Together they fix the warm-boot (battery not pulled) key reboot seen on v1.3.3 hardware.
- **Corrected gating of the `L0[00]` guard**: the v1.3.3 real-camera trace proved that on playback → half-shutter exit the stock arbiter clears `L0[00]` and does not rewrite it, driving `comb/de0/df0/e00` to zero → black screen with working AF. The v1.3.3 guard gated on `([0x116333FAC] & 3) == 1`, but that byte is only a transient `AVIO_ChangeVFmt` callback flag (0 for the whole real-camera session), so one 425 ms black screen slipped past it. v1.3.4 removes that false gating condition and keeps the real criteria (`UI_STATE==(1,1,0)`, `L0[0]==0 && COMB[0]==0 && AND(L0[1..20])!=0`, `PB_ARM`, `STABLE_TICKS=20`, `COOL_TICKS=350`); `__tft_sig` now updates its signature only when a snapshot is really emitted and lets an `L0[0]` edge bypass the cooldown, so events are no longer swallowed.
- **Full clear of non-persisted runtime state**: ring pointers, state machines, cooldown counters and snapshot caches are zeroed at boot, eliminating warm-boot residue.
- **`S9LOG_PREV.BIN` archive protection**: when archiving the old `S9LOG.BIN`, an existing `S9LOG_PREV.BIN` is never overwritten by an empty source.
- **Inherited from v1.3.2 (FULL_TRACE)**:
- **`A:\S9TRACE.BIN` forensic black box**: lock-free SPSC KeyHook ring (`0x60..0x65`) plus main ring (`M3+0x3200`) with separate overflow counters. Logs full boot chain (`TR_BOOT_START/HW/CFG/SUBSYS`, `BOOT_STEP D1..D9`), wake and OBS lifecycle (`WAKE_REQ/GATE/OPEN`, step/plane failures, `CLOSE`, `HOOK_HEAL`, `RESTORE_DETAIL`, `OSD_GUARD`), 5-second idle `WORKER_HB`, and six enhanced `SNAP 0x90..0x95` records per snapshot group: trigger reason, `C512`, `UI_MODE_BUSY`, AVIO `comb/mute_cache/hw_mute/hw_effective`, plane ch0..3 and AC, ISP state, `obs_opens/hook_on`, all 21 Layer-0 mirrors plus key L1 mirrors, exact 21-bit `L0 != L1` diff masks, GFX and `drv_v9` summaries. Every record carries a `cntvct_el0` monotonic timestamp.
- **Append-only across power cycles**: written via native `__tfc_write` (`CARD_APPEND 0x11CB24620`) in `S9T1` chunks (32 B header + up to 128 × 16 B records). Existing `S9T1` files are never truncated; a read-probe guard checks the first 4 bytes before writing if an APPEND length looks wrong. Every boot gets a fresh `boot_id` and appears as its own session in the decoder.
- **Flush policy and limits**: liveview backlog ≥64 every 25 ticks, <64 every 125 ticks; non-liveview idle flush after 180 ticks (~2.6–3 s) without requiring `liveview_ok`; deferred while `REC==1`; per-boot write cap of 4 MiB.
- **Layer0 deterministic repair (inherited from c6_layer0_fix)**: official paired voter entry `0x11C759BF0` keeps L0/L1 symmetric; on OBS close it clears the OBS framebuffer, calls `LAYER_ENABLE(0,0)` (up to 3 retries), restores `P07_ATTR9_VA` (`0x11E7F341C`) to stock `0x2A1303E2` with cache sync, then restores only `0x09` (DBG) and `0x0A` (WGFX) via the paired entry and verifies L0 + L1. Replaces direct private calls to `0x11D354530` with official queue entry `P06_PLANE_END_QUEUE 0x11D354460(ch,0,0)`, uses true elapsed ticks (`HW_PLANE_RETRY_TICKS=32`, ~192 ms), and gates log flushes by liveview state.
- **Carries forward v1.3.1 / v1.3.0 / T2R6**: SINGLE_POOL_V1 cold-boot AF stabilization + CN localization, `S9 1.3.2` title, R1/R2 menu handling, R3V2.2 watchdog fail-open, five full-height ProRes LT ratios with native vector tiles and `apcs` playback pass-through, experimental ProRes RAW unlock (mutually exclusive with LT), ARRI LogC3 Log View Assist, `UNIV` gyro/IBIS logging, HFR 100/120p, UHS-I SDR104, `1/16000s` electronic shutter, external `S9FONT.BIN`, and T43 preview ratio fix.

## Verification and boundaries

| Test | Result |
| --- | --- |
| Offline Unicorn suites (10, CN + EN) | **665 PASS / 0 FAIL**: `verify_v134` 115/0, `full_trace` 70/0, `layer0_fix` 50/0, `pb_diag` 44/0, `raw18` 57/0, `single_pool_v1` 24/0, `state_machine` 80/0, R1 matrix 0 FAIL, `v130_r3` 126/0, `wd_support` exit 0 (see [verify_v134_rerun.log](03_osd_firmware_pack/v1.3.4/evidence/verify_v134_rerun.log)). The inherited `verify_full_trace.py` suite still covers: static Capstone checks for paired voter `0x11C759BF0`, queue entry `0x11D354460`, `CARD_APPEND 0x11CB24620` and absence of retired addresses `0x11C7598C0` / `0x11D354530`; zero firmware-RAM writes by trace routines; KeyHook ring preservation and 12-bypass test; failure return values preserved; append-only read-probe guard under simulated write errors; REC deferral and non-LV 180-tick fallback; multi-chunk and 4 MiB cap; decoder round-trip with 0 bad / 0 trailing |
| Checksums | `sha256sum -c SHA256SUMS.txt` → **19 / 19 OK** |
| Hesperus CN ZIP · Boot#1 | `S9TRACE.BIN` Session#1 **90 chunks / 337 records**, `boot_id=0x017c767f`, `dropped=0 seq_gaps=0 r3_trips=0`, `L0!=L1=0`, legacy double-writes `0`; playback → half-shutter `+244.0641 s` `L0[00]=0x00` → `+244.1091 s` `0xBF` (Δ 45.0 ms), `comb/de0` back 270 ms later |
| Hesperus CN ZIP · Boot#2 (same card directory, cold boot from flash) | Pure append to **12,704 B / 136 chunks / 2 sessions** (`0x017c767f` and `0x0166ea4f`, Session#2 46 chunks / 185 records); Boot#1 prefix byte-identical; `bad_chunks=0 trailing=0 dropped=0`. See [cn_multiboot_trace.txt](03_osd_firmware_pack/v1.3.4/evidence/cn_multiboot_trace.txt) |
| Layer0 audit (CN and EN) | `L0==L1 True`, `diffs=[]`, `L0[09]=0xFB`, `L0[0A]=0xFF`, `P07=0x2A1303E2` (stock) |
| Hesperus EN ZIP | `S9TRACE.BIN` **5,120 B / 51 chunks / 218 records / 1 session**, `build=0x01340102` (`v1.3.4 c1_warmunhook_l0b0 EN`), `bad_chunks=0 trailing=0 dropped=0`. See [en_boot1_trace.txt](03_osd_firmware_pack/v1.3.4/evidence/en_boot1_trace.txt) |
| Decoder | Decodes both new `S9T1` (`S9TRACE.BIN`) and legacy `S9LOG.BIN` (including `0x50..0x59` snapshots); suppresses legacy `0x50` mirrors when paired with new `0x90` mirrors |
| **Real hardware** | **No v1.3.4 real-camera flash recorded.** Evidence object is **v1.3.3**: its `S9TRACE.BIN` established the root-cause chain — on playback → half-shutter exit the stock arbiter clears `L0[00]` after 9.7 ms and does not rewrite `0xBF` after returning to `(1,1,0)`, so `comb / de0 / df0 / e00` go to zero → black screen with working AF; pressing PLAY again recovers within 98 ms. v1.3.4 fixes the mis-gating of the `L0[00]` guard accordingly. Root-cause write-up: [docs/23](docs/23_PB_HALFSHUTTER_L0B0_ROOT_CAUSE.md); code review: [docs/24](docs/24_C7_FULL_TRACE_CODE_REVIEW.md) |

### Non-negotiable boundaries

- DC-S9 FW 0210 only. 100% RAM-only; never writes Flash, eMMC or EEPROM. EEPROM forbidden range `0x10F810000..0x10F9163FF` is off-limits.
- Do not mix CN and EN files, or combine v1.3.4 with v1.3.2/v1.3.1/v1.3.0/other autostart packs.
- Normal ProRes 422 5.7K 30p recording is unavailable; ProRes RAW is experimental and does not support in-camera RAW playback. ProRes LT and ProRes RAW are mutually exclusive.
- R3 `tick` is a worker tick, not wall-clock milliseconds; state/CRC fields are sampled images.
- Historical packs (`v1.3.1`, `v1.3.0`, `Test2R6`, `1.1.0` and earlier) are preserved unchanged as read-only archives.

## Quick start (`v1.3.4`)

1. Confirm **FW 0210** and a working **State 8** base (PC: [`01_state8_base/`](01_state8_base/README.md) or [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat); Android: [`05_android_base_flasher/`](05_android_base_flasher/README.md)).
2. Back up and remove old SD-root mod files. Move old `S9LOG.BIN`, `S9TRACE.BIN` and `S9LOG_PREV.BIN` off the card (keep them if you want history). Extract **one** archive — `S9_0210_1.3.4_CN.zip` **or** `S9_0210_1.3.4_EN.zip` — and copy all **8 files** to the SD root: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`, `S9MOD.CFG`, `S9MOD.PKG`.
3. Verify root `S9CORE.BIN` size/hash (CN 58,524 B `16b09b20…`; EN 58,568 B `8737a0ca…`) and `S9AUTO.BIN` (1,848 B `2ab2b9d3…`). The bundled `S9MOD.CFG` defaults to `mode=0, mask=0, ext=0xB0`, wake `2×Q`.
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
│   ├── README.md                   OSD pack index (current v1.3.4 + archives)
│   ├── v1.3.4/                     Current release: ZIPs, unpacked, checksums, manifest, decoder, README, evidence/
│   ├── v1.3.2/                     Archive: FULL_TRACE (c7_full_trace)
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
- Maintainer: **`@wlxz-v`** — State 8 base, `prores_alli`, OSD releases, CN/EN packages, Android Base Flasher v2.2.1, and v1.3.0–v1.3.4 releases.