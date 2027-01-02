# latent-venus — LUMIX DC-S9 · FW 0210 固件研究

**State 8 持久化底座 · SD 卡自启功能包 · 通用 5 栏多语言 OSD**

> **当前发布：`v1.3.4`（`WARMUNHOOK_L0B0` / c1_warmunhook_l0b0）** — 依据 v1.3.3 真机现场日志根治四项问题：关机自动摘钩 + `S9AUTO` DMA 前兜底摘钩（修暖开机按键重启）、修正 `L0[00]` 黑屏防护的误门控、非持久化运行态全量清零、`S9LOG_PREV.BIN` 黑匣子归档保护。在 c6_layer0_fix 的 Layer0 确定性修复之上保留常开全量现场黑盒日志 `A:\\S9TRACE.BIN`：跨开关机追加、按会话区分，一次刷卡即可连续抓取多轮「稳定唤醒 / 2×Q 开关 OBS / 回放与半按快门切换」现场。CN / EN 各一个 8 文件 SD 卡包，100% RAM-only。

[English](README_EN.md) · [v1.3.4 发布说明与完整校验](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) · [v1.3.2 历史归档](03_osd_firmware_pack/v1.3.2/README_1.3.2.md) · [v1.3.1 历史归档](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) · [v1.3.0 历史归档](03_osd_firmware_pack/v1.3.0/README_1.3.0.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)

> **验证状态先读这一段**：`v1.3.4`（c1_warmunhook_l0b0）通过了离线 Unicorn 二进制级验证 **665 PASS / 0 FAIL**（10 套）、解包 ZIP 的 Hesperus 0.8.1 CN 两次冷启动与 EN 冷启动验证，以及 `sha256sum -c` **19 / 19**。**本构建尚无真机刷入记录**；四项修复的直接依据是 v1.3.3 的真机 `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN`（归档于证据目录）。v1.3.3 真机上「回放后半按快门永久黑屏」已不再复现，仍存在的是切模期间约 0.6–0.9 秒的原厂黑场（原厂关回放解码器再重启传感器所需，非故障）。**v1.3.4 不把「仿真通过」说成「真机已验收」**。Hesperus 不编码视频，不能替代实机长测；长时间睡眠/唤醒浸泡、录制并发、全模式 RAW/LT 编码与 NLE 兼容仍未全面验收。

---

**Latent Venus** 是一个 LUMIX DC-S9（FW 0210）/ Venus Engine 固件研究项目。名字取自摄影中的「潜影」（latent image）——能力早已存在于机器之中，只是等待显影。

> **兄弟项目**：[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) 专注 100% RAM-only 运行期固件调制；本仓库 **latent-venus** 负责 **State 8 Flash 持久化底座、SD 卡自启功能包，以及通用 5 栏多语言 OSD 固件包**。

> **刷写底座前请注意**：需要全功能 TYPE-C 或 USB 3.0 接口及数据线；接口或线材不全会导致无法刷入。

## 当前发布：`v1.3.4`

| 语言 / 组件 | 压缩包或文件 | 大小 / 核心 | SHA-256 |
| --- | --- | ---: | --- |
| **中文界面 · `v1.3.4`** | [`S9_0210_1.3.4_CN.zip`](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_CN.zip)（8 文件） | ZIP `84,152 B` / `S9CORE.BIN` `58,524 B` | ZIP `74fd419f74dffb58918c174eb252218436b3e3c95247dff8abf2f5d1a4fc75be` |
| **English UI · `v1.3.4`** | [`S9_0210_1.3.4_EN.zip`](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_EN.zip)（8 文件） | ZIP `84,266 B` / `S9CORE.BIN` `58,568 B` | ZIP `b8f85d44c5857d11277727e42f39cb61714575397fede3ace45e5b67de392767` |
| **发布说明 / 校验 / 证据** | [`README_1.3.4.md`](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.4/SHA256SUMS.txt) · [`v134_manifest.json`](03_osd_firmware_pack/v1.3.4/v134_manifest.json) · [`evidence/`](03_osd_firmware_pack/v1.3.4/evidence/verify_v134_rerun.log) | 19 项包校验（含解码器）；Hesperus CN 多启动 / EN 运行记录与完整 trace 解码文本；离线验证重跑日志 | `S9MOD.PKG`（CN/EN 一致）SHA-256 `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`（115,336 B，随本构建重新生成；非 T2R6 的 `cfd70eb4…`） |
| **全量日志解码器** | [`decode_full_trace.py`](03_osd_firmware_pack/v1.3.4/decode_full_trace.py)（同时兼容 `S9TRACE.BIN` 与旧 `S9LOG.BIN`） | `34,453 B` | `20fef4c8439d4ae2bb31334807553c7f4c24c8ff33acda3b85b99df40b122455` |
| **Android 手机端底座刷写 App（`v2.2.1` · 双语）** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B`（内置 `lv-plan/1`） | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

核心 CORE SHA-256：CN `16b09b20d401eb5e231f62ec5f98fd070a3a46bf339a42e506e8495e4f75b37b`；EN `8737a0ca91e1661e05c1939bd3bc64018226f835b07bf1ef0bd84979fc9e14a5`。共享 `S9AUTO.BIN` 1,848 B `2ab2b9d35e05e596693a164bbed6f5deeca18f6bad371383bcd994ed5f53a7dd`（新增 DMA 前兜底摘钩）；`S9MOD.PKG` 115,336 B `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129`（CN/EN 一致，与 v1.3.2 相同）。对比 v1.3.2 同语言 ZIP，8 个文件中仅 `S9CORE.BIN` 与 `S9AUTO.BIN` 变化。

### v1.3.4 实跑画面（Hesperus 0.8.1 仿真，不是实机拍摄）

| 中文包 · 运行画面（顶栏 `S9 1.3.4`） | English pack · runtime screen |
| :---: | :---: |
| ![v1.3.4 中文包 Hesperus 运行画面](03_osd_firmware_pack/previews/v134_hesperus_menu_zh.png) | ![v1.3.4 English pack Hesperus runtime screen](03_osd_firmware_pack/previews/v134_hesperus_menu_en.png) |

> 两张图都是 `v1.3.4` 实际 ZIP 在 Hesperus 0.8.1 中完成 2×Q 唤醒 OBS、开关菜单与半按快门流程时抓取的 960×640 屏幕。CN 包为简体中文，EN 包为英文。另保留 [v1.3.1 的实跑截图与宣传图](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) 作为历史归档；仿真画面不代表真机编码或长时间唤醒测试。

### v1.3.4 更新重点

| 项目 | 结果 |
| --- | --- |
| **暖启按键重启双保险（关机摘钩 + `S9AUTO` DMA 前兜底摘钩）** | `S9CORE` 在关机/休眠态（`UI_STATE[0x1C]!=0` 且未强制打开）自动调用 `__hw_remove_hook` 还原 `0x11C9E6D90` 与 carrier 钩子并同步 I-cache，关机期间禁止自愈重装，输出 `0x89 TR_SHUTDOWN_UNHOOK`；取消关机后下一拍自动重新挂钩。新 `S9AUTO.BIN`（body `0x728`）在 `CARD_READ("A:\\S9CORE.BIN")` 之前补一道零偏移尾补丁：若入口仍是 `BL` 且目标落在旧池/任意存活 `S9A2 (tag=0x210)` 模块内，立即还原原厂 `0x97FCC734` 并刷 I-cache，彻底消除暖启 2.5 s 竞态窗口。 |
| **修正 `L0[00]` 黑屏防护的误门控与快照冷却吞事件** | v1.3.3 真机 trace 证明半按快门退出回放时原厂仲裁清 `L0[00]` 且不回写 → `comb/de0/df0/e00` 归零黑屏。v1.3.3 防护以 `([0x116333FAC] & 3) == 1` 作门控，而该字节只是 `AVIO_ChangeVFmt` 临时回调标志（真机全程为 0），导致漏拦一次 425 ms 卡黑。v1.3.4 移除该误门控，保留 `UI_STATE==(1,1,0)`、`L0[0]==0 && COMB[0]==0 && AND(L0[1..20])!=0`、`PB_ARM`、`STABLE_TICKS=20`、`COOL_TICKS=350` 等真实判据；`__tft_sig` 只在真正发射快照时更新签名，`L0[0]` 跳变绕过冷却，精确测量原生恢复耗时。 |
| **非持久化 `M3_AREA` 全量清零、冷启 `R3` 净化与冷启 `S9LOG` 环清零** | `_render_m3_entry` 清零 `ACT_BUSY / AUTO_READY / REQ_SEQ / ARMED / CLOSE_REASON / HOOK_CALLS / WAKE_ARMED / FORCE / DBL_* / CHORD_* / HELD* / GUARD_* / BB_* / LOG_* / FONT_*`，保留 `M3_PERSIST`、`BOOT_GESTURE`、`ENTRY_*`；冷启时 `M3+0x2000` 魔数非 `R3V2`/`R3V1` 则清头部（消除假 `r3_trip=1`）；`__log_init` 冷启清零 2,048 B 日志体。 |
| **保护 `S9LOG_PREV.BIN` 黑匣子归档** | `__diag_flush_sync` 在 `M3_BB_STATE==1` 时跳过写 `A:\S9LOG.BIN`（仍早期刷新 `S9TRACE.BIN`），避免 `D9_PREOSD_RC` 提前冲掉上一轮 `S9LOG.BIN`；终态降级退出前清零 `M3_BB_STATE` 确保故障日志落盘。 |
| **解码器升级** | `decode_full_trace.py` 新增 build tag `0x01340101`（CN）/ `0x01340102`（EN），新增 `0x89 TR_SHUTDOWN_UNHOOK` 与会话统计 `shutdown_unhooks`，向后兼容 v1.3.2 / v1.3.3 日志。 |
| **以下为继承自 v1.3.2 / c6_layer0_fix 的能力** | 全量现场日志、跨启动追加、落盘策略与 Layer0 确定性修复保持不变。 |
| **全量现场黑盒日志 `A:\\S9TRACE.BIN`** | 保留原有 2 KB `S9LOG.BIN`，另开常开独立大文件。双环形队列：按键路径专用无锁 SPSC KeyHook 环（`0x60..0x65` 六类事件，连按 12 次旁路不丢边沿）+ 主环 `M3+0x3200`；溢出单独计 `dropped` / `kh_dropped`。记录完整启动链（`TR_BOOT_START/HW/CFG/SUBSYS`、`BOOT_STEP D1..D9`、配置与 P07 初值/重试）、唤醒与 OBS 全链路（`WAKE_REQ/GATE/OPEN/OPEN_FAIL/OPEN_STEP_FAIL/PLANE_STALL/PLANE_END_RC/CLOSE/HOOK_HEAL/DROP/RESTORE_DETAIL/OSD_GUARD`）、5 秒空闲心跳 `WORKER_HB`，以及 6 条一组的增强快照 `SNAP 0x90..0x95`：含触发源、`C512`、`UI_MODE_BUSY`、AVIO `comb/mute_cache/hw_mute/hw_effective`、平面 ch0..3 与 AC、ISP 状态机、`obs_opens/hook_on`、全部 21 路 L0 + 关键 L1 镜像和 21 位 `L0 != L1` 精确差异掩码、GFX 与 `drv_v9` 摘要。每条带 `cntvct_el0` 单调时间戳，解码显示相对秒数与 `(Δ ms)`。 |
| **跨开关机追加、绝不截断已有日志** | 通过原生 `__tfc_write`（`CARD_APPEND 0x11CB24620`）追加 `S9T1` 块（32 B 头 + 最多 128 条 × 16 B）。卡上已有 `S9T1` 文件时只追加；若 APPEND 长度异常且本地尚未确认文件存在，先 READ 探测前 4 字节，是 `S9T1` 就置位 `FILE_EXISTS` 并跳过本轮写入，宁可不写也不冲掉旧日志。每次启动生成新 `boot_id`，解码器按会话分段统计。 |
| **落盘时机与容量** | 取景态：积压 ≥64 条每 25 tick 写一次，<64 条每 125 tick；非取景/黑屏态：无按键静止 180 tick（约 2.6–3 秒）兜底落盘，不要求 `liveview_ok`；录影中（`REC==1`）暂停，退出后补写；单次开机最多新写 4 MiB。 |
| **Layer0 确定性修复（继承自 c6_layer0_fix）** | ① 全部改用官方配对投票器入口 `0x11C759BF0`，L0/L1 21 路保持对称；② 关闭 OBS 时不再覆写另外 19 路原生投票器：清空 OSD 帧缓冲 → `LAYER_ENABLE(0,0)`（最多 3 次）→ 先恢复 `P07_ATTR9_VA 0x11E7F341C=0x2A1303E2` 并同步代码缓存 → 只通过配对入口恢复我们改过的 `0x09(DBG)` / `0x0A(WGFX)` → 同时校验 L0 与 L1；③ 不再跨线程直调私有 `0x11D354530`，改用官方入队 `P06_PLANE_END_QUEUE 0x11D354460(ch,0,0)`，平面等待用真实耗时差满 `HW_PLANE_RETRY_TICKS=32`（约 192 ms）；④ `__log_flush_tick` 增加常态取景空闲门控。 |
| **继承 v1.3.1 / v1.3.0 的全部功能与菜单** | SINGLE_POOL_V1 AF 自动镜头冷开机单池修复与 CN 中文化；标题 `S9 1.3.4`；R1 画质解锁前三项排序；R2 仅排除真重复 `0x010C` 的 25 行枚举；R3V2.2 看门狗熔断锁存后原生 OBS fail-open 与四个观测字段。 |

**继承自 T2R6 基线的画质能力仍在**：ProRes LT 五档满高（`6K` / `6:5` / `C4K` / `4:3` / `UHD`，原厂 3 格矢量磁贴、按 QID 查询帧率的 HUD、`apcs` 机内回放放行）；实验性 ProRes RAW 解锁菜单（与 LT 互斥、共享底座 `0x000B` 自动切换）；ARRI LogC3 实时 Log View Assist；全格式 `UNIV` 陀螺仪 / IBIS 记录；HFR 100/120p；UHS-I SDR104；`1/16000s` 电子快门；外置 `S9FONT.BIN`；T43 取景比例修复；`S9LOG.BIN` / `S9LOG_PREV.BIN` 黑匣子。完整归因见[贡献者与致谢](#贡献者与致谢)。

### 验证状态（2027-01-02）

| 项目 | v1.3.4（c1_warmunhook_l0b0）结果 |
| --- | --- |
| 离线 Unicorn 全套（10 套） | **665 PASS / 0 FAIL**（CN + EN）：`verify_v134` 115/0、`full_trace` 70/0、`layer0_fix` 50/0、`pb_diag` 44/0、`raw18` 57/0、`single_pool_v1` 24/0、`state_machine` 80/0、R1 矩阵 0 FAIL、`v130_r3` 126/0、`wd_support` exit 0；含 Capstone 静态审计配对投票器 `0x11C759BF0`、排队平面结束 `0x11D354460`、`CARD_APPEND 0x11CB24620`，全部 trace 函数零固件 RAM 写入；关机摘钩 / DMA 前摘钩 / `L0[00]` 防护移除 / 运行态清零 / `S9LOG_PREV` 保护均有专项断言 |
| 二进制 SHA-256 | `sha256sum -c SHA256SUMS.txt` **19 / 19 OK**（含 `decode_full_trace.py` 更新后哈希） |
| Hesperus 0.8.1 · CN 实际 ZIP · Boot#1 | **PASS**：真冷启 → 2×Q 唤醒并开关 OBS → 进回放 → 半按快门切回 → DISP 手动快照；`S9TRACE.BIN` Session#1 **90 块 / 337 条**，`boot_id=0x017c767f`，`dropped=0 seq_gaps=0 r3_trips=0`，`L0!=L1=0`，legacy 双写 `0`；回放半按快门 `+244.0641 s` `L0[00]=0x00` → `+244.1091 s` 回写 `0xBF`（Δ 45.0 ms），`comb/de0` 270 ms 后恢复 |
| Hesperus 0.8.1 · CN 实际 ZIP · Boot#2（同一 SD 卡目录） | **PASS**：Boot#2 从闪存重新真冷启动并挂载同一卡目录；文件追加增长至 **12,704 B / 136 块 / 2 sessions**，Boot#1 前缀字节逐一相等；Session#2 `boot_id=0x0166ea4f`（46 块 / 185 条）；`bad_chunks=0 trailing=0 dropped=0`。见 [CN 多启动 trace](03_osd_firmware_pack/v1.3.4/evidence/cn_multiboot_trace.txt) 与 [验证重跑日志](03_osd_firmware_pack/v1.3.4/evidence/verify_v134_rerun.log) |
| Layer0 审计（CN Boot#1 关闭/回放返回、Boot#2 关闭三处 + EN） | 全部 `L0==L1: True diffs=[]`、`L0[09]=L0[09]=0xFB`、`L0[10]=0xFF`、`P07=0x2A1303E2`（原厂值） |
| Hesperus 0.8.1 · EN 实际 ZIP | **PASS**：`S9TRACE.BIN` **5,120 B / 51 块 / 218 条 / 1 session**，`build=0x01340102 (v1.3.4 c1_warmunhook_l0b0 EN)`，`bad_chunks=0 trailing=0 dropped=0`；Layer0 审计通过 |
| 解码器 | 新 `S9T1`（CN/EN）与旧版含 `0x50..0x59` 快照的 `S9LOG.BIN` 均正确解码；旧 `0x50` 若伴随新 `0x90` 镜像自动去重并单行标注 |
| **真机（证据对象：v1.3.3，不是 v1.3.4）** | v1.3.3 真机回传的 `S9TRACE.BIN` 确认根因链：半按快门退出回放后 9.7 ms 清 `L0[00]`、回到 `(1,1,0)` 后未回写 `0xBF`，`comb / de0 / df0 / e00` 全 0 → 黑屏但可对焦；再按 PLAY 98 ms 内恢复。v1.3.4 据此修正 `L0[00]` 防护的误门控；本构建尚无真机刷入记录 |
| 长时间睡眠/唤醒浸泡、录制并发、完整编码矩阵 | **尚未验收**（Hesperus 不编码，不能替代实机长测） |

> **测试脚本教训（已修复，不涉及固件缺陷）**：首次 CN 多启动测试出现 Boot#2 `S9TRACE.BIN 9984 → 6032 B` 「变小」。根因是旧测试脚本让 Boot#2 恢复 Boot#1 极早期（`S9TRACE.BIN` 尚未产生时）保存的 `b1_cc1.hesperus-state`，Hesperus `--load-state` 同时恢复快照内的旧空卡镜像，相机于是正常新建文件。改为 Boot#2 从闪存冷启动并挂载同一卡目录后，纯追加行为即通过验证。

### 已知边界（请勿外推）

- **黑屏根因已由 v1.3.3 真机日志定因（见 [docs/23](docs/23_PB_HALFSHUTTER_L0B0_ROOT_CAUSE.md)）**：原生仲裁在半按快门退出回放时清 `L0[00]` 后未回写，`comb/de0/df0/e00` 归零导致黑屏但可对焦。v1.3.4 修正了 `L0[00]` 黑屏防护的误门控（移除把 AVIO 临时回调字节当门控的条件）；v1.3.3 真机上永久黑屏不再复现，但切模时约 0.6–0.9 秒的原厂黑场仍存在且属于原厂行为。**v1.3.4 自身仅过离线与 Hesperus 仿真，尚无真机记录**。
- 全量日志是新代码路径（KeyHook SPSC、`CARD_APPEND`、`S9T1` 编码、快照镜像）；离线与 Hesperus 通过不等于真实 SD 卡/真实相机长时间运行全部通过。首次真机使用请先备份卡，并按[发布说明](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)流程回传 `S9TRACE.BIN`。
- R3 的 `tick` 是 worker 节拍不是墙钟毫秒；`state` 是采样镜像，状态 1/5/7、CRC/滚动校验、generation 绑定回调与完整多控制器锁未实现；覆盖层持有期间的孤立 `REQ` 仍不熔断；`open_ticks` 可能因采样时机为 0。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定，不在本版承诺内；不含被真机否决的 5KPROBE 或 R7 格式表/缓存过滤实验。
- **ProRes RAW 机内回放不支持**；RAW 实际输出、曝光/白平衡、NLE 兼容、LT 各模式真机录制仍以 T2R6 原始记录为准，不在本版新承诺内。
- 仅支持 **DC-S9 / FW 0210**。100% RAM-only，不写 Flash / eMMC / EEPROM；EEPROM 禁区 `0x10F810000..0x10F9163FF`。不要绕过 S9CORE 的重叠/范围护栏，不要把不同版本、语言包或独立 `S9AUTO.BIN` 混搭。

### 快速开始（`v1.3.4`）

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`01_state8_base/`](01_state8_base/README.md) 或 [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat)；Android 见 [`05_android_base_flasher/`](05_android_base_flasher/README.md)）。
2. 备份并移除 SD 卡根目录旧版调制文件；旧 `S9LOG.BIN`、`S9TRACE.BIN`、`S9LOG_PREV.BIN` 先移走留档。**任选一个**语言包解压：`S9_0210_1.3.4_CN.zip` 或 `S9_0210_1.3.4_EN.zip`，把全部 **8 个文件**复制到卡根：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG`、`S9MOD.PKG`。
3. 核对卡根 `S9CORE.BIN`：CN 58,524 B `16b09b20…e4f75b37b`；EN 58,568 B `8737a0ca…79fc9e14a5`。不要混拷 CN/EN，也不要与旧版或其他自启包混用。包内预置 `S9MOD.CFG`（28 B，`03239edf…becf798d`）为 `mode=0, mask=0, ext=0xB0, wake=2×Q`；若要保留自定义设置，先备份核对。
4. 拔 USB → 关机 → 拆下电池断电至少 30 秒（清除残留并让新包从干净状态启动）→ 装回电池正常开机。
5. 默认配置下先等系统稳定，双击 **`2×Q`** 应唤出 OBS；中文包为中文界面、顶栏 `S9 1.3.4`。按平时最容易出问题的方式连续用机：多次开关机/睡眠唤醒、`2×Q` 开关 OBS 后半按快门退出、回放播放中直接半按快门切回（含不唤醒 OBS 的对照组）。**无需每轮清卡**，`S9TRACE.BIN` 会跨启动追加。
6. **抓到黑屏/唤醒失败时的关键动作**：停在故障画面不要碰按键，**先等 5～6 秒**让 5 秒心跳与非取景空闲兜底落盘；也可顺手按一下 `DISP` 触发手动快照后再等 ≥2 秒，然后才关机。不要立刻拔电池；**下次开机不要删 `S9TRACE.BIN`**，让新会话追加。取卡回传 **`S9TRACE.BIN` + `S9LOG.BIN`**（有 `S9LOG_PREV.BIN` 一并带上），并注明第几次开机、做了什么、是否黑屏/唤醒失败。
7. **本地解码**：`python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`；旧日志 `python -X utf8 decode_full_trace.py S9LOG.BIN > S9LOG.txt`。输出按 `=== Session #k boot_id=... ===` 分段，末尾汇总 `records / dropped / wake_reqs / obs_opens / wake_drops / dbl_cancels / kh_bypasses / plane_stalls / open_fails / restore_fails / snaps_with_l0_ne_l1 / r3_trips`；正常整轮应 `bad_chunks=0 trailing_partial_bytes=0 max_dropped=0`。
8. **启用 ProRes LT**：在「画质解锁」同时开启 `PRORES与ALL-I菜单解锁` 与 `PRORES LT 解锁`（半按快门提交），再到原厂 `Rec. File Format → ProRes LT` 选画幅。**ProRes LT 与 ProRes RAW 互斥**；RAW 为实验路径，先读发布说明。`ProRes LT` 与 `6K 2.37:1 (S2)`、`4.6K 6:5 (S21)` 共享 6K Open Gate 管线，切换前先回 `MOV` 并关闭 `ProRes LT`。
9. **回退**：删除卡根上述 8 个文件 → 拆电池 30 秒 → 正常开机；或整套换回已验证的旧版 8 文件（不要混搭）。彻底卸载 Flash State 8 用 PC 工具菜单 `[6]`。

> **旧日志/排障**：v1.3.1 的 `decode_wake_diag_log.py` 仍可解旧 `S9LOG.BIN`；v1.3.4 的 `decode_full_trace.py` 同时兼容两者。若关机后无法唤醒，先移除 SD 卡 8 个调制文件并断电回滚；仍异常时恢复相机出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、拨盘切到视频 M 档再开机。

### 目录结构

```text
latent-venus/
├── README.md / README_EN.md                中英总览（当前发布 v1.3.4）
├── S9_一键刷入工具.bat                      Windows 底座刷入 / 探测 / SD 部署 / 卸载
├── 01_state8_base/                          State 8 Flash 持久化底座（独立备份，不随 OSD 包分发）
├── 02_sd_autostart_packs/                   独立 SD 自启功能包（ARRI VA / 陀螺仪 / ProRes All-I / 回放修复）
├── 03_osd_firmware_pack/
│   ├── README.md                            OSD 固件包总索引（当前 v1.3.4 + 历史归档）
│   ├── v1.3.4/                              ★ 当前发布：CN/EN ZIP、unpacked、校验、manifest、日志解码器、发布说明、evidence/
│   ├── v1.3.2/  v1.3.1/  v1.3.0/            历史归档
│   ├── previews/                            v1.3.4 Hesperus 实跑截图、v1.3.1 宣传图与历史截图
│   ├── experimental/test2r6/                历史实验基线 T2R6（1.2.5test）
│   ├── prores_fullheight/ warmboot/         历史源码与测试（PR #9 / #8）
│   ├── RELEASE_NOTES_*.md                   各历史版本发布说明
│   └── S9_0210_<旧版本>_*.zip               历史归档（1.1.0 / 1.0.9 / …），保持只读
├── 04_osd_developer_docs/                   上游 OSD 开发者手册镜像（历史参考）
├── 05_android_base_flasher/                 Android 手机端底座刷写 App v2.2.1（双语）
└── docs/                                    专项技术文档
```

### 分层组件与状态

| 目录 | 作用 | 状态 |
| --- | --- | --- |
| `01_state8_base/` | State 8 Flash 持久化底座（8 步刷写、断点续传、完整卸载回 State 0） | 离线 270/270 + 62/62；已上机部署的历史基线，本版未改 |
| `02_sd_autostart_packs/sd_playback_fix/` | 独立单文件自启包（高速卡回放秒进；`@JimiZhou` · PR #2） | 2026-12-20 真机已验证 |
| `02_sd_autostart_packs/arri_va_fix/` | ARRI LogC3 实时 Log View Assist（`@andrewkng` · PR #11） | 真机已验证实时监看；已集成进 OSD 包 |
| `02_sd_autostart_packs/gyro_ibis_logger/` | 陀螺仪 + IBIS 记录器 v1.7 / `UNIV` / `12-bit S35`（`@yshui1` · PR #5/#12） | 已有上机记录；`UNIV` 已集成进 OSD 包 |
| `03_osd_firmware_pack/v1.3.4/` | **当前发布 v1.3.4 WARMUNHOOK_L0B0**：关机/DMA 前自动摘钩 + 修正 `L0[00]` 防护的误门控 + 运行态全量清零 + `S9LOG_PREV.BIN` 保护 + 全量现场日志 + 继承 v1.3.1/v1.3.0/T2R6 功能 | **离线 665/0、Hesperus CN 多启动 + EN PASS、19/19 校验；无本构建真机记录** |
| `03_osd_firmware_pack/v1.3.2/` | 历史发布 FULL_TRACE（c7_full_trace） | 历史归档；离线 70/0、Hesperus 通过；无真机记录 |
| `03_osd_firmware_pack/v1.3.1/` | 历史发布 SINGLE_POOL_V1 rev2 行为基线 + 中文 OBS + S9 1.3.1 | 历史归档；离线 24/24、Hesperus 通过；行为基线 rev2 曾上机验证 AF 冷启，v1.3.1 未单独刷机 |
| `03_osd_firmware_pack/v1.3.0/` | 历史发布 R1/R2/R3V2.2（c5_r3v22） | 历史归档 |
| `03_osd_firmware_pack/experimental/test2r6/` | T2R6 实验档（`1.2.5test`，历史冻结基线） | 历史归档 |
| `05_android_base_flasher/` | Android 手机端底座刷写与串口开关 App（`v2.2.1` 双语） | 离线构建与校验通过；OTG 持续适配中 |

### 安全红线

- 只支持 **Panasonic LUMIX DC-S9，FW 0210**；写入前校验固件指纹与全站点预检，不符则零字节写入并退出。
- 100% RAM-only：不写 Flash / eMMC / EEPROM；EEPROM 禁区 `0x10F810000..0x10F9163FF`。
- 不覆写原厂 wrapper 控制块 `0x11E5AAA00` 及服务模式非零区 `0x11E5B4000..0x11E5B6000`。
- 交付不可变：旧阶段包只作历史归档；当前唯一对外入口为 `03_osd_firmware_pack/v1.3.4/`。每个版本的只读归档同时见 [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)。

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
| **`@wlxz-v`** | 项目维护者 | State 8 底座、`prores_alli`、OSD 各版本集成、CN/EN 包、Android Base Flasher v2.2.1；v1.3.0 R1/R2/R3V2.2/R4、v1.3.1 SINGLE_POOL、v1.3.2 FULL_TRACE 与 v1.3.4 WARMUNHOOK_L0B0 发布同步 |

### 可移植性约定

仓库内的说明文档、链接、命令示例均以**仓库根目录**为基准，使用相对路径；clone 到 Windows / macOS / Linux 任意位置即可按相对路径使用。

---

## English summary

**Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The current release is **v1.3.4 (WARMUNHOOK_L0B0, stage c1_warmunhook_l0b0)**. It adds shutdown/DMA-pre auto unhook, fixes the mis-gating of the `L0[00]` guard, clears non-persisted runtime state, protects `S9LOG_PREV.BIN`, and keeps the deterministic Layer0 repairs from c6_layer0_fix and adds an always-on, cross-boot forensic log at `A:\\S9TRACE.BIN` alongside the original 2 KB `S9LOG.BIN`. Read the full English overview in **[README_EN.md](README_EN.md)** and the complete release notes, checksums and boundaries in the **[v1.3.4 release notes](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)**.

- **What is new (v1.3.4)**: automatic hook removal on shutdown and before the `S9AUTO` DMA warm-boot path (fixes warm-boot key reboot); a corrected gating condition for the `L0[00]` black-screen guard; full clear of non-persisted runtime state at boot; `S9LOG_PREV.BIN` black-box archive protection. **Inherited from v1.3.2**: lock-free SPSC KeyHook ring plus main ring; six enhanced `SNAP 0x90..0x95` records with all 21 L0 mirrors and exact `L0 != L1` masks; append-only `S9T1` chunks with read-probe guard; 4 MiB per-boot cap.
- **Verification**: offline Unicorn suites **665 PASS / 0 FAIL** (10 suites); Hesperus 0.8.1 CN multi-boot **PASS** (`S9TRACE.BIN` 12,704 B, 136 chunks, pure append, 2 sessions `0x017c767f` / `0x0166ea4f`, 0 dropped, `L0!=L1=0`) and EN **PASS** (5,120 B, 51 chunks, 218 records, `build=0x01340102`); `sha256sum -c` **19 / 19 OK**.
- **Downloads**: [CN ZIP](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_CN.zip) (`84,152 B`) · [EN ZIP](03_osd_firmware_pack/v1.3.4/S9_0210_1.3.4_EN.zip) (`84,266 B`) · [decoder](03_osd_firmware_pack/v1.3.4/decode_full_trace.py) · [all releases on GitHub](https://github.com/wlxz-v/latent-venus/releases).
- **Verified scope and the black-screen claim**: v1.3.4 itself passed offline and Hesperus checks only; no real-camera flash of this build is recorded. The four fixes are based on v1.3.3 real-camera `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN`. On v1.3.3 hardware the permanent black screen after playback → half-shutter no longer reproduced; what remains is the stock ~0.6–0.9 s black frame while switching modes (not a fault). **v1.3.4 does not claim hardware acceptance**; Hesperus does not encode video and does not substitute for long hardware soak.
- **Safety**: DC-S9 FW 0210 only, 100% RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`. Historical `v1.3.1`, `v1.3.0`, `Test2R6` and earlier packs are read-only archives; do not mix files from different releases or languages.
