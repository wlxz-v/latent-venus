# Latent Venus `v1.1.0` 发布说明 / Release Notes（CN & EN）

> **历史发布说明 · Historical release notes**：`v1.1.0` 为历史版本。当前发布是 [`v1.3.1`](v1.3.1/README_1.3.1.md)（行为基线 SINGLE_POOL_V1 rev2；包含 AF 自动镜头冷启动单池修复与中文 OBS 校正，摘要见该页）。文中“最新正式版 / Latest Official Release”均为 2026 年发布时的状态；其中的实机验证记录只属于 `v1.1.0`，不继承为 v1.3.0 或 v1.3.1 的真机结论。


[中文](#中文) · [English](#english)

![Latent Venus v1.1.0 中文宣传图](previews/promo_v110_zh_16x9.png)

> **最新双语言正式版 / Latest Official Dual-Language Release**
> - 中文版：**`S9_0210_1.1.0_CN.zip`**（`73,755 B`，8 文件，SHA-256 `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a`）
> - English UI：**`S9_0210_1.1.0_EN.zip`**（`73,901 B`，8 文件，SHA-256 `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d`）
> - **状态**：**实机验证正常**（`100% RAM-only` 运行，零 Flash / EEPROM 写入；需 FW 0210 + State 8 底座）

---

## 中文

### 1. 本版重大合入与新特性（`v1.0.9 → v1.1.0`）

`v1.1.0` 正式合入社区 **4 个重要 PR（`#8`、`#9`、`#11`、`#12`）**，并在实测迭代中完成了 **ProRes LT 全套原厂 3 格矢量磁贴 UI**、**Live View 顶栏字体对齐**、**`apcs` 机内回放复用放行** 以及 **`S9AUTO.BIN` v3 唤醒链路根治修复**。

#### ① 5 档满高 ProRes LT + 原厂 3 格矢量磁贴 UI + `apcs` 机内回放放行（基于 PR #9 · `@vetmiker`）
- **新增 5 档满高 ProRes LT（23.98p）**：`6K`（`5952×3968`）、`6:5`（`3840×3200`）、`C4K`（`4096×2736`）、`4:3`（`3840×2880`）、`UHD`（`3840×2560`），在扩展菜单 `画质解锁` 中同时开启 `ProRes & All-I` 与 `ProRes LT` 后出现在原厂 `Rec. File Format` 中。
- **100% 原厂 Panasonic 风格 3 格矢量磁贴**（[native_badges.py](prores_fullheight/native_badges.py) / [display_ui.py](prores_fullheight/display_ui.py)）：从 FW 0210 ROM 原生矢量轮廓提取 5 枚 `42×24` type-11 矢量磁贴（`[6K|24p / 422LT]` ~ `[UHD|24p / 422LT]`），分配合成 `icon_id` `0x48E0..0x48E4`（映射空 `res_id` `0x35F7..0x35FB`），驻留于已验证全零空洞 `0x11E5B1000..0x11E5B1FA0`（`4,000 B`），共植入 **8 处 OSD 挂钩**覆盖：
  - **Rec Quality 列表**：未选中白 / 选中橙底黑字，左侧 4 行参数字体与标点严格对齐原厂 ProRes。
  - **MENU → Image Format → Rec Quality 右侧取值**：自动显示原厂 3 格矢量磁贴（选中橙底黑字）。
  - **视频 Q.MENU（实机短按 Q 键）**：新增 `qmenu_icon_hook`（`0x11E870B80`）、`master_col_hook`（`0x11E8787A0`）、`rows6_hook`（`0x11E7D8B00`），右上角磁贴与底部 5 档选择栏均完整呈现原厂 3 格矢量磁贴与橙色高亮。
- **Live View 实时取景顶栏字体修复**（[lt.s](prores_fullheight/lt.s)）：将 `suffix:` 字体样式从无效值 `w3=1`（误落回 `36×36` 宽体）修正为原厂窄体 HUD 字体 **`w3=9`（`20×36`）**、字距 `20`，`ProRes  UHD 422LT  23.98p  FULL` 字高、字宽与基线完全统一。
- **ProRes LT（`apcs`）机内回放解复用放行**：在 `S9MOD.PKG` profile `0x11D` 中植入 P09 MOV 解复用器 3 处 `stsd` 检查点（`0x11F03F59C`、`0x11F04196C`、`0x11F05385C`）的 `apcs` → `apcn` 放行补丁；落盘 `.MOV` 文件仍保持标准 `apcs` FourCC（兼容 DaVinci / Premiere / macOS）。
- **与 `6K 2.37:1` / `4.6K 6:5` 强制互斥（设计预期）**：`ProRes LT (0x011D)` 与 **`6K 2.37:1 (S2 / 0x0102)`**、**`4.6K 6:5 (S21 / 0x0115)`** 共享 6K Open Gate ISP 位点（`0x11CA8E054`），预检会主动**fail-closed 拒绝同时启用**，以防多补丁叠加引发取景比例或录制几何异常。启用 `6K 2.37:1` 或 `4.6K 6:5` 前，请先在原厂菜单切回 `MOV` 并在 `画质解锁` 中**关闭 `ProRes LT`**（半按快门提交）；反之开启 `ProRes LT` 前需先退出这两档（其余 15 个视频档位不受影响）。

#### ② ARRI LogC3 实时 Log View Assist 原生集成（PR #11 · `@andrewkng`）
- 在 `S9AUTO.BIN` 中集成 `arri_va_fix` 的两处前置校验守卫写：`0x11C56AC84`（`PRED_A` 提前返回改 `nop`）与 `0x11C8D8EC0`（`isVLogPair` 尾跳至 `isLogOrARRI`），写前严格校验原厂指令字，不符整处跳过。
- 实机录制不受影响（`ffprobe` 核验）；回放模式仍受素材 MakerNote tag `0x89` 控制（详见 [`02_sd_autostart_packs/arri_va_fix/README.md`](../02_sd_autostart_packs/arri_va_fix/README.md)）。

#### ③ 陀螺仪 + IBIS 全格式 `UNIV` 自动识别集成 & 源码新增 12-bit S35 实验包（PR #12 · `@yshui1`）
- 正式包内置 **`S9GYRA.BIN`**（`1,396 B`，与原 `v1.1.0` 逐字节一致）、**`S9GYRO.DAT`**（`352,768 B`，688 扇区）及 **`S9GYRO.CFG`**（`116 B`，默认 **`MODE=UNIV`**），升级为 **`9dc0332` 全格式 `UNIV`**：自动识别原厂 **MOV / MP4 / MP4 Lite · FULL / APS-C / Pixel-to-Pixel** 及**实验性自动 MOV S&Q**（共 236 种实时 + 158 种 S&Q 组合，100 个质量 ID 经 FW 0210 P05/P06 镜像核验）并写 Gyroflow `.JSONL`（未落盘共享环缓存上限 **80 秒**；拍摄常规项请关闭电子防抖与实时裁切；若不需要陀螺仪记录可将 `S9GYRO.CFG` 首行改为 `MODE=OFF`）。
- 仓库源码树同时包含 `12-bit S35` 变形宽银幕包与 `geometry.py` 帧级裁切矩形监控工具；注：其余 5 个核心 OSD / ProRes LT / ARRI 文件与已实机验证的 `v1.1.0` 逐字节一致。

#### ④ `S9AUTO.BIN` v3 唤醒链路根治修复 + 热重启移植归档（PR #8 · `@YlmfGo`）
- 以官方稳定 `1.0.9 S9AUTO.BIN` 为底座，彻底修复早期合并包中 PR #12 `S9GYRA` 读卡链的 4 处根因缺陷：
  1. 移除覆盖原厂活跃固件代码的硬编码缓冲 `0x11F604000`，改用 `S9PL` 池尾部未使用的 4 KB 页 `[H + 0x4E000, H + 0x4F000)` 并在用后整页清零；
  2. 改用 callee-saved 寄存器（`x19/w20/w21`）严格遵守 AAPCS64；
  3. 补齐 `CARD_READ` 前后 DMA `dc civac + dsb sy` 与执行前 I-cache 维护；
  4. 将 PR #11 / PR #12 执行时机前移至 `S9CORE.__entry` 之前，消除并发 SD I/O 竞态与 `0x11C9E6D90` 锚点冲突，并增加热重启零 I/O 守卫。
- 同时合入 **`@YlmfGo` 的 [PR #8](https://github.com/wlxz-v/latent-venus/pull/8)**（将热重启 OSD 修复移植至 `v1.0.6`，位于 `03_osd_firmware_pack/warmboot/`、`src/` 与 `tests/`）。
- 正式版 `S9CORE.BIN` 菜单标题由 `S9 1.1.0-test` 修正为 **`S9 1.1.0`**（仅改动 5 字节标题与 4 字节 `S9A2` FNV-1a32 校验，其余字节与实测 `v4` 逐字节一致）。

### 2. Hesperus 实机级 UI 效果展示

| Rec Quality 列表（原厂 3 格矢量磁贴） | MENU 图像格式页（右侧原生磁贴） |
| :---: | :---: |
| ![Rec Quality](previews/v110_prores_lt_rec_quality.png) | ![MENU Image Format](previews/v110_prores_lt_menu_format.png) |

| 视频 Q.MENU 右上角磁贴 | 视频 Q.MENU 底部 5 档选择栏 |
| :---: | :---: |
| ![Q.MENU Tile](previews/v110_prores_lt_qmenu_tile.png) | ![Q.MENU Bottom Strip](previews/v110_prores_lt_qmenu_strip.png) |

![Live View 顶栏窄体 HUD](previews/v110_prores_lt_live_view_hud.png)

### 3. 正式版产物与完整 SHA-256 清单（**8 文件**）

| 语言包 | 大小 | Zip SHA-256 | 校验清单 |
| --- | ---: | --- | --- |
| **`S9_0210_1.1.0_CN.zip`** | `73,755 B` | `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a` | [S9_0210_1.1.0_CN.json](S9_0210_1.1.0_CN.json) |
| **`S9_0210_1.1.0_EN.zip`** | `73,901 B` | `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d` | [S9_0210_1.1.0_EN.json](S9_0210_1.1.0_EN.json) |

| 文件 | 大小（CN / EN） | SHA-256 |
| --- | ---: | --- |
| `S9AUTO.BIN` | `1,768 B` | `ee5077be6df4551c0279f41d39d2534f8b533b36ca52b1a90c8f66dcac1c0208` |
| `S9CORE.BIN`（CN） | `41,232 B` | `8697e4716ebca94b26cbcb8f1031225b9459f7e7d89e6b764621a592d876d903` |
| `S9CORE.BIN`（EN） | `41,280 B` | `6c78cfb5feb0f44f6ad9958b5d920546a06fdd80088d5d500cf5ec5ed6aac088` |
| `S9MOD.PKG` | `97,156 B` | `7787bbe03ec88241140b132e8e2e4b9377bb73ab084f182c4f3f2d1db87a77bf` |
| `S9MOD.CFG` | `28 B` | `9324b33216dd675de81bf7fef6aa4f8363ae1bb068f60dcb8be8791aba75bce5` |
| `S9FONT.BIN` | `20,088 B` | `ee72c799b5e25b86f0e9169e95160292ecfec36c862549fbc5b1159d3bc28f5e` |
| `S9GYRA.BIN` | `1,396 B` | `28c69f85e635b159e96c6978243e796be1c0895773fe4888da01d552ff8dc7f4` |
| `S9GYRO.DAT` | `352,768 B` | `6d717b111b013dfa733f46aa19565fea295aa523092f2625de434d06b25df3c2` |
| `S9GYRO.CFG` | `116 B` | `715a182e6a6d7d91c2925e1d38b9b40dce763ca207d21eddb6577b4f5ce5ebc0` |

### 4. 验证记录
- **实机测试**：核心 6 文件（`S9AUTO`/`S9CORE`/`S9MOD.PKG`/`S9MOD.CFG`/`S9FONT`/`S9GYRA`）与机主已实测通过的 `1.1.0-test v4` / 初版 `v1.1.0` 逐字节一致；本次原地更新的全格式 `UNIV` (`9dc0332`) `S9GYRO.DAT` / `S9GYRO.CFG` 已完成离线与 Hesperus 全链路校验（真机 MP4 / Lite / Pixel-Pixel / S&Q 同步待进一步实拍复核）。
- **离线回归与仿真**：`test_package.py` CN/EN 全过；Unicorn P09 `apcs` 放行 `18/18`、Q.MENU 钩子 `27/27`、`S9AUTO` v3 正负例全过；全格式 `UNIV`（`verify_ids.py` 100 ID + `test_geometry.py` `3/3` + Unicorn **399/399** 应记录片段、`lost 0`、`status writes failed 0`）；Hesperus 冷启动 679 个不可变扇区（`334,896 B`）逐字节一致 + PR11 ARRI + PR12 GYRA + **3/3 `BACK+Q` 唤醒**全部通过；`S9AUTO`/`S9CORE`/`S9GYRA` 均通过 `card.verify`。

### 5. 升级与回滚
1. 确认相机为 **FW 0210** 且已刷入 **State 8** 底座。
2. 备份并删除 SD 卡根目录旧版 mod 文件，解压 **`S9_0210_1.1.0_CN.zip`** 或 **`S9_0210_1.1.0_EN.zip`** 内全部 **8 个文件**到 SD 卡根目录（切勿混拷）。
3. 拔 USB → 关机 → **拆电池静置 30 秒** → 装回开机，默认 **`BACK + Q`** 唤醒。
4. 提示：使用 ProRes LT 时请在 `画质解锁` 中同时开启 `ProRes & All-I` 与 `ProRes LT`（半按快门提交切换）。**互斥注意**：`ProRes LT` 与 `6K 2.37:1 (S2)`、`4.6K 6:5 (S21)` 共享 `0x11CA8E054` 强制互斥——使用这两档前请先切回 `MOV` 并关闭 `ProRes LT`；开启 `ProRes LT` 前请先退出这两档（其余 15 个视频档位不受影响）。
5. **回滚**：删除 SD 卡根目录 8 个文件，拆电池 30 秒后正常开机。

### 6. 贡献者与致谢
衷心感谢所有为 `latent-venus` 与 **`v1.1.0`** 做出贡献的开发者与开源项目：
- **`@vetmiker`** — [PR #9](https://github.com/wlxz-v/latent-venus/pull/9)：5 档满高 ProRes LT 核心实现与测试套件
- **`@andrewkng`** — [PR #11](https://github.com/wlxz-v/latent-venus/pull/11)：`arri_va_fix`（ARRI LogC3 实时 Log View Assist）及回放 MakerNote tag `0x89` 根因分析
- **`@yshui1`** — [PR #5](https://github.com/wlxz-v/latent-venus/pull/5) & [PR #12](https://github.com/wlxz-v/latent-venus/pull/12)：陀螺仪 + IBIS 记录器 v1.7、`UNIV` 自动识别、`12-bit S35` 实验包及录制支持矩阵文档
- **`@YlmfGo`** — [PR #8](https://github.com/wlxz-v/latent-venus/pull/8)：`v1.0.6` 热重启 OSD 唤醒修复移植与完整测试
- **`@blink1xxxx1`** — [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4)：真 14-bit RAW 静态读出（`S18` / `0x0112`）
- **`@JimiZhou`** — [PR #2](https://github.com/wlxz-v/latent-venus/pull/2)（由 **`@scope-mobile`** 合并）：`sd_playback_fix` 高速卡回放秒进
- **BetterS9 `fw_0210.h`** — 拍照电子快门 `1/16000s` 原 4 处 getter 桩参考
- **`hesperus-emulator`**（`v0.8.1`，`GPL-3.0-or-later`）— 4 核 DC-S9 硬件级仿真器，用于冷启、UI 与挂钩全链路验证
- **`@wlxz-v`** — 项目维护者（State 8 底座、OSD 菜单、v1.1.0 原厂 3 格矢量磁贴 UI、HUD 字体对齐、`apcs` 回放放行、`S9AUTO` v3 唤醒修复与双语正式打包）

---

## English

![Latent Venus v1.1.0 English Banner](previews/promo_v110_en_16x9.png)

### 1. Highlights (`v1.0.9 → v1.1.0`)
- **Merged 4 community PRs (`#8`, `#9`, `#11`, `#12`)** into `main` preserving full commit history and author attribution.
- **5 Full-Height ProRes LT Modes + Native 3-Cell Tiles + In-Camera `apcs` Playback Passthrough** (built on PR #9 by **`@vetmiker`**):
  - `6K` (`5952×3968`), `6:5` (`3840×3200`), `C4K` (`4096×2736`), `4:3` (`3840×2880`), `UHD` (`3840×2560`) at `23.98p`.
  - ROM-derived `42×24` type-11 3-cell vector badges (`icon_id` `0x48E0..0x48E4`, cave `0x11E5B1000..0x11E5B1FA0`) wired through **8 stock OSD hooks** covering **Rec Quality**, **MENU → Image Format**, and **Video Q.MENU** (top-right tile + bottom 5-tile strip with stock orange highlight).
  - Fixed Live View HUD font style `w3=1 → w3=9` (`20×36` condensed, stride `20`) so `ProRes UHD 422LT 23.98p FULL` matches stock baseline and glyph width.
  - Added 3 P09 MOV demuxer `stsd` hooks (`0x11F03F59C`, `0x11F04196C`, `0x11F05385C`) passing `apcs` through as `apcn` for in-camera playback while keeping standard `apcs` FourCC on disk.
  - **Intentional mutual exclusion with `6K 2.37:1` & `4.6K 6:5`**: `ProRes LT (0x011D)` shares the 6K Open Gate ISP site `0x11CA8E054` with **`6K 2.37:1 (S2 / 0x0102)`** and **`4.6K 6:5 (S21 / 0x0115)`**; preflight intentionally fails closed to prevent geometry/framing bugs. Return to `MOV` and turn OFF `ProRes LT` under `QUALITY` (commit with half-shutter) before enabling `S2`/`S21`, and exit `S2`/`S21` before enabling `ProRes LT` (all other 15 video modes are unaffected).
- **ARRI LogC3 Live Log View Assist Integrated** (PR #11 by **`@andrewkng`**): two guarded writes (`0x11C56AC84`, `0x11C8D8EC0`) built into `S9AUTO.BIN`. Recording is untouched; playback remains governed by clip MakerNote tag `0x89`.
- **Full-Format `UNIV` Gyro + IBIS Logger Integrated & 12-bit S35 in Source Tree** (PR #12 by **`@yshui1`**): bundles `S9GYRA.BIN` (unchanged, `1,396 B`) + refreshed `S9GYRO.DAT` (`352,768 B`, 688 sectors) + `S9GYRO.CFG` (`116 B`, default `MODE=UNIV`) built from **`9dc0332`**, covering stock **MOV / MP4 / MP4 Lite · FULL / APS-C / Pixel-to-Pixel** plus experimental auto **MOV S&Q** (236 real-time + 158 S&Q combinations, 100 quality IDs verified against FW 0210 P05/P06; 80 s unwritten ring buffer; disable E-Stabilization & Live Cropping). Set `MODE=OFF` in `S9GYRO.CFG` to disable logging.
- **`S9AUTO.BIN` v3 Wake Fix** + **PR #8 (`@YlmfGo`)**: moved PR #11/#12 execution before `S9CORE.__entry`, replaced active firmware clobber `0x11F604000` with zeroed 4 KB `S9PL` tail `[H+0x4E000, H+0x4F000)`, enforced AAPCS64 callee-saved registers, added DMA `dc civac` + warm-boot zero-I/O guards, and merged `@YlmfGo`'s `v1.0.6` warm-reboot port under `03_osd_firmware_pack/warmboot/`.
- **Title finalized**: `S9CORE.BIN` display title updated from `S9 1.1.0-test` → **`S9 1.1.0`** (9-byte surgical diff: 5 title bytes + 4-byte `S9A2` FNV-1a32 CRC, verified with `card.verify`).

### 2. Downloads & SHA-256 (8 Files per Archive)
- **English UI**: [`S9_0210_1.1.0_EN.zip`](S9_0210_1.1.0_EN.zip) (`73,901 B`, SHA-256 `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d`, [manifest](S9_0210_1.1.0_EN.json))
- **Chinese UI**: [`S9_0210_1.1.0_CN.zip`](S9_0210_1.1.0_CN.zip) (`73,755 B`, SHA-256 `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a`, [manifest](S9_0210_1.1.0_CN.json))

### 3. Deployment
1. Ensure **DC-S9 FW 0210** with **State 8** base installed.
2. Back up and remove older mod files from the SD card root, then extract all **8 files** from either `S9_0210_1.1.0_EN.zip` or `S9_0210_1.1.0_CN.zip` to the SD card root.
3. Disconnect USB, power off, **remove the battery for 30 seconds**, reinstall, and boot normally.
4. Default wake shortcut: **`BACK + Q`**. Enable both `ProRes & All-I` and `ProRes LT` under `QUALITY` to expose ProRes LT. **Mutual exclusion**: `ProRes LT` is mutually exclusive with `6K 2.37:1 (S2)` and `4.6K 6:5 (S21)` (shared `0x11CA8E054` site) — return to `MOV` and disable `ProRes LT` before enabling `S2`/`S21`, and exit `S2`/`S21` before enabling `ProRes LT` (all other 15 video modes are unaffected).
5. **Rollback**: delete the 8 files from the SD card root and pull the battery for 30 seconds.

### 4. Verification & Contributors
- **Verification**: Core 6 files (`S9AUTO`/`S9CORE`/`S9MOD.PKG`/`S9MOD.CFG`/`S9FONT`/`S9GYRA`) are byte-identical to camera-verified `1.1.0-test v4` / initial `v1.1.0`. Refreshed full-format `UNIV` (`9dc0332`) `S9GYRO.DAT`/`S9GYRO.CFG` passed `verify_ids.py` (100 IDs), `test_geometry.py` (`3/3`), Unicorn (`399/399` clips, `lost 0`, `status writes failed 0`), and Hesperus (`679` immutable RAM sectors / `334,896 B` byte-matched, `3/3` `BACK+Q` wakes PASS); real-camera sync checks for MP4 / Lite / Pixel-Pixel / S&Q remain pending. Offline suites: `test_package.py` CN/EN PASS, Unicorn P09 `apcs` `18/18` PASS, Q.MENU `27/27` PASS, `S9AUTO` v3 tests PASS.
- Huge thanks to **`@vetmiker`** (PR #9), **`@andrewkng`** (PR #11), **`@yshui1`** (PR #5/#12), **`@YlmfGo`** (PR #8), **`@blink1xxxx1`** (`lumix-s9-mod` PR #4), **`@JimiZhou`** (PR #2, merged by **`@scope-mobile`**), **BetterS9 `fw_0210.h`**, **`hesperus-emulator`** (`v0.8.1`), and **`@wlxz-v`**.
