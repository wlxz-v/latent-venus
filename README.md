# latent-venus — DC-S9 FW 0210 · State 8 持久化底座 + SD 卡自启包 + 通用 5 栏多语言 OSD 扩展菜单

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

| 中文宣传图 | English banner |
| :---: | :---: |
| [![[Test2R6 中文宣传图]](03_osd_firmware_pack/previews/promo_test2r6_zh_16x9.png)](03_osd_firmware_pack/experimental/test2r6/README.md) | [![[Test2R6 English banner]](03_osd_firmware_pack/previews/promo_test2r6_en_16x9.png)](03_osd_firmware_pack/experimental/test2r6/README.md) |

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

> **Latent Venus** 是一个 LUMIX DC-S9（FW 0210）/ Venus Engine 固件研究项目。名字取自摄影中的「潜影」（latent image）——能力早已存在于机器之中，只是等待显影。

[中文](#中文) · [English](#english) · [Standalone English Edition (README_EN.md)](README_EN.md) · [v1.1.0 发布说明 (CN/EN)](03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md)

![Latent Venus v1.1.0 中文宣传图](03_osd_firmware_pack/previews/promo_v110_zh_16x9.png)

## 中文

> ⚠️ **重要提示：需要全功能 TYPE-C 或 USB 3.0 接口及数据线，否则会导致无法刷入。**

> **兄弟项目**：[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) 专注 **100% RAM-only 运行期固件调制**（ProRes / All-Intra 解锁、真 0% 降噪与锐化、自定义传感器读出模式等）；本仓库 **latent-venus** 负责 **Flash State 8 持久化底座、SD 卡自启功能包、以及通用 5 栏多语言 OSD 扩展菜单固件包（最新正式版：`v1.1.0` 中文 `S9_0210_1.1.0_CN.zip` / 英文 `S9_0210_1.1.0_EN.zip`，8 文件，实机验证正常！正式合入社区 PR #8 / #9 / #11 / #12，包含 5 档满高 ProRes LT + 原厂 3 格矢量磁贴 UI + `apcs` 机内回放放行 + ARRI LogC3 实时 View Assist + `UNIV` 陀螺仪自动识别 + `S9AUTO` v3 唤醒修复）**。

### 最新正式版：`v1.1.0`（`S9_0210_1.1.0_CN.zip` & `S9_0210_1.1.0_EN.zip`）— **8 文件 · 实机验证正常**

| 语言包 / 组件 | 压缩包 | 大小 / 核心 | Zip SHA-256 |
| --- | --- | ---: | --- |
| **中文界面 · 最新正式版（`v1.1.0`）** | [S9_0210_1.1.0_CN.zip](03_osd_firmware_pack/S9_0210_1.1.0_CN.zip) (`8 文件`) | `73,755 B` / `S9CORE` `41,232 B` | `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a` |
| **English UI · Latest Release (`v1.1.0`)** | [S9_0210_1.1.0_EN.zip](03_osd_firmware_pack/S9_0210_1.1.0_EN.zip) (`8 文件`) | `73,901 B` / `S9CORE` `41,280 B` | `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d` |
| **上一版归档（`v1.0.9`，7 文件）** | [CN](03_osd_firmware_pack/S9_0210_1.0.9_CN.zip) / [EN](03_osd_firmware_pack/S9_0210_1.0.9_EN.zip) | `54.5 / 54.6 KB` | 不含 ProRes LT、ARRI VA 与 `UNIV` 陀螺仪 |
| **Android 手机端底座刷写 App（`v2.2.1` · 双语）** | [LatentVenus-BaseFlasher-2.2.1.apk](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B`（内置 `lv-plan/1`） | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

### 实测界面预览（`v1.1.0` Hesperus 渲染）

| Rec Quality 列表（原厂 3 格矢量磁贴） | MENU → Image Format（右侧原生磁贴） |
| :---: | :---: |
| ![Rec Quality](03_osd_firmware_pack/previews/v110_prores_lt_rec_quality.png) | ![MENU Image Format](03_osd_firmware_pack/previews/v110_prores_lt_menu_format.png) |

| 视频 Q.MENU 右上角磁贴 | 视频 Q.MENU 底部 5 档选择栏 |
| :---: | :---: |
| ![Q.MENU Tile](03_osd_firmware_pack/previews/v110_prores_lt_qmenu_tile.png) | ![Q.MENU Bottom Strip](03_osd_firmware_pack/previews/v110_prores_lt_qmenu_strip.png) |

![Live View 顶栏 20×36 窄体 HUD 对齐](03_osd_firmware_pack/previews/v110_prores_lt_live_view_hud.png)

| 扩展菜单 Tab 0（视频模式） | 扩展菜单 Tab 1（画质解锁） |
| :---: | :---: |
| ![Tab 0](03_osd_firmware_pack/previews/v105_tab0_backq.png) | ![Tab 1](03_osd_firmware_pack/previews/v105_tab1_backq.png) |

### `v1.1.0` 重大更新（合入 PR #8 / #9 / #11 / #12）

- **5 档满高 ProRes LT + 原厂 3 格矢量磁贴 UI**（基于 **[PR #9](https://github.com/wlxz-v/latent-venus/pull/9)** · `@vetmiker`）：`6K` / `6:5` / `C4K` / `4:3` / `UHD`（`23.98p`）；从 FW 0210 ROM 轮廓提取 5 枚 `42×24` type-11 矢量磁贴，通过 **8 处 OSD 挂钩**实现 **Rec Quality 列表、MENU 图像格式页、视频 Q.MENU（右上角磁贴 + 底部 5 档栏）** 100% 原厂配色与选中橙底高亮。
- **Live View 顶栏 UHD 字体对齐**：`suffix:` 字体样式由无效值 `w3=1` 修正为原厂窄体 HUD 字体 **`w3=9`（`20×36`）**、字距 `20`，`ProRes  UHD 422LT  23.98p  FULL` 基线与字宽完全统一。
- **ProRes LT（`apcs`）机内回放复用放行**：P09 MOV 解复用器 3 处 `stsd` 检查点（`0x11F03F59C` / `0x11F04196C` / `0x11F05385C`）放行 `apcs` → `apcn`；落盘 `.MOV` 维持标准 `apcs` FourCC 不变。
- **ARRI LogC3 实时 Log View Assist 原生集成**（**[PR #11](https://github.com/wlxz-v/latent-venus/pull/11)** · `@andrewkng`）：`S9AUTO.BIN` 内置 `0x11C56AC84` 与 `0x11C8D8EC0` 两处带校验守卫写，实时监看生效、录制不受影响（回放仍受素材 MakerNote tag `0x89` 控制）。
- **陀螺仪 + IBIS 全格式 `UNIV` 自动识别 & `12-bit S35` 实验包**（**[PR #12](https://github.com/wlxz-v/latent-venus/pull/12)** · `@yshui1`）：正式包已内置全格式 **`UNIV` (`9dc0332`)**（`S9GYRA.BIN` 未变 + 更新 `S9GYRO.DAT` `352,768 B` / `S9GYRO.CFG` `116 B`，默认 `MODE=UNIV`：覆盖原厂 MOV / MP4 / Lite · FULL / APS-C / Pixel-Pixel + 自动 MOV S&Q，80 s 环缓；可改 `MODE=OFF` 关闭）；源码树同时包含 `12-bit S35` 与支持矩阵文档 [docs/S9_RECORDING_GYRO_SUPPORT.md](docs/S9_RECORDING_GYRO_SUPPORT.md)。
- **`S9AUTO.BIN` v3 唤醒链路根治修复** + **热重启移植归档**（**[PR #8](https://github.com/wlxz-v/latent-venus/pull/8)** · `@YlmfGo`）：消除 `0x11F604000` 活跃固件代码覆盖，改用 `S9PL` 池 4 KB 尾页 `[H+0x4E000, H+0x4F000)` 并用后清零；遵守 AAPCS64 与 DMA `dc civac`；PR #11/#12 前移至 `S9CORE.__entry` 之前消除竞态与锚点冲突，增加热重启零 I/O 守卫。完整变更与校验见 [RELEASE_NOTES_1.1.0.md](03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md)。
- **完整继承 `v1.0.1–v1.0.9` 全部能力**：4 档独立 HFR 100/120p（安全载体 `0x00FB`）、UHS-I SDR104 默认启用、17 点位拍照电子快门 `1/16000s`、外置字库 `S9FONT.BIN`（`S9F1`）、T43 模式切换取景比例修复、Layer0 唤醒守护、`S9LOG.BIN` / `S9LOG_PREV.BIN` 黑匣子与可开关 `模式状态码`（`HEX BADGE`）。

### 目录结构

```text
latent-venus/                                  [根目录：总项目]
├── README.md                                  本总览（中英双语）
├── README_EN.md                               独立英文总览
├── S9_一键刷入工具.bat                         Windows 纯 ASCII 启动器（自检 / 探测 / 刷入 / SD 部署 / 卸载）
├── docs/S9_RECORDING_GYRO_SUPPORT.md          S9 原厂录制模式陀螺仪支持矩阵（PR #12）
├── 01_state8_base/                            [① State 8 Flash 持久化底座（全依赖独立备份）]
├── 02_sd_autostart_packs/                     [② SD 卡独立自启功能包总目录]
│   ├── README.md                              功能包索引与开发规范
│   ├── arri_va_fix/                           [ARRI LogC3 实时 Log View Assist · PR #11（已集成进 v1.1.0）]
│   ├── gyro_ibis_logger/                      [陀螺仪 + IBIS 记录器 v1.7 + UNIV + 12-bit S35 实验包 · PR #5/#12]
│   ├── prores_alli/                           [ProRes + All-Intra 双文件自启包]
│   └── sd_playback_fix/                       [高速卡回放秒进 + V60 开机直进 UHS-II · PR #2]
├── 03_osd_firmware_pack/                      [③ 通用 5 栏多语言 OSD 固件包（最新正式版 v1.1.0，8 文件）]
│   ├── README.md                              中英双语索引、SHA-256 清单与部署步骤
│   ├── RELEASE_NOTES_1.1.0.md                 v1.1.0 正式版发布说明（CN/EN）
│   ├── S9_0210_1.1.0_CN.zip / .json           最新中文 UI 8 文件包（73,755 B）+ 校验清单
│   ├── S9_0210_1.1.0_EN.zip / .json           最新纯英文 UI 8 文件包（73,901 B）+ 校验清单
│   ├── prores_fullheight/                     [5 档满高 ProRes LT + 原厂 3 格矢量磁贴 UI + apcs 回放放行源码 · PR #9]
│   ├── warmboot/ src/ tests/                  [v1.0.6 热重启唤醒修复移植与测试 · PR #8]
│   ├── decode_s9log.py                        S9LOG.BIN / S9LOG_PREV.BIN 解码器
│   ├── experimental/test2r6/                  [🎁 2027 新年礼物实验档 S9_0210_Test2R6 · ProRes LT + RAW · 证据]
│   ├── previews/                              v1.1.0 / Test2R6 宣传图（ZH/EN）与 Hesperus 实测截图
│   └── S9_0210_1.0.9_*.zip ...                历史版本归档（1.0.9 / 1.0.6 / 1.0.5 / 1.0.3 / 1.0.1 / Beta / RC37 / RC31）
├── 04_osd_developer_docs/                     [④ OSD 开发者文档（12 份手册）]
└── 05_android_base_flasher/                   [⑤ Android 手机端底座刷写 App（v2.2.1 · 双语 · Material Design 3）]
```

### 快速开始（`v1.1.0`）

1. 确认相机为 **FW 0210** 且已刷入 **State 8** 底座（电脑端见 [01_state8_base/README.md](01_state8_base/README.md) 或 [S9_一键刷入工具.bat](S9_一键刷入工具.bat)；Android 手机端见 [05_android_base_flasher/](05_android_base_flasher/README.md)）。
2. 按需**任选一个**语言包解压：**`S9_0210_1.1.0_CN.zip`**（中文）或 **`S9_0210_1.1.0_EN.zip`**（英文）。
3. 备份并清除旧版文件后，将包内全部 **8 个文件**（`S9AUTO.BIN`、`S9CORE.BIN`、`S9MOD.PKG`、`S9MOD.CFG`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.DAT`、`S9GYRO.CFG`）复制到 **SD 卡根目录**；切勿与旧版或独立 `S9AUTO.BIN` 混拷。
4. 拔 USB → 关机 → **拆下电池静置 30 秒彻底断电** → 装回电池正常开机。
5. 默认同时按 **`BACK + Q`** 唤醒 5 栏菜单；启用 ProRes LT 请在 `画质解锁` 同时开启 `ProRes & All-I` 与 `ProRes LT`（半按快门提交）。启用 `6K 2.37:1` / `4.6K 6:5` 前请先切回 `MOV` 并关闭 `ProRes LT`。不需要陀螺仪记录时可将 `S9GYRO.CFG` 首行改为 `MODE=OFF`。
6. **回滚**：删除 SD 卡根目录 8 个文件并拔电池 30 秒；彻底卸载 Flash State 8 请运行 `S9_一键刷入工具.bat` 菜单 `[6]`。

> ⚠️ **档位互斥说明（`ProRes LT` ↔ `6K 2.37:1` / `4.6K 6:5`）**：`ProRes LT (0x011D)` 与 `6K 2.37:1 (S2 / 0x0102)`、`4.6K 6:5 (S21 / 0x0115)` 共享 6K Open Gate 管线位点（`0x11CA8E054`），为防止多补丁叠加引发取景比例或录制几何异常，预检已**强制互斥（fail-closed）**。启用 `6K 2.37:1` 或 `4.6K 6:5` 前，请先在原厂菜单切回 `MOV`，并在扩展菜单 `画质解锁` 中**关闭 `ProRes LT`**（半按快门提交）；反之开启 `ProRes LT` 前需先退出这两档（其余 15 个视频档位不受影响）。

### 使用须知：关机后菜单无法唤醒的恢复方法

1. 在相机菜单中**恢复默认出厂设置**；
2. 关机后**断开数据线、拔出内存卡、扣下电池**（静置约 30 秒彻底断电）；
3. 装回电池，**无卡开机启动一次**；
4. 关机后重新插回内存卡，模式拨盘切到**视频 M 档**再开机。若仍偶发异常，欢迎将复现条件及 `S9LOG.BIN` / `S9LOG_PREV.BIN` 提交 Issue。

### 分层组件与状态

| 目录 | 作用 | 状态 |
| --- | --- | --- |
| `01_state8_base/` | State 8 Flash 持久化底座（8 步刷写、断点续传、完整卸载回 State 0） | 离线 270/270 + 62/62；已上机部署 |
| `02_sd_autostart_packs/prores_alli/` | 独立双文件自启包（ProRes + 43 项 All-Intra） | 离线 11/11 彩排通过 |
| `02_sd_autostart_packs/sd_playback_fix/` | 独立单文件自启包（高速卡回放秒进；@JimiZhou · PR #2） | **2026-12-20 真机已验证** |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 实时 Log View Assist（@andrewkng · PR #11） | **真机已验证实时监看；已合入 `v1.1.0`** |
| `02_sd_autostart_packs/gyro_ibis_logger/` | 陀螺仪 + IBIS 记录器 v1.7 / `UNIV` / `12-bit S35`（@yshui1 · PR #5/#12） | `6K30`/`6KOG`/`6K65` 已上机；`UNIV` 已合入 `v1.1.0` |
| `03_osd_firmware_pack/` | 通用 5 栏多语言 OSD（**`v1.1.0`**，**8 文件**，5 档满高 ProRes LT + 原厂 3 格磁贴 UI + `apcs` 回放放行 + ARRI VA + `UNIV` + `S9AUTO` v3 唤醒修复 + 4 HFR + SDR104 + `1/16000s`） | **实机验证正常** |
| `03_osd_firmware_pack/experimental/test2r6/` | 🎁 **2027 新年礼物实验档 `S9_0210_Test2R6`**（`1.2.5test`，CN/EN 8 文件；ProRes LT + ProRes RAW 同包、互斥双档） | **实验档**：Hesperus 状态机 80/80、RAW shim 逐支校验通过；真机 R6 回测待完成 |
| `04_osd_developer_docs/` | 12 份开发者手册（2026-12-16 基线镜像） | 参考镜像 |
| `05_android_base_flasher/` | Android 手机端底座刷写与串口开关 App（`v2.2.1`，双语，Material Design 3） | 离线构建与校验通过；OTG 持续适配中 |

### 安全红线

- 严禁写入 EEPROM 禁区 `0x10F810000..0x10F9163FF`（所有补丁站点已自动校验隔离）。
- 严禁覆写原厂 wrapper 控制块 `0x11E5AAA00` 及服务模式非零区 `0x11E5B4000..0x11E5B6000`。
- 写入前校验 `DC-S9 / FW 0210` 指纹与全站点预检；任何不符零字节写入并安全退出。

### 贡献者与致谢

衷心感谢所有参与开发、研究、测试与代码贡献的社区开发者与上游开源项目！

| 贡献者 / 项目 | 内容与 PR | 说明 |
| --- | --- | --- |
| **`@vetmiker`** | [`PR #9`](https://github.com/wlxz-v/latent-venus/pull/9) | 贡献 **5 档满高 ProRes LT**（`6K`/`6:5`/`C4K`/`4:3`/`UHD`）核心实现与测试套件（`v1.1.0` 在此基础上升级原厂 3 格矢量磁贴 UI 与 `apcs` 回放放行） |
| **`@andrewkng`** | [`PR #11`](https://github.com/wlxz-v/latent-venus/pull/11) | 贡献 `02_sd_autostart_packs/arri_va_fix/`（ARRI LogC3 实时 Log View Assist 双守卫写入，已合入 `v1.1.0`）及回放 MakerNote tag `0x89` 根因分析 |
| **`@yshui1`** | [`PR #5`](https://github.com/wlxz-v/latent-venus/pull/5) · [`PR #12`](https://github.com/wlxz-v/latent-venus/pull/12) | 贡献 `gyro_ibis_logger` v1.7（MIT）、全格式 `UNIV`（`9dc0332`：MOV / MP4 / Lite · FULL / APS-C / Pixel-Pixel + 自动 MOV S&Q，80 s 环缓，已集成进 `v1.1.0`）、`12-bit S35` 变形宽银幕包与录制支持矩阵文档 |
| **`@YlmfGo`** | [`PR #8`](https://github.com/wlxz-v/latent-venus/pull/8) | 贡献 `v1.0.6` 热重启 OSD 唤醒修复移植（`03_osd_firmware_pack/warmboot/`、`src/` 与测试套件） |
| **`@blink1xxxx1`** | [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4)（`eed6470`） | 贡献**真 14-bit RAW 静态读出**（`S18` / `0x0112`，`画质解锁 → RAW14bit`） |
| **`@JimiZhou`** | [`PR #2`](https://github.com/wlxz-v/latent-venus/pull/2)（由 **`@scope-mobile`** 合并） | 贡献 `02_sd_autostart_packs/sd_playback_fix/`（`S9AUTO.BIN` `1,896 B`），修复高速卡回放黑屏卡顿 |
| **BetterS9 `fw_0210.h`** | 上游 FW `0210` 拍照快门桩参考 | 参考原 4 处 `1/16000s` getter 桩点位；`v1.0.3` 扩展补齐 `UpdateTVLimit@0x11C8D1C20` 等共 17 点位解锁真实拍照上限 |
| **`hesperus-emulator`** | [`hesperus-project/hesperus-emulator`](https://github.com/hesperus-project/hesperus-emulator)（`GPL-3.0-or-later`，`v0.8.1`） | Rust 开源 4 核 LUMIX DC-S9 硬件级仿真器，用于冷启、原厂磁贴 UI、唤醒、SDR104 与 `1/16000s` 全链路验证 |
| **`@wlxz-v`** | 项目维护者 | State 8 底座、`prores_alli`、`v1.1.0` 正式版集成（原厂 3 格矢量磁贴 UI、Live View HUD 字体修复、`apcs` 回放放行、`S9AUTO` v3 唤醒根治修复）、CN/EN 双包及 Android Base Flasher `v2.2.1` |

### 可移植性约定

仓库内**不含任何绝对路径**。所有文档链接、命令示例、构建入口均以**仓库根目录**为基准，clone 到任意位置（Windows / macOS / Linux）后按原样执行即可。

---

## English

> ⚠️ **Important: requires a full-featured Type-C or USB 3.0 port and a data cable; otherwise flashing will fail.**

See the standalone English overview in **[README_EN.md](README_EN.md)** and the full bilingual **`v1.1.0`** changelog & checksums in **[03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md](03_osd_firmware_pack/RELEASE_NOTES_1.1.0.md)**.

- **Latest English UI (`v1.1.0`, 8 files, pure ASCII, full-format `UNIV` `9dc0332`)**: [`03_osd_firmware_pack/S9_0210_1.1.0_EN.zip`](03_osd_firmware_pack/S9_0210_1.1.0_EN.zip) (`73,901 B`, SHA-256 `efe9e45b038b633c61febf8cb5e89ad4837b2af12afa9fb7646b3133ae784f3d`)
- **Latest Chinese UI (`v1.1.0`, 8 files, full-format `UNIV` `9dc0332`)**: [`03_osd_firmware_pack/S9_0210_1.1.0_CN.zip`](03_osd_firmware_pack/S9_0210_1.1.0_CN.zip) (`73,755 B`, SHA-256 `be40fa6a96d557fbbdee6f9efb3da124e5d2b5f90785a721ddfae343392e891a`)
- **Android Base Flasher App (`v2.2.1`, Bilingual CN/EN, Material Design 3)**: [`05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) (`117,967 B`, SHA-256 `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5`)
- **Merged PRs**: `#8` (`@YlmfGo`), `#9` (`@vetmiker`), `#11` (`@andrewkng`), `#12` (`@yshui1`).
- **Mode mutual exclusion**: `ProRes LT (0x011D)` is intentionally mutually exclusive with **`6K 2.37:1 (S2 / 0x0102)`** and **`4.6K 6:5 (S21 / 0x0115)`** (shared 6K Open Gate ISP site `0x11CA8E054`; preflight fails closed). Return to `MOV` and turn OFF `ProRes LT` under `QUALITY` before enabling `S2`/`S21` (and vice versa); all other 15 video modes are unaffected.
