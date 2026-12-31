# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包 / Universal 5-Tab Multi-Language OSD Pack

## 🎁 2027 新年礼物 · `S9_0210_Test2R6` 实验档

**ProRes LT ＋ ProRes RAW 同包登场。** 一份提前拆开的新年礼物：五档满高 ProRes LT 的创作自由，加上原生 ProRes RAW 菜单的实验性一步，装进同一份 CN/EN 实验档；两档互斥、自动切换，不能同时录制。特别致谢 **[`@vetmiker` · PR #9](https://github.com/wlxz-v/latent-venus/pull/9)** 贡献五档满高 ProRes LT 的核心实现与测试；同场致意 **`@yshui1`（PR #5/#12）**、**`@andrewkng`（PR #11）**、**`@YlmfGo`（PR #8）**，全格式陀螺仪 / IBIS `UNIV`、ARRI LogC3 实时监看与热重启唤醒修复等相关社区更新也一起介绍。

**这是实验档，不是新的正式版**：`v1.1.0` 仍是最新稳定版，Test2R6 保持 `1.2.5test`。R6 修正 RAW 激活后按原生菜单键回到初始设置 / 重启的跳转偏移，Hesperus 状态机 **80/80**、RAW shim 逐支校验通过；**真机 R6 回测、RAW 实际录制与 NLE 兼容、LT 逐档 HUD 待确认**，普通 Apple ProRes 直选已知异常未修复。请先读 **[实验说明、已知问题与验收清单](experimental/test2r6/README.md)**。下载 **[CN 实验档](experimental/test2r6/S9_0210_Test2R6_CN.zip)** · **[EN experimental build](experimental/test2r6/S9_0210_Test2R6_EN.zip)**。

![Test2R6 2027 新年礼物中文宣传图](previews/promo_test2r6_zh_16x9.png)

[中文](#中文) · [English](#english) · [v1.1.0 发布说明 (CN/EN)](RELEASE_NOTES_1.1.0.md)

![Latent Venus v1.1.0 宣传图](previews/promo_v110_zh_16x9.png)

## 中文

> **最新双语言正式版：`v1.1.0` — `S9_0210_1.1.0_CN.zip`（中文）/ `S9_0210_1.1.0_EN.zip`（纯英文 ASCII）** · **实机验证正常**  
> **本版重点**：正式合入社区 **PR #8 / #9 / #11 / #12**！新增 **5 档满高 ProRes LT（`6K` / `6:5` / `4:3` / `C4K` / `UHD`）+ 原厂 3 格矢量磁贴 UI**（Rec Quality / MENU / 视频 Q.MENU 底部 5 档栏）、**Live View 窄体 HUD 字体对齐（`w3=9`）**、**ProRes LT（`apcs`）机内回放复用放行**、**ARRI LogC3 实时 Log View Assist**、**陀螺仪 + IBIS 全格式 `UNIV` 自动识别（`9dc0332`：MOV / MP4 / Lite · FULL / APS-C / Pixel-Pixel · 自动 MOV S&Q，80 s 环缓）** 及 **`S9AUTO.BIN` v3 唤醒链路根治修复**。  
> ⚠️ **8 个文件（含外置字库 `S9FONT.BIN` 与 `S9GYRA.BIN`）**：解压**任一**语言包内全部 **8 个文件**到 SD 卡根目录即可。切勿混拷不同语言包或与旧版 / 独立自启包混用。

### 版本选择表

| 语言 / 版本 | 压缩包 | 大小 | `S9CORE.BIN` | 状态 |
| --- | --- | ---: | ---: | --- |
| **🎁 实验档（2027 新年礼物 · `Test2R6`）** | [CN](experimental/test2r6/S9_0210_Test2R6_CN.zip) / [EN](experimental/test2r6/S9_0210_Test2R6_EN.zip) | `77,987 / 78,152 B`（各 8 文件） | `44,584 / 44,644 B` | **实验档 · `1.2.5test`**：ProRes LT ＋ ProRes RAW 同包（互斥双档）；Hesperus 状态机 80/80、RAW shim 分支校验通过；**真机 R6 回测待完成** |
| **中文界面 · 最新正式版（`v1.1.0`）** | [S9_0210_1.1.0_CN.zip](S9_0210_1.1.0_CN.zip) | `73,755 B` (8 文件) | `41,232 B` | **核心实机验证 + 全格式 `UNIV` (`9dc0332`) 已更新** · PR #8/#9/#11/#12 + 原厂 3 格矢量磁贴 + `apcs` 回放放行 |
| **English UI · Latest Release (`v1.1.0`)** | [S9_0210_1.1.0_EN.zip](S9_0210_1.1.0_EN.zip) | `73,901 B` (8 文件) | `41,280 B` | **Core camera verified + full-format `UNIV` (`9dc0332`)** · pure ASCII, same `v1.1.0` feature set |
| **上一版归档（`v1.0.9`，7 文件）** | [CN](S9_0210_1.0.9_CN.zip) / [EN](S9_0210_1.0.9_EN.zip) | `54.5 / 54.6 KB` | `41.2 KB` | 不含 ProRes LT、ARRI VA 与 `UNIV` 陀螺仪集成 |
| **历史归档（`v1.0.6`，7 文件）** | [CN](S9_0210_1.0.6_CN.zip) / [EN](S9_0210_1.0.6_EN.zip) | `53.1 / 53.3 KB` | `38.3 KB` | 含 `0x0118/0x011B` NTSC 起录修复（真机已验 `119.88p`） |
| **热重启移植包（`warmboot/` · PR #8）** | [warmboot/README.md](warmboot/README.md) | `52.4 KB` | — | `@YlmfGo` 贡献的 `v1.0.6` 热重启修复独立包 |
| **日志解码工具（已更新）** | [decode_s9log.py](decode_s9log.py) | `7,052 B` | — | 解码 `A:\S9LOG.BIN` 与 `S9LOG_PREV.BIN`（支持 `0x07 BLACKBOX_PREV`、`0x2E OSD_GUARD`） |
| **历史归档（`v1.0.3` / `v1.0.1` / `v1.0-beta` / `RC37` / `RC31`）** | [v1.0.3 CN](S9_0210_1.0.3_CN.zip) · [v1.0.1 CN](S9_0210_1.0.1_CN.zip) · [Beta CN](S9_0210_STABLE_1.0_BETA_CN.zip) · [RC37](S9_0210_B_RC37.zip) | — | — | 历史归档保留 |

### `v1.1.0` ProRes LT 原厂磁贴 UI 实测截图

| Rec Quality 列表 | MENU 图像格式页 |
| :---: | :---: |
| ![Rec Quality](previews/v110_prores_lt_rec_quality.png) | ![MENU Image Format](previews/v110_prores_lt_menu_format.png) |

| 视频 Q.MENU 右上角磁贴 | 视频 Q.MENU 底部 5 档选择栏 |
| :---: | :---: |
| ![Q.MENU Tile](previews/v110_prores_lt_qmenu_tile.png) | ![Q.MENU Bottom Strip](previews/v110_prores_lt_qmenu_strip.png) |

![Live View 顶栏窄体 HUD](previews/v110_prores_lt_live_view_hud.png)

### 分辨率排序菜单（16 个可见视频项 + 还原项，3 页）

- **第 `1/3` 页**：`S2` `5952×2512` 6K 2.37:1 → `S21` `4608×3840` 4.6K 6:5 → `S14` `3840×2160` 4K OG 4:2:2 → `S4` `3840×1600` 4K 2.4:1 → `S5` `3840×1440` 4K 8:3 → `S7` `2976×1984` 3K OG 2976
- **第 `2/3` 页**：`S6` `2880×1920` 3K OG 2880 24–60p → **`HFR_OG` `2880×1920` 120p** → `S9` `2880×1152` 3K 5:2 24–60p → **`HFR_CS` `2880×1152` 120p** → `S10` `2880×960` 3K 3:1 24–60p → **`HFR_US` `2880×960` 120p**
- **第 `3/3` 页**：`S22` `2304×1920` 2.3K 6:5 24–60p → **`HFR_65` `2304×1920` 120p** → `S8` `1920×1280` 2K OG 120p → `S23` `1536×1280` 1.5K 6:5 120p → `恢复完全原厂`
- **新增 5 档满高 ProRes LT（`23.98p`）**：在 `画质解锁` 同时开启 `ProRes & All-I` 与 `ProRes LT`（半按快门提交）后，于原厂 `Rec. File Format → ProRes LT` 选择 `6K` / `6:5` / `C4K` / `4:3` / `UHD`。

> ⚠️ **档位互斥提示（`ProRes LT` ↔ `6K 2.37:1` / `4.6K 6:5`）**：`ProRes LT (0x011D)` 与 `6K 2.37:1 (S2 / 0x0102)`、`4.6K 6:5 (S21 / 0x0115)` 共享 6K Open Gate 管线位点（`0x11CA8E054`），预检已**强制互斥（fail-closed）**。启用 `6K 2.37:1` 或 `4.6K 6:5` 前，请先在原厂菜单切回 `MOV` 并在 `画质解锁` 中**关闭 `ProRes LT`**（半按快门提交）；反之开启 `ProRes LT` 前需先退出这两档（其余 15 个视频档位不受影响）。

### 部署步骤（**8 文件**）

1. 确认相机为 **FW 0210** 且已刷入 **State 8** 底座。
2. 备份并清除 SD 卡根目录旧版 mod 文件，解压 **`S9_0210_1.1.0_CN.zip`** 或 **`S9_0210_1.1.0_EN.zip`**，将全部 **8 个文件**复制到 SD 卡根目录：
   - `S9AUTO.BIN`、`S9CORE.BIN`、`S9MOD.PKG`、`S9MOD.CFG`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.DAT`、`S9GYRO.CFG`（默认 `MODE=UNIV` 全格式自动识别：MOV / MP4 / Lite · FULL / APS-C / Pixel-Pixel · 自动 MOV S&Q，80 s 环缓；拍摄常规项请关电子防抖与实时裁切；不需要陀螺仪记录时可改为 `MODE=OFF`）。
3. 拔 USB → 关机 → **拆电池静置 30 秒** → 装回电池正常开机。
4. 默认同时按 **`BACK + Q`** 唤醒（`扩展设置 → 唤醒按键` 可选 `BACK+Q` / `单按Q` / `2xBACK` / `2xQ`）。
5. **回滚**：删除 SD 卡根目录上述 8 个文件 → 拔电池 30 秒 → 正常开机。

### 完整更新日志与校验值

- **`v1.1.0` 发布说明**：[RELEASE_NOTES_1.1.0.md](RELEASE_NOTES_1.1.0.md) · **SHA-256 清单**：[S9_0210_1.1.0_CN.json](S9_0210_1.1.0_CN.json) · [S9_0210_1.1.0_EN.json](S9_0210_1.1.0_EN.json)
- **源码子目录**：[`prores_fullheight/`](prores_fullheight/README.md)（PR #9 + 原厂磁贴 UI / `apcs` 回放放行）· [`warmboot/`](warmboot/README.md)（PR #8）
- **历史发布说明**：[1.0.9](RELEASE_NOTES_1.0.9.md) · [1.0.6](RELEASE_NOTES_1.0.6.md) · [1.0.5](RELEASE_NOTES_1.0.5.md) · [1.0.3](RELEASE_NOTES_1.0.3.md) · [1.0.1](RELEASE_NOTES_1.0.1.md) · [v1.0-beta](RELEASE_NOTES_STABLE_1.0_BETA.md) · [B_RC37](RELEASE_NOTES_B_RC37.md)

### 使用须知：关机后菜单无法唤醒的恢复方法

- **最稳定的恢复步骤**：1) 相机菜单恢复出厂默认设置；2) 关机后断开数据线、拔卡、扣电池静置 30 秒；3) 无卡开机一次；4) 关机插卡、切至视频 M 档再开机。欢迎将复现条件及 `S9LOG.BIN` / `S9LOG_PREV.BIN` 提交 Issue。

---

## English

### 🎁 2027 New Year Gift — `S9_0210_Test2R6` Experimental Build

**ProRes LT + ProRes RAW, both in one package.** An early New Year gift: five full-height ProRes LT modes plus an experimental step toward a native ProRes RAW menu, wrapped together in one CN/EN experimental build. The two profiles are mutually exclusive siblings with automatic switching—never simultaneous recording. **Special tribute to [`@vetmiker` · PR #9](https://github.com/wlxz-v/latent-venus/pull/9)** for the core implementation and test suite behind five full-height ProRes LT modes; also honoring **`@yshui1` (PR #5/#12)**, **`@andrewkng` (PR #11)**, and **`@YlmfGo` (PR #8)**. Related community updates—full-format gyro/IBIS `UNIV`, ARRI LogC3 live View Assist, and warm-reboot wake repairs—are introduced alongside this release.

**Experimental, not a new stable release:** `v1.1.0` remains the latest stable build; Test2R6 keeps version `1.2.5test`. R6 fixes the external-branch offset that sent the native menu key back to initial setup or reboot after RAW activation. Hesperus state machine **80/80** and RAW shim branch checks pass; **R6 real-camera retesting, actual RAW recording and NLE compatibility, and per-rate LT HUD checks remain pending**, and the known direct stock Apple ProRes selection issue is unchanged. Read the **[experimental notes, known issues, and acceptance checklist](experimental/test2r6/README.md)** first. Download **[CN experimental build](experimental/test2r6/S9_0210_Test2R6_CN.zip)** · **[EN experimental build](experimental/test2r6/S9_0210_Test2R6_EN.zip)**.

![Test2R6 2027 New Year Gift English banner](previews/promo_test2r6_en_16x9.png)

![Latent Venus v1.1.0 English Banner](previews/promo_v110_en_16x9.png)

> **Latest Official Dual-Language Release: `v1.1.0` (`S9_0210_1.1.0_EN.zip` pure-ASCII English & `S9_0210_1.1.0_CN.zip` Chinese) — 8 files.**  
> Merges **PR #8 (`@YlmfGo`)**, **PR #9 (`@vetmiker`)**, **PR #11 (`@andrewkng`)**, and **PR #12 (`@yshui1`)**, adding 5 full-height ProRes LT modes with **native 3-cell vector tiles** across Rec Quality / MENU / Video Q.MENU, **condensed `w3=9` Live View HUD alignment**, **P09 `apcs` playback demuxer passthrough**, **ARRI LogC3 live View Assist**, **full-format `UNIV` (`9dc0332`: MOV / MP4 / Lite · FULL / APS-C / Pixel-to-Pixel + experimental auto MOV S&Q, 80 s ring buffer)**, and the **`S9AUTO.BIN` v3 wake fix**.

- **Latest English UI**: [S9_0210_1.1.0_EN.zip](S9_0210_1.1.0_EN.zip) (`73,901 B`, SHA-256 `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d`, [manifest](S9_0210_1.1.0_EN.json))
- **Latest Chinese UI**: [S9_0210_1.1.0_CN.zip](S9_0210_1.1.0_CN.zip) (`73,755 B`, SHA-256 `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a`, [manifest](S9_0210_1.1.0_CN.json))
- **Release notes & log decoder**: [RELEASE_NOTES_1.1.0.md](RELEASE_NOTES_1.1.0.md) · [decode_s9log.py](decode_s9log.py)
- **Previous fallbacks**: [v1.0.9 EN](S9_0210_1.0.9_EN.zip) / [CN](S9_0210_1.0.9_CN.zip) · [v1.0.6 EN](S9_0210_1.0.6_EN.zip) / [CN](S9_0210_1.0.6_CN.zip) · [v1.0.5 EN](S9_0210_1.0.5_EN.zip) / [CN](S9_0210_1.0.5_CN.zip)

### Deployment (8 Files)
1. Ensure the camera runs **FW 0210** with the **State 8** base installed.
2. Back up and remove older mod files, extract all **8 files** (`S9AUTO.BIN`, `S9CORE.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9FONT.BIN`, `S9GYRA.BIN`, `S9GYRO.DAT`, `S9GYRO.CFG`) from either `S9_0210_1.1.0_EN.zip` or `S9_0210_1.1.0_CN.zip` to the SD card root.
3. Disconnect USB, power off, **remove the battery for 30 seconds**, reinstall, and boot normally.
4. Default wake: **`BACK + Q`**. Enable both `ProRes & All-I` and `ProRes LT` under `QUALITY` to use ProRes LT.
5. **Rollback**: delete the 8 files from the SD card root and pull the battery for 30 seconds.

> ⚠️ **Mode Mutual Exclusion (`ProRes LT` ↔ `6K 2.37:1` / `4.6K 6:5`)**: `ProRes LT (0x011D)` is intentionally mutually exclusive with **`6K 2.37:1 (S2 / 0x0102)`** and **`4.6K 6:5 (S21 / 0x0115)`** (shared 6K Open Gate ISP site `0x11CA8E054`; preflight fails closed to prevent geometry/framing bugs). Before enabling `6K 2.37:1` or `4.6K 6:5`, return to `MOV` and turn OFF `ProRes LT` under `QUALITY` (commit with half-shutter); conversely, disable `S2`/`S21` before enabling `ProRes LT`. All other 15 video modes are unaffected.
