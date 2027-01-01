# latent-venus — LUMIX DC-S9 · FW 0210 固件研究

**State 8 持久化底座 · SD 卡自启功能包 · 通用 5 栏多语言 OSD**

> **当前交付候选：`v1.3.0`（`c5_r3v22` / R3V2.2）** — 以 T2R6 冻结基线为起点，主线是 **ProRes 菜单重排、隐藏重复项清理、菜单/唤醒稳定性优化、版本统一**。CN / EN 各一个 8 文件 SD 卡包，100% RAM-only。

[中文](#中文) · [English](#english) · [Standalone English Edition](README_EN.md) · [v1.3.0 发布说明与校验](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)

| 中文宣传图 | English banner |
| :---: | :---: |
| [![Latent Venus v1.3.0 中文宣传图](03_osd_firmware_pack/previews/promo_v130_zh_16x9.png)](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) | [![Latent Venus v1.3.0 English banner](03_osd_firmware_pack/previews/promo_v130_en_16x9.png)](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) |

> **验证状态先读这一段**：`v1.3.0` 已通过离线 Unicorn、状态机、PKG 运行期与 Hesperus 0.8.1 仿真，**真机睡眠/唤醒浸泡、录制并发等实机验收尚未执行**。它是当前经过仿真验证的候选包，不是「实机已验证」的声明。`Test2R6`（`1.2.5test`）已降为历史基线；`v1.1.0` 及更早版本为历史归档。

---

## 中文

**Latent Venus** 是一个 LUMIX DC-S9（FW 0210）/ Venus Engine 固件研究项目。名字取自摄影中的「潜影」（latent image）——能力早已存在于机器之中，只是等待显影。

> **兄弟项目**：[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) 专注 100% RAM-only 运行期固件调制；本仓库 **latent-venus** 负责 **State 8 Flash 持久化底座、SD 卡自启功能包，以及通用 5 栏多语言 OSD 固件包**。

> **刷写底座前请注意**：需要全功能 TYPE-C 或 USB 3.0 接口及数据线；接口或线材不全会导致无法刷入。

### 当前版本：`v1.3.0`（`c5_r3v22` / R3V2.2）

| 语言 / 组件 | 压缩包或文件 | 大小 / 核心 | SHA-256 |
| --- | --- | ---: | --- |
| **中文界面 · 当前候选（`v1.3.0`）** | [`S9_0210_1.3.0_CN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_CN.zip)（8 文件） | ZIP `78,903 B` / `S9CORE.BIN` `46,712 B` | ZIP `dea6c27d8f97b73fbc6db80b71aafefecfb880c352b1e714d11da925cbfb29bd` |
| **English UI · current candidate（`v1.3.0`）** | [`S9_0210_1.3.0_EN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_EN.zip)（8 files） | ZIP `79,080 B` / `S9CORE.BIN` `46,772 B` | ZIP `269697913341ee59793811a49b928c12b079b8ef6d4394d77616e53b66b369f6` |
| **发布说明 / 校验 / 证据** | [`README_1.3.0.md`](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.0/SHA256SUMS.txt) · [`v130_manifest.json`](03_osd_firmware_pack/v1.3.0/v130_manifest.json) | 18 项校验；含 Hesperus CN/EN 报告 | `S9MOD.PKG` 与 T2R6 基线逐字节一致：`cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d` |
| **Android 手机端底座刷写 App（`v2.2.1` · 双语）** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B`（内置 `lv-plan/1`） | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

### v1.3.0 Hesperus 仿真画面（S9 1.3.0）

| 中文 · 画质解锁首屏 | English · QUALITY UNLOCKS |
| :---: | :---: |
| ![v1.3.0 中文画质解锁首屏](03_osd_firmware_pack/previews/v130_hesperus_menu_tab1_zh.png) | ![v1.3.0 English Quality Unlocks](03_osd_firmware_pack/previews/v130_hesperus_menu_tab1_en.png) |

> 以上为 **Hesperus 0.8.1 DRAM 注入仿真**下的 `c5_r3v22` 实际渲染（960×640）：顶栏显示 `S9 1.3.0`，首屏前三项依次为 **ProRes & All-I → ProRes RAW → ProRes LT**。这不是实机拍摄截图，不代表真机录制或长时间唤醒已通过。

### `v1.3.0` 更新重点

| 编号 | 目标 | 结果 |
| --- | --- | --- |
| **R1** | ProRes 三个入口排到一起 | 「画质解锁」首屏前三项：**ProRes & All-I 菜单解锁 → ProRes RAW 解锁 → ProRes LT 解锁**；EN 对应 `PRORES & ALL-I MENU → PRORES RAW UNLOCK → PRORES LT UNLOCK`。 |
| **R2** | 清理完全重复的隐藏菜单 | 枚举表 **25 行**（外层 Tab0 16 个可见模式 + Tab1 8 个独立项 + 还原项）；只把同 profile、同操作指纹的重复项 **`0x010C`** 从枚举排除。`0x0106` 等独立项保留，**PKG 原生格式表与缓存零改动**。 |
| **R3** | 菜单/唤醒稳定性系统优化 | R3 状态机 + 看门狗：孤立 `HW_REQ` 的 `req_streak` 连续累计到 300 tick 熔断并锁存 `trip`。**R3V2.2 将熔断后的原生 OBS 开窗改为 fail-open**，并新增 4 个可观测字段（`diag_marker`、`overlay_exempt_ticks`、`open_ticks`、`trip_pass_count`）。 |
| **R4** | 版本统一 `1.3.0` | 界面顶栏 `S9 1.3.0`、包名、目录、manifest、CN/EN 双语包统一。 |

**R3V2.2 的关键语义**：熔断锁存（`trip=1`）后，开窗门继续放行原生 OBS 流程（即使 `REC_FLAG` 置位），每次放行计 `trip_pass_count` 并递增 `gen`、写入事件环；`trip` 不自动清除，`tick` 继续推进。仍会拒绝的只有：自身块可信、`trip=0`（未熔断）且正在录制；或自身块头自检损坏。异己/部分零块直接放行且 R3 零写入。计数器与判定表详见 [v1.3.0 发布说明](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)。

### 继承自 T2R6 基线的能力

v1.3.0 从 `Test2R6` 冻结基线继续，以下模块保持不动并随包提供：

- **ProRes LT 五档满高**：`6K` / `6:5` / `C4K` / `4:3` / `UHD`（设计为 `23.98p`）、原厂 3 格矢量磁贴 UI、Live View 顶栏按 QID 动态查询帧率的 HUD、`apcs` 机内回放放行 shim（常驻底座 `0x000B`）。
- **ProRes RAW 解锁菜单**：与 ProRes LT 为互斥兄弟档，共享 ProRes 底座 `0x000B`、自动切换，不能同时开启录制；R6 已修正 RAW 模块 9 条对外跳转偏移。
- **既有画质与系统能力**：ARRI LogC3 实时 Log View Assist 双守卫写入、全格式 `UNIV` 陀螺仪 / IBIS 记录、`S9AUTO.BIN` v3 唤醒修复、4 档独立 HFR 100/120p、UHS-I SDR104、`1/16000s` 拍照电子快门、外置 `S9FONT.BIN` 外置字库、T43 取景比例修复、`S9LOG.BIN` / `S9LOG_PREV.BIN` 黑匣子日志。
- **社区成果**：`@vetmiker` 的 ProRes LT 五档核心（PR #9）、`@andrewkng` 的 ARRI VA（PR #11）、`@yshui1` 的陀螺仪/UNIV（PR #5/#12）、`@YlmfGo` 的热重启修复（PR #8）等。完整归因见[贡献者与致谢](#贡献者与致谢)。

### 验证状态（2027-01-01）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn `verify_v130_r3.py` | **126 / 126 PASS**（fail-open、计数器、旧块原地升级、回绕） |
| 离线 R1 矩阵 `verify_v130_r1.py` | **PASS**：25 行，`0x0106` 保留，`0x010C` 仅枚举去除 |
| 状态机 `verify_state_machine.py` | **80 / 80 PASS** |
| PKG 运行期 `verify_pkg_runtime.py` | CN / EN **PASS**；`test2r1` / `verify_pb` / `verify_raw` shim **PASS** |
| Hesperus 0.8.1 CN | **59 / 59 checks PASS**（318.4 s，0 失败） |
| Hesperus 0.8.1 EN | **61 / 61 checks PASS**（321.4 s，0 失败） |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| **真机唤醒浸泡 / 录制并发实测** | **尚未执行** |

### 已知边界（请勿外推为已实现）

- **v1.3.0 只有离线 + 仿真验证**。Hesperus 不编码、不完整模拟传感器/镜头/电源时序，不能证明真实录像正常、录制不冻结或长时间睡眠唤醒稳定。上机前请备份原卡，先短测：多次睡眠/唤醒、半按快门、镜头伸缩、原生菜单反复开关、原生录制并发、长覆盖层负载。
- `tick` 是 worker 节拍，不是墙钟毫秒；300 tick 阈值需按真机负载校准。R3 `state` 是采样镜像，不是实时硬件状态；状态 1/5/7、CRC/滚动校验、generation 绑定回调/完整多控制器锁定均未实现。`open_ticks` 只在 tick 当下读取 `HW_OPEN`，原生开窗若完成于两次 tick 之间，该计数可能保持 0 而 `trip_pass`/事件环已增长。
- 覆盖层（`UI_MODE_BUSY` / `REC_FLAG`）持有期间真正孤立的 `REQ` 仍不会熔断（原有设计未改）。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定，不在 v1.3.0 承诺内；不要合并已被真机否决的 5KPROBE。
- **ProRes RAW 机内回放不支持**（无缩略图/时长/不显示）；RAW 实际录制链路、曝光与白平衡、NLE 解码兼容性、LT 全档真机录制需按 T2R6 原始记录单独验证，不在 v1.3.0 新承诺范围内。
- R7 系列的格式表/缓存过滤实验已证伪（破坏原生下拉或仍绘灰 RAW 行），本包不包含任何 R7 改动。
- 仅支持 **DC-S9 / FW 0210**。100% RAM-only，不写 Flash / eMMC / EEPROM；严禁写入 EEPROM 禁区 `0x10F810000..0x10F9163FF`。

### 快速开始（`v1.3.0`）

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`01_state8_base/`](01_state8_base/README.md) 或 [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat)；Android 见 [`05_android_base_flasher/`](05_android_base_flasher/README.md)）。
2. 备份并清除 SD 卡根目录旧版调制文件。**任选一个**语言包解压：`S9_0210_1.3.0_CN.zip` 或 `S9_0210_1.3.0_EN.zip`；把全部 **8 个文件**复制到 SD 卡根目录：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG`、`S9MOD.PKG`。
3. 不要混拷 CN/EN 两个语言包，也不要与旧版、独立 `S9AUTO.BIN` 或其他自启包混用。
4. 拔 USB → 关机 → **拆下电池静置 30 秒** → 装回电池正常开机。
5. 默认同时按 **`BACK + Q`** 唤醒扩展菜单；`扩展设置 → 唤醒按键` 可改组合。本版首屏「画质解锁」前三项即 ProRes & All-I、ProRes RAW、ProRes LT。
6. **启用 ProRes LT**：在「画质解锁」同时开启 `ProRes & All-I` 与 `ProRes LT`（半按快门提交），再到原厂 `Rec. File Format → ProRes LT` 选择画幅。**ProRes LT 与 ProRes RAW 互斥**，由状态机自动切换，不能同时录制；RAW 为实验性路径，请先读发布说明。
7. **画幅互斥**：`ProRes LT` 与 `6K 2.37:1 (S2)`、`4.6K 6:5 (S21)` 共享 6K Open Gate 管线，预检强制互斥。启用 `6K 2.37:1` / `4.6K 6:5` 前先切回 `MOV` 并关闭 `ProRes LT`。
8. **回滚**：删除 SD 卡根目录上述 8 个文件 → 拆电池 30 秒 → 正常开机。彻底卸载 Flash State 8 请运行 `S9_一键刷入工具.bat` 菜单 `[6]`。不需要陀螺仪记录时可把 `S9GYRO.CFG` 首行改为 `MODE=OFF`。

> **排障**：若关机后菜单无法唤醒，先移除 SD 卡 8 个调制文件并断电 30 秒回滚；仍异常时在相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插回卡、模式拨盘切到视频 M 档再开机。欢迎附复现条件与 `S9LOG.BIN` / `S9LOG_PREV.BIN` 提交 Issue。

### 目录结构

```text
latent-venus/
├── README.md / README_EN.md                中英总览（当前版本 v1.3.0）
├── S9_一键刷入工具.bat                      Windows 底座刷入 / 探测 / SD 部署 / 卸载
├── 01_state8_base/                          State 8 Flash 持久化底座（独立备份，不随 OSD 包分发）
├── 02_sd_autostart_packs/                   独立 SD 自启功能包（ARRI VA / 陀螺仪 / ProRes All-I / 回放修复）
├── 03_osd_firmware_pack/
│   ├── README.md                            OSD 固件包总索引（当前 v1.3.0 + 历史归档）
│   ├── v1.3.0/                              ★ 当前候选：CN/EN ZIP、unpacked、校验、manifest、发布说明、evidence/
│   ├── previews/                            v1.3.0 宣传图与 Hesperus 实测截图 + 历史图片
│   ├── experimental/test2r6/                历史实验基线 T2R6（1.2.5test，已被 v1.3.0 取代）
│   ├── prores_fullheight/ warmboot/         历史源码与测试（PR #9 / #8）
│   ├── RELEASE_NOTES_*.md                   各历史版本发布说明
│   └── S9_0210_<旧版本>_*.zip               历史归档（1.1.0 / 1.0.9 / 1.0.6 / …），保持只读
├── 04_osd_developer_docs/                   上游 OSD 开发者手册镜像（历史参考）
├── 05_android_base_flasher/                 Android 手机端底座刷写 App v2.2.1（双语）
└── docs/                                    专项技术文档
```

### 分层组件与状态

| 目录 | 作用 | 状态 |
| --- | --- | --- |
| `01_state8_base/` | State 8 Flash 持久化底座（8 步刷写、断点续传、完整卸载回 State 0） | 离线 270/270 + 62/62；已上机部署的历史基线，本版未改 |
| `02_sd_autostart_packs/prores_alli/` | 独立双文件自启包（ProRes + 43 项 All-Intra） | 离线 11/11 彩排通过（历史独立包） |
| `02_sd_autostart_packs/sd_playback_fix/` | 独立单文件自启包（高速卡回放秒进；`@JimiZhou` · PR #2） | 2026-12-20 真机已验证 |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 实时 Log View Assist（`@andrewkng` · PR #11） | 真机已验证实时监看；已集成进 OSD 包 |
| `02_sd_autostart_packs/gyro_ibis_logger/` | 陀螺仪 + IBIS 记录器 v1.7 / `UNIV` / `12-bit S35`（`@yshui1` · PR #5/#12） | 已有上机记录；`UNIV` 已集成进 OSD 包 |
| `03_osd_firmware_pack/v1.3.0/` | **当前候选 v1.3.0**（CN/EN 8 文件：ProRes LT 五档满高 + ProRes RAW 解锁 + R1 排序 + R2 去重 + R3V2.2 + 版本统一） | **离线 126/126、状态机 80/80、Hesperus CN 59/59、EN 61/61 全通过；真机浸泡待做** |
| `03_osd_firmware_pack/experimental/test2r6/` | T2R6 实验档（`1.2.5test`，v1.3.0 的冻结基线） | 历史归档：已被 v1.3.0 取代，不再作为当前下载入口 |
| `04_osd_developer_docs/` | 上游 OSD 开发者手册镜像（2026-12-16 基线） | 参考镜像 |
| `05_android_base_flasher/` | Android 手机端底座刷写与串口开关 App（`v2.2.1` 双语 Material Design 3） | 离线构建与校验通过；OTG 持续适配中 |

### 安全红线

- 只支持 **Panasonic LUMIX DC-S9，FW 0210**；写入前校验固件指纹与全站点预检，不符则零字节写入并退出。
- 100% RAM-only：不写 Flash / eMMC / EEPROM；EEPROM 禁区 `0x10F810000..0x10F9163FF`。
- 不覆写原厂 wrapper 控制块 `0x11E5AAA00` 及服务模式非零区 `0x11E5B4000..0x11E5B6000`。
- 交付不可变：旧阶段包只作历史归档；当前唯一对外入口为 `03_osd_firmware_pack/v1.3.0/`。

### 贡献者与致谢

| 贡献者 / 项目 | 内容与 PR | 说明 |
| --- | --- | --- |
| **`@vetmiker`** | [`PR #9`](https://github.com/wlxz-v/latent-venus/pull/9) | 5 档满高 ProRes LT（`6K`/`6:5`/`C4K`/`4:3`/`UHD`）核心实现与测试套件；后在 v1.1.0 升级原厂 3 格矢量磁贴 UI 与 `apcs` 回放放行 |
| **`@andrewkng`** | [`PR #11`](https://github.com/wlxz-v/latent-venus/pull/11) | ARRI LogC3 实时 Log View Assist 双守卫写入，及回放 MakerNote tag `0x89` 根因分析 |
| **`@yshui1`** | [`PR #5`](https://github.com/wlxz-v/latent-venus/pull/5) · [`PR #12`](https://github.com/wlxz-v/latent-venus/pull/12) | `gyro_ibis_logger` v1.7（MIT）、全格式 `UNIV`（MOV / MP4 / Lite、自动 S&Q）、`12-bit S35` 与录制支持矩阵 |
| **`@YlmfGo`** | [`PR #8`](https://github.com/wlxz-v/latent-venus/pull/8) | 热重启 OSD 唤醒修复移植与测试，为 `S9AUTO.BIN` v3 唤醒链路提供基础 |
| **`@blink1xxxx1`** | [`lumix-s9-mod` PR #4](https://github.com/wlxz-v/lumix-s9-mod/pull/4)（`eed6470`） | 真 14-bit RAW 静态读出（`S18` / `0x0112`，画质解锁 → RAW 14bit） |
| **`@JimiZhou`** | [`PR #2`](https://github.com/wlxz-v/latent-venus/pull/2)（由 `@scope-mobile` 合并） | `sd_playback_fix` 修复高速卡回放黑屏卡顿 |
| **BetterS9 `fw_0210.h`** | 上游 FW 0210 拍照快门桩参考 | 原始 getter 桩参考，v1.0.3 扩展为 17 点位 `1/16000s` 解锁 |
| **`hesperus-emulator`** | [`hesperus-project/hesperus-emulator`](https://github.com/hesperus-project/hesperus-emulator)（GPL-3.0-or-later，v0.8.1） | Rust 4 核 DC-S9 仿真器，用于冷启、原厂 UI、唤醒与 hook 逻辑验证 |
| **`@wlxz-v`** | 项目维护者 | State 8 底座、`prores_alli`、OSD 各版本集成、CN/EN 包、Android Base Flasher v2.2.1；v1.3.0 的 R1/R2/R3V2.2/R4 |

### 可移植性约定

仓库内**不含任何绝对路径**。所有文档链接、命令示例与路径均以**仓库根目录**为基准；clone 到 Windows / macOS / Linux 任意位置后按相对路径使用即可。

---

## English

**Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The latest candidate is **v1.3.0 (`c5_r3v22` / R3V2.2)**, built on the frozen `Test2R6` (`1.2.5test`) baseline. Read the full English overview in **[README_EN.md](README_EN.md)** and the complete verification/limits in the **[v1.3.0 release notes](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)**.

- **Status**: simulation-verified candidate only — offline Unicorn 126/126, state machine 80/80, PKG runtime CN/EN PASS, Hesperus 0.8.1 CN 59/59 and EN 61/61. **Real-camera sleep/wake soak and recording-concurrency testing have not been performed.**
- **What's new in v1.3.0**: R1 reorder of the Quality Unlocks first screen (`ProRes & All-I → ProRes RAW → ProRes LT`); R2 removal of the single true duplicate `0x010C` from the 25-row enumeration with the PKG format table untouched; R3V2.2 watchdog fail-open plus four observability fields; R4 unified version/UI `S9 1.3.0`.
- **Inherited from T2R6**: five full-height ProRes LT modes with stock vector tiles and `apcs` playback passthrough; experimental ProRes RAW unlock menu (mutually exclusive sibling of LT); ARRI LogC3 live Log View Assist; full-format `UNIV` gyro/IBIS logging; `S9AUTO.BIN` v3 wake fix; HFR 100/120p modes, SDR104, `1/16000s` shutter and `S9FONT`/`S9LOG` support.
- **Known boundaries**: plain ProRes 422 5.7K 30p recording is not available; ProRes RAW in-camera playback is unsupported; real RAW output, NLE compatibility and per-mode real-device LT recording require separate validation per the T2R6 record. R7 format-table experiments are rejected and not included.
- **Current downloads**: [Chinese UI `S9_0210_1.3.0_CN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_CN.zip) (`78,903 B`, SHA-256 `dea6c27d8f97b73fbc6db80b71aafefecfb880c352b1e714d11da925cbfb29bd`) · [English UI `S9_0210_1.3.0_EN.zip`](03_osd_firmware_pack/v1.3.0/S9_0210_1.3.0_EN.zip) (`79,080 B`, SHA-256 `269697913341ee59793811a49b928c12b079b8ef6d4394d77616e53b66b369f6`).
- **Android Base Flasher `v2.2.1`** (bilingual): [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) (`117,967 B`, SHA-256 `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5`).
- **Historical archives**: `Test2R6` (`1.2.5test`) is the frozen experimental baseline superseded by v1.3.0; `v1.1.0` and earlier remain archived for provenance and are not the current download.
- **Safety**: 100% RAM-only, DC-S9 FW 0210 only, never write EEPROM `0x10F810000..0x10F9163FF`.
