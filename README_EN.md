# Latent Venus — LUMIX DC-S9 (FW 0210) · State 8 Base + SD Autostart Packs + Universal Multi-Language OSD Menu

## 🎁 A 2027 New Year Gift — for the S9 creators who still believe firmware can feel like magic

> **Latent Venus experimental build `S9_0210_Test2R6` is here: ProRes LT + ProRes RAW, both in one package.**
>
> An early New Year gift: **five full-height ProRes LT modes** for more creative freedom on set, plus a **native ProRes RAW menu path** as an experimental step into RAW workflows—wrapped together in one bilingual experimental package. They are **mutually exclusive sibling profiles with automatic switching, never simultaneous recording**: one champions full-height formats, the other explores a C4K 23.98p RAW path. One package, two paths—choose what the shot needs.
>
> First, a gift of thanks to those who paved the way. **Special tribute to [`@vetmiker` · PR #9](https://github.com/wlxz-v/latent-venus/pull/9)**: the core implementation and test suite for five full-height ProRes LT modes turned an idea into a usable creative format. Also honoring **[`@yshui1` · PR #5/#12](https://github.com/wlxz-v/latent-venus/pull/12)** (gyro/IBIS, full-format `UNIV`, 12-bit S35), **[`@andrewkng` · PR #11](https://github.com/wlxz-v/latent-venus/pull/11)** (ARRI LogC3 live Log View Assist), and **[`@YlmfGo` · PR #8](https://github.com/wlxz-v/latent-venus/pull/8)** (warm-reboot OSD wake). Looking back at `v1.1.0`, these related community updates deserve the spotlight too: full-format gyro/IBIS auto-detection, live monitoring, wake-chain repairs, and more.
>
> **Experimental, not a new stable release.** `v1.1.0` remains the latest official release; Test2R6 keeps version `1.2.5test`. R6 fixes the external-branch offset that returned to initial setup or rebooted after pressing the native menu key with RAW active. In Hesperus the menu opens and survives continuous navigation, with the state machine at **80/80**. **R6 real-camera retesting is still pending**; actual RAW recording and NLE compatibility, per-rate LT HUD confirmation, and the known direct stock Apple ProRes selection issue remain open.
>
> **Before unwrapping, read the [experimental notes, risks, and acceptance checklist](03_osd_firmware_pack/experimental/test2r6/README.md).** Download: [Chinese experimental ZIP](03_osd_firmware_pack/experimental/test2r6/S9_0210_Test2R6_CN.zip) · [English experimental ZIP](03_osd_firmware_pack/experimental/test2r6/S9_0210_Test2R6_EN.zip)

| Chinese promo banner | English banner |
| :---: | :---: |
| [![[Test2R6 中文宣传图]](03_osd_firmware_pack/previews/promo_test2r6_zh_16x9.png)](03_osd_firmware_pack/experimental/test2r6/README.md) | [![[Test2R6 English banner]](03_osd_firmware_pack/previews/promo_test2r6_en_16x9.png)](03_osd_firmware_pack/experimental/test2r6/README.md) |

## 🎁 2027 新年礼物 · 给仍相信固件有温度的 S9 创作者

> **Latent Venus 实验档 `S9_0210_Test2R6` 发布：ProRes LT ＋ ProRes RAW 同包登场。**
>
> 一份提前拆开的新年礼物：**五档满高 ProRes LT** 给创作更多画幅与自由，**原生 ProRes RAW 菜单**为 RAW 工作流迈出实验性一步，两者装进同一份中英双语实验档。它们是**互斥的兄弟档、由系统自动切换，不能同时开启录制**：一个主打多画幅满高，一个探索 C4K 23.98p RAW 路径；同一包内，按创作需要选择。
>
> 这份礼物先献给铺路的人。**特别致谢 [`@vetmiker` · PR #9](https://github.com/wlxz-v/latent-venus/pull/9)**：贡献五档满高 ProRes LT 的核心实现与测试套件，让 LT 从想法变成可用的创作档；同场致意 **[`@yshui1` · PR #5/#12](https://github.com/wlxz-v/latent-venus/pull/12)**（陀螺仪 / IBIS、全格式 `UNIV`、12-bit S35）、**[`@andrewkng` · PR #11](https://github.com/wlxz-v/latent-venus/pull/11)**（ARRI LogC3 实时 Log View Assist）、**[`@YlmfGo` · PR #8](https://github.com/wlxz-v/latent-venus/pull/8)**（热重启 OSD 唤醒）。回望 `v1.1.0`，这些相关社区更新也一起介绍：全格式陀螺仪 / IBIS 自动识别、实时监看、唤醒链路修复等，让 S9 的创作能力更完整。
>
> **实验档，不是新正式版。** `v1.1.0` 仍是最新稳定正式版；Test2R6 保持版本号 `1.2.5test`。R6 修复 RAW 激活后按原生菜单键回到初始设置 / 重启的对外跳转偏移，Hesperus 中菜单打开与连续导航稳定、状态机 **80/80**；**真机 R6 回测尚未完成**，RAW 实际录制与 NLE 兼容、LT 逐档 HUD 仍待真机确认，普通 Apple ProRes 直选的已知异常也未在本版修复。
>
> **提前拆礼物前，请先读[实验说明、风险与验收清单](03_osd_firmware_pack/experimental/test2r6/README.md)。** 下载：[中文实验档 CN ZIP](03_osd_firmware_pack/experimental/test2r6/S9_0210_Test2R6_CN.zip) · [English experimental ZIP](03_osd_firmware_pack/experimental/test2r6/S9_0210_Test2R6_EN.zip)

[中文总览 (README.md)](README.md) · **English Edition** · [v1.1.0 Release Notes (CN/EN)](03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md)

![Latent Venus v1.1.0 English Banner](03_osd_firmware_pack/previews/promo_v110_en_16x9.png)

> **Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The name comes from the photographic **latent image** — capabilities already present inside the camera, waiting to be developed.

> **Sibling project**: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) focuses on **100% RAM-only runtime firmware modulation** (ProRes / All-Intra unlocks, true 0% noise reduction and sharpening, custom sensor readout modes). **latent-venus** provides the **persistent State 8 flash base**, **standalone SD-card autostart packs**, and the **universal 5-tab multi-language extended OSD firmware pack** (**Latest official release: `v1.1.0` — 8 files, camera verified! Merges community PR #8 / #9 / #11 / #12 with 5 full-height ProRes LT modes, native 3-cell vector tiles, `apcs` playback demuxer passthrough, ARRI LogC3 live View Assist, `UNIV` gyro auto-detection, and the `S9AUTO.BIN` v3 wake fix**).

> ⚠️ **Important: requires a full-featured Type-C or USB 3.0 port and a data cable; otherwise flashing will fail.**

## Latest Release: `v1.1.0` (`EN` & `CN`) — **8 Files · Camera Verified**

| Edition | Archive | Size / Core | Zip SHA-256 |
| --- | --- | ---: | --- |
| **English UI · Latest Release (`v1.1.0`)** | [`03_osd_firmware_pack/S9_0210_1.1.0_EN.zip`](03_osd_firmware_pack/S9_0210_1.1.0_EN.zip) (`8 files`) | `73,901 B` / `S9CORE` `41,280 B` | `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d` |
| **Chinese UI · Latest Release (`v1.1.0`)** | [`03_osd_firmware_pack/S9_0210_1.1.0_CN.zip`](03_osd_firmware_pack/S9_0210_1.1.0_CN.zip) (`8 files`) | `73,755 B` / `S9CORE` `41,232 B` | `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a` |
| **Previous Archive (`v1.0.9`, 7 files)** | [`EN`](03_osd_firmware_pack/S9_0210_1.0.9_EN.zip) / [`CN`](03_osd_firmware_pack/S9_0210_1.0.9_CN.zip) | `54.6 / 54.5 KB` | Prior release without ProRes LT, ARRI VA & `UNIV` |
| **Android Base Flasher App (`v2.2.1`, Bilingual CN/EN)** | [`05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B` (`lv-plan/1`) | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

## Screenshots (`v1.1.0` Hesperus Renders)

| Rec Quality List (Native 3-Cell Tiles) | MENU → Image Format (Native Tile) |
| :---: | :---: |
| ![Rec Quality](03_osd_firmware_pack/previews/v110_prores_lt_rec_quality.png) | ![MENU Image Format](03_osd_firmware_pack/previews/v110_prores_lt_menu_format.png) |

| Video Q.MENU Top-Right Tile | Video Q.MENU Bottom 5-Tile Selector |
| :---: | :---: |
| ![Q.MENU Tile](03_osd_firmware_pack/previews/v110_prores_lt_qmenu_tile.png) | ![Q.MENU Bottom Strip](03_osd_firmware_pack/previews/v110_prores_lt_qmenu_strip.png) |

![Live View Condensed HUD](03_osd_firmware_pack/previews/v110_prores_lt_live_view_hud.png)

## What's New in `v1.1.0` (PR #8 / #9 / #11 / #12 Merged)

- **5 Full-Height ProRes LT Modes + Native 3-Cell Vector Tiles** (built on **[PR #9](https://github.com/wlxz-v/latent-venus/pull/9)** by **`@vetmiker`**): `6K`, `6:5`, `C4K`, `4:3`, and `UHD` (`23.98p`). Five ROM-derived `42×24` type-11 vector badges (`icon_id` `0x48E0..0x48E4`, verified zero cave `0x11E5B1000..0x11E5B1FA0`) wired through **8 stock OSD hooks** covering **Rec Quality**, **MENU → Image Format**, and **Video Q.MENU** (top-right tile + bottom 5-tile strip with orange highlight).
- **Live View Condensed HUD Font Fix**: changed `suffix:` style from invalid `w3=1` to stock condensed HUD font **`w3=9` (`20×36`)**, stride `20`, aligning `ProRes UHD 422LT 23.98p FULL` height, width, and baseline with stock items.
- **In-Camera ProRes LT (`apcs`) Playback Passthrough**: 3 P09 MOV demuxer `stsd` hooks (`0x11F03F59C`, `0x11F04196C`, `0x11F05385C`) pass `apcs` through as `apcn` while preserving standard `apcs` FourCC on recorded `.MOV` files.
- **ARRI LogC3 Live Log View Assist Integrated** (**[PR #11](https://github.com/wlxz-v/latent-venus/pull/11)** by **`@andrewkng`**): two guarded writes (`0x11C56AC84`, `0x11C8D8EC0`) in `S9AUTO.BIN`. Recording is untouched; playback remains governed by clip MakerNote tag `0x89`.
- **Full-Format `UNIV` Gyro + IBIS Auto-Detection & 12-bit S35 Packs** (**[PR #12](https://github.com/wlxz-v/latent-venus/pull/12)** by **`@yshui1`**): bundles **`S9GYRA.BIN`** (unchanged, `1,396 B`) + refreshed `S9GYRO.DAT` (`352,768 B`, 688 sectors) + `S9GYRO.CFG` (`116 B`, default `MODE=UNIV`) built from **`9dc0332`**: **MOV / MP4 / MP4 Lite · FULL / APS-C / Pixel-to-Pixel** plus experimental auto **MOV S&Q** (80 s unwritten ring buffer; disable E-Stabilization & Live Cropping; set `MODE=OFF` to disable). Source tree also includes `12-bit S35` packs plus [`docs/S9_RECORDING_GYRO_SUPPORT.md`](docs/S9_RECORDING_GYRO_SUPPORT.md).
- **`S9AUTO.BIN` v3 Wake Fix** & **PR #8 (`@YlmfGo`)**: moved PR #11/#12 execution before `S9CORE.__entry`, replaced active FW clobber `0x11F604000` with zeroed 4 KB `S9PL` tail `[H+0x4E000, H+0x4F000)`, enforced AAPCS64 callee-saved registers, added DMA `dc civac` + warm-boot zero-I/O guards, and merged `@YlmfGo`'s `v1.0.6` warm-reboot port under `03_osd_firmware_pack/warmboot/`.
- **Inherits all `v1.0.1–v1.0.9` features**: 4 independent HFR 100/120p modes (`0x00FB` safe carrier), UHS-I SDR104 enabled by default, 17-site photo `1/16000s` shutter, external `S9FONT.BIN` (`S9F1`), T43 Live View geometry fix, Layer0 wake guard, `S9LOG.BIN`/`S9LOG_PREV.BIN` black-box logger, and toggleable `HEX BADGE`. Full details: [`RELEASE_NOTES_1.1.0.md`](03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md).

## Quick Start (`v1.1.0`)

1. Ensure the camera runs **FW 0210** with the **State 8** base installed (`01_state8_base/` on PC, or [`05_android_base_flasher/`](05_android_base_flasher/README.md) on Android via USB OTG).
2. Extract **one** archive: **`S9_0210_1.1.0_EN.zip`** (English) **or** **`S9_0210_1.1.0_CN.zip`** (Chinese).
3. Back up and remove older mod files, then copy all **8 files** (`S9AUTO.BIN`, `S9CORE.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.DAT`, `S9GYRO.CFG`) to the SD card root.
4. Disconnect USB, power off, **remove the battery for 30 seconds**, reinstall, and boot normally.
5. Default wake: **`BACK + Q`**. Enable both `ProRes & All-I` and `ProRes LT` under `QUALITY` to use ProRes LT (switch back to `MOV` and disable `ProRes LT` before enabling `6K 2.37:1` / `4.6K 6:5`). Change `S9GYRO.CFG` first line to `MODE=OFF` to disable gyro logging.
6. **Rollback**: delete the 8 SD-card files → pull the battery for 30 seconds → boot normally.

> ⚠️ **Mode Mutual Exclusion (`ProRes LT` ↔ `6K 2.37:1` / `4.6K 6:5`)**: `ProRes LT (0x011D)` is intentionally mutually exclusive with **`6K 2.37:1 (S2 / 0x0102)`** and **`4.6K 6:5 (S21 / 0x0115)`** (they share the 6K Open Gate ISP site `0x11CA8E054`; preflight fails closed to prevent geometry/framing bugs). Before enabling `6K 2.37:1` or `4.6K 6:5`, return the camera to `MOV` and turn OFF `ProRes LT` under `QUALITY` (commit with half-shutter); conversely, disable `S2`/`S21` before enabling `ProRes LT`. All other 15 video modes are unaffected.

## Components Summary

| Directory | Purpose | Status |
| --- | --- | --- |
| `01_state8_base/` | Persistent State 8 flash base (8-step install, full rollback to State 0) | Offline 270/270 + 62/62; deployed on body |
| `02_sd_autostart_packs/prores_alli/` | Two-file SD autostart pack (ProRes & 43 All-Intra modes) | Offline 11/11 rehearsal |
| `02_sd_autostart_packs/sd_playback_fix/` | Single-file SD autostart pack fixing V60/UHS-II playback stalls (`@JimiZhou`, PR #2) | **Real-device verified 2026-12-20** |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 live Log View Assist (`@andrewkng`, PR #11) | **Live View verified; integrated into `v1.1.0`** |
| `02_sd_autostart_packs/gyro_ibis_logger/` | Gyro + IBIS logger v1.7 / `UNIV` / `12-bit S35` (`@yshui1`, PR #5/#12, MIT) | Camera-tested; `UNIV` integrated into `v1.1.0` |
| `03_osd_firmware_pack/` | Universal 5-tab multi-language OSD (**`v1.1.0`**, **8 files**, 5 ProRes LT + native 3-cell tiles + `apcs` playback + ARRI VA + `UNIV` + `S9AUTO` v3 wake fix + 4 HFR + SDR104 + `1/16000s`) | **Camera verified** |
| `03_osd_firmware_pack/experimental/test2r6/` | 🎁 **2027 New Year Gift experimental build `S9_0210_Test2R6`** (`1.2.5test`, CN/EN 8 files; ProRes LT + ProRes RAW in one package, mutually exclusive siblings) | **Experimental**: Hesperus state machine 80/80, RAW shim branches verified; R6 real-camera retest pending |
| `04_osd_developer_docs/` | 12 mirrored upstream manuals (2026-12-16 baseline) | Reference mirror |
| `05_android_base_flasher/` | Standalone Android USB OTG base flasher & RAM `0x9340` serial switch (`v2.2.1`) | Offline verified; real-phone OTG ongoing |

## Contributors & Acknowledgements

Huge thanks to everyone who contributed code, reverse engineering, testing, and tooling to **`latent-venus` `v1.1.0`**!

| Contributor / Project | Contribution | Notes |
| --- | --- | --- |
| **`@vetmiker`** | [`PR #9`](https://github.com/wlxz-v/latent-venus/pull/9) | 5 full-height ProRes LT modes (`6K`/`6:5`/`C4K`/`4:3`/`UHD`) and test suite (upgraded in `v1.1.0` with native 3-cell vector tiles & `apcs` playback passthrough) |
| **`@andrewkng`** | [`PR #11`](https://github.com/wlxz-v/latent-venus/pull/11) | `arri_va_fix` (ARRI LogC3 live Log View Assist, integrated into `v1.1.0`) and clip MakerNote tag `0x89` playback root-cause analysis |
| **`@yshui1`** | [`PR #5`](https://github.com/wlxz-v/latent-venus/pull/5) · [`PR #12`](https://github.com/wlxz-v/latent-venus/pull/12) | `gyro_ibis_logger` v1.7 (MIT), `UNIV` stock MOV/MP4 auto-detection, `12-bit S35` packs, and recording support matrix |
| **`@YlmfGo`** | [`PR #8`](https://github.com/wlxz-v/latent-venus/pull/8) | Warm-reboot OSD wake fix port to `v1.0.6` (`03_osd_firmware_pack/warmboot/`, `src/`, `tests/`) |
| **`@blink1xxxx1`** | [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4) | True 14-bit RAW photo readout (`S18` / `0x0112`) |
| **`@JimiZhou`** | [`PR #2`](https://github.com/wlxz-v/latent-venus/pull/2) (merged by **`@scope-mobile`**) | `sd_playback_fix` fixing V60/UHS-II playback stalls |
| **BetterS9 `fw_0210.h`** | Upstream `1/16000s` shutter stub ref | Original 4 getter stubs expanded to 17 verified P06 sites in `v1.0.3` |
| **`hesperus-emulator`** | [`hesperus-project/hesperus-emulator`](https://github.com/hesperus-project/hesperus-emulator) (`v0.8.1`, `GPL-3.0-or-later`) | Rust 4-core DC-S9 hardware emulator used for cold-boot, UI, HUD, and hook verification |
| **`@wlxz-v`** | Maintainer | State 8 base, `prores_alli`, `v1.1.0` integration (native 3-cell tiles, HUD font fix, `apcs` playback passthrough, `S9AUTO` v3 wake fix), CN/EN builds, and Android Base Flasher `v2.2.1` |

## Portability
Zero absolute paths are used anywhere in this repository. All links and commands are relative to the repository root.
