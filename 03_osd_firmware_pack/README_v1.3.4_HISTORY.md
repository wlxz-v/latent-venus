# v1.3.4 · 历史版本总览

> 以下为 v1.3.4 时期的归档说明，旧基线数值不是 v1.4.0 的测试、下载入口或真机回归。

# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包

> **当前发布：`v1.3.4`（`WARMUNHOOK_L0B0` / c1_warmunhook_l0b0）** — 依据 v1.3.3 真机现场日志根治四项问题：关机自动摘钩 + `S9AUTO` DMA 前兜底摘钩（修暖开机按键重启）、修正 `L0[00]` 黑屏防护的误门控、非持久化运行态全量清零、`S9LOG_PREV.BIN` 黑匣子归档保护。继承 c6_layer0_fix 的 Layer0 确定性修复与 v1.3.2 的跨开关机全量现场黑盒日志 `A:\S9TRACE.BIN`，同时保留原有 2 KB `S9LOG.BIN`。CN / EN 各一个 8 文件 SD 卡包，100% RAM-only。
> 当前请使用 [`v1.3.4/`](v1.3.4/README_1.3.4.md)；[`v1.3.2/`](v1.3.2/README_1.3.2.md)、[`v1.3.1/`](v1.3.1/README_1.3.1.md)、[`v1.3.0/`](v1.3.0/README_1.3.0.md)、`experimental/test2r6/` 及更早版本只作历史归档。各版本 GitHub Release（含对应 CN/EN ZIP、校验清单与原始发布说明）统一见 **[wlxz-v/latent-venus Releases](https://github.com/wlxz-v/latent-venus/releases)**。

![v1.3.4 中文包 Hesperus 运行画面](previews/v134_hesperus_menu_zh.png)

| 项目 | 内容 |
| --- | --- |
| 当前版本 | **`v1.3.4`**（`c1_warmunhook_l0b0` / `WARMUNHOOK_L0B0`），CN / EN 各一个 8 文件 SD 卡包，100% RAM-only |
| 当前下载 | 中文 [`S9_0210_1.3.4_CN.zip`](v1.3.4/S9_0210_1.3.4_CN.zip)（`84,152 B`，ZIP SHA-256 `74fd419f74dffb58918c174eb252218436b3e3c95247dff8abf2f5d1a4fc75be`）· English [`S9_0210_1.3.4_EN.zip`](v1.3.4/S9_0210_1.3.4_EN.zip)（`84,266 B`，ZIP SHA-256 `b8f85d44c5857d11277727e42f39cb61714575397fede3ace45e5b67de392767`） |
| 核心校验 | CN `S9CORE.BIN` `58,524 B` / `16b09b20d401eb5e231f62ec5f98fd070a3a46bf339a42e506e8495e4f75b37b`；EN `S9CORE.BIN` `58,568 B` / `8737a0ca91e1661e05c1939bd3bc64018226f835b07bf1ef0bd84979fc9e14a5`；`S9AUTO.BIN` `1,848 B` / `2ab2b9d35e05e596693a164bbed6f5deeca18f6bad371383bcd994ed5f53a7dd` |
| 完整说明 | [v1.3.4 发布说明 / 校验 / 证据 / 边界](v1.3.4/README_1.3.4.md) · [GitHub Release v1.3.4](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.4) |
| 校验与清单 | [SHA256SUMS.txt](v1.3.4/SHA256SUMS.txt)（19 项，含日志解码器）· [v134_manifest.json](v1.3.4/v134_manifest.json) · [验证重跑日志](v1.3.4/evidence/verify_v134_rerun.log) |
| 日志解码器 | [decode_full_trace.py](v1.3.4/decode_full_trace.py)：兼容新 `S9TRACE.BIN`（`S9T1`）与旧 `S9LOG.BIN`；`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` |
| 上层总览 | [中文根 README](../README.md) · [English root README](../README_EN.md) |

## 当前版本 `v1.3.4` 改变了什么

| 项目 | 结果 |
| --- | --- |
| **关机自动摘钩 + DMA 前兜底摘钩** | S9CORE 在关机路径主动摘除全部运行期钩子并恢复函数入口；`S9AUTO.BIN` 新增在 DMA 搬运 CORE 之前的兜底摘钩。两者共同修掉 v1.3.3 真机上出现的「暖开机（不拆电池）后按键失灵/重启」问题。 |
| **修正 `L0[00]` 黑屏防护的误门控** | v1.3.2 的防护以 `L0[00]==0` 判定黑屏并阻塞操作；v1.3.3 真机 trace 证明半按快门退出回放时原厂仲裁会短暂清 `L0[00]`（约 45 ms 后自行回写 `0xBF`），该防护会把正常切模误判为黑屏。v1.3.4 移除该门控，黑屏根因修复改为不再干预原厂仲裁。 |
| **非持久化运行态全量清零** | 启动时把所有不跨启动保存的运行态（环指针、状态机、冷却计数、快照缓存）整块清零，杜绝暖开机残留状态。 |
| **`S9LOG_PREV.BIN` 归档保护** | 关机归档旧 `S9LOG.BIN` 为 `S9LOG_PREV.BIN` 时，若目标已存在且来源为空则不覆盖，保住上一次的黑匣子。 |
| **继承 v1.3.2：全量现场日志 `A:\S9TRACE.BIN`** | 按键路径专用无锁 SPSC KeyHook 环（`0x60..0x65`）+ 主环（`M3+0x3200`）；完整启动链、唤醒/OBS 开关、Layer0 恢复明细、5 秒 `WORKER_HB`，以及 6 条一组的增强快照 `SNAP 0x90..0x95`（全部 21 路 L0 + 关键 L1 镜像和 21 位 `L0 != L1` 掩码），每条带 `cntvct_el0` 时间戳。 |
| **继承 v1.3.2：跨启动追加与落盘策略** | 原生 `CARD_APPEND 0x11CB24620` 写 `S9T1` 块（32 B 头 + 最多 128×16 B）；已有文件只追加，异常时先 READ 探测再决定；取景态 25 / 125 tick 落盘，非取景静止 180 tick 兜底，`REC==1` 暂停，单次开机最多 4 MiB。 |
| **继承 c6_layer0_fix：Layer0 确定性修复** | 全部改用官方配对投票器 `0x11C759BF0`；关闭 OBS 时清 OBS 帧缓冲 → `LAYER_ENABLE(0,0)` → 恢复 `P07_ATTR9_VA 0x11E7F341C` 为原厂 `0x2A1303E2` → 只经配对入口恢复 `0x09(DBG)` / `0x0A(WGFX)` 并校验 L0/L1；平面结束走官方队列 `P06_PLANE_END_QUEUE 0x11D354460(ch,0,0)`。 |
| **继承 v1.3.1 / v1.3.0 / T2R6** | SINGLE_POOL_V1 冷开机 AF 单池修复与 CN 中文化；顶栏 `S9 1.3.4`；R1/R2/R3V2.2；ProRes LT 五档满高、ProRes RAW 解锁、`apcs` 回放放行、ARRI LogC3 Live View Assist、`UNIV` 陀螺仪/IBIS、HFR 100/120p、SDR104、`1/16000s` 电子快门、外置字库、T43 取景比例修复。 |

> 对比 v1.3.2 同语言 ZIP，8 个文件中仅 `S9CORE.BIN` 与 `S9AUTO.BIN` 发生变化；`S9MOD.PKG`（115,336 B，`e88c21de…`）与 v1.3.2 完全一致。

## 当前验证结果与边界（2027-01-02）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn 全套（10 套，CN + EN） | **665 PASS / 0 FAIL**：`verify_v134` 115/0、`full_trace` 70/0、`layer0_fix` 50/0、`pb_diag` 44/0、`raw18` 57/0、`single_pool_v1` 24/0、`state_machine` 80/0、R1 矩阵 0 FAIL、`v130_r3` 126/0、`wd_support` exit 0。见 [verify_v134_rerun.log](v1.3.4/evidence/verify_v134_rerun.log) |
| `sha256sum -c SHA256SUMS.txt` | **19 / 19 OK** |
| Hesperus 0.8.1 · CN 实际 ZIP（Boot#1 + Boot#2 同卡追加） | **PASS**：Session#1 `boot_id=0x017c767f`（90 块 / 337 条）；Boot#2 从闪存重新冷启动并挂载同一卡目录后追加至 **12,704 B**（136 块，2 sessions，Session#2 `boot_id=0x0166ea4f` 46 块 / 185 条），Boot#1 前缀字节完全一致；`bad_chunks=0 trailing=0 dropped=0 seq_gaps=0 r3_trips=0 L0!=L1=0`；回放半按快门 `+244.0641 s` `L0[00]=0x00` → `+244.1091 s` 回写 `0xBF`，`comb/de0` 270 ms 后恢复。见 [cn_multiboot_trace.txt](v1.3.4/evidence/cn_multiboot_trace.txt) |
| Hesperus 0.8.1 · EN 实际 ZIP | **PASS**：`S9TRACE.BIN` 5,120 B（51 块，218 条，1 session，`build=0x01340102`），`dropped=0`。见 [en_boot1_trace.txt](v1.3.4/evidence/en_boot1_trace.txt) |
| Layer0 审计（CN / EN 多处采样） | 全部 `L0==L1 True`、`diffs=[]`、`L0[09]=0xFB`、`L0[0A]=0xFF`、`P07=0x2A1303E2` |
| **真机状态** | **v1.3.4 无真机刷入记录**。四项修复的直接依据是 **v1.3.3 真机**回传的 `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN`（根因分析见 [docs/23](../docs/23_PB_HALFSHUTTER_L0B0_ROOT_CAUSE.md)，代码复核见 [docs/24](../docs/24_C7_FULL_TRACE_CODE_REVIEW.md)）。v1.3.3 真机上「回放后半按快门永久黑屏」已不再复现，切模期间约 0.6–0.9 秒的原厂黑场仍存在（原厂关回放解码器再重启传感器所需，非故障）。**v1.3.4 不把仿真通过说成真机已验收** |
| 长时间睡眠/唤醒浸泡、录制并发、完整编码矩阵 | **尚未验收**（Hesperus 不编码视频） |

## 当前版本画面（Hesperus 0.8.1 仿真，非实机拍摄）

| 中文包 · 运行画面（顶栏 `S9 1.3.4`） | English pack · runtime screen |
| :---: | :---: |
| ![v1.3.4 中文运行画面](previews/v134_hesperus_menu_zh.png) | ![v1.3.4 English runtime screen](previews/v134_hesperus_menu_en.png) |

![v1.3.4 中文包回放画面](previews/v134_hesperus_playback_zh.png)

v1.3.2 / v1.3.1 的历史仿真截图与宣传图仍保留在 `previews/`（`v132_*.png`、`v131_*.png`、`promo_v131_*.png`），不代表当前版本。

## 包内文件（CN / EN 各 8 个，全部复制到 SD 卡根目录）

| 文件 | 作用 |
| --- | --- |
| `S9AUTO.BIN` | SD 自启加载器与单池发布（`0x300000`），**新增 DMA 前兜底摘钩**，SHA-256 `2ab2b9d35e05e596693a164bbed6f5deeca18f6bad371383bcd994ed5f53a7dd`，1,848 B |
| `S9CORE.BIN` | 中文或英文 OSD 核心：SINGLE_POOL 布局、5 栏界面、R1 行表、R3V2.2 状态机/看门狗、Layer0 配对恢复、全量追踪记录器、关机自动摘钩、运行态清零、顶栏 `S9 1.3.4` |
| `S9MOD.PKG` | ProRes / All-Intra 格式包，115,336 B，SHA-256 `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`（CN/EN 一致，与 v1.3.2 相同） |
| `S9MOD.CFG` | 调制/日志/热键配置；包内为 `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d`（`mode=0, mask=0, ext=0xB0`，唤醒 `2×Q`） |
| `S9FONT.BIN` | 外置 OSD 字库 `S9F1`，20,088 B，`ee72c799b5e25b86f0e9169e95160292ecfec36c862549fbc5b1159d3bc28f5e` |
| `S9GYRA.BIN` | 陀螺仪记录固件模块（1,396 B） |
| `S9GYRO.CFG` | 陀螺仪模式（116 B，默认 `MODE=UNIV`；`MODE=OFF` 关闭） |
| `S9GYRO.DAT` | 陀螺仪记录数据/元数据（352,768 B） |

## 部署、抓取现场与回滚

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`../01_state8_base/`](../01_state8_base/README.md) 或 [`../S9_一键刷入工具.bat`](../S9_一键刷入工具.bat)；Android 见 [`../05_android_base_flasher/`](../05_android_base_flasher/README.md)）。需要全功能 TYPE-C 或 USB 3.0 接口与数据线。
2. 备份并移除旧调制文件；旧 `S9LOG.BIN` / `S9TRACE.BIN` / `S9LOG_PREV.BIN` 先移出卡根留档。**任选一个**语言包：`v1.3.4/S9_0210_1.3.4_CN.zip` 或 `S9_0210_1.3.4_EN.zip`，把 8 个文件全部解压到卡根。不要混拷 CN/EN、旧版或独立自启包。
3. 核对卡根 `S9CORE.BIN`：CN 58,524 B `16b09b20…e4f75b37b`；EN 58,568 B `8737a0ca…79fc9e14a5`；`S9AUTO.BIN` 1,848 B `2ab2b9d3…f53a7dd`。拔 USB → 关机 → **拆电池断电至少 30 秒** → 装回正常开机。
4. 稳定后双击 **`2×Q`** 唤醒 OBS；顶栏应为 `S9 1.3.4`。按平时最容易出问题的顺序使用（多次睡眠/唤醒、暖开机不拆电池、OBS 开关后半按快门、回放中直接半按快门，含不唤醒 OBS 的对照），**轮次之间不要删 `S9TRACE.BIN`**。
5. **故障发生时**：停在故障画面别碰按键，**等 5～6 秒**让心跳与非取景空闲落盘；可按一下 `DISP` 触发手动快照再等 ≥2 秒，然后正常关机。**不要立刻拔电池，下次开机也不要删 `S9TRACE.BIN`**。取卡回传 `S9TRACE.BIN` + `S9LOG.BIN`（有 `S9LOG_PREV.BIN` 一并带上），注明第几次启动、操作步骤与现象。
6. **解码**：`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`。按 `boot_id` 分 Session 输出并汇总计数；正常文件应为 `bad_chunks=0 trailing_partial_bytes=0 max_dropped=0`。
7. **ProRes LT**：「画质解锁」同时开启 `PRORES与ALL-I菜单解锁` 与 `PRORES LT 解锁`（半按快门提交）→ 原厂 `Rec. File Format → ProRes LT` 选画幅。**ProRes LT 与 ProRes RAW 互斥**；启用 `6K 2.37:1 (S2)` / `4.6K 6:5 (S21)` 前先切回 `MOV` 并关闭 `ProRes LT`。
8. **回滚**：删除卡根 8 个文件 → 拆电池 30 秒 → 正常开机；或整套换回已验证的旧版 8 文件（禁止混搭）。彻底卸载 Flash State 8 用 PC 工具菜单 `[6]`。

> **排障**：若无法唤醒，先移除卡根 8 个调制文件并断电回滚；仍异常则相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、拨盘切到视频 M 档再开机。

## 已知边界（摘要，完整见发布说明）

- **v1.3.4 只在离线与 Hesperus 验证过**；四项修复的依据是 v1.3.3 真机日志，不等于 v1.3.4 已真机验收。切模期间约 0.6–0.9 秒的原厂黑场属于原厂行为。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定；不含被否决的 5KPROBE 或 R7 实验。**ProRes RAW 机内回放不支持**，RAW 为实验路径。
- R3 `tick` 是 worker 节拍非墙钟毫秒；`state` 是采样镜像；部分状态位、CRC/滚动校验与多控制器锁未实现。
- 仅 **DC-S9 / FW 0210**；RAM-only；EEPROM 禁区 `0x10F810000..0x10F9163FF`；不覆写原厂 wrapper 控制块 `0x11E5AAA00`。不要绕过 S9CORE 的重叠/范围护栏。

## 版本总索引与历史归档（只读保留，不作当前下载入口）

| 版本 | 仓库位置 / ZIP | GitHub Release | 定位 |
| --- | --- | --- | --- |
| **`v1.3.4`（当前）** | [`v1.3.4/`](v1.3.4/README_1.3.4.md) · [CN](v1.3.4/S9_0210_1.3.4_CN.zip) / [EN](v1.3.4/S9_0210_1.3.4_EN.zip) | [Release v1.3.4](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.4) | `WARMUNHOOK_L0B0`（c1_warmunhook_l0b0）：关机/DMA 前自动摘钩、修正 `L0[00]` 防护门控、运行态清零、`S9LOG_PREV` 保护；离线 665/0 与 Hesperus 验证 |
| `v1.3.2` | [`v1.3.2/`](v1.3.2/README_1.3.2.md) · [CN](v1.3.2/S9_0210_1.3.2_CN.zip) / [EN](v1.3.2/S9_0210_1.3.2_EN.zip) | [Release v1.3.2](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.2) | `FULL_TRACE`（c7_full_trace），Layer0 修复 + 跨启动全量 `S9TRACE.BIN`；离线与 Hesperus 验证 |
| `v1.3.1` | [`v1.3.1/`](v1.3.1/README_1.3.1.md) · [CN](v1.3.1/S9_0210_1.3.1_CN.zip) / [EN](v1.3.1/S9_0210_1.3.1_EN.zip) | [Release v1.3.1](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.1) | SINGLE_POOL_V1 rev2 行为基线 + 中文 OBS + `S9 1.3.1` |
| `v1.3.0` | [`v1.3.0/`](v1.3.0/README_1.3.0.md) · [CN](v1.3.0/S9_0210_1.3.0_CN.zip) / [EN](v1.3.0/S9_0210_1.3.0_EN.zip) | [Release v1.3.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.0) | R1 菜单排序、R2 真重复清理、R3V2.2 稳定性（`c5_r3v22`） |
| T2R6 实验基线 | [`experimental/test2r6/`](experimental/test2r6/README.md) | 随 v1.3.0 源码历史 | `1.2.5test` 冻结基线，v1.3.0 的前身 |
| `v1.1.0` | [CN](S9_0210_1.1.0_CN.zip) / [EN](S9_0210_1.1.0_EN.zip) · [发布说明](RELEASE_NOTES_1.1.0.md) | [Release v1.1.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.1.0) | 合入 PR #8/#9/#11/#12：5 档 LT + 原厂磁贴 UI + `apcs` + ARRI VA + `UNIV` + `S9AUTO` v3 |
| `v1.0.9` | [CN](S9_0210_1.0.9_CN.zip) / [EN](S9_0210_1.0.9_EN.zip) · [发布说明](RELEASE_NOTES_1.0.9.md) | [Release v1.0.9](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.9) | 历史 7 文件归档；不含 ProRes LT、ARRI VA 与 `UNIV` |
| `v1.0.6` | [CN](S9_0210_1.0.6_CN.zip) / [EN](S9_0210_1.0.6_EN.zip) · [发布说明](RELEASE_NOTES_1.0.6.md) | [Release v1.0.6](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.6) | 含 `0x0118/0x011B` NTSC 起录修复 |
| `v1.0.5` | [CN](S9_0210_1.0.5_CN.zip) / [EN](S9_0210_1.0.5_EN.zip) · [发布说明](RELEASE_NOTES_1.0.5.md) | [Release v1.0.5](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.5) | 唤醒热路径优化与快门上限工作 |
| `v1.0.3` | [CN](S9_0210_1.0.3_CN.zip) / [EN](S9_0210_1.0.3_EN.zip) · [发布说明](RELEASE_NOTES_1.0.3.md) | [Release v1.0.3](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.3) | 17 点位电子快门 `1/16000s` 解锁 |
| `v1.0.1` | [CN](S9_0210_1.0.1_CN.zip) / [EN](S9_0210_1.0.1_EN.zip) · [发布说明](RELEASE_NOTES_1.0.1.md) | [Release v1.0.1](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.1) | 首个正式 1.0.x 双语版（由公测 1.0 迭代） |
| `v1.0-beta` | [CN](S9_0210_STABLE_1.0_BETA_CN.zip) / [EN](S9_0210_STABLE_1.0_BETA_EN.zip) · [发布说明](RELEASE_NOTES_STABLE_1.0_BETA.md) | [Release v1.0-beta](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0-beta) | 稳定版公测 1.0；更早的 RC27/31/37 归档仍在仓库根目录保留 |
| 历史源码与工具 | [`warmboot/`](warmboot/README.md) · [`prores_fullheight/`](prores_fullheight/README.md) · [decode_s9log.py](decode_s9log.py) | — | PR #8/#9 历史源码；旧 `S9LOG.BIN` 解码工具 |

历史图片、旧发布说明与旧压缩包保持原样仅作溯源；旧文档中的“最新正式版 / 最新稳定版 / 仅仿真验证候选”等表述均为当时状态，不代表当前版本。

---

## English (brief)

**Current release: `v1.3.4` (`WARMUNHOOK_L0B0` / c1_warmunhook_l0b0)**. Based on v1.3.3 real-camera logs it adds automatic hook removal on shutdown plus a fallback unhook in `S9AUTO` before the DMA path (fixes warm-boot key reboot), corrects the gating of the `L0[00]` black-screen guard, clears all non-persisted runtime state at boot, and protects `S9LOG_PREV.BIN`. It keeps the Layer0 deterministic repairs and the append-only cross-boot forensic log at `A:\S9TRACE.BIN`. Downloads: [CN `S9_0210_1.3.4_CN.zip`](v1.3.4/S9_0210_1.3.4_CN.zip) (`84,152 B`) · [EN `S9_0210_1.3.4_EN.zip`](v1.3.4/S9_0210_1.3.4_EN.zip) (`84,266 B`). Full notes: **[v1.3.4 README](v1.3.4/README_1.3.4.md)** · [Release v1.3.4](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.4) · [root English README](../README_EN.md).

- **Verification**: offline Unicorn **665 PASS / 0 FAIL** (10 suites); Hesperus 0.8.1 CN two-boot pure append (`12,704 B`, 136 chunks, 2 sessions, 0 dropped, `L0!=L1=0`) and EN PASS (`5,120 B`, 51 chunks, 218 records); `sha256sum -c` 19/19. Layer0 audits report `L0==L1`, `09=0xFB`, `0A=0xFF`, `P07=0x2A1303E2`.
- **Hardware truth**: v1.3.4 itself has no recorded real-camera flash; its fixes are based on v1.3.3 real-camera `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN`. On v1.3.3 hardware the permanent playback → half-shutter black screen no longer reproduced; the stock ~0.6–0.9 s black frame while switching modes remains and is not a fault. v1.3.4 does **not** claim hardware acceptance. Hesperus does not encode video.
- **Boundaries**: plain ProRes 422 5.7K 30p unavailable; ProRes RAW in-camera playback unsupported; LT and RAW mutually exclusive; DC-S9 FW 0210 only, RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`.
- **Deploy & capture**: State 8 base on FW 0210 → choose one language ZIP → copy all 8 files to card root → pull battery 30 s → boot (`2×Q` wakes OBS). On a black screen or wake failure, wait 5–6 s untouched (optionally press `DISP` once, then wait ≥2 s) before normal power-off; do not delete `S9TRACE.BIN` before rebooting. Rollback: delete the eight files and power-cycle.
- **Releases and archives**: every version from `v1.0-beta` through `v1.3.4` is published on **[GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)**; earlier directories stay as read-only history.
