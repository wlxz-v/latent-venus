# latent-venus — LUMIX DC-S9 · FW 0210 Firmware Research

> 🇬🇧 **Native README tip:** The full English version is now also built directly into [`README.md` on the main repo page](https://github.com/wlxz-v/latent-venus#lv-english) — expand the **🇬🇧 English** fold on that page without opening this file.
**State 8 Flash persistence base · SD-card RAM-only packs · 5-tab CN/EN OSD · 16 video + 8 quality profiles + UNIV gyro logging**

> **Current release: `v1.4.0` (CN / EN packs).** A systematic rework of cross-boot state, snapshot freshness, profile switching and one-touch factory restore, paired with a three-site preclean `S9AUTO.BIN`. Defaults: `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`.

🌐 **Bilingual website (switch the whole page from the top bar, no file jump)**：[English Site](https://wlxz-v.github.io/latent-venus/?lang=en) · [中文主页](https://wlxz-v.github.io/latent-venus/)　｜　[Download v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · [v1.4.0 release notes](03_osd_firmware_pack/v1.4.0/README_1.4.0_EN.md) · [Version archive](03_osd_firmware_pack/README.md)

> Open the bilingual site above and click **English / 中文** in the top-right header to switch the entire page in place — no jumping between `README.md` and `README_EN.md` files; your language choice is remembered.

| Ready-to-copy SD packs | Size | SHA-256 |
| --- | --- | --- |
| **[English SD pack `S9_0210_1.4.0_EN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip)** | 88,086 B · 8 files | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| **[中文 SD 包 `S9_0210_1.4.0_CN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip)** | 87,930 B · 8 个文件 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` |

> **Verification scope up front:** v1.4.0 passes **14 offline Unicorn suites (808 PASS / 0 FAIL)**, **19/19** manifest SHA-256 checks and **Hesperus v0.8.1 runs of the actual ZIPs** (CN: two cold boots, continuous video switching and stuck-state recovery; EN: cold boot, OBS open and return to viewfinder). The maintainer has additionally reported hardware results for the single-pool cold-boot AF fix, R3V2.2 post-fuse fail-open and the half-press playback black-screen fix. **The new build has not undergone full real-camera, all-mode long-record regression.** Screenshots below are from Hesperus simulation, not camera photos.

<!-- QUICKSTART-ACTIVATE-EN:START -->
### From activation to first shot: 6-step quick start

> Two different meanings of "activation": **base activation** (the State 8 boot chain latching into RAM) happens once after flashing the base; day-to-day operation is just **the SD-card RAM pack autostarting** with the card, without writing flash.

1. **Confirm State 8 base is installed and activated (skip if already done):** requires **LUMIX DC-S9 on FW 0210 + State 8 persistent base**. You can flash the base either from an **Android phone app** or a **PC** — pick one:
   - **Option A: Android Base Flasher app (no PC needed, via USB OTG)** — install **Android Base Flasher `v2.2.1`** (`io.wlxz.lvflasher`, Android 7.0+, bilingual CN/EN UI): [Download APK (`LatentVenus-BaseFlasher-2.2.1.apk`, 117,967 B)](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) (SHA-256 `f762d3ee…20e202f5`) · [App guide](05_android_base_flasher/README.md). Four steps on the phone: **①** Power the camera OFF, hold **Playback + AF-ON + ↓** while switching ON to enter service mode (`04DA:2370`), connect with a **full-featured Type-C / USB 3.0 data cable** (or OTG adapter + data cable) and grant USB permission (charge-only cables fail); **②** on the **Connect** tab tap **Enable Serial / 打开串口** (sets volatile RAM `9340=1`, never writes EEPROM), keep the camera ON and **replug USB once** so it re-enumerates as CDC serial `04DA:FFFE`; **③** open the **Base / 底座** tab → **Probe State / 探测状态** → **Flash Base → State 8** (or *Restore Stock → State 0* to roll back; embedded payload SHA-256 verified, pre-write backup and read-back checks); **④** return to **Connect** and tap **Disable Serial / 关闭串口** (`9340=0`), replug USB to restore normal USB, then **remove the battery for 30 seconds** before a normal boot.
   - **Option B: PC tool:** run `S9_一键刷入工具.bat` in the repo root (or `_install.py --chain install --steps 8 --resume --verify` under `01_state8_base/`, with `tools/exit_service.py` to reset `9340`; see the [PC base guide](01_state8_base/README.md)).
   - **How activation actually takes effect (both routes):** base "activation" means the three-stage chain `HOOK (0x11CA5E4C4) → WRAPPER → LOADER` is latched in RAM so LOADER can verify and read `S9AUTO.BIN` from the card root. Flipping the power switch alone is **not** enough — you must complete one **30-second battery-out cold boot** into a normal power-on (do **not** hold the `Playback + AF-ON + Down` service-mode combo on normal boots).
2. **Copy all 8 files to the SD card root:** unzip either the CN or EN pack and copy all **8 files directly to the card root** (no subfolder, do not mix CN and EN files). Replace `S9AUTO.BIN` as part of the full set — never reuse a v1.3.4 `S9AUTO.BIN` with the new `S9CORE.BIN`.
3. **Cold boot to load the runtime pack:** insert the card and power on normally. The base runs `S9AUTO.BIN` (three-site preclean), then loads `S9CORE.BIN` and `S9FONT.BIN`. Default state is `mode=0`: the menu core is live, but **extended video profiles are not auto-applied at boot**.
4. **Open the menu & controls:** by default, **double-press `Q` quickly (`2×Q`, ~84 ms window)** to open the OSD. D-pad **Up/Down** moves the cursor, **Left/Right** switches the 5 tabs (Video Mode / Quality Unlock / Gyro / Extended Settings / System) or adjusts values, **SET** confirms, and **BACK / Q** closes back to the viewfinder. **Half-pressing the shutter or pressing REC** immediately closes the OSD and passes through to stock shooting. Change the wake gesture under *Extended Settings → Wake Key* (single `Q`, `BACK+Q`, etc.).
5. **Pick profiles and verify in the native UI:** choose from the 16 video carrier profiles (6 rows per page, 3 pages) or toggle Quality Unlock items (ProRes 422 / LT / RAW / All-I / zero NR / high shutter). **ProRes LT and ProRes RAW are mutually exclusive**; RAW depends on the `0x000B` ProRes base and has no in-camera playback. Selections are saved to `A:\S9MOD.CFG`, but before shooting always exit the OSD and **confirm actual resolution, codec and V-Log/LUT in the native camera UI**.
6. **Restore & troubleshooting:** *Restore Full Stock* in the Video tab or *Factory Restore* in System Management restores config, carriers and outer hooks together — followed by a 30-second battery-out cold boot for a clean state. **Deleting the 8 card files is NOT uninstalling the State 8 base** (base uninstall is a separate `uninstall` procedure). If anything misbehaves, keep `S9TRACE.BIN` / `S9LOG.BIN` on the card and decode them with `03_osd_firmware_pack/v1.4.0/decode_full_trace.py` rather than deleting logs or power-cycling repeatedly.
<!-- QUICKSTART-ACTIVATE-EN:END -->

![v1.4.0 English OSD simulation](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_en.png)
![v1.4.0 CN menu](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_cn.png)

---

## 1. What Latent Venus is

**Latent Venus** is an open-source firmware research project for the **Panasonic LUMIX DC-S9 (FW 0210)** and its **Venus Engine**.

In photography, a *latent image* is the picture already formed on film at exposure, waiting for development. We chose the name because the S9 already holds imaging capabilities inside its silicon — the manufacturer simply hid them behind menu gates, or never shipped a convenient way to reach them. Rather than pretending to turn the camera into another model, we find what the hardware can already do, put a bilingual interface on top of it, and document exactly where each feature is and isn't proven.

The project is deliberately split into two layers:

| Layer | Component | Where it lives | Role |
| --- | --- | --- | --- |
| **Persistence base** | State 8 Base (Flash) | Camera flash, installed once via PC tools or the Android flasher | Gives Venus Engine a stable, verifiable anchor and boot environment. Changing SD packs does **not** require reflashing the base. |
| **Runtime & UI** | SD autostart pack (`S9CORE.BIN`, `S9AUTO.BIN`, `S9MOD.PKG`, `S9FONT.BIN`, etc.) | SD card root, **RAM-only at runtime** | Runs the 5-tab OSD, 16 custom video carriers, ProRes / All-I / LT / RAW unlocks, zero video NR, 14-bit still readout, ARRI LogC3 curves, 1/16000s shutter, UNIV gyro logger and trace logging. |

**Why RAM-on-SD matters:** features live on the card and execute in RAM. Reverting to stock from the OSD or switching off card autostart removes the runtime state without touching the State 8 flash base (uninstalling the base itself is a separate, documented procedure). That keeps experimentation reversible and auditable.

Two complementary ways to use this work:
- **Resident 5-tab OSD (this repo):** best if you want a polished Chinese or English menu system on the camera screen, one-tap profile switching, settings, gyro logging and one-touch restore — with major community pull requests integrated, conflict-checked and verified as one bundle.
- **On-demand modulation ([lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod)):** our sibling project for enabling selected RAM-time modifications in a more modular, per-feature way.

![v1.4.0 English HUD back to viewfinder](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_hud_en.png)

---

## 2. What v1.4.0 fixes

Unlocked features are only half the story — the other half is whether switching between them twenty times still leaves a clean camera. v1.4.0 focuses on four failure modes:

- **Factory restore that actually restores.** When a temporary mode never finished mounting (`active_mode_id=0`), older restore logic could skip cleaning its patches. `RESTORE_ALL` now scans all written carrier/patch sites and restores **config, carrier and outer hooks as one set**, reading real stock values and recording evidence on failure paths.
- **State and snapshots are layered cleanly.** Cold and warm boots share a version-gated `M3_AREA` cleanup path (`M3_MAGIC_V14` checked before entry counters are adjusted, preserving valid `KIND=3` entries), zeroing non-persistent state while keeping allowed persistent fields and hardware wake gestures. Shared snapshots between core, guard and logger carry a **`SS_VALID` freshness gate** that invalidates on path exit or sleep.
- **Preflight checks and atomic rollback.** Profile switches validate the real carrier, busy flags, memory budget and feature conflicts before writing. Same-carrier changes wait for commit and async convergence; main-flow busy states refuse further writes. Failed applications roll back profile ID, scratch state and target config atomically. Hook verification (`__hook_verify`) is strictly read-only (`OWN_INSTALLED / STOCK / CROSS_S9A2 / FOREIGN`).
- **Matching `S9AUTO.BIN` with three-site preclean.** Before DMA copy, the loader restores the key-scan hook **plus** the two video-carrier hooks `SET_QUAL` and `GET_QUAL_MIRROR`. v1.3.4 only covered the key path — **always pair the v1.4.0 CORE with the v1.4.0 AUTO file from the same ZIP.**
- **Smaller cores, bigger margins.** CN and EN `S9CORE.BIN` shrink by **536 B** versus v1.3.4 (`57,988 B` CN / `58,032 B` EN against a 60,000 B soft cap, leaving 2,012 / 1,968 B free).
- **Black-box tracing you can decode.** Beyond the 2 KB `S9LOG.BIN` (toggleable in SETUP), `A:\S9TRACE.BIN` appends across boots using a lock-free SPSC key ring plus a main event ring with per-boot `boot_id` and drop counters. Decode it on PC with the bundled `decode_full_trace.py`.
- **Carried-over quality-of-life:** shutdown unhook and warm-restart key handling, external bitmap font `S9FONT.BIN` freeing roughly **19.1 KiB** of internal RAM, T43 aspect-ratio fixes, ProRes `apcs`/`apcn` playback support, HFR NTSC/PAL start-record fixes, and a ~84 ms double-Q menu wake with recording guards.

---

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

---

## 3. The 8 files on your card, install and rollback

Each language ZIP is a complete 8-file set for the **root of a FAT32 / exFAT SD card** (do not mix CN and EN files in the same card folder):

| File | Build / hash note | Purpose |
| --- | --- | --- |
| `S9CORE.BIN` | EN `58,032 B` (tag `0x01400102`) / CN `57,988 B` (tag `0x01400101`) | Main resident OSD, hooks and recovery engine |
| `S9AUTO.BIN` | `1,912 B` · SHA-256 `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` (identical on CN & EN) | Boot autostart + three-site pre-DMA unhook |
| `S9MOD.PKG` / `S9MOD.CFG` | 25 PKG records (24 visible + hidden merged carrier); shared hashes | Profile parameters and saved slot config |
| `S9FONT.BIN` | Shared across languages | External bitmap font |
| `S9GYRA.BIN` / `S9GYRO.CFG` / `S9GYRO.DAT` | Shared across languages | UNIV gyro logger binary, config and lookup tables |

**Getting started in three steps:**
1. **Confirm firmware and base:** your camera must run **FW 0210** with the **State 8** base installed. Base install/uninstall is documented in [`01_state8_base/README.md`](01_state8_base/README.md) and [`05_android_base_flasher/README.md`](05_android_base_flasher/README.md) — use a full-data USB-C cable for any base operation.
2. **Extract all 8 files flat to the SD root:** unpack **one** language ZIP straight into the card root (no nested folder).
3. **Double-tap Q (`2×Q`) to open OBS:** auto-load is on by default. Enter **VIDEO** or **QUALITY**, apply one profile, and check the status badge to confirm it mounted. To revert, run **RESTORE ALL STOCK** (or SYSTEM → RESTORE STOCK), then power off completely (remove the battery for ~30 seconds) and cold-boot to verify.

**Recovery:** if anything behaves oddly, avoid rapid repeated switching — run one-touch restore, reboot from power-off, and keep `S9TRACE.BIN` on the card so you can decode what happened with `decode_full_trace.py` from the v1.4.0 archive.

---

## 4. Verification evidence and limits

| Area | Evidence on record |
| --- | --- |
| Offline Unicorn suites | **14/14 suites, 808 PASS / 0 FAIL** — including 139 core/snapshot tests, 58 pool-cleanup tests, 32 read-only hook checks, 52 switching/restore tests and 12 memory-budget checks. |
| Package integrity | Both ZIPs self-check; **19/19** manifest hashes match and unpacked files match byte-for-byte. |
| Hesperus · CN pack | Real shipping CN ZIP run: two cold boots append cleanly to `S9TRACE.BIN` (8,240 → 12,704 B, prior prefix intact); continuous video switching, stock restore and stuck-state recovery PASS. Simulated Flash image SHA-256 unchanged (`a6527773…41f43`). |
| Hesperus · EN pack | Cold boot / OBS / return flow PASS (4,448 B trace, 46 blocks, 186 events, 1 session) — reported on its own terms, not overstated as the CN stress run. |
| Reported hardware-verified items | Single-pool cold-boot AF fix (verified on earlier rev2 and carried in); R3V2.2 fuse threshold triggers intentional native-OBS fail-open window; v1.3.3 trace isolated `L0[00]` for the post-playback half-press permanent black screen (fixed there, leaving the stock ~0.6–0.9 s transition blank). |
| Not yet proven on hardware | Full long-record tests on the new v1.4.0 core, extended sleep/wake cycles, ProRes RAW external recording and NLE decoding across the board, every lens combination, and stock ProRes 422 5.7K 30p. Also in simulation, `S9LOG_PREV.BIN` was rejected by the 4 GiB FAT32 image due to its non-8.3 name — we record that plainly rather than claiming it was written. |

**Strict compatibility:** LUMIX **DC-S9** on **FW 0210 only**. Anchor and prologue checks refuse writes on mismatched firmware.

---

## 5. Repository map, license and credits

```text
01_state8_base/            State 8 flash base and PC tool documentation
02_sd_autostart_packs/     SD autostart source lineage, UNIV gyro logger and s35 experiments
03_osd_firmware_pack/      All release ZIPs, 5-tab OSD source, release notes and previews
  └── v1.4.0/              Current CN/EN ZIPs, SHA256SUMS, Hesperus evidence and refactor docs
04_osd_developer_docs/     OSD developer notes, memory map and debugging guides
05_android_base_flasher/   Android State 8 base installer/uninstaller
```

**License and disclaimer:** Open-source research project by **[@wlxz-v](https://github.com/wlxz-v)**. **Commercial use is strictly prohibited.** Flashing or running firmware research carries inherent risk; you use it at your own risk. Please respect the original licenses of upstream contributions.

Credits to the contributors whose work makes this pack possible: [@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9) (ProRes LT tiers and tests), [@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11) (ARRI LogC3 and MakerNote), [@yshui1](https://github.com/wlxz-v/latent-venus/pull/12) (UNIV gyro / IBIS logger), [@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8) (warm boot), [@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2) (fast-card playback), `@blink1xxxx1` (RAW still readout), all upstream PR authors, and [Hesperus Emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1 (GPL-3.0-or-later). Sibling project: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod). Older builds stay archived in [`03_osd_firmware_pack/`](03_osd_firmware_pack/README.md) and [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases).
