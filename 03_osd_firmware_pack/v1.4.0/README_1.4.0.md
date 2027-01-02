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

---

<!-- V140-DEEP-DIVE-ZH:START -->

## 深度菜单百科：5 栏 OSD 与 24 项配置逐项详解（与根目录 README 同步）

## 5 栏 OSD 全景：24 个配置逐项说明

系统页「已加载配置数」明确显示 **24**（**视频 16 + 画质解锁 8**），底层 `S9MOD.PKG` 还包含 1 个不单独占行的隐藏合成档 `0x010C`。五栏标签依次为：**视频模式 · 画质解锁 · 陀螺仪 · 扩展设置 · 系统管理**。以下 ID、名称与规格均直接取自 v1.4.0 成品 `osd_ui_rc9.json` 与 `S9MOD.PKG`。

### 第 1 栏 · 视频模式（UNIV 全格式）——16 个自定义视频档

这一栏集中管理 16 个编码 / 画幅 / 帧率扩展档位，每页 6 行、分 3 页浏览，每行右侧有状态徽章，底部附参数说明。标题中的 **UNIV（全格式）** 指这一栏的模式都在全格式陀螺仪 / IBIS 数据记录的适配范围内（使用前关闭电子防抖 EIS 与 Live Cropping）。栏内另设「恢复完全原厂」动作，可一键关掉全部扩展功能并回到出厂默认。

| 菜单名称 | Profile ID | 分辨率与画幅 | 帧率范围 | 定位与画面特点 |
| --- | --- | --- | --- | --- |
| **6K 2.37:1 25p** | `0x0102` (S2) | `5952×2512` · 2.37:1 超宽银幕 | 24–30p（随系统频率自动选 6K24/25/30 载体） | 接近电影宽银幕的极宽视野，适合大场景风光、建筑与氛围镜头；横向视角拉满，纵向构图需要预留天地留白。与 ProRes LT 存在 ISP 站点冲突。 |
| **4.6K 6:5 30p** | `0x0115` (S21) | `4608×3840` · 6:5 近方形 | 24–30p | 大底高像素近方形读出，竖向信息充裕，为横竖双版本二次裁切、稳定后期留足余量；同样与 ProRes LT 的 ISP 站点冲突。 |
| **4K OG 4:2:2 50/60p** | `0x010E` (S14) | `3840×2160` · H.264 4:2:2 | 50 / 60p | 菜单标签保留内部 `OG` 代号，固件描述为 `3840×2160 H264 422`：相比 8-bit 420，4:2:2 色度采样在后期抠像、肤色过渡与 Log 调色时更耐折腾，兼顾 50/60p 流畅度。 |
| **4K 2.4:1 24-60p** | `0x0104` (S4，合并 S3) | `3840×1600` 或 `4096×1728` | 24–60p | 由 S3 / S4 合并而来的宽银幕档，支持 4K / C4K 宽度、48–60p（载波含 C4K60/50/48）以及 23.98/24/25/29.97p 低速帧率，标准 2.4:1 电影遮幅无需后期再加黑边。 |
| **4K 8:3 60p** | `0x0105` (S5) | `3840×1440` · 8:3（约 2.67:1） | 48–60p | 比 2.39:1 更扁的宽银幕比例，适合横向空间感极强的风光、运动跟拍与音乐现场横幅构图。 |
| **3K OG 2976 24-60p** | `0x0107` (S7) | `2976×1984` · 3:2 原生画幅 | 24–60p | 3:2 比例贴合全画幅传感器原生形状，单机横拍构图自然，后期可自由裁成 16:9 或竖幅。 |
| **3K OG 2880 24-60p** | `0x0106` (S6) | `2880×1920` · 3:2 画幅 | 24–60p | 略紧凑的 3:2 读出档，兼顾全画幅视角感与文件体积 / 带宽压力。 |
| **HFR 3K OG 2880 120p** | `0x0118` | `2880×1920` · 3:2 高帧率 | 100 / 120p（NTSC `0x0177` / PAL `0x00FB`） | 3K 3:2 画幅的高帧率版本，5 倍慢放（25p 时间线）依然有充裕解析力，适合人物动态、液体、运动镜头。 |
| **3K 5:2 24-60p** | `0x0109` (S9) | `2880×1152` · 5:2 超宽比 | 24–60p | 2.5:1 超宽画幅，比 16:9 多出一整条横向叙事空间，适合旅行短片与电影感空镜。 |
| **HFR 3K 5:2 120p** | `0x0119` | `2880×1152` · 5:2 高帧率 | 100 / 120p | 超宽银幕与 120fps 高帧率叠加，直接拍出宽画幅慢动作。 |
| **3K 3:1 24-60p** | `0x010A` (S10) | `2880×960` · 3:1 极宽比 | 24–60p | 极具风格化的 3 倍宽银幕比例，适合长条横向构图、多主体并排场景与创意分屏。 |
| **HFR 3K 3:1 120p** | `0x011A` | `2880×960` · 3:1 高帧率 | 100 / 120p | 3:1 极宽画幅的 100/120p 版本。 |
| **2.3K 6:5 24-60p** | `0x0116` (S22) | `2304×1920` · 6:5 | 24–60p | 6:5 方正比例的 60p 版本，兼顾竖向余量与更流畅的快门/运动表现。 |
| **HFR 2.3K 6:5 120p** | `0x011B` | `2304×1920` · 6:5 高帧率 | 100 / 120p | 6:5 近方形画幅慢动作，适合手持记录与人物特写升格。 |
| **2K OG 120p** | `0x0108` (S8) | `1920×1280` · 3:2 | 100 / 120p | 轻巧的 3:2 100/120p 高帧率档，传感器读取压力相对更小，适合日常升格素材。 |
| **1.5K 6:5 120p** | `0x0117` (S23) | `1536×1280` · 6:5 | 100 / 120p | 轻量 6:5 高帧率档，以较小的码率换取 120p 慢动作与更灵活的构图。 |

**这一栏背后的机制**：每种分辨率并非简单改菜单字串，而是绑定底层传感器 / ISP 载体（Carrier），切换时同步处理外层钩子、`SET_QUAL` / `GET_QUAL_MIRROR` 载体镜像与互斥关系。4 个独立 HFR 档与宽画幅档共用 UNIV 陀螺仪元数据，录制完成后可直接为 Gyroflow 等后期稳定流程提供数据条件。

### 第 2 栏 · 画质解锁（8 个独立档位 + 恢复完全原厂）

画质栏的 8 个档位不占用视频模式列表名额，主要扩展编码格式、传感器位深、色彩科学或快门上限。动作项 **恢复完全原厂（RESTORE ALL STOCK）** 会关闭全部扩展功能并恢复出厂设置。

#### 1. `0x000B` · ProRes与All-I菜单解锁（`PRORES & ALL-I MENU`）
原厂菜单隐藏的编码能力总开关，也是 ProRes 生态的底座档位。它保留 MP4 Lite 的可用性，在 **17 个补丁点**（5 处代码门控 + 12 处指针/表项）上放行菜单过滤，把 **Apple ProRes 422** 与 **43 行高码率 All-Intra（All-I）** 写入选项表。ProRes 422 的 I 帧帧内压缩为调色与抠像提供比长 GOP 更高的余量；All-I 则让不支持 ProRes 的后期环节也能直接吃下高码率帧内编码素材。

#### 2. `0x011D` · ProRes LT 解锁（`ProRes LT Unlock`）——32 档 ProRes 422 LT
向相机注入 **32 个完整验证过的 ProRes 422 LT 档**，用比 ProRes 422 更低的码率换取帧内编码的工作流优势：

| LT 分组 | 画幅 / 分辨率级别 | 帧率 | 档位数 |
| --- | --- | --- | --- |
| 满高读出组 | 6K 3:2（6K OG）、6:5、4:3、C4K、UHD | 23.98 / 24 / 25 / 29.97p | **20 档**（5 种画幅 × 4 档帧率） |
| 高帧率补充组 | C4K 17:9、FHD 16:9 | 23.98–59.94p（含 50 / 59.94p） | **12 档**（2 种画幅 × 6 档帧率） |

技术上这一档做得非常细，值得单独说明：
- **原厂磁贴与格式入口**：在格式选择菜单 1036 中按 59.94 / 50 / 24 Hz 系统频率广播 LT 格式项（`0x4000a`），格式卡片、摘要标签与录制质量磁贴显示独立 ProRes LT 样式，并沿用原厂 ProRes 警告确认页。
- **保留原生 ProRes 422 不被误转**：编码与元数据钩子先检查 `og_selected()`，只有选中自定义满高 LT 档位时才把编码参数切到 LT（FourCC 写入 `apcs`），**原厂 C4K / FHD ProRes 422（`apcn`）绝不走 LT 分支**。普通非 LT 分支照旧返回标准编码器路径。
- **V-Log / ARRI / LUT 完整保留**：`is_raw` 钩子主动清除这 32 个 LT QID 在原厂表里携带的 ProRes RAW 标志（其中不少 QID 与 RAW 复用，如 `0x15F`、`0x165`、`0x168`、`0x222..0x231`），因此这些档位保持完整的 V-Log、ARRI LogC3 与 LUT 能力。
- **机内回放 `apcs` 放行**：文件写入标准 LT FourCC `apcs`，常驻的 3 个解复用补丁（`pb_stsd1` / `pb_qual` / `pb_stsd2`）在机内回放时把 `apcs` 视同 `apcn` 处理——拍完当场就能在相机里看回放，不必拷到电脑验货。
- **缓存环与 HUD 帧率修正**：6K OG（Tier 1）使用实测稳定的 **128 MiB** 输出环形缓存（其他档为 254 MiB）；顶栏 HUD 用 LT 自带的 QID→帧率枚举表替代原厂查表，修正了合成 23.98p QID 与 30/60p 别名查不到时硬编码显示 23.98p 的问题。取景预览针对 6:5（宽基准 4768）与 4:3（宽基准 5280）档位重算缩放比例、裁切宽度与构图辅助线。
- **互斥与已知边界**：ProRes LT 与 ProRes RAW（`0x011E`）互斥；与 6K 2.37:1（`0x0102`）/ 4.6K 6:5（`0x0115`）存在 ISP 站点冲突；常规 ProRes 422 5.7K 30p 的底层问题并未因 LT 解锁而消失，长稳与特定编码组合仍需单独验证。

#### 3. `0x011E` · ProRes RAW 解锁（`ProRes RAW Unlock`）——18 个 RAW / RAW HQ 档
开放 18 个原生 ProRes RAW 质量 ID（RAW 与 RAW HQ 成对），覆盖 C4K 与 5.7K。它使用格式 ID **12（`0x4000c`）** 挂在菜单里，刻意**不 Hook 原厂的 `is_prores_raw_qid()`（`0x11C99E680`）**——让 `0x22B` 等 QID 的原生 RAW 属性原样存活，不伪造任何返回值。

| 分辨率 | 帧率 | ProRes RAW QID | ProRes RAW HQ QID |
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

注意：5.7K 23.98p（`0x225` / `0x160`）不在上游 v1.3.1 的 OG 列表中，因此有意不列入。由于这 18 个 QID 全部与 LT 的 QID 池重叠，而 LT 激活时会清掉它们的 RAW 标志，所以 **RAW 与 LT 严格互斥**（检测逻辑用原生 `is_prores_raw_qid()` 判定，两者同时加载时 RAW 自动让位）。**这是实验性入口：不支持机内回放，外录 / 后期解码链路与长时录制稳定性都需要使用者自行评估。**

#### 4. `0x001A` · 全量零降噪（仅视频）（`ZERO NR (VIDEO ONLY)`）
在视频录制链路中把降噪（NR）与机内锐化彻底归零，但**只作用于视频，不改动照片降噪**。它的价值在于把传感器直出的原始纹理还给你：原厂降噪为了画面“干净”会涂抹暗部细节、磨平皮肤与织物纹理，锐化则留下白边光晕；关掉之后，画面细节由你后期用降噪软件精确掌控。相应地，暗光画面噪点会更明显、直出锐度更柔和，适合光线充足或本来就要进达芬奇等软件做降噪的工作流。

#### 5. `0x0112` · 真14bit RAW 照片（`TRUE 14BIT RAW PHOTO`）
解锁静态拍照的 **14-bit RAW 传感器读出（S18）**，突破常规读出位深的限制，为高光拉回和暗部宽容度保留更多原始数据。菜单提示明确：**切换照片风格后再拍摄**，让相机重新走一遍静态读出配置。

#### 6. `0x0113` · ARRI LogC3 K1 标准原厂（`ARRI LOGC3 K1 (STD)`）
写入标准原厂参数的 **LogC3 V3 曲线（参数 `OFF97, 71Q`）**，对应 Photo Style 中的 ARRI LogC3 配置。配合底座内置的 **ARRI Live Log View Assist（实时 Log 监看）** 一起使用——View Assist 通过两处带守卫的原厂写入（`0x11C56AC84` NOP + `0x11C8D8EC0` 跳转至原厂 `isLogOrARRI` 判定），使 Photo Style `0x25` 在实时取景时也能套上正常还原的监看画面，而不是灰蒙蒙的 Log 原片直看；同时还包含 MakerNote `0x89` 回放标记研究支持。

#### 7. `0x0114` · ARRI LogC3 SOFT 实测特化（`ARRI LOGC3 SOFT (ALT)`）
同为 LogC3 V3 曲线的另一组实测调校参数（`K560 C703, 71Q`）。K1 偏标准原厂基准，SOFT 是社区实拍后调校的版本，两者构成**互斥对**：开启 SOFT 会自动还原/退出 K1，避免两组参数同时覆写。实拍对比时建议同机位、同曝光固定光源各拍一段灰卡与肤色，挑出更合你口味的一条曲线。

#### 8. `0x011C` · 照片快门 1/16000（`Photo 1/16000s`）
把机械/电子快门前电子快门最高速从原厂 **1/8000s 推到 1/16000s**。这不是改一个 UI 显示数字，而是经过 **17 个点位**的根因级解锁（含曝光计时、快门速度表与上限校验），并且修复了 NTSC 制式下 `0x0118` / `0x011B` 等档位的起始记录边界问题。强光下开大光圈、或拍摄高速飞溅/运动瞬间时，多出来的两档快门速度非常实用。

### 第 3 栏 · 陀螺仪（UNIV 全格式）——给 Gyroflow 的原始稳定数据

这一栏控制由上游 `@yshui1` 引入并持续集成的 **UNIV 陀螺仪 / IBIS 数据记录器**，不改画面本身，而是把后期增稳需要的运动数据完整保存下来：

- **采集内容**：同时记录陀螺仪角速度（gyro）、机身防抖（IBIS）与镜头数据，采样率可达 **500 Hz**；IBIS 关闭时支持 GCSV 回退与 **IBS 250 Hz** 原始数据回退。SD 卡根目录的 `S9GYRO.CFG` 用来配置采集参数，`S9GYRO.TXT` 记录当前工作状态。
- **全格式覆盖（UNIV）**：覆盖 **100 个画质 ID**（78 个 MOV、14 个 MP4、8 个 MP4 Lite），包含 **236 个实时录制组合 + 158 个 MOV S&Q 组合 = 394 种组合**，共享 179 个元数据 Profile。第 1 栏那 16 个自定义视频模式同样在此覆盖范围内，因此栏目标题叫「陀螺仪(UNIV全格式)」。
- **裁切与后期对齐**：内置 **80 秒环形缓冲**，并采样机内 ISP 矩形框，区分 FULL / APS-C / Pixel-to-Pixel 等裁切条件，方便 Gyroflow 把位移补偿精确对回画面视角。
- **输出形式**：默认以 Gyroflow 可读取的 **JSONL sidecar（.jsonl）** 随视频一同写出（视频同目录配套文件）。
- **开关与资源占用**：`MODE=OFF` 时走早期干净退出路径，**0 个钩子挂载、0 额外内存占用**；「开机开关」独立切换并保留所选模式，OSD 里可实时看到「已录数 / 已写数」计数。使用陀螺仪记录时请务必关闭机内 **EIS（电子防抖）** 与 **Live Cropping**，否则画面已被机内裁切防抖过一次，后期无法对齐。
- **S&Q 高分辨率读出实验（不进默认包）**：源码仓库 `02_sd_autostart_packs/gyro_ibis_logger/experiments/s35` 下保留了 S35 实验包装（B443 `4096×3072` 4:3、B465 `3680×3072` 6:5 等，12-bit 传感器读出记录为 10-bit HEVC；B465 满高读出参考 4768×3968，含 PR18 固定 12 行条纹从 4.6 降到 0.1 电平及底边暗带修复、可选 B465-USB960 USB 监看）。这些属于独立实验分支，**不包含在默认 8 文件 ZIP 内，也不默认启用**。

### 第 4 栏 · 扩展设置（界面、唤醒与安全护栏）

| 菜单项（EN 标签） | 可选值 | 作用 |
| --- | --- | --- |
| 背景风格（BG STYLE） | 深色半透 / 纯黑实底 / 通透悬浮（DARK / BLACK / GLASS） | 切换 944×624 面板的底色与整体配色风格。 |
| 状态显示（STATUS BAR） | 精简状态 / 十六进制（SHORT / HEX） | 切换页脚运行状态的显示格式，普通用户看精简，调试时看 HEX 原始码。 |
| 唤醒按键（WAKE KEY） | `BACK+Q` / `单按Q` / `2xBACK` / `2xQ`（默认 `2×Q`） | 自定义打开 OBS 菜单的组合键；默认双击 Q 唤醒速度约 **84ms**（相比早期版本约 10× 提速），并带录制防误触保护。 |
| 开机自启（AUTO LOAD） | 自动加载 / 手动触发（AUTO / MANUAL） | 决定开机后自动应用上次配置，还是等你进菜单手动触发。 |
| SD LOG 开关（SD LOG） | 关闭 / 开启（OFF / ON） | 控制向 SD 卡写入 2 KB 黑匣子日志 `S9LOG.BIN`（跨启动全量日志 `A:\S9TRACE.BIN` 独立常开）。 |
| 安全护栏（SAFE GUARD） | 严格拦截（STRICT，只读） | 写入预检与内存预算护栏常开，不允许用户误关。 |
| 固件锚点（FW ANCHOR） | 零冲突（OK，只读） | 实时显示固件序言/锚点校验状态，非 FW 0210 或锚点不符时拒绝乱写。 |
| 模式状态码（HEX BADGE） | 关闭 / 开启（OFF / ON） | 在面板顶部状态栏直接显示当前模式码与画质码，方便排查档位是否真正挂上。 |

### 第 5 栏 · 系统管理（系统与一键还原）

这一栏面向日常维护，提供 5 个条目：**一键还原原厂**（`RESTORE STOCK`，扫描并还原全部视频档与增强档，即便某临时档 `active_mode_id=0` 未成功挂上也会清理遗留补丁）、**关闭扩展菜单**（`CLOSE MENU`，退出 OSD 并保持当前档位）、**目标固件版本**（`0210`）、**已加载配置数**（`24`，视频 16 + 画质解锁 8）以及**免责声明**（开源项目、严禁商用、使用风险自担）。注：早期 RC5 之前的闪光灯栏已在正式代码中移除，v1.4.0 不存在三级闪光灯菜单。

<!-- V140-DEEP-DIVE-ZH:END -->
