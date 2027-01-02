# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包

> **当前发布：`v1.3.2`（`FULL_TRACE` / c7_full_trace）** — 继承 c6_layer0_fix 的 Layer0 确定性修复，新增跨开关机追加的全量现场黑盒日志 `A:\S9TRACE.BIN`，同时保留原有 2 KB `S9LOG.BIN`。CN / EN 各一个 8 文件 SD 卡包，100% RAM-only。
> 当前请使用 [`v1.3.2/`](v1.3.2/README_1.3.2.md)；[`v1.3.1/`](v1.3.1/README_1.3.1.md)、[`v1.3.0/`](v1.3.0/README_1.3.0.md)、`experimental/test2r6/` 及更早版本只作历史归档。各版本 GitHub Release（含对应 CN/EN ZIP、校验清单与原始发布说明）统一见 **[wlxz-v/latent-venus Releases](https://github.com/wlxz-v/latent-venus/releases)**。

![v1.3.2 中文包 Hesperus 运行画面](previews/v132_hesperus_menu_zh.png)

| 项目 | 内容 |
| --- | --- |
| 当前版本 | **`v1.3.2`**（`c7_full_trace` / `FULL_TRACE`），CN / EN 各一个 8 文件 SD 卡包，100% RAM-only |
| 当前下载 | 中文 [`S9_0210_1.3.2_CN.zip`](v1.3.2/S9_0210_1.3.2_CN.zip)（`83,195 B`，ZIP SHA-256 `3a296e40a2457973eb529406d82b17e4b6fd77357e8dfb5156594c2b64725b91`）· English [`S9_0210_1.3.2_EN.zip`](v1.3.2/S9_0210_1.3.2_EN.zip)（`83,302 B`，ZIP SHA-256 `bbd24163cb22f4e27cbf1c16d8a8e87c50ce7def03e05b710e8e242aa7d91223`） |
| 核心校验 | CN `S9CORE.BIN` `56,944 B` / `233ec1c68211cd681d040f516c1c6a9642c78c31f0f839cd0098f4fd678b9acd`；EN `S9CORE.BIN` `56,988 B` / `999b7b298286985df5d85e3d7f017aa20163fbd9c29f3c5e72134197331bd9dc` |
| 完整说明 | [v1.3.2 发布说明 / 校验 / 证据 / 边界](v1.3.2/README_1.3.2.md) · [GitHub Release v1.3.2](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.2) |
| 校验与清单 | [SHA256SUMS.txt](v1.3.2/SHA256SUMS.txt)（19 项，含日志解码器）· [v132_manifest.json](v1.3.2/v132_manifest.json) · [v132_evidence_summary.json](v1.3.2/evidence/v132_evidence_summary.json) |
| 日志解码器 | [decode_full_trace.py](v1.3.2/decode_full_trace.py)：兼容新 `S9TRACE.BIN`（`S9T1`）与旧 `S9LOG.BIN`；`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` |
| 上层总览 | [中文根 README](../README.md) · [English root README](../README_EN.md) |

## 当前版本 `v1.3.2` 改变了什么

| 项目 | 结果 |
| --- | --- |
| **全量现场日志 `A:\S9TRACE.BIN`** | 按键路径专用无锁 SPSC KeyHook 环（`0x60..0x65` 六类事件）+ 主环（`M3+0x3200`），独立溢出计数。记录完整启动链、唤醒/OBS 开关全链路、Layer0 恢复明细、5 秒 `WORKER_HB` 心跳，以及 6 条一组的增强快照 `SNAP 0x90..0x95`（`C512`、`UI_MODE_BUSY`、AVIO 静音状态、平面/AC/ISP 状态、全部 21 路 L0 + 关键 L1 镜像和 21 位 `L0 != L1` 掩码、GFX 摘要），每条带 `cntvct_el0` 单调时间戳。 |
| **跨启动追加，不截断旧日志** | 通过原生 `__tfc_write`（`CARD_APPEND 0x11CB24620`）写入 `S9T1` 块（32 B 头 + 最多 128×16 B 记录）；卡上已有 `S9T1` 文件只追加；异常时先 READ 探测文件头再决定是否写入；每次启动分配新 `boot_id`，解码器按 Session 分段。 |
| **落盘策略** | 取景态按积压每 25 / 125 tick 写盘；非取景/黑屏静止 180 tick（约 2.6–3 秒）兜底落盘；录影（`REC==1`）中暂停、退出后补写；单次开机最多新写 4 MiB。 |
| **Layer0 确定性修复（继承自 c6_layer0_fix）** | 全部改用官方配对投票器 `0x11C759BF0`；关闭 OBS 时清 OBS 帧缓冲 → `LAYER_ENABLE(0,0)` → 恢复 `P07_ATTR9_VA 0x11E7F341C` 为原厂 `0x2A1303E2` → 只经配对入口恢复 `0x09(DBG)` / `0x0A(WGFX)` 并同时校验 L0/L1；平面结束改走官方队列 `P06_PLANE_END_QUEUE 0x11D354460(ch,0,0)`，按真实耗时等待 `HW_PLANE_RETRY_TICKS=32`（约 192 ms）；日志落盘增加常态取景门控。 |
| **继承 v1.3.1 / v1.3.0 / T2R6** | SINGLE_POOL_V1 冷开机 AF 单池修复与 CN 中文化；顶栏 `S9 1.3.2`；R1/R2/R3V2.2；ProRes LT 五档满高、ProRes RAW 解锁、`apcs` 回放放行、ARRI LogC3 Live View Assist、`UNIV` 陀螺仪/IBIS、HFR 100/120p、SDR104、`1/16000s` 电子快门、外置字库、T43 取景比例修复。 |

> 对比 v1.3.1 同语言 ZIP，8 个文件中仅 `S9CORE.BIN` 与随本构建重新生成的 `S9MOD.PKG`（115,336 B，`e88c21de…`，不再是 v1.3.1 的 115,344 B `cfd70eb4…`）发生变化；CN/EN 之间只有 `S9CORE.BIN` 不同。

## 当前验证结果与边界（2027-01-02）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn `verify_full_trace.py` | **70 PASS / 0 FAIL**（CN + EN）：静态地址审计、trace 零固件 RAM 写入、SPSC 环与连按测试、写异常读探测保护、录影延迟落盘、非取景 180 tick 兜底、4 MiB 上限、解码往返 |
| `sha256sum -c SHA256SUMS.txt` | **19 / 19 OK** |
| Hesperus 0.8.1 · CN 实际 ZIP（Boot#1 + Boot#2 同卡追加） | **PASS**：Boot#1 `S9TRACE.BIN` 9,984 B（90 块，1 session `0x0100cca0`，444 条，dropped=0）；Boot#2 从闪存重新冷启动并挂载同一卡目录后追加至 **15,216 B**（+5,232 B，135 块，2 sessions `0x0100cca0` / `0x0100ae7f`），Boot#1 前缀字节完全一致，`bad_chunks=0 trailing=0 dropped=0` |
| Hesperus 0.8.1 · EN 实际 ZIP | **PASS**：`S9TRACE.BIN` 6,032 B（49 块，1 session，`build=0x01320702`），`dropped=0` |
| Layer0 审计（CN / EN 多处采样） | 全部 `L0==L1 True`、`diffs=[]`、`L0[09]=0xFB`、`L0[0A]=0xFF`、`P07=0x2A1303E2` |
| **真机状态** | **v1.3.2 无真机刷入记录**。此前 **c6_layer0_fix** 上机日志确认 `mode=0, mask=0` 且 OBS 开/关与 Layer0 修复链干净，但回放 → 半按快门**仍复现黑屏**。v1.3.2 **不声称已治好黑屏**；它的价值是用一次刷卡连续拿到完整现场 `S9TRACE.BIN` |
| 长时间睡眠/唤醒浸泡、录制并发、完整编码矩阵 | **尚未验收**（Hesperus 不编码视频） |

## 当前版本画面（Hesperus 0.8.1 仿真，非实机拍摄）

| 中文包 · 运行画面（顶栏 `S9 1.3.2`） | English pack · runtime screen |
| :---: | :---: |
| ![v1.3.2 中文运行画面](previews/v132_hesperus_menu_zh.png) | ![v1.3.2 English runtime screen](previews/v132_hesperus_menu_en.png) |

v1.3.1 的历史仿真截图与宣传图仍保留在 `previews/`（`v131_*.png`、`promo_v131_*.png`）及 [v1.3.1 发布说明](v1.3.1/README_1.3.1.md) 中，不代表当前版本。

## 包内文件（CN / EN 各 8 个，全部复制到 SD 卡根目录）

| 文件 | 作用 |
| --- | --- |
| `S9AUTO.BIN` | SD 自启加载器与单池发布（`0x300000`），SHA-256 `91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318`，1,636 B |
| `S9CORE.BIN` | 中文或英文 OSD 核心：SINGLE_POOL 布局、5 栏界面、R1 行表、R3V2.2 状态机/看门狗、Layer0 配对恢复与全量追踪记录器、顶栏 `S9 1.3.2` |
| `S9MOD.PKG` | ProRes / All-Intra 格式包（本构建重新生成），115,336 B，SHA-256 `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`（CN/EN 一致） |
| `S9MOD.CFG` | 调制/日志/热键配置；包内为 `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d`（`mode=0, mask=0, ext=0xB0`，唤醒 `2×Q`） |
| `S9FONT.BIN` | 外置 OSD 字库 `S9F1`，20,088 B，`ee72c799b5e25b86f0e9169e95160292ecfec36c862549fbc5b1159d3bc28f5e` |
| `S9GYRA.BIN` | 陀螺仪记录固件模块（1,396 B） |
| `S9GYRO.CFG` | 陀螺仪模式（116 B，默认 `MODE=UNIV`；`MODE=OFF` 关闭） |
| `S9GYRO.DAT` | 陀螺仪记录数据/元数据（352,768 B） |

## 部署、抓取现场与回滚

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`../01_state8_base/`](../01_state8_base/README.md) 或 [`../S9_一键刷入工具.bat`](../S9_一键刷入工具.bat)；Android 见 [`../05_android_base_flasher/`](../05_android_base_flasher/README.md)）。需要全功能 TYPE-C 或 USB 3.0 接口与数据线。
2. 备份并移除旧调制文件；旧 `S9LOG.BIN` / `S9TRACE.BIN` / `S9LOG_PREV.BIN` 先移出卡根留档。**任选一个**语言包：`v1.3.2/S9_0210_1.3.2_CN.zip` 或 `S9_0210_1.3.2_EN.zip`，把 8 个文件全部解压到卡根。不要混拷 CN/EN、旧版或独立自启包。
3. 核对卡根 `S9CORE.BIN`：CN 56,944 B `233ec1c6…d678b9acd`；EN 56,988 B `999b7b29…131bd9dc`。拔 USB → 关机 → **拆电池断电至少 30 秒** → 装回正常开机。
4. 稳定后双击 **`2×Q`** 唤醒 OBS；顶栏应为 `S9 1.3.2`。按平时最容易出问题的顺序使用（多次睡眠/唤醒、OBS 开关后半按快门、回放中直接半按快门，含不唤醒 OBS 的对照），**轮次之间不要删 `S9TRACE.BIN`**。
5. **故障发生时**：停在故障画面别碰按键，**等 5～6 秒**让心跳与非取景空闲落盘；可按一下 `DISP` 触发手动快照再等 ≥2 秒，然后正常关机。**不要立刻拔电池，下次开机也不要删 `S9TRACE.BIN`**。取卡回传 `S9TRACE.BIN` + `S9LOG.BIN`（有 `S9LOG_PREV.BIN` 一并带上），注明第几次启动、操作步骤与现象。
6. **解码**：`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`。按 `boot_id` 分 Session 输出并汇总计数；正常文件应为 `bad_chunks=0 trailing_partial_bytes=0 max_dropped=0`。
7. **ProRes LT**：「画质解锁」同时开启 `PRORES与ALL-I菜单解锁` 与 `PRORES LT 解锁`（半按快门提交）→ 原厂 `Rec. File Format → ProRes LT` 选画幅。**ProRes LT 与 ProRes RAW 互斥**；启用 `6K 2.37:1 (S2)` / `4.6K 6:5 (S21)` 前先切回 `MOV` 并关闭 `ProRes LT`。
8. **回滚**：删除卡根 8 个文件 → 拆电池 30 秒 → 正常开机；或整套换回已验证的旧版 8 文件（禁止混搭）。彻底卸载 Flash State 8 用 PC 工具菜单 `[6]`。

> **排障**：若无法唤醒，先移除卡根 8 个调制文件并断电回滚；仍异常则相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、拨盘切到视频 M 档再开机。

## 已知边界（摘要，完整见发布说明）

- **v1.3.2 只在离线与 Hesperus 验证过**，真机黑屏根因仍未定位；`c6_layer0_fix` 的实机结果不能外推为 v1.3.2 已验证或已修好。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定；不含被否决的 5KPROBE 或 R7 实验。**ProRes RAW 机内回放不支持**，RAW 为实验路径。
- R3 `tick` 是 worker 节拍非墙钟毫秒；`state` 是采样镜像；部分状态位、CRC/滚动校验与多控制器锁未实现。
- 仅 **DC-S9 / FW 0210**；RAM-only；EEPROM 禁区 `0x10F810000..0x10F9163FF`；不覆写原厂 wrapper 控制块 `0x11E5AAA00`。不要绕过 S9CORE 的重叠/范围护栏。

## 版本总索引与历史归档（只读保留，不作当前下载入口）

| 版本 | 仓库位置 / ZIP | GitHub Release | 定位 |
| --- | --- | --- | --- |
| **`v1.3.2`（当前）** | [`v1.3.2/`](v1.3.2/README_1.3.2.md) · [CN](v1.3.2/S9_0210_1.3.2_CN.zip) / [EN](v1.3.2/S9_0210_1.3.2_EN.zip) | [Release v1.3.2](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.2) | `FULL_TRACE`（c7_full_trace），Layer0 修复 + 跨启动全量 `S9TRACE.BIN`；离线与 Hesperus 验证 |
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

**Current release: `v1.3.2` (`FULL_TRACE` / c7_full_trace)**. It keeps the Layer0 deterministic repairs inherited from c6_layer0_fix and adds an append-only cross-boot forensic log at `A:\S9TRACE.BIN` (decoded alongside `S9LOG.BIN` by `decode_full_trace.py`). Downloads: [CN `S9_0210_1.3.2_CN.zip`](v1.3.2/S9_0210_1.3.2_CN.zip) (`83,195 B`) · [EN `S9_0210_1.3.2_EN.zip`](v1.3.2/S9_0210_1.3.2_EN.zip) (`83,302 B`). Full notes: **[v1.3.2 README](v1.3.2/README_1.3.2.md)** · [Release v1.3.2](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.2) · [root English README](../README_EN.md).

- **Verification**: offline Unicorn 70 PASS / 0 FAIL; Hesperus 0.8.1 CN two-boot pure append (`9,984 B → 15,216 B`, 2 sessions, 0 dropped) and EN PASS (`6,032 B`, 49 chunks); `sha256sum -c` 19/19. Layer0 audits report `L0==L1`, `09=0xFB`, `0A=0xFF`, `P07=0x2A1303E2`.
- **Hardware truth**: v1.3.2 itself has no recorded real-camera flash. Earlier real-camera c6_layer0_fix logs (`mode=0, mask=0`) showed clean OBS open/close (`restore_err=0`) yet still reproduced playback → half-shutter black screen. v1.3.2 does **not** claim to cure it; it captures the full trace needed to find the cause. Hesperus does not encode video.
- **Boundaries**: plain ProRes 422 5.7K 30p unavailable; ProRes RAW in-camera playback unsupported; LT and RAW mutually exclusive; DC-S9 FW 0210 only, RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`.
- **Deploy & capture**: State 8 base on FW 0210 → choose one language ZIP → copy all 8 files to card root → pull battery 30 s → boot (`2×Q` wakes OBS). On a black screen or wake failure, wait 5–6 s untouched (optionally press `DISP` once, then wait ≥2 s) before normal power-off; do not delete `S9TRACE.BIN` before rebooting. Rollback: delete the eight files and power-cycle.
- **Releases and archives**: every version from `v1.0-beta` through `v1.3.2` is published on **[GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)** with its CN/EN ZIPs, checksums/manifests and original release notes. Older directories and root archives remain read-only for provenance.