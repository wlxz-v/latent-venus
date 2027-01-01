# latent-venus — LUMIX DC-S9 · FW 0210 firmware research

**Persistent State 8 base · SD-card autostart packs · Universal 5-tab multi-language OSD**

> **Current delivery candidate: `v1.3.0` (`c5_r3v22` / R3V2.2)** — built on the frozen T2R6 baseline. The main line is **ProRes menu reordering, hidden duplicate cleanup, menu/wake-path stability, and one unified version**. One 8-file SD pack per language (CN / EN), 100% RAM-only.

[中文总览](README.md) · [v1.3.0 release notes, checksums and verification](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)

| Chinese banner | English banner |
| :---: | :---: |
| [![Latent Venus v1.3.0 中文宣传图](03_osd_firmware_pack/previews/promo_v130_zh_16x9.png)](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) | [![Latent Venus v1.3.0 English banner](03_osd_firmware_pack/previews/promo_v130_en_16x9.png)](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) |

> **Read this status first.** `v1.3.0` has passed offline Unicorn, state-machine, PKG-runtime and Hesperus 0.8.1 simulation checks. **Real-camera sleep/wake soak testing, recording-concurrency testing and the remaining hardware checks have not been performed.** It is the current candidate verified in simulation — not a claim that it is camera-verified. `Test2R6` (`1.2.5test`) is now the historical experimental baseline; `v1.1.0` and earlier are historical archives.

---

**Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The name comes from the photographic **latent image** — capabilities already inside the camera, waiting to be developed.

> **Sibling project**: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) focuses on **100% RAM-only runtime firmware modulation** (ProRes / All-Intra unlocks, true 0% noise reduction and sharpening, custom sensor readout modes). **latent-venus** provides the **persistent State 8 flash base**, **standalone SD-card autostart packs**, and the **universal 5-tab multi-language OSD firmware pack**.

> **Before flashing the base**: a full-featured Type-C or USB 3.0 port and a data cable are required; otherwise flashing will fail.

## Current candidate: `v1.3.0` (`c5_r3v22` / R3V2.2)

| Edition / component | Archive or file | Size / core | SHA-256 |
| --- | --- | ---: | --- |
| **Chinese UI · current candidate (`v1.3.0`)** | [`S9_0210_1.3.0_CN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_CN.zip) (8 files) | ZIP `78,903 B` / `S9CORE.BIN` `46,712 B` | ZIP `dea6c27d8f97b73fbc6db80b71aafefecfb880c352b1e714d11da925cbfb29bd` |
| **English UI · current candidate (`v1.3.0`)** | [`S9_0210_1.3.0_EN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_EN.zip) (8 files) | ZIP `79,080 B` / `S9CORE.BIN` `46,772 B` | ZIP `269697913341ee59793811a49b928c12b079b8ef6d4394d77616e53b66b369f6` |
| **Release notes / checksums / evidence** | [`README_1.3.0.md`](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.0/SHA256SUMS.txt) · [`v130_manifest.json`](03_osd_firmware_pack/v1.3.0/v130_manifest.json) | 18 checksums; includes Hesperus CN/EN reports | `S9MOD.PKG` is byte-identical to the T2R6 baseline: `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d` |
| **Android base flasher (`v2.2.1`, bilingual)** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B` (built-in `lv-plan/1`) | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

## v1.3.0 Hesperus simulation captures (S9 1.3.0)

| Chinese · Quality Unlocks first screen | English · QUALITY UNLOCKS |
| :---: | :---: |
| ![v1.3.0 中文画质解锁首屏](03_osd_firmware_pack/previews/v130_hesperus_menu_tab1_zh.png) | ![v1.3.0 English Quality Unlocks](03_osd_firmware_pack/previews/v130_hesperus_menu_tab1_en.png) |

> These are **actual renders of `c5_r3v22` under Hesperus 0.8.1 DRAM-injection simulation** (960×640): the title bar reads `S9 1.3.0`, and the first three rows are **ProRes & All-I → ProRes RAW → ProRes LT**. They are not photographs of the camera and do not show that real recording or long-duration wake is verified.

## What's new in `v1.3.0`

| ID | Goal | Result |
| --- | --- | --- |
| **R1** | Put the three ProRes entries together | The first screen under Quality Unlocks now starts with **ProRes & All-I menu unlock → ProRes RAW unlock → ProRes LT unlock** (CN: `PRORES与ALL-I菜单解锁 → PRORES RAW 解锁 → PRORES LT 解锁`). |
| **R2** | Remove the hidden menu that is a true duplicate | Enumeration table of **25 rows** (16 visible video modes on outer Tab0 + 8 independent Tab1 items + the restore item). Only **`0x010C`**, which shares a profile and operation fingerprint, is excluded from enumeration. Independent items such as `0x0106` remain. **The native PKG format table and cache are untouched.** |
| **R3** | Systematic menu/wake-path stability | R3 state machine plus watchdog: the `req_streak` of an orphaned `HW_REQ` accumulates on consecutive ticks and latches `trip` at 300 ticks. **R3V2.2 changes native OBS opening after a latched trip to fail-open** and adds four observability fields (`diag_marker`, `overlay_exempt_ticks`, `open_ticks`, `trip_pass_count`). |
| **R4** | One version: `1.3.0` | Title bar `S9 1.3.0`, archive names, directory, manifest and both language packs are aligned. |

**The key R3V2.2 semantics**: once `trip=1` is latched, the open gate continues to allow the native OBS path even when `REC_FLAG` is set. Each allowed pass increments `trip_pass_count`, advances `gen` and records an event in the ring. `trip` is not cleared automatically, and `tick` keeps advancing. The only remaining denials are: our own block is trusted, `trip=0` (not tripped) and recording is active; or our own block header fails its self-check. Foreign or partially-zeroed blocks pass straight through and R3 writes nothing. The full gate table and counter map are in the [v1.3.0 release notes](03_osd_firmware_pack/v1.3.0/README_1.3.0.md).

## Inherited from the T2R6 baseline

- **Five full-height ProRes LT modes**: `6K` / `6:5` / `C4K` / `4:3` / `UHD` (designed for `23.98p`), the stock three-cell vector tile UI, a Live View top-bar HUD that queries the frame rate per QID, and an `apcs` in-camera playback passthrough shim (resident in base `0x000B`).
- **ProRes RAW unlock menu**: an experimental sibling profile, mutually exclusive with ProRes LT; both share the ProRes base `0x000B` and the state machine switches automatically, so they can never record at the same time. R6 corrected nine external-branch jump offsets in the RAW module.
- **Existing quality and system features**: ARRI LogC3 live Log View Assist with two guarded writes; full-format `UNIV` gyro / IBIS logging; `S9AUTO.BIN` v3 wake fix; four independent HFR 100/120p modes; UHS-I SDR104; `1/16000s` photo electronic shutter; external `S9FONT.BIN`; T43 framing-ratio fix; `S9LOG.BIN` / `S9LOG_PREV.BIN` black-box logs. These capabilities came from T2R6 and earlier releases; their original real-device acceptance records still apply and v1.3.0 does not re-verify them on hardware.
- **Community work**: ProRes LT core by `@vetmiker` (PR #9, five modes), ARRI VA by `@andrewkng` (PR #11), gyro/UNIV by `@yshui1` (PR #5/#12), warm-boot fix by `@YlmfGo` (PR #8), and others. See [Contributors & Acknowledgements](#contributors--acknowledgements).

## Verification status (2027-01-01)

| Item | Result |
| --- | --- |
| Offline Unicorn `verify_v130_r3.py` | **126 / 126 PASS** (fail-open, counters, in-place upgrade of older blocks, wraparound) |
| Offline R1 matrix `verify_v130_r1.py` | **PASS**: 25 rows, `0x0106` kept, `0x010C` excluded from enumeration only |
| State machine `verify_state_machine.py` | **80 / 80 PASS** |
| PKG runtime `verify_pkg_runtime.py` | CN / EN **PASS**; `test2r1` / `verify_pb` / `verify_raw` shims **PASS** |
| Hesperus 0.8.1 CN | **59 / 59 checks PASS** (318.4 s, 0 failures) |
| Hesperus 0.8.1 EN | **61 / 61 checks PASS** (321.4 s, 0 failures) |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| **Real-camera wake soak / recording concurrency** | **Not performed** |

## Known boundaries

- **v1.3.0 is verified offline and in simulation only.** Hesperus does not encode video and does not fully model the sensor, lens or power sequencing, so it cannot prove that real recording works or that long sleep/wake cycles are stable. Before using it on the camera, back up your card and run short trials covering repeated sleep/wake, half-shutter, lens extension, toggling the native menu, recording concurrency and long overlay load.
- `tick` is a worker cadence, not wall-clock milliseconds; the 300-tick threshold needs calibration against real-device load. The R3 `state` field is a sampled mirror, not live hardware state. States 1/5/7, CRC/rolling validation, generation-bound callbacks and full multi-controller locking are not implemented. `open_ticks` only samples `HW_OPEN` when a tick runs; a native open that completes between ticks may leave that counter at 0 even though `trip_pass_count` and the event ring advance.
- A genuinely orphaned `REQ` while an overlay (`UI_MODE_BUSY` / `REC_FLAG`) is held still does not trip the watchdog; this design is unchanged.
- **Plain ProRes 422 5.7K 30p recording is not available**; the root cause is unresolved and is outside v1.3.0. Do not merge the rejected 5KPROBE work.
- **ProRes RAW in-camera playback is unsupported** (no thumbnail/duration). Actual RAW output, exposure/white balance, NLE decoding compatibility and per-mode real-device LT recording remain subject to the original T2R6 records and are not new v1.3.0 claims.
- The R7 format-table/cache filter experiments were disproved (they broke the native dropdown or still drew grey RAW rows); no R7 change is included.
- **DC-S9 / FW 0210 only.** 100% RAM-only: no Flash, eMMC or EEPROM writes. Never touch the EEPROM forbidden range `0x10F810000..0x10F9163FF`.

## Quick start (`v1.3.0`)

1. Confirm the camera runs **FW 0210** with the **State 8** base installed (PC: [`01_state8_base/`](01_state8_base/README.md) or [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat); Android: [`05_android_base_flasher/`](05_android_base_flasher/README.md)).
2. Back up and remove older mod files from the SD-card root. Extract **exactly one** language pack: `S9_0210_1.3.0_CN.zip` or `S9_0210_1.3.0_EN.zip`. Copy all **8 files** to the card root: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`, `S9MOD.CFG`, `S9MOD.PKG`.
3. Do not mix CN and EN packs, and do not mix with older versions, standalone `S9AUTO.BIN`, or other autostart packs.
4. Disconnect USB → power off → **remove the battery for 30 seconds** → reinstall and boot normally.
5. Default wake shortcut: **`BACK + Q`**. `SETUP → wake key` lets you change the chord. On the first screen, `QUALITY` starts with ProRes & All-I, ProRes RAW and ProRes LT.
6. **Enable ProRes LT**: under Quality Unlocks turn on both `ProRes & All-I` and `ProRes LT` (commit with a half-shutter), then pick the format under the stock `Rec. File Format → ProRes LT`. **ProRes LT and ProRes RAW are mutually exclusive**; the state machine switches automatically and they cannot record simultaneously. Treat RAW as experimental and read the release notes first.
7. **Mode mutual exclusion**: `ProRes LT` is mutually exclusive with `6K 2.37:1 (S2)` and `4.6K 6:5 (S21)` because they share the 6K Open Gate pipeline; preflight enforces this. Switch back to `MOV` and turn `ProRes LT` off before enabling `6K 2.37:1` or `4.6K 6:5`.
8. **Rollback**: delete the eight files above from the SD-card root → pull the battery for 30 seconds → boot normally. To remove the flash State 8 base entirely, use menu `[6]` of `S9_一键刷入工具.bat`. To disable gyro logging, set the first line of `S9GYRO.CFG` to `MODE=OFF`.

> **Troubleshooting**: if the menu cannot be woken after power-on, first remove the eight mod files from the card and power-cycle for 30 seconds. If the problem persists, restore factory settings from the camera menu, power off and disconnect the data cable, remove the card and battery for about 30 seconds, boot once without the card, then power off, reinsert the card, set the mode dial to video M and boot again. When reporting an issue, include reproduction conditions and `S9LOG.BIN` / `S9LOG_PREV.BIN` if available.

## Repository layout

```text
latent-venus/
├── README.md / README_EN.md                Bilingual overview (current candidate v1.3.0)
├── S9_一键刷入工具.bat                      Windows base flash / probe / SD deploy / uninstall tool
├── 01_state8_base/                         Persistent State 8 flash base (backed up separately, not shipped inside OSD packs)
├── 02_sd_autostart_packs/                  Standalone SD autostart packs (ARRI VA / gyro / ProRes All-I / playback fix)
├── 03_osd_firmware_pack/
│   ├── README.md                           OSD pack index (current v1.3.0 + historical archive)
│   ├── v1.3.0/                             ★ Current candidate: CN/EN ZIP, unpacked/, checksums, manifest, release notes, evidence/
│   ├── previews/                           v1.3.0 banners and Hesperus captures + historical images
│   ├── experimental/test2r6/               Historical experimental baseline T2R6 (1.2.5test, superseded by v1.3.0)
│   ├── prores_fullheight/ warmboot/        Historical sources and tests (PR #9 / #8)
│   ├── RELEASE_NOTES_*.md                  Release notes for historical versions
│   └── S9_0210_<older>_*.zip               Historical archives (1.1.0 / 1.0.9 / 1.0.6 / ...), kept read-only
├── 04_osd_developer_docs/                  Mirror of upstream OSD developer manuals (historical reference)
├── 05_android_base_flasher/                Android base flasher app v2.2.1 (bilingual)
└── docs/                                   Specialised technical notes
```

## Components and status

| Directory | Purpose | Status |
| --- | --- | --- |
| `01_state8_base/` | Persistent State 8 flash base (8-step install, resumable, complete uninstall back to State 0) | Offline 270/270 + 62/62; historical camera-deployed baseline, unchanged in this release |
| `02_sd_autostart_packs/prores_alli/` | Standalone two-file autostart pack (ProRes + 43 All-Intra modes) | Offline 11/11 rehearsal (historical standalone pack) |
| `02_sd_autostart_packs/sd_playback_fix/` | Standalone single-file autostart pack (fast playback on fast cards; `@JimiZhou` · PR #2) | Real-device verified 2026-12-20 |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 live Log View Assist (`@andrewkng` · PR #11) | Live View verified on camera; integrated into OSD packs |
| `02_sd_autostart_packs/gyro_ibis_logger/` | Gyro + IBIS logger v1.7 / `UNIV` / `12-bit S35` (`@yshui1` · PR #5/#12) | Camera-tested records; `UNIV` integrated into OSD packs |
| `03_osd_firmware_pack/v1.3.0/` | **Current candidate v1.3.0** (CN/EN 8 files: five full-height ProRes LT modes + ProRes RAW unlock + R1 + R2 + R3V2.2 + version unification) | **Offline 126/126, state machine 80/80, Hesperus CN 59/59, EN 61/61; real-camera soak pending** |
| `03_osd_firmware_pack/experimental/test2r6/` | T2R6 experimental build (`1.2.5test`, frozen baseline of v1.3.0) | Historical archive: superseded by v1.3.0, no longer the download entry |
| `04_osd_developer_docs/` | Mirror of upstream OSD developer manuals (2026-12-16 baseline) | Reference mirror |
| `05_android_base_flasher/` | Android USB-OTG base flasher and RAM `0x9340` serial switch (`v2.2.1` bilingual Material Design 3) | Offline build and verification passed; OTG device coverage ongoing |

## Safety rules

- Panasonic LUMIX DC-S9, FW 0210 only. Firmware fingerprint and full-site preflight are checked before any write; a mismatch means zero bytes written and immediate exit.
- 100% RAM-only: no Flash / eMMC / EEPROM writes; EEPROM forbidden range `0x10F810000..0x10F9163FF`.
- Never overwrite the stock wrapper control block `0x11E5AAA00` or the service-mode non-zero range `0x11E5B4000..0x11E5B6000`.
- Deliveries are immutable: older stage packs stay as history. The only current public entry is `03_osd_firmware_pack/v1.3.0/`.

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
| **`@wlxz-v`** | Maintainer | State 8 base, `prores_alli`, OSD integration across releases, CN/EN packs, Android Base Flasher `v2.2.1`, and v1.3.0 R1/R2/R3V2.2/R4 |

## Portability

No absolute paths are used in this repository. All document links, commands and path examples are relative to the repository root; clone to any location on Windows, macOS or Linux and use them as-is.
