# v1.4.0 · 系统化重构与切换 / 恢复修复（CN / EN 候选包）

2027-01-02｜DC-S9 · FW 0210｜**仿真验证候选包，真机回归待测**。本版独立于 v1.3.x 的旧发布树，保留后者作历史归档。沿用默认 `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`，CN / EN 各自是完整的 8 文件 SD 包。

**重点：** 统一并加强跨启/卡死后的恢复路径；修复暖启与运行态残留、快照新鲜度及视频模式切换的回滚和同载体等待。**不承诺恢复任意软件坏态**，未重新完成实机稳定性与编码验收。

## 项目构想与这次更新

**Latent Venus（潜影）** 是对 LUMIX DC-S9（FW 0210）/ Venus Engine 的固件研究：能力已经在相机内部，我们研究原厂如何工作，让值得保留的能力有可进入、可理解、可回退的入口。这个包不只是多一套菜单：对拍摄者，它把画质、监看、取景与后期选项聚在一起；对研究者，它把每次调试留下的状态变成下一次能解读的日志。**我们做的是把能力变成可使用的工具，同时把已经知道与仍需实测的地方写明白。**

v1.4.0 的中心工作是把切换与恢复这一层做扎实。冷、暖启只清理允许重置的现场，保留合法持久化字段与运行参数；只读钩子检查不再顺便改配置；共享快照有过期的门控。模式切换先查真实载体与原厂状态，忙碌时等一下，失败时回滚档位、scratch 与视频设置；恢复原厂不依赖「逻辑模式还开着」，也继续寻找上次留下的载体补丁。新版 `S9AUTO.BIN` 在 DMA 前恢复按键扫描及两个视频载体钩子，和本版 CORE 配套。实际改动范围、逐项检查及仿真与真机边界见下方验证记录；旧版真机证据不自动转移给新版。

## v1.4.0 更新重点与现有功能

- **跨越冷/暖启的状态与观测。** `M3_AREA` 在版本校验之后分层清理，不再旧状态与当前阶段混读。`SS_VALID` 门控协调日志、核心与守护；范围结束、睡眠后失效。挂载检查有独立只读路径，让「看到的状态」和「正在改的状态」分开。
- **从切换到恢复都有退路。** 同一载体等待 `UI_MODE_BUSY` 收敛，拒绝主流程忙碌时抢写；应用失败原子回退。恢复全部时会清理残余载体、撤掉外层钩子、保存一致的原厂选择，即使此前已无 `active_mode_id` 仍有恢复路径。
- **预清理覆盖完整启动链。** `S9AUTO.BIN` 保留关机摘钩和按键路径的 DMA 前兜底，并覆盖 `SET_QUAL / GET_QUAL_MIRROR` 三站点；原厂数据优先从载体读回，不把内存里为零的值误认为原厂成功还原。
- **保留全天候现场观测。** `A:\S9TRACE.BIN` 追加会话记录启动、按键、OBS 开窗、取景及画面层变化，2 KB `S9LOG.BIN` 黑匣子与上一轮日志保护继续保留。双环、增强快照及解码器用于解释何时丢事件、哪些层状态对不上。
- **继续保留 OSD 与介质基础。** `2×Q` 五栏 CN/EN 界面、外置 `S9FONT.BIN`、`SINGLE_POOL_V1` 镜头冷开与 AF 共享池修复、R3V2.2 失败后停止重复唤醒但保留原厂打开路径。SD 自启、持久化底座和 PC/Android 工具分别维护，新 OSD 不重刷底座。
- **保留画质与后期研究入口。** ProRes LT 五档满高 `6K/6:5/C4K/4:3/UHD`（原厂磁贴、帧率 HUD 和 `apcs` 回放），ProRes RAW 菜单实验（与 LT 互斥，无机内回放），ARRI LogC3 实时 Log View Assist 与回放标记 `0x89`，三轴 `UNIV` 陀螺仪 / IBIS 数据（MOV / MP4 / Lite 等格式、画幅与裁切条件按原版），100/120p、UHS-I SDR104、`1/16000s`、T43 与 14-bit 静态读出等继承项目。**继承的入口、已有实拍记录以及本轮新 CORE 的重新验收是三件不同的事**；常规 ProRes 422 5.7K 30p 的未解问题仍在，实验 S&Q、RAW 与长稳不作全模式通用保证。

以上功能在包内分别对应入口；具体隐藏规格和适用条件由下方安装、附包说明与历史实验记录共同约束。项目要解决的是能力发现与可回退，而不是把每项雄心都写成已完成。

## 下载与校验
| 文件 | 大小 / 构建标记 | SHA-256 |
| --- | --- | --- |
| [中文 SD 包](S9_0210_1.4.0_CN.zip) | 87,930 B · 8 文件 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` |
| [English SD pack](S9_0210_1.4.0_EN.zip) | 88,086 B · 8 files | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| `S9CORE.BIN`（CN） | 57,988 B · tag `0x01400101` | `a5b9d349963a169507f5585e3144565f2cd8c320630023d98368e3a58c6ec414` |
| `S9CORE.BIN`（EN） | 58,032 B · tag `0x01400102` | `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| `S9AUTO.BIN`（双语共用） | 1,912 B · 三站点预清理 | `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` |
| [日志解码器](decode_full_trace.py) | 35,386 B | `8b099b6a7a60aa79ecb4469857c7b0a73cbfb8742d5f9722e530873ea2c04b6f` |
| [校验列表](SHA256SUMS.txt) · [构建清单](v140_manifest.json) | 19 项（含解码器、双 ZIP 与解包文件） | 构建时自校验 19/19 |

在发布目录运行 `sha256sum -c SHA256SUMS.txt`（Windows Git Bash）可核对解包文件、两个 ZIP 与解码器。列表不包含自身或发布说明。`unpacked_CN/`、`unpacked_EN/` 是解包副本，**部署任选其中唯一一套 8 文件**。

## 这版改了什么

- **跨启状态与快照分层。** `M3_AREA` 冷启 / 暖启走统一清理路径，只保留版本允许的持久化、硬件启动手势、worker 优先级和入口计数等字段；历史头须先通过 `M3_MAGIC_V14` 校验再调整入口计数，保护合法的 `KIND=3` 入口。`SS_VALID` 四位新鲜度门控协调核心、守护、日志与全量层镜像采样，普通拍复用已采样数据，路径结束或睡眠时失效，避免输出不一致或过期的状态快照。
- **清理与验证不再互相污染。** `__hook_verify` 只读检查 `OWN_INSTALLED / STOCK / CROSS_S9A2 / FOREIGN`；独立暖启测试覆盖池内残钩、暖启回收和守卫。只读 `L0/L1` 复核继续保留；恢复过程拒绝把 hooks 与状态配置拆散提交。
- **视频模式切换 / 恢复。** 原子回滚覆盖旧档、scratch 和载体恢复；忙碌时拒绝载体应用与切换；同载体修改先等待提交及异步状态收敛。`RESTORE_ALL` 即使 `active_mode_id=0` 也继续扫描遗留的载体补丁，并统一恢复配置、载体与外层钩子。保留真实出厂值读取和失败路径的恢复证据，不把“已清状态”当作“已写回代码”。
- **`S9AUTO.BIN` 三站点预清理。** 在 DMA 拷贝前同时还原按键扫描钩子与 `SET_QUAL`、`GET_QUAL_MIRROR` 两个视频载体钩子；旧版 v1.3.4 只覆盖按键路径，本版与新 CORE 配套，勿与旧版混用。
- **统一构建与交付。** 冻结上游资产经 5/5 校验，CN 与 EN 独立产出；CORE 均比 v1.3.4 小 536 B（软上限 60,000 B，余量 2,012 / 1,968 B）。包内保留 `S9TRACE.BIN` 现场日志、日志解码器及既有菜单 / 画质实验入口；**历史能力的真机证据不转移给 v1.4.0**。新增模式的完整编码、NLE 与长稳均未验证。

完整细节见 [v1.4.0 重构与验证记录](source_docs/docs/25_V140_REFACTOR.md)。该公开副本对本地路径作脱敏，构建、运行和校验件保持原样。

## 验证结果与边界

| 项目 | 已取得的证据 |
| --- | --- |
| 离线 Unicorn 全套 | **14/14 套件，808 PASS / 0 FAIL**，包括 139 项 v1.4.0 核心 / 快照、58 项池清理、32 项只读钩子校验、52 项模式切换与恢复、12 项加载预算；见 [机器可读报告](evidence/verify_report.json) 与 [汇总](evidence/verify_all_summary.txt) |
| 成品校验 | 两次 ZIP 自检通过，19 个清单项匹配，各 ZIP 的 8 个文件与对应 `unpacked_*` 和 CORE 构建输出逐字节一致 |
| Hesperus v0.8.1 · CN | 加载实际成品 ZIP：两次冷启的会话记录追加增长、视频模式连续切换、原厂恢复与卡死次态恢复 PASS；CN `S9TRACE.BIN` 8,240 → 12,704 B（89 → 135 块），旧前缀保留；见 [仿真审计](evidence/HESPERUS_V140_AUDIT.json)、[CN 会话解码](evidence/cn_boot1_trace.txt) |
| Hesperus v0.8.1 · EN | 实际英文 ZIP 冷启 / OBS / 返回流程通过；4,448 B、46 块、186 条、1 个会话；不把英文流程概括成与 CN 同样的压力回归；见 [英文解码](evidence/en_boot1_trace.txt) |
| 仿真文件与画面 | 前后仿真 Flash 镜像 SHA-256 同为 `a6527773b12b928e1eb25066f3915a40607f729263c3672d3cd1682537441f43`。保存的中英文菜单与返回取景截图来自 Hesperus 英文 / 中文运行；原会话记录见 [CN 运行日志](evidence/cn_b1_closed.log)、[EN 运行日志](evidence/en_b1_closed.log)。图片为仿真记录，不是实机拍摄 |
| 日志归档边界 | CN Boot#2 保留旧日志的 DRAM 缓冲与 Boot#1 `S9LOG.BIN` 一致；4 GiB FAT32 仿真相卡拒绝写 `S9LOG_PREV.BIN`（10.3 非 8.3 文件名），因此不把它写成该仿真文件已落盘，也未在本组仿真中重新证明所有故障计数均为零 |
| **真机状态** | **本目录保留了 v1.4.0 公开时候的候选验证记录，下面转述维护者最新报告，两者分开。** 维护者确认已实测 R3V2.2 熔断后 fail-open 的观察与 AF 单池冷开修复；回放半按黑屏有独立的实机复现和修复记录。没有为每条恢复路径、全部拍摄规格与两种语言再补一组逐步硬件证据；长时间开关／休眠、编码和 NLE 兼容仍按方法边界评估。 |


---

# v1.4.0 · Systematic refactor and switch/recovery fixes (English SD pack)

2027-01-02 · DC-S9 / **FW 0210** · **Simulation-tested candidate; real-camera regression pending.** This release is decoupled from the v1.3.x archive tree. The 8-file English pack uses the shared `S9AUTO.BIN` and `S9MOD.PKG` from the same v1.4.0 build, with its own English `S9CORE.BIN`, `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`.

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

**Real-camera regression for this build is not archived and remains pending.** Hesperus does not encode video; check parallel OBS/playback/recording and the intended recovery states separately on hardware.

## Deploy, capture and roll back

1. Confirm the camera is FW 0210 on the working State 8 base. Back up the card. Move old OSD files and existing trace archives off the SD root. Do not mix language packs or old and new loaders.
2. Unzip this single archive. Copy **all eight files** into the **SD card root**: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`. Verify the English CORE size and SHA-256. Retain only the eight runtime files on the card, not the unpacked directory or the documentation.
3. Remove USB power/data, switch off the camera, remove the battery for at least 30 seconds, replace it and boot normally. Double-press `2×Q` for OBS, starting with the defaults. Leave sufficient time between steps and record the action sequence.
4. On a fault, preserve the on-card logs: wait 5–6 seconds untouched on the failed view or press `DISP` once and wait at least two seconds, then use normal power-off. Copy `S9TRACE.BIN`, `S9LOG.BIN` and `S9LOG_PREV.BIN` when present; don't delete the trace between tests.
5. Decode with `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` (the same tool reads legacy `S9LOG.BIN`). Review each session's build, action records and `bad_chunks / trailing_partial_bytes / max_dropped`. A growing file alone is not sufficient.
6. To roll back, remove the eight mod files from the SD root, disconnect and remove the battery for at least 30 seconds, then boot. To reinstate prior OSD behavior, use a complete older 8-file set; never mix versions. This OSD pack does not flash or uninstall State 8 by itself. Restoring the base is a separate documented process. Material in `source_docs/` and `evidence/` is documentation, not card input.

The CN/EN language labels in [the full notes](README_1.4.0.md) or the [main English overview](../../README_EN.md) explain the broader release and archive. Do not infer strong EN stress coverage from the CN records; see the linked language-specific evidence.


---

## 双语仿真预览（非实机拍摄）

| 中文：菜单 | English：菜单 |
| :---: | :---: |
| ![v1.4.0 中文菜单仿真](evidence/v140_hesperus_menu_cn.png) | ![v1.4.0 English menu simulation](evidence/v140_hesperus_menu_en.png) |

| 中文：返回取景 | English: back to viewfinder |
| :---: | :---: |
| ![v1.4.0 中文返回取景仿真](evidence/v140_hesperus_hud_cn.png) | ![v1.4.0 English HUD simulation](evidence/v140_hesperus_hud_en.png) |

## 安装、回滚与日志解码（FW 0210）

1. 先确认相机固件是 **FW 0210**，底座是 **State 8**。已有底座无需随 OSD 包重刷。备份卡根已有内容；把旧调制文件和旧日志移出卡根，勿直接覆盖旧日志。
2. 从 **CN 或 EN ZIP 任选一个**，把完整 8 文件放 SD 卡根：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9MOD.PKG`、`S9MOD.CFG`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`。核对 `S9CORE.BIN` 的大小和哈希与所选语言一致；不要混语言，不要把本版 `S9CORE` 与旧版 `S9AUTO` 搭用。
3. 拔数据线，关机并拆电池断电至少 30 秒，再装回正常开机。系统稳定后双击 `2×Q` 可唤出 OBS。首次使用选 `mode=0` 等默认配置，按需测试，从压力操作中区分原版行为与有问题的状态。
4. 若出现异常：停止操作，保留故障现场并等待 5–6 秒，也可按一次 `DISP` 后等待至少 2 秒，再正常关机；取卡保留 `S9TRACE.BIN`、`S9LOG.BIN` 与 `S9LOG_PREV.BIN` 并记录启动次数、操作顺序。**新候选的真实硬件回归尚未归档**。
5. 独立解码：`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`；旧 `S9LOG.BIN` 同样可送入当前解码器。检查会话中的 `build`、事件和汇总字段 `bad_chunks / trailing_partial_bytes / max_dropped`，分启动结果不能只凭「文件变大」判断。
6. **回滚：** 移除卡根新增或替换的八个文件，拆电池断电 30 秒，再开机；需要旧 OSD 行为时整套恢复 [v1.3.4](../v1.3.4/README_1.3.4.md) 的八文件，禁止跨版本混搭。State 8 清理属于底座操作，不是删除 OSD 文件就能自动完成的步骤。部署与恢复的更多细节见 [中文总览](../../README.md)。

## 版本、兼容性与证据来源

[返回版本索引](../../README.md) · [English root](../../README_EN.md) · [完整 GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)

本 OSD 包的调制路径只修改 RAM，不写 Flash/eMMC/EEPROM；不自行刷写或卸载 State 8。约束和验证事实见[重构记录](source_docs/docs/25_V140_REFACTOR.md)。上游模块来自已有 v1.3.x 发布基线及其[项目致谢](../../README.md)。仿真日志对工作机目录脱敏，序列化 JSON 保留字段与值，不提供可执行的下载路径。
