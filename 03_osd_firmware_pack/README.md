# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包

> **当前交付候选：`v1.3.0`（`c5_r3v22` / R3V2.2）** — 基于 T2R6 冻结基线，主线为菜单排序、重复项清理、唤醒稳定性与版本统一。
> **状态：离线与 Hesperus 0.8.1 仿真验证通过；真机睡眠/唤醒浸泡与录制并发实测尚未执行。** 当前请使用 [`v1.3.0/`](v1.3.0/README_1.3.0.md) 下的包；其余版本仅作历史归档，不再作为下载入口。

![v1.3.0 中文宣传图](previews/promo_v130_zh_16x9.png)

| 项目 | 内容 |
| --- | --- |
| 当前版本 | **`v1.3.0`**（`c5_r3v22` / R3V2.2），CN / EN 各一个 8 文件 SD 卡包，100% RAM-only |
| 当前下载 | [中文 `S9_0210_1.3.0_CN.zip`](v1.3.0/S9_0210_1.3.0_CN.zip)（`78,903 B`）· [English `S9_0210_1.3.0_EN.zip`](v1.3.0/S9_0210_1.3.0_EN.zip)（`79,080 B`） |
| 完整说明 | [v1.3.0 发布说明 / 校验 / 证据 / 边界](v1.3.0/README_1.3.0.md) |
| 校验 | [SHA256SUMS.txt](v1.3.0/SHA256SUMS.txt)（18 项）· [v130_manifest.json](v1.3.0/v130_manifest.json) |
| 上层总览 | [中文根 README](../README.md) · [English root README](../README_EN.md) |

## 当前版本 `v1.3.0` 改变了什么

| 编号 | 目标 | 结果 |
| --- | --- | --- |
| **R1** | ProRes 菜单重排 | 「画质解锁」首屏前三项：**ProRes & All-I 菜单解锁 → ProRes RAW 解锁 → ProRes LT 解锁**。 |
| **R2** | 隐藏重复菜单去重 | 枚举表 **25 行**；只把同 profile、同操作指纹的重复项 **`0x010C`** 从枚举排除；`0x0106` 等独立项保留；**不动 PKG 原生格式表与缓存**。 |
| **R3** | 菜单/唤醒稳定性 | R3V2.2：异己 `HW_REQ` 连续 300 tick 熔断并锁存 `trip`；**熔断后原生 OBS 开窗改为 fail-open**，每次放行累计 `trip_pass_count`；新增 `diag_marker` / `overlay_exempt_ticks` / `open_ticks` / `trip_pass_count` 四个可观测字段。 |
| **R4** | 版本统一 | 顶栏 `S9 1.3.0`、包名、目录、manifest 统一为 `1.3.0`。 |

继承自 T2R6 冻结基线且本版未重写的能力：五档满高 ProRes LT（原厂 3 格矢量磁贴、HUD、`apcs` 回放放行）、实验性 ProRes RAW 解锁菜单（与 LT 互斥自动切换）、ARRI LogC3 实时 Log View Assist、全格式 `UNIV` 陀螺仪 / IBIS 记录、`S9AUTO.BIN` v3 唤醒修复、4 档 HFR 100/120p、UHS-I SDR104、`1/16000s` 电子快门、外置 `S9FONT.BIN`、T43 取景比例修复与 `S9LOG` 黑匣子日志。这些能力原先的真机验收记录仍以对应历史文档为准；**不表示 v1.3.0 已完成新的真机验收**。

## 当前验证结果（2027-01-01）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn `verify_v130_r3.py` | **126 / 126 PASS** |
| 离线 R1 矩阵 `verify_v130_r1.py` | **PASS**：25 行，`0x0106` 保留，`0x010C` 仅枚举去除 |
| 状态机 `verify_state_machine.py` | **80 / 80 PASS** |
| PKG 运行期 `verify_pkg_runtime.py` 及 shim | CN / EN **PASS**；`test2r1` / `verify_pb` / `verify_raw` **PASS** |
| Hesperus 0.8.1 | CN **59 / 59**（318.4 s）· EN **61 / 61**（321.4 s），0 失败 |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| 真机唤醒浸泡 / 录制并发 | **尚未执行** |

## 当前版本画面（Hesperus 0.8.1 仿真，非实机拍摄）

| 中文 · 画质解锁首屏 | English · QUALITY UNLOCKS |
| :---: | :---: |
| ![v1.3.0 中文画质解锁首屏](previews/v130_hesperus_menu_tab1_zh.png) | ![v1.3.0 English Quality Unlocks](previews/v130_hesperus_menu_tab1_en.png) |

## v1.3.0 包内文件（CN / EN 各 8 个，全部复制到 SD 卡根目录）

| 文件 | 作用 |
| --- | --- |
| `S9AUTO.BIN` | SD 自启加载器（含 ARRI LogC3 实时 Log View Assist 等守卫写入） |
| `S9CORE.BIN` | 中文或英文 OSD 核心：5 栏界面、R1 行表、R3V2.2 状态机与看门狗 |
| `S9MOD.PKG` | 原厂 ProRes / All-Intra 格式包，**与 T2R6 基线逐字节相同**（SHA-256 `cfd70eb4…8105d`） |
| `S9MOD.CFG` | 调制开关配置 |
| `S9FONT.BIN` | 外置 OSD 字库 `S9F1` |
| `S9GYRA.BIN` | 陀螺仪记录固件模块 |
| `S9GYRO.CFG` | 陀螺仪模式（默认 `MODE=UNIV`；`MODE=OFF` 关闭） |
| `S9GYRO.DAT` | 陀螺仪记录数据/元数据 |

## 部署与回滚

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 工具见 [`../01_state8_base/`](../01_state8_base/README.md) 或 [`../S9_一键刷入工具.bat`](../S9_一键刷入工具.bat)；Android 见 [`../05_android_base_flasher/`](../05_android_base_flasher/README.md)）。需要全功能 TYPE-C 或 USB 3.0 接口与数据线。
2. 备份并清除 SD 卡根目录旧版调制文件。**任选一个**语言包解压：`v1.3.0/S9_0210_1.3.0_CN.zip` 或 `v1.3.0/S9_0210_1.3.0_EN.zip`；把上表 **8 个文件**复制到卡根目录。不要混拷 CN/EN，不要与旧版或其他自启包混用。
3. 拔 USB → 关机 → **拆下电池静置 30 秒** → 装回正常开机。
4. 默认 **`BACK + Q`** 唤醒扩展菜单（`扩展设置 → 唤醒按键` 可改）。首屏「画质解锁」前三项即 ProRes & All-I、ProRes RAW、ProRes LT。
5. **启用 ProRes LT**：在「画质解锁」同时开启 `ProRes & All-I` 与 `ProRes LT`（半按快门提交），再到原厂 `Rec. File Format → ProRes LT` 选择画幅。**ProRes LT 与 ProRes RAW 互斥**，由状态机自动切换，不能同时录制。
6. **画幅互斥**：启用 `6K 2.37:1 (S2)` / `4.6K 6:5 (S21)` 前先切回 `MOV` 并关闭 `ProRes LT`；它们共享 6K Open Gate 管线，预检强制互斥。
7. **回滚**：删除 SD 卡根目录上述 8 个文件 → 拆电池 30 秒 → 正常开机。彻底卸载 Flash State 8 请用 PC 工具菜单 `[6]`。

> **排障**：关机后菜单无法唤醒时，先移除 SD 卡 8 个调制文件并断电 30 秒；仍异常则相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、切到视频 M 档再开机。附复现条件与 `S9LOG.BIN` / `S9LOG_PREV.BIN` 提交 Issue。

## 已知边界（摘要，完整见发布说明）

- v1.3.0 只有离线与 Hesperus 仿真验证；仿真不编码、不完整模拟传感器/镜头/电源时序，**真机唤醒浸泡、录制并发与长覆盖层负载未做**。
- `tick` 是 worker 节拍不是墙钟毫秒，300 tick 阈值需真机校准；`state` 是采样镜像；状态 1/5/7、CRC/滚动校验、generation 绑定回调/完整多控制器锁定未实现；`open_ticks` 是 tick 瞬时采样，开窗落在两次 tick 之间时可能为 0。
- 覆盖层持有期间的孤立 `REQ` 仍不熔断（原设计）。熔断后仍拒绝的只有：未熔断且正在录制，或自身块头损坏；异己块直接放行且 R3 零写入。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定，不在 v1.3.0 内；不含被否决的 5KPROBE 或 R7 格式表/缓存过滤实验。
- **ProRes RAW 机内回放不支持**；RAW 实际输出、曝光/白平衡、NLE 兼容、LT 逐档真机录制仍按 T2R6 原始记录单独确认，不在 v1.3.0 新承诺内。
- 仅 **DC-S9 / FW 0210**；RAM-only；EEPROM 禁区 `0x10F810000..0x10F9163FF`；不覆写原厂 wrapper 控制块 `0x11E5AAA00`。

## 历史归档（只读保留，不作当前下载入口）

| 版本 / 目录 | 定位 | 说明 |
| --- | --- | --- |
| [`experimental/test2r6/`](experimental/test2r6/README.md) | T2R6 实验档（`1.2.5test`，`1.2.5` 系列） | v1.3.0 的冻结基线，已被取代；技术记录与原始验收边界保留 |
| `v1.1.0`：[CN](S9_0210_1.1.0_CN.zip) / [EN](S9_0210_1.1.0_EN.zip) | 历史版本 | 合入 PR #8/#9/#11/#12，5 档 LT + 原厂磁贴 UI + `apcs` 回放 + ARRI VA + `UNIV` + `S9AUTO` v3；[发布说明](RELEASE_NOTES_1.1.0.md) |
| `v1.0.9`：[CN](S9_0210_1.0.9_CN.zip) / [EN](S9_0210_1.0.9_EN.zip) | 历史归档（7 文件） | 不含 ProRes LT、ARRI VA 与 `UNIV`；[发布说明](RELEASE_NOTES_1.0.9.md) |
| `v1.0.6`：[CN](S9_0210_1.0.6_CN.zip) / [EN](S9_0210_1.0.6_EN.zip) | 历史归档（7 文件） | 含 `0x0118/0x011B` NTSC 起录修复；[发布说明](RELEASE_NOTES_1.0.6.md) |
| [`warmboot/`](warmboot/README.md) · [`prores_fullheight/`](prores_fullheight/README.md) | 历史源码与测试 | PR #8 热重启移植 / PR #9 与磁贴 UI 源码 |
| `v1.0.5` / `v1.0.3` / `v1.0.1` / `v1.0-beta` / `RC37` / `RC31` | 历史归档 | 原发布说明与压缩包保持只读：[1.0.5](RELEASE_NOTES_1.0.5.md) · [1.0.3](RELEASE_NOTES_1.0.3.md) · [1.0.1](RELEASE_NOTES_1.0.1.md) · [v1.0-beta](RELEASE_NOTES_STABLE_1.0_BETA.md) · [B_RC37](RELEASE_NOTES_B_RC37.md) |
| [decode_s9log.py](decode_s9log.py) | 日志解码工具 | 解码 `S9LOG.BIN` / `S9LOG_PREV.BIN`（含 `0x07 BLACKBOX_PREV`、`0x2E OSD_GUARD`） |

历史图片、旧发布说明与旧压缩包保持原样仅作溯源；旧文档中的“最新正式版 / 最新稳定版”等表述均为当时状态，不代表当前建议。

---

## English (brief)

**Current candidate: `v1.3.0` (`c5_r3v22` / R3V2.2)**, built on the frozen T2R6 baseline. Downloads: [Chinese UI `S9_0210_1.3.0_CN.zip`](v1.3.0/S9_0210_1.3.0_CN.zip) (`78,903 B`) · [English UI `S9_0210_1.3.0_EN.zip`](v1.3.0/S9_0210_1.3.0_EN.zip) (`79,080 B`). Full verification, checksums and limits: **[v1.3.0 README](v1.3.0/README_1.3.0.md)** · [root English overview](../README_EN.md).

- **R1**: Quality Unlocks first screen starts `ProRes & All-I → ProRes RAW → ProRes LT`. **R2**: 25-row enumeration; only the true duplicate `0x010C` is excluded; PKG format table untouched. **R3V2.2**: 300-tick watchdog latch, native OBS opening fails open after latch, four observability fields added. **R4**: unified `S9 1.3.0`.
- **Status**: offline Unicorn 126/126, R1 matrix PASS, state machine 80/80, PKG runtime CN/EN PASS, Hesperus 0.8.1 CN 59/59 and EN 61/61, checksums 18/18 OK. **Real-camera wake soak and recording concurrency are not yet tested.** The two UI images above are Hesperus simulation captures, not camera photographs.
- **Limits**: plain ProRes 422 5.7K 30p recording unavailable; ProRes RAW in-camera playback unsupported; RAW output and NLE compatibility remain per the original T2R6 records; R7 experiments excluded; DC-S9 FW 0210 only, RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`.
- **Deploy**: install State 8 base on FW 0210, pick exactly one language ZIP, copy all 8 files to the SD-card root, power off, pull the battery for 30 seconds, boot. Wake with `BACK + Q`. Enable both `ProRes & All-I` and `ProRes LT`, commit with half-shutter, then pick formats under stock `Rec. File Format → ProRes LT`. ProRes LT and ProRes RAW are mutually exclusive. Rollback: delete the eight files and power-cycle for 30 seconds.
- **Historical builds** (`experimental/test2r6/`, `v1.1.0`, `v1.0.9`, older) are archived read-only for provenance and are no longer the current download entry.
