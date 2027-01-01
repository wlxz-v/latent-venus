# latent-venus — LUMIX DC-S9 · FW 0210 firmware research

**Persistent State 8 base · SD-card autostart packs · Universal 5-tab multi-language OSD**

> **Current release: `v1.3.1` (behavior baseline `SINGLE_POOL_V1 rev2`)** — fixes the AF autofocus lens cold-boot failure to wake the custom OBS menu, restores the actual Chinese UI in the pack labelled CN, and synchronizes the version to `S9 1.3.1`. One 8-file SD pack per language, 100% RAM-only.

[中文总览](README.md) · [Chinese root README](README.md) · [v1.3.1 release notes, checksums and verification](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) · [v1.3.0 historical archive](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)

| Chinese banner | English banner |
| :---: | :---: |
| [![Latent Venus v1.3.1 中文宣传图](03_osd_firmware_pack/previews/promo_v131_zh_16x9.png)](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) | [![Latent Venus v1.3.1 English banner](03_osd_firmware_pack/previews/promo_v131_en_16x9.png)](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) |

> **Read this status first.** `v1.3.1` itself passed offline Unicorn checks, a cold boot of the actual packaged ZIPs in Hesperus 0.8.1, CN/EN UI inspection, and `sha256sum -c` (18/18). It differs from the camera-tested `SINGLE_POOL_V1 rev2` only by the UI version digit and the header checksum bytes that follow the content. **The AF cold-boot fix, the Chinese-localization fix, the four complete real-camera boot chains and nine real-camera open/close cycles belong to rev2; v1.3.1 was not separately flashed.** Long sleep/wake soak, recording concurrency, full RAW/LT encoding matrices and NLE compatibility remain open acceptance items.

---

**Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The name comes from the photographic **latent image** — capabilities already inside the camera, waiting to be developed.

> **Sibling project**: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) focuses on **100% RAM-only runtime firmware modulation** (ProRes / All-Intra unlocks, true 0% noise reduction and sharpening, custom sensor readout modes). **latent-venus** provides the **persistent State 8 flash base**, **standalone SD-card autostart packs**, and the **universal 5-tab multi-language OSD firmware pack**.

> **Before flashing the base**: a full-featured Type-C or USB 3.0 port and a data cable are required; otherwise flashing will fail.

## Current release: `v1.3.1`

| Edition / component | Archive or file | Size / core | SHA-256 |
| --- | --- | ---: | --- |
| **Chinese UI · `v1.3.1`** | [`S9_0210_1.3.1_CN.zip`](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_CN.zip) (8 files) | ZIP `79,194 B` / `S9CORE.BIN` `47,480 B` | ZIP `8b5ce12edbda0817c6fe0d1d526cb25b6fa15d1bbd7c1957a76e7c3ace1727e0` |
| **English UI · `v1.3.1`** | [`S9_0210_1.3.1_EN.zip`](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_EN.zip) (8 files) | ZIP `79,351 B` / `S9CORE.BIN` `47,540 B` | ZIP `f9d068a809a88109bdd97d0fe3cfe336a485dfc622267e5347238d12fff698b6` |
| **Release notes / checksums / evidence** | [`README_1.3.1.md`](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.1/SHA256SUMS.txt) · [`v131_manifest.json`](03_osd_firmware_pack/v1.3.1/v131_manifest.json) | 18 package checksums; Hesperus CN/EN run logs; rev2 camera logs | `S9MOD.PKG` is byte-identical to T2R6/v1.3.0: `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d` |
| **Android base flasher (`v2.2.1`, bilingual)** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B` (built-in `lv-plan/1`) | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

CORE SHA-256: CN `d73848611c7c2f7bf645b25a7c14a7f073ea0670db830cfd2e1554d8003314aa`; EN `7d38a638c232ffdc333b3b0b31463f3f46f06c2af11645aafd1485b3d2eaad6d`.

## v1.3.1 runtime captures (Hesperus 0.8.1 simulation, not camera photos)

| CN pack · main menu (real Simplified Chinese UI, title `S9 1.3.1`) | English pack · main menu |
| :---: | :---: |
| ![v1.3.1 Chinese main menu](03_osd_firmware_pack/previews/v131_hesperus_menu_zh.png) | ![v1.3.1 English main menu](03_osd_firmware_pack/previews/v131_hesperus_menu_en.png) |
| **CN pack · Quality Unlocks first screen** | **English pack · Quality Unlocks** |
| ![v1.3.1 Chinese Quality Unlocks](03_osd_firmware_pack/previews/v131_hesperus_quality_zh.png) | ![v1.3.1 English Quality Unlocks](03_osd_firmware_pack/previews/v131_hesperus_quality_en.png) |

> These four 960×640 images are actual renders of the packaged `v1.3.1` ZIPs under Hesperus 0.8.1. The CN pack shows a Simplified Chinese menu; the EN pack shows English. Both list ProRes & All-I, ProRes RAW and ProRes LT as the first three rows. Emulator captures do not establish real encoding or long-duration wake stability.

## What's new in `v1.3.1`

| Item | Result |
| --- | --- |
| **AF autofocus cold-boot fix (SINGLE_POOL_V1)** | On AF cold boots the old build created a second vendor memory pool for OSD; the allocator placed its block inside S9AUTO's persistent `H` pool, so the `FB_POOL` guard rejected it and the worker degraded. The fixed layout keeps only **one `0x300000` pool created and published by S9AUTO**. The OSD framebuffer is the reserved first block at **`H+0x50000`**, with the HUD/font region after it; S9CORE no longer creates a second mpl. Controller observations: `POOL_RECORD.magic=0x53395058`, `mplid=0x100001a`, `H==base`, `fb_slot=H+0x50000`, `conflict=0`. Range and overlap guards remain. **On real hardware rev2 opens OBS on an AF cold boot; MF works.** |
| **Chinese UI restored in the CN pack** | The first single-pool package accidentally built the CN pack from overwritten English firmware and UI resources, so it was labelled CN but rendered English. **rev2** restored `CN/candidate_b.py`, `CN/osd_ui_rc9.json` and `CN/osd_rc9.json` from the Chinese locale source and rebuilt. Hesperus v1.3.1 confirms Chinese text on the CN pack and English on the EN pack. |
| **Version synchronized to `v1.3.1`** | CN / EN `osd_ui_rc9.json` `text.title` is now **`S9 1.3.1`**; archive names, folder and manifest follow. Versus the camera-tested rev2, each language CORE differs by only **5 bytes**: four header checksum bytes at `0x08..0x0B` and one ASCII title digit `'0'→'1'` at `0x9EB3`. `S9MOD.PKG`, `S9AUTO.BIN`, `S9FONT.BIN` and the other shared files are identical. |
| **Inherits v1.3.0 menu and stability work** | R1 reorders the first Quality Unlocks rows; R2 keeps a 25-row enumeration and excludes only the true duplicate `0x010C`; R3V2.2 latches the watchdog `trip` and makes native OBS opening after a trip **fail-open**, with four observability fields (`diag_marker`, `overlay_exempt_ticks`, `open_ticks`, `trip_pass_count`). |

**Inherited picture-quality capabilities from T2R6 remain**: five full-height ProRes LT modes (`6K` / `6:5` / `C4K` / `4:3` / `UHD`) with stock three-cell vector tiles, per-QID frame-rate HUD and `apcs` playback passthrough; the experimental ProRes RAW unlock menu (mutually exclusive sibling of LT, shared base `0x000B`, automatic switch); ARRI LogC3 live Log View Assist; full-format `UNIV` gyro/IBIS logging; four HFR 100/120p modes; UHS-I SDR104; `1/16000s` electronic shutter; external `S9FONT.BIN`; T43 framing fix; `S9LOG` black-box logs. See [Contributors & Acknowledgements](#contributors--acknowledgements) for credits.

## Verification status (2027-01-01)

| Item | v1.3.1 result |
| --- | --- |
| Offline Unicorn `verify_single_pool_v1.py` | **24 / 24 PASS** (12 checks per language; real generated code for pool layout, guards, addresses, logging/degrade) |
| Binary difference vs camera-tested rev2 CORE | **5 bytes per language**: four header checksum bytes + the title digit; every other byte identical |
| Hesperus 0.8.1 · actual CN ZIP | **PASS** — 171.2 s cold boot; `mode_cnt=16 indep_cnt=8 rowcount=25 conflict=0 hw_open=1`; singleton `POOL_RECORD`, `H==base true`, `slot=H+0x50000`; screenshot confirms Chinese OBS and `S9 1.3.1` |
| Hesperus 0.8.1 · actual EN ZIP | **PASS** — 171.2 s cold boot; same singleton pool/M3 fields; screenshot confirms English OBS and `S9 1.3.1`; Quality Unlocks reached with `level=1 tab=1 cursor=0` |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| **Real-camera AF cold boot (artifact: SINGLE_POOL_V1 rev2)** | Owner confirmed the AF autofocus lens now shows the custom OBS menu on a cold boot; MF works. Main log `S9LG v1 cap256 seq=126 boot_cnt=4`: all four boots reach D0 phases `0x10..0x16`; each records `D5 raw = D6 aligned = 0x11960F000`, `D7 H = 0x1195BF000`, `aligned-H=0x50000`, `D8 alloc_status=OK`, `D9 rc=0`; zero `D1_OSD_FAIL`, zero `D2_DEGRADE`, zero `FB_POOL`. `WAKE_REQ=9 → WAKE_OPEN_OK=9 → WAKE_CLOSE=9`, all `restore_err=0`; 11 `OSD_GUARD` records all healthy HB |
| Long sleep/wake soak, recording concurrency, complete encoding matrix | **Not yet fully accepted on hardware** (Hesperus does not encode video) |

Device logs, decoded text and emulator outputs are in [`v1.3.1/evidence/`](03_osd_firmware_pack/v1.3.1/evidence/v131_evidence_summary.json).

## Known boundaries

- **The new hardware conclusion covers rev2's AF cold-boot wake and its log chain only.** `v1.3.1` changes the version digit; it passed offline and emulator checks but was not flashed again. Earlier hardware records for T2R6/v1.3.0 retain their original scope.
- R3 `tick` is a worker cadence, not wall-clock milliseconds; `state` is a sampled mirror. States 1/5/7, CRC/rolling validation, generation-bound callbacks and full multi-controller locking are not implemented. An orphaned `REQ` while an overlay is held still does not trip the watchdog, and `open_ticks` can read zero depending on sampling timing.
- **Plain ProRes 422 5.7K 30p recording is unavailable**; root cause unresolved and outside this release. Rejected 5KPROBE and R7 format-table/cache filters are not included.
- **ProRes RAW in-camera playback is unsupported.** Actual RAW output, exposure/white balance, NLE compatibility and per-mode hardware LT recording remain governed by the original T2R6 record, not new v1.3.1 claims.
- **DC-S9 / FW 0210 only.** 100% RAM-only: no Flash/eMMC/EEPROM writes; never touch EEPROM `0x10F810000..0x10F9163FF`. Do not bypass the overlap/range guards or mix files from different releases, languages or standalone `S9AUTO.BIN` packages.

## Quick start (`v1.3.1`)

1. Confirm the camera runs **FW 0210** with the **State 8** base installed (PC: [`01_state8_base/`](01_state8_base/README.md) or [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat); Android: [`05_android_base_flasher/`](05_android_base_flasher/README.md)).
2. Back up and remove older mod files from the SD-card root; move old `S9LOG.BIN` / `S9LOG_PREV.BIN` off the card for reference first. Extract **exactly one** language pack: `S9_0210_1.3.1_CN.zip` or `S9_0210_1.3.1_EN.zip`, and copy all **8 files** to the card root: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`, `S9MOD.CFG`, `S9MOD.PKG`.
3. Check the card-root `S9CORE.BIN`: CN `47,480 B`, `d7384861…3314aa`; EN `47,540 B`, `7d38a638…eaad6d`. Never mix CN/EN files, older releases or other autostart packs. The shipped `S9MOD.CFG` (`03239edf…f798d`) already carries SD LOG and the `2×Q` hotkey setting; back up any custom config before overwriting.
4. Disconnect USB → power off → preferably pull the battery for 30 seconds → reinstall and boot normally.
5. The configured wake gesture is double-tap **`2×Q`** (`SETUP → wake key` lets you change it). After an AF-lens cold boot settles, double-tap Q. The CN pack must show a Chinese UI with title `S9 1.3.1`.
6. **Enable ProRes LT**: under Quality Unlocks enable both `PRORES & ALL-I MENU` and `PRORES LT UNLOCK` (commit with a half-shutter), then pick a format under stock `Rec. File Format → ProRes LT`. **ProRes LT and ProRes RAW are mutually exclusive**; treat RAW as experimental and read the release notes first.
7. **Mode exclusion**: `ProRes LT` shares the 6K Open Gate pipeline with `6K 2.37:1 (S2)` and `4.6K 6:5 (S21)`; switch back to `MOV` and turn off `ProRes LT` before enabling those modes.
8. **Rollback**: delete those eight files from the card root → pull the battery for 30 seconds → boot normally; or replace all eight with a previously verified pack, never a mixture. To remove the persistent flash State 8 base completely, use menu `[6]` in `S9_一键刷入工具.bat`.

> **Troubleshooting**: if the menu cannot be woken, first remove the eight mod files and power-cycle. If the problem persists, restore factory settings in the camera, power off and disconnect USB, remove card and battery for ~30 seconds, boot once without the card, then power off, reinsert the card, select video M mode and boot. Include reproduction details, chosen language pack and `S9LOG.BIN` / `S9LOG_PREV.BIN` when reporting. Decode logs with `python -X utf8 decode_wake_diag_log.py S9LOG.BIN > S9LOG.txt` (decoder ships with v1.3.1).

## Optional ProRes LTC build (experimental)

**QUALITY → ProRes LTC 24p** is off by default. When enabled, the S9 reads right-channel LTC while idle and sets its FREE RUN clock. The camera writes timecode directly to the ProRes MOV `tmcd` track. With lock, both recorded channels carry the left-channel microphone mix. Without lock, stereo passes through unchanged. HEVC is unaffected.

1. Build the [optional 1.3.1 package](03_osd_firmware_pack/src/prores_ltc/README.md). Standard ZIPs omit this feature.
2. Set the **RØDE Wireless PRO** to TC1 at 23.98. Connect the receiver to MIC with a stereo 3.5 mm TRS cable. Turn plug-in power off.
3. Select 59.94 Hz, ProRes 23.98p, FREE RUN, non-drop and 48 kHz stereo. Enable ProRes & All-I, LT if needed, and ProRes LTC 24p. Wait about ten seconds before recording.

**Mute playback until checked.** Missing or lost lock can leave loud LTC on the right. Keep the transmitter WAVs for separate microphones.

Tested on DC-S9 firmware 2.1 with the Wireless PRO. Short 23.98p 422, HQ and LT clips had continuous timecode and no detectable LTC tone. Unplugging the receiver preserved stereo. Other right-channel LTC generators may work but are untested. True 24.00p has only emulator coverage. Exact receiver alignment and long-term drift were not measured.

## Repository layout

```text
latent-venus/
├── README.md / README_EN.md                Bilingual overview (current release v1.3.1)
├── S9_一键刷入工具.bat                      Windows base flash / probe / SD deploy / uninstall tool
├── 01_state8_base/                         Persistent State 8 flash base (separate backup, not in OSD packs)
├── 02_sd_autostart_packs/                  Standalone SD autostart packs (ARRI VA / gyro / ProRes All-I / playback fix)
├── 03_osd_firmware_pack/
│   ├── README.md                           OSD pack index (current v1.3.1 + historical archive)
│   ├── v1.3.1/                             ★ Current release: CN/EN ZIPs, unpacked/, checksums, manifest, notes, evidence/
│   ├── v1.3.0/                             Previous release archive (R1/R2/R3V2.2, no AF single-pool fix)
│   ├── previews/                           v1.3.1 banners and Hesperus captures + historical images
│   ├── experimental/test2r6/               Historical experimental baseline T2R6 (1.2.5test)
│   ├── prores_fullheight/ warmboot/        Historical sources and tests (PR #9 / #8)
│   ├── RELEASE_NOTES_*.md                  Historical release notes
│   └── S9_0210_<older>_*.zip               Historical archives (1.1.0 / 1.0.9 / legacy 1.2.x / ...), read-only
├── 04_osd_developer_docs/                  Upstream OSD developer-manual mirror (historical reference)
├── 05_android_base_flasher/                Android base flasher app v2.2.1 (bilingual)
└── docs/                                   Specialised technical notes
```

## Components and status

| Directory | Purpose | Status |
| --- | --- | --- |
| `01_state8_base/` | Persistent State 8 flash base (8-step install, resumable, uninstall back to State 0) | Offline 270/270 + 62/62; previously camera-deployed baseline, unchanged here |
| `02_sd_autostart_packs/sd_playback_fix/` | Standalone single-file pack for fast-card playback (`@JimiZhou` · PR #2) | Camera-verified 2026-12-20 |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 live Log View Assist (`@andrewkng` · PR #11) | Live View verified on camera; integrated into OSD packs |
| `02_sd_autostart_packs/gyro_ibis_logger/` | Gyro + IBIS logger v1.7 / `UNIV` / `12-bit S35` (`@yshui1` · PR #5/#12) | Has camera-test records; `UNIV` integrated into OSD packs |
| `03_osd_firmware_pack/v1.3.1/` | **Current release v1.3.1**: AF cold-boot single-pool fix + Chinese localization + S9 1.3.1 + inherited v1.3.0/T2R6 capabilities | **Offline 24/24, Hesperus CN/EN PASS; rev2 behavior baseline camera-verified for AF cold boot and 9 open/close cycles; soak pending** |
| `03_osd_firmware_pack/v1.3.0/` | Previous release (R1/R2/R3V2.2; c5_r3v22) | Historical archive; lacks AF single-pool fix and Chinese localization correction |
| `03_osd_firmware_pack/experimental/test2r6/` | T2R6 experimental build (`1.2.5test`, historical frozen baseline) | Historical archive |
| `05_android_base_flasher/` | Android base flasher and serial switch app (`v2.2.1`, bilingual Material Design 3) | Offline build and verification passed; OTG coverage ongoing |

## Safety rules

- Panasonic LUMIX DC-S9, FW 0210 only. Firmware fingerprint and full-site preflight are checked before any write; a mismatch means zero bytes written and immediate exit.
- 100% RAM-only: no Flash / eMMC / EEPROM writes; EEPROM forbidden range `0x10F810000..0x10F9163FF`.
- Never overwrite the stock wrapper control block `0x11E5AAA00` or the service-mode non-zero range `0x11E5B4000..0x11E5B6000`.
- Deliveries are immutable: older stage packs stay as history. The only current public entry is `03_osd_firmware_pack/v1.3.1/`.

## Contributors & Acknowledgements

| Contributor / project | Contribution / PR | Notes |
| --- | --- | --- |
| **`@vetmiker`** | [`PR #9`](https://github.com/wlxz-v/latent-venus/pull/9) | Core implementation and test suite for five full-height ProRes LT modes (`6K`/`6:5`/`C4K`/`4:3`/`UHD`); `v1.1.0` added the stock three-cell vector tiles and `apcs` playback passthrough |
| **`@andrewkng`** | [`PR #11`](https://github.com/wlxz-v/latent-venus/pull/11) | ARRI LogC3 live Log View Assist with two guarded writes, plus the clip MakerNote tag `0x89` playback root-cause analysis |
| **`@yshui1`** | [`PR #5`](https://github.com/wlxz-v/latent-venus/pull/5) · [`PR #12`](https://github.com/wlxz-v/latent-venus/pull/12) | `gyro_ibis_logger` v1.7 (MIT), full-format `UNIV` auto-detection (MOV / MP4 / Lite / auto S&Q), `12-bit S35` packs and the recording support matrix |
| **`@YlmfGo`** | [`PR #8`](https://github.com/wlxz-v/latent-venus/pull/8) | Warm-reboot OSD wake fix port and tests; basis for the `S9AUTO.BIN` v3 wake chain |
| **`@blink1xxxx1`** | [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4) (`eed6470`) | True 14-bit RAW photo readout (`S18` / `0x0112`, Quality Unlocks → RAW 14bit) |
| **`@JimiZhou`** | [`PR #2`](https://github.com/wlxz-v/latent-venus/pull/2) (merged by `@scope-mobile`) | `sd_playback_fix` fixing playback stalls on fast cards |
| **BetterS9 `fw_0210.h`** | Upstream FW 0210 photo shutter stub reference | Original getter stubs expanded in `v1.0.3` into 17 sites for the `1/16000s` unlock |
| **`hesperus-emulator`** | [`hesperus-project/hesperus-emulator`](https://github.com/hesperus-project/hesperus-emulator) (`v0.8.1`, `GPL-3.0-or-later`) | Rust 4-core DC-S9 emulator used for cold boot, stock UI, wake and hook verification |
| **`@wlxz-v`** | Maintainer | State 8 base, `prores_alli`, OSD integration across releases, CN/EN packs, Android Base Flasher `v2.2.1`, v1.3.0 R1/R2/R3V2.2/R4, and the v1.3.1 SINGLE_POOL release sync |

## Portability

Repository documentation, links and commands are relative to the repository root. Clone it to any location on Windows, macOS or Linux and use the relative paths as-is.
