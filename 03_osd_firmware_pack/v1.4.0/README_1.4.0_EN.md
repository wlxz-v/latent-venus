# v1.4.0 · Systematic refactor and switch/recovery fixes (English SD pack)

2027-01-02 · DC-S9 / **FW 0210** · **Simulation-tested candidate; real-camera regression pending.** This release is decoupled from the v1.3.x archive tree. The 8-file English pack uses the shared `S9AUTO.BIN` and `S9MOD.PKG` from the same v1.4.0 build, with its own English `S9CORE.BIN`, `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`.

## Project purpose and what this update changes

**Latent Venus** is firmware research for the Panasonic LUMIX DC-S9 (FW 0210) / Venus Engine. The name refers to a latent image: capability already present inside the camera, waiting to be developed. We study the stock behavior and expose a usable, inspectable and reversible entry for capabilities worth keeping. For a shooter, the pack brings capture, monitoring and post-production options together; for a researcher, it preserves the state behind an experiment so the next trace can be understood. **The aim is a practical toolkit with visible evidence, not a promise that every supported-looking option has been tested in every mode.**

The main work in v1.4.0 is the boundary between switching and restoring. Cold and warm boots reset only permitted runtime areas, keeping legal persisted values and active workers; read-only hook checks no longer mutate configuration. Coordinated snapshots can expire after a path ends or the camera sleeps. A switch validates the actual carrier and stock settings, waits for busy transitions and rolls back profile, scratch and video settings on failure. `RESTORE_ALL` continues scanning for old carrier writes even when no logical mode is active. The companion `S9AUTO.BIN` restores the key-scan hook and both video carrier sites before DMA; use it with the matching CORE. Existing logs and hardware results belong to their own builds.

## v1.4.0 highlights and existing capabilities

- **Boot state, snapshots and checks.** Version-gated cleanup of `M3_AREA` separates persistent, worker and stage-specific fields. Shared evidence uses `SS_VALID` freshness gating and expires when a path ends or sleep begins. Inspecting mounted hooks has a read-only path separate from changing configuration.
- **Switch and recovery as one workflow.** Same-carrier operations wait for `UI_MODE_BUSY` to settle and reject mutation during busy transitions. An apply failure rolls back atomically. Recovery looks beyond an active-mode flag to cover leftover carriers, outer hooks and saved stock choices; carrier readback distinguishes a real stock value from a zeroed in-memory copy.
- **Pre-DMA cleanup of three sites.** `S9AUTO.BIN` restores the key hook plus `SET_QUAL` and `GET_QUAL_MIRROR`. Shutdown unhook and the former warm-boot fallback remain relevant to the launch path.
- **On-camera evidence.** `A:\S9TRACE.BIN` appends boot/key/OBS/view sessions, alongside the 2 KB `S9LOG.BIN` black box and previous-log protection. Separate rings, enhanced snapshots and the decoder help distinguish missing events from disagreeing display-layer state.
- **Interface and capture infrastructure.** Retains the double-`2×Q` five-tab CN/EN OBS, external `S9FONT.BIN`, `SINGLE_POOL_V1` AF pool repair and the R3V2.2 latch/fail-open behavior. The State 8 base, SD autostart packs and PC/Android tooling are separate from a normal OSD deployment.
- **Research and format entries.** ProRes LT full-height `6K/6:5/C4K/4:3/UHD` with native tiles, QID frame-rate lookup and `apcs` playback; experimental ProRes RAW (exclusive with LT, no in-camera playback); ARRI LogC3 live monitoring and MakerNote `0x89`; UNIV gyro/IBIS data across the documented MOV/MP4/Lite configurations and on/off transitions; plus inherited HFR 100/120p, UHS-I SDR104, `1/16000s`, T43 and 14-bit RAW still readout. **An existing entry, an earlier capture test and validation of the new CORE are distinct scopes.** The ordinary ProRes 422 5.7K 30p issue and the limits of new-build soak, NLE and experimental S&Q checks remain as documented. The separate release tables below are the reference for actual checks and boundaries.

## English download
| Item | Identity |
| --- | --- |
| [S9_0210_1.4.0_EN.zip](S9_0210_1.4.0_EN.zip) | 88,086 B · 8 files · `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| `S9CORE.BIN` | 58,032 B · build `0x01400102` · `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| Shared `S9AUTO.BIN` | 1,912 B · `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` |
| Companion files | [v140_manifest.json](v140_manifest.json) · [SHA256SUMS.txt](SHA256SUMS.txt) · [decode_full_trace.py](decode_full_trace.py) |

## What changed

- **Boot and snapshot layers.** Version-gated cleanup of `M3_AREA` permits only the persisted fields and legal hardware/worker state; read-only hook checks stay separate from live configuration. Coordinated snapshots share a four-flag freshness gate which is invalidated when paths end or the camera sleeps.
- **Switching and recovery.** Apply/restore respects active carrier commits and busy transitions; atomic rollback handles old profile, scratch and carrier restoration. `RESTORE_ALL` can clear leftover carriers even when no logical mode is active and restores hooks/configuration as a group. Original factory readback and failure paths remain part of the design.
- **Early cleanup in `S9AUTO.BIN`.** Before DMA it restores the key-scanning hook and `SET_QUAL` / `GET_QUAL_MIRROR` (three sites). It is a new companion loader, not interchangeable with v1.3.4.
- **Retained functionality, not new hardware claims.** The menu, log decoder, external font and experimental format entries continue from the v1.3.x baseline. New-build recording/NLE and long-duration reliability remain unverified.

## Verification from this archive

Offline verification: **14 suites / 808 PASS / 0 FAIL**. Both ZIPs pass their 8-member integrity check; each packs the same bytes as the matching unpacked folder and its CORE build. The [integrity list](SHA256SUMS.txt) covers 19 files including the ZIPs and decoder.

Hesperus v0.8.1 ran the actual CN and EN ZIPs. The **CN** check covers two cold boots, trace append (8,240 → 12,704 B), switching, factory and wedged-state recovery. The **EN** check covers cold boot, OBS and return: `S9TRACE.BIN` 4,448 B, 46 chunks, 186 records, one session. The CN and EN validation procedures are not identical. The emulator Flash image digest before and after the group is `a6527773b12b928e1eb25066f3915a40607f729263c3672d3cd1682537441f43`. See [step-by-step evidence](evidence/HESPERUS_V140_AUDIT.json) and [English decoded trace](evidence/en_boot1_trace.txt). These recordings do not prove zero failures in every possible hardware state, nor do they constitute a real-camera soak.

**The original verification archive covers simulation and offline checks. Maintainer-reported hardware results are now listed below and are distinct from the original per-test archive.** The latest hardware-report scope confirms the R3V2.2 fail-open behavior after latch and single-pool cold-start AF, with separate hardware reproduction and repair records for playback → half-shutter black screen. It does not provide a new individual hardware trace for each recovery path or verify every payload, recording format and post workflow.

| Hardware scope reported by the maintainer | Original evidence and limits |
| --- | --- |
| R3V2.2 watchdog-latched fail-open and single-pool AF cold-start repair | Earlier field results, not a blanket certification of this release. |
| Playback → half-shutter black screen | A separately reproduced hardware defect with a documented fix; do not infer that this verifies every combined mode transition. |


## Deploy, capture and roll back

1. Confirm the camera is FW 0210 on the working State 8 base. Back up the card. Move old OSD files and existing trace archives off the SD root. Do not mix language packs or old and new loaders.
2. Unzip this single archive. Copy **all eight files** into the **SD card root**: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`. Verify the English CORE size and SHA-256. Retain only the eight runtime files on the card, not the unpacked directory or the documentation.
3. Remove USB power/data, switch off the camera, remove the battery for at least 30 seconds, replace it and boot normally. Double-press `2×Q` for OBS, starting with the defaults. Leave sufficient time between steps and record the action sequence.
4. On a fault, preserve the on-card logs: wait 5–6 seconds untouched on the failed view or press `DISP` once and wait at least two seconds, then use normal power-off. Copy `S9TRACE.BIN`, `S9LOG.BIN` and `S9LOG_PREV.BIN` when present; don't delete the trace between tests.
5. Decode with `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` (the same tool reads legacy `S9LOG.BIN`). Review each session's build, action records and `bad_chunks / trailing_partial_bytes / max_dropped`. A growing file alone is not sufficient.
6. To roll back, remove the eight mod files from the SD root, disconnect and remove the battery for at least 30 seconds, then boot. To reinstate prior OSD behavior, use a complete older 8-file set; never mix versions. This OSD pack does not flash or uninstall State 8 by itself. Restoring the base is a separate documented process. Material in `source_docs/` and `evidence/` is documentation, not card input.

The CN/EN language labels in [the full notes](README_1.4.0.md) or the [main English overview](../../README_EN.md) explain the broader release and archive. Do not infer strong EN stress coverage from the CN records; see the linked language-specific evidence.

---

<!-- V140-DEEP-DIVE-EN:START -->

## Deep menu reference: all 5 OSD tabs and 24 profiles (synced with root README)

## The 5-tab OSD in full: every one of the 24 profiles explained

The SYSTEM tab reports **24 loaded profiles** (**16 video + 8 quality unlocks**); the underlying `S9MOD.PKG` also carries one hidden merged carrier entry (`0x010C`) that does not occupy its own row. The five sidebar tabs are **VIDEO · QUALITY · GYRO · SETUP · SYSTEM**. Every ID, label and spec below is read directly from the shipping v1.4.0 `osd_ui_rc9.json` and `S9MOD.PKG`.

### Tab 1 — VIDEO (UNIV ALL FORMATS): 16 custom video modes

Sixteen extended resolution / aspect / frame-rate modes, paged **6 rows per page across 3 pages**, with status badges and a bottom parameter strip. **UNIV** means these custom video profiles sit inside the universal gyro / IBIS logging matrix (turn off EIS and Live Cropping first). The tab also includes the **RESTORE ALL STOCK** action row to disable all extended features and return to factory defaults.

| Menu label | Profile ID | Resolution & aspect | Frame rates | What it is for |
| --- | --- | --- | --- | --- |
| **6K 2.37:1 25p** | `0x0102` (S2) | `5952×2512` · 2.37:1 scope | 24–30p (carrier auto-picks 6K24/25/30 to system freq) | A true widescreen scope frame straight from the sensor. Great for landscapes, architecture and cinematic establishing shots; leaves you wide horizontal field of view with no post letterboxing. Shares an ISP site conflict with ProRes LT. |
| **4.6K 6:5 30p** | `0x0115` (S21) | `4608×3840` · 6:5 near-square | 24–30p | A tall, high-pixel-count 6:5 readout that leaves generous headroom for reframing into both 16:9 and vertical 9:16 deliverables, or extra room for stabilization. Also shares the LT ISP site conflict. |
| **4K OG 4:2:2 50/60p** | `0x010E` (S14) | `3840×2160` · H.264 4:2:2 | 50 / 60p | The label keeps its internal `OG` tag while the firmware spec reads `3840×2160 H264 422`: 4:2:2 chroma sampling holds up much better in chroma key, skin-tone gradients and heavy grading than 8-bit 4:2:0, at full 50/60p motion. |
| **4K 2.4:1 24-60p** | `0x0104` (S4, merges S3) | `3840×1600` or `4096×1728` | 24–60p | Merged S3/S4 widescreen tier spanning C4K/4K widths and 48–60p carriers (including C4K60/50/48) down through 23.98/24/25/29.97p. Standard 2.4:1 cinema aspect in-camera. |
| **4K 8:3 60p** | `0x0105` (S5) | `3840×1440` · 8:3 (~2.67:1) | 48–60p | Even wider than 2.39:1 scope; a striking panoramic frame for landscapes, action and music-stage wides. |
| **3K OG 2976 24-60p** | `0x0107` (S7) | `2976×1984` · native 3:2 | 24–60p | Matches the 3:2 shape of the full-frame sensor, making it easy to extract either 16:9 or vertical crops in post. |
| **3K OG 2880 24-60p** | `0x0106` (S6) | `2880×1920` · 3:2 | 24–60p | A slightly tighter 3:2 Open-Gate readout balancing full-frame feel against data rate and file size. |
| **HFR 3K OG 2880 120p** | `0x0118` | `2880×1920` · 3:2 high frame rate | 100 / 120p (NTSC `0x0177` / PAL `0x00FB`) | High-frame-rate 3K 3:2: up to 5× slow motion on a 25p timeline while retaining 3K resolution — ideal for people in motion, splashes and sports. |
| **3K 5:2 24-60p** | `0x0109` (S9) | `2880×1152` · 5:2 ultrawide | 24–60p | A 2.5:1 cinematic strip that adds extra horizontal breathing room over 16:9. |
| **HFR 3K 5:2 120p** | `0x0119` | `2880×1152` · 5:2 HFR | 100 / 120p | Ultrawide 5:2 framing combined with 120fps slow motion. |
| **3K 3:1 24-60p** | `0x010A` (S10) | `2880×960` · 3:1 extreme scope | 24–60p | A stylized 3:1 ratio for multi-subject horizontal blocking, creative banners and split-screen layouts. |
| **HFR 3K 3:1 120p** | `0x011A` | `2880×960` · 3:1 HFR | 100 / 120p | The 3:1 extreme-widescreen look at 100/120fps. |
| **2.3K 6:5 24-60p** | `0x0116` (S22) | `2304×1920` · 6:5 | 24–60p | A 6:5 square-ish readout at up to 60p for smoother motion with vertical framing margin. |
| **HFR 2.3K 6:5 120p** | `0x011B` | `2304×1920` · 6:5 HFR | 100 / 120p | 6:5 near-square slow motion, handy for handheld and portrait slow-mo. |
| **2K OG 120p** | `0x0108` (S8) | `1920×1280` · 3:2 | 100 / 120p | A lighter 3:2 100/120p tier with a smaller sensor-readout footprint for everyday B-roll slow motion. |
| **1.5K 6:5 120p** | `0x0117` (S23) | `1536×1280` · 6:5 | 100 / 120p | Compact 6:5 high-frame-rate capture trading raw resolution for lighter 120p files. |

**Under the hood:** these are not cosmetic menu strings. Each profile is bound to a real sensor/ISP **carrier**, and switching drives outer hooks, `SET_QUAL` / `GET_QUAL_MIRROR` carrier mirrors and mutual-exclusion rules together. The four standalone HFR modes and the widescreen tiers all participate in the UNIV gyro metadata matrix for downstream stabilization in tools such as Gyroflow.

### Tab 2 — QUALITY UNLOCKS (8 independent profiles + RESTORE ALL STOCK)

These eight toggles live outside the 16-row video carrier list and unlock codec menus, sensor bit depth, color science or shutter limits. **RESTORE ALL STOCK** turns off all extended features and restores factory settings.

#### 1. `0x000B` — PRORES & ALL-I MENU
The master codec-menu unlock and the foundation for all ProRes profiles. It **preserves MP4 Lite** while patching **17 sites** (5 code gates + 12 table/pointer entries) to expose **Apple ProRes 422** and **43 rows of high-bitrate All-Intra (All-I)** in the native Rec Quality menu. ProRes 422's intra-frame coding gives much more grading and keying latitude than long-GOP interframe codecs, while All-I gives an intra-only option for NLEs that do not ingest ProRes natively.

#### 2. `0x011D` — ProRes LT Unlock (32 ProRes 422 LT tiers)
Injects **32 fully validated ProRes 422 LT tiers**, trading bitrate below ProRes 422 for an intra-frame post pipeline:

| LT group | Aspect / size tier | Frame rates | Count |
| --- | --- | --- | --- |
| Full-height group | 6K 3:2 (6K OG), 6:5, 4:3, C4K, UHD | 23.98 / 24 / 25 / 29.97p | **20 tiers** (5 geometries × 4 rates) |
| High-rate group | C4K 17:9, FHD 16:9 | 23.98–59.94p (incl. 50 / 59.94p) | **12 tiers** (2 geometries × 6 rates) |

Implementation details worth knowing:
- **Native tiles and format entry:** menu 1036 advertises the LT format entry (`0x4000a`) across 59.94 / 50 / 24 Hz system frequencies. Format cards, summary strings and Rec Quality tiles use dedicated ProRes LT labels and keep Panasonic's stock ProRes warning dialog.
- **Stock ProRes 422 is never hijacked:** both the encoder and metadata hooks check `og_selected()` first, so only custom full-height LT selections switch into LT (writing FourCC `apcs`); **stock C4K / FHD ProRes 422 (`apcn`) never takes the LT branch**.
- **Full V-Log / ARRI / LUT support:** an `is_raw` hook clears the stock ProRes RAW flag on all 32 LT QIDs (many reuse RAW IDs such as `0x15F`, `0x165`, `0x168` and `0x222..0x231`), keeping V-Log, ARRI LogC3 and LUT support intact on those quality rows.
- **In-camera playback of `apcs`:** files are written with the standard LT FourCC `apcs`, and three resident demuxer patches (`pb_stsd1`, `pb_qual`, `pb_stsd2`) treat `apcs` as `apcn` during playback — so you can review LT clips right on the camera screen.
- **Buffer rings and HUD frame-rate fix:** 6K OG (Tier 1) uses a tested **128 MiB** output ring (other tiers use 254 MiB). The top-bar HUD resolves frame rate through a dedicated QID→rate table instead of the stock lookup, fixing synthetic 23.98p QIDs and 30/60p aliases that otherwise fall back to a hardcoded 23.98p label. Preview hooks recompute ratio, crop width (4768 reference for 6:5, 5280 for 4:3) and framing guides.
- **Mutual exclusions and caveats:** ProRes LT is mutually exclusive with ProRes RAW (`0x011E`) and conflicts on ISP sites with 6K 2.37:1 (`0x0102`) and 4.6K 6:5 (`0x0115`). Unlocking LT does not fix the unresolved stock ProRes 422 5.7K 30p issue; long-duration recording and specific codec combinations still require your own verification.

#### 3. `0x011E` — ProRes RAW Unlock (18 RAW / RAW HQ QIDs)
Exposes **18 native ProRes RAW quality IDs** (RAW and RAW HQ pairs) across C4K and 5.7K. It uses format ID **12 (`0x4000c`)** and deliberately **does not hook stock `is_prores_raw_qid()` (`0x11C99E680`)**, leaving native RAW flags (such as `0x22B`) authentic and never synthesizing return values.

| Resolution | Frame rate | ProRes RAW QID | ProRes RAW HQ QID |
| --- | --- | --- | --- |
| C4K `4096×2160` | 59.94p | `0x222` | `0x223` |
| C4K `4096×2160` | 50p | `0x22C` | `0x22D` |
| C4K `4096×2160` | 29.97p | `0x228` | `0x229` |
| C4K `4096×2160` | 25p | `0x22E` | `0x22F` |
| C4K `4096×2160` | 24p | `0x230` | `0x231` |
| C4K `4096×2160` | 23.98p | `0x22A` | `0x22B` |
| 5.7K | 29.97p | `0x224` | `0x15F` |
| 5.7K | 25p | `0x226` | `0x165` |
| 5.7K | 24p | `0x227` | `0x168` |

5.7K 23.98p (`0x225` / `0x160`) is intentionally omitted because it is not in the upstream v1.3.1 OG list. All 18 QIDs overlap the LT QID pool, and LT clears their RAW flag while active — so **RAW and LT are strictly mutually exclusive** (RAW detection queries native `is_prores_raw_qid()`, making RAW yield cleanly when both profiles are loaded). **Experimental only: no in-camera playback; external recording, NLE decoding and long-record stability are on you to test.**

#### 4. `0x001A` — ZERO NR (VIDEO ONLY)
Drops in-camera **noise reduction and sharpening to true 0% during video recording only**, leaving photo NR untouched. Stock NR smears fine texture, fabric and skin pores to make shadows look "clean," and stock sharpening adds halos; zero NR returns the sensor's raw texture so you can apply modern temporal/spatial denoise in post on your own terms. Low-light clips will show real grain/noise and softer straight-out sharpness — best suited to well-lit scenes or a proper post workflow (e.g., DaVinci Resolve).

#### 5. `0x0112` — TRUE 14BIT RAW PHOTO
Unlocks **14-bit RAW sensor readout (S18)** for still photography, retaining more highlight recovery and shadow latitude in the RAW file. As the on-screen hint notes, **switch Photo Style once before shooting** so the camera re-applies its still readout configuration.

#### 6. `0x0113` — ARRI LOGC3 K1 (STD)
Loads the **standard official-parameter LogC3 V3 curve (`OFF97, 71Q`)** as an ARRI LogC3 Photo Style. Works together with the base layer's built-in **ARRI Live Log View Assist**: two guarded writes (`0x11C56AC84` NOP and `0x11C8D8EC0` branching to stock `isLogOrARRI`) let Photo Style `0x25` preview a normally graded image while shooting Log instead of looking at a flat log image, alongside MakerNote `0x89` playback-tag research.

#### 7. `0x0114` — ARRI LOGC3 SOFT (ALT)
A second, community-tested **LogC3 V3 parameter set (`K560 C703, 71Q`)** tuned from real-world captures. K1 stays close to the official reference; SOFT is the tuned alternative. The pair is **mutually exclusive** — enabling SOFT restores/backs out K1 automatically so the two curves never overwrite each other. For comparison, shoot the same grey card and skin tone under fixed light and exposure and keep the curve you prefer.

#### 8. `0x011C` — Photo 1/16000s
Raises the electronic shutter ceiling from stock **1/8000s to 1/16000s**. This is not a label edit: it is a **17-site** root-cause unlock covering exposure timing, shutter tables and limit checks, plus NTSC start-recording fixes covering profiles such as `0x0118` and `0x011B`. Two extra stops of shutter speed make shooting wide open in harsh daylight or freezing fast motion far easier.

### Tab 3 — GYRO (UNIV): motion data for Gyroflow post stabilization

Managed by the UNIV gyro / IBIS logger contributed by `@yshui1`. It does not alter the image itself; it records the motion telemetry that post-stabilization tools need:

- **What it logs:** gyro angular rate plus IBIS and lens data at up to **500 Hz**, with GCSV fallback when IBIS is off and **IBS 250 Hz** raw fallback. `S9GYRO.CFG` on the SD root holds logger settings and `S9GYRO.TXT` reports runtime status.
- **UNIV full-format coverage:** **100 quality IDs** (78 MOV, 14 MP4, 8 MP4 Lite), spanning **236 real-time combinations + 158 MOV S&Q combinations = 394 combinations** across 179 shared metadata profiles — including the 16 custom video profiles on Tab 1.
- **Crop-aware alignment:** an **80-second ring buffer** and sampled ISP rectangles distinguish FULL / APS-C / Pixel-to-Pixel crops so post stabilization maps the motion back to the actual field of view.
- **Output format:** a **Gyroflow-compatible JSONL sidecar** alongside each clip.
- **Clean OFF state and counters:** setting `MODE=OFF` takes an early clean exit with **zero hooks and zero memory footprint**; a separate boot toggle remembers your selected mode, and the menu shows live recorded / written counters. Always turn off in-camera **EIS and Live Cropping** before recording gyro clips, since the footage must reach Gyroflow un-cropped and unstabilized.
- **Experimental S&Q readout packs (not in the default ZIP):** experimental packs live in the source tree under `02_sd_autostart_packs/gyro_ibis_logger/experiments/s35` (B443 `4096×3072` 4:3, B465 `3680×3072` 6:5 recording 12-bit sensor readout as 10-bit HEVC; B465 full-height 4768×3968 readout with PR18 fixed 12-row banding reduced from 4.6 to 0.1 levels, bottom-edge fix and optional B465-USB960 USB live view). They are **separate experiments, not shipped or enabled in the default 8-file ZIP**.

### Tab 4 — EXTENDED SETUP (interface, wake and safety rails)

| Setting (EN label) | Options | Function |
| --- | --- | --- |
| BG STYLE | DARK / BLACK / GLASS (深色半透 / 纯黑实底 / 通透悬浮) | Switches the 944×624 panel's background and color scheme. |
| STATUS BAR | SHORT / HEX (精简状态 / 十六进制) | Sets the footer status display to plain text or raw hex codes. |
| WAKE KEY | `BACK+Q` / `Q` (单按) / `2xBACK` / `2xQ` (default `2×Q`) | Chooses the OBS hotkey; default double-tap Q wakes in roughly **84 ms** (~10× faster than early builds) with recording guards. |
| AUTO LOAD | AUTO / MANUAL (自动加载 / 手动触发) | Applies the remembered profile at boot automatically, or waits for manual trigger. |
| SD LOG | OFF / ON | Toggles the 2 KB `S9LOG.BIN` card log (the larger cross-boot `A:\S9TRACE.BIN` trace stays independent and always on). |
| SAFE GUARD | STRICT (严格拦截, read-only) | Write preflight and memory-budget guards are permanently on and cannot be disabled by accident. |
| FW ANCHOR | OK (零冲突, read-only) | Live firmware prologue/anchor verification status; refuses unsafe writes on non-FW 0210 or mismatched anchors. |
| HEX BADGE | OFF / ON | Overlays the active mode and quality codes on the top bar so you can confirm what is actually mounted. |

### Tab 5 — SYSTEM & RESET (maintenance and one-touch restore)

Five entries: **RESTORE STOCK** (`一键还原原厂` — scans and restores all video and quality profiles, including leftover patches when `active_mode_id=0` never mounted a temporary profile), **CLOSE MENU** (`关闭扩展菜单` — exits the OSD while keeping the active profile), **TARGET FW** (`0210`), **PROFILES** (`24` — 16 video + 8 quality unlocks) and **DISCLAIMER** (open-source project, commercial use prohibited, use at your own risk). Note that the flash/TTL submenu from pre-RC5 development builds was removed; v1.4.0 has no third-level flash menu.

<!-- V140-DEEP-DIVE-EN:END -->
