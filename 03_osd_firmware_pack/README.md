# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包

> **当前发布：`v1.3.1`（行为基线 `SINGLE_POOL_V1 rev2`）** — 修复 AF 自动镜头冷开机 OBS 不显示、恢复 CN 包简体中文界面，并同步版本号 `S9 1.3.1`。
> 当前请使用 [`v1.3.1/`](v1.3.1/README_1.3.1.md)；[`v1.3.0/`](v1.3.0/README_1.3.0.md)、`experimental/test2r6/` 及更早版本只作历史归档。

![v1.3.1 中文宣传图](previews/promo_v131_zh_16x9.png)

| 项目 | 内容 |
| --- | --- |
| 当前版本 | **`v1.3.1`**（`SINGLE_POOL_V1 rev2` 行为基线），CN / EN 各一个 8 文件 SD 卡包，100% RAM-only |
| 当前下载 | 中文 [`S9_0210_1.3.1_CN.zip`](v1.3.1/S9_0210_1.3.1_CN.zip)（`79,194 B`，ZIP SHA-256 `8b5ce12edbda0817c6fe0d1d526cb25b6fa15d1bbd7c1957a76e7c3ace1727e0`）· English [`S9_0210_1.3.1_EN.zip`](v1.3.1/S9_0210_1.3.1_EN.zip)（`79,351 B`，ZIP SHA-256 `f9d068a809a88109bdd97d0fe3cfe336a485dfc622267e5347238d12fff698b6`） |
| 核心校验 | CN `S9CORE.BIN` `47,480 B` / `d73848611c7c2f7bf645b25a7c14a7f073ea0670db830cfd2e1554d8003314aa`；EN `S9CORE.BIN` `47,540 B` / `7d38a638c232ffdc333b3b0b31463f3f46f06c2af11645aafd1485b3d2eaad6d` |
| 完整说明 | [v1.3.1 发布说明 / 校验 / 证据 / 边界](v1.3.1/README_1.3.1.md) |
| 校验与清单 | [SHA256SUMS.txt](v1.3.1/SHA256SUMS.txt)（18 项包文件）· [v131_manifest.json](v1.3.1/v131_manifest.json) · [v131_evidence_summary.json](v1.3.1/evidence/v131_evidence_summary.json) |
| 日志解码器 | [decode_wake_diag_log.py](v1.3.1/decode_wake_diag_log.py)：`python -X utf8 decode_wake_diag_log.py S9LOG.BIN > S9LOG.txt` |
| 上层总览 | [中文根 README](../README.md) · [English root README](../README_EN.md) |

## 当前版本 `v1.3.1` 改变了什么

| 项目 | 结果 |
| --- | --- |
| **AF 冷开机单池修复** | SINGLE_POOL_V1：S9AUTO 只创建并发布一块 `0x300000` 池；OSD 帧缓冲为池内 `H+0x50000` 保留首块，HUD/字体随后，S9CORE 自用池尾，**不再创建第二块厂商 mpl**，从布局上消除与 H 池的重叠。原重叠/边界护栏保留。Hesperus：`POOL_RECORD.magic=0x53395058`、`mplid=0x100001a`、`H==base`、`slot=H+0x50000`、`conflict=0`。**rev2 真机 AF 冷开机 OBS 可见，MF 正常。** |
| **CN 包中文化** | 首版 single-pool 打包时中文源码/UI JSON 被英文副本覆盖。rev2 从中文源恢复 `CN/candidate_b.py`、`CN/osd_ui_rc9.json`、`CN/osd_rc9.json` 后重建。v1.3.1 的 CN ZIP 在 Hesperus 里显示简体中文菜单，EN ZIP 显示英文菜单。 |
| **版本号 `S9 1.3.1`** | CN/EN `osd_ui_rc9.json` 的 `text.title` 同步为 `S9 1.3.1`。相对 rev2，每语言 CORE 只差 5 字节：4 字节头校验字 + 1 字节 ASCII `'0'→'1'`；`S9AUTO.BIN`、`S9MOD.PKG`、`S9FONT.BIN` 等未动。 |
| **继承 v1.3.0 / T2R6** | R1 画质解锁排序（ProRes & All-I → ProRes RAW → ProRes LT）、R2 25 行枚举仅排除真重复 `0x010C`、R3V2.2 熔断后原生 OBS fail-open + 四个可观测字段；ProRes LT 五档满高、ProRes RAW 解锁、`apcs` 回放放行、ARRI LogC3 Live View Assist、`UNIV` 陀螺仪/IBIS、HFR 100/120p、SDR104、`1/16000s` 电子快门、外置字库、T43 取景比例修复、S9LOG 黑匣子均保留。 |

> v1.3.1 是版本同步包：其产品行为来自已经在真机上验证 AF 冷启动的 rev2；v1.3.1 自身只做了离线与 Hesperus 验证，没有再次刷机。

## 当前验证结果（2027-01-01）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn `verify_single_pool_v1.py`（对 v1.3.1 源码生成物） | **24 / 24 PASS**（CN/EN 各 12） |
| 与 rev2 的 CORE 二进制差异 | CN / EN 各 **5 B**：`0x08..0x0B` 头校验字 + `0x9EB3` 标题数字；其余逐字节相同 |
| Hesperus 0.8.1 · v1.3.1 CN 实际 ZIP | **PASS**（171.2 s）：`mode_cnt=16 indep_cnt=8 rowcount=25 hw_open=1 conflict=0`；单池发布/帧槽一致；顶栏和主菜单为中文 `S9 1.3.1` |
| Hesperus 0.8.1 · v1.3.1 EN 实际 ZIP | **PASS**（171.2 s）：同 M3/单池数据；英文菜单、顶栏 `S9 1.3.1`；进入画质解锁页 `level=1 tab=1 cursor=0` |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| **真机（对象为 rev2，CN 修复版）** | 主人确认 AF 自动镜头冷开 OBS 可见。主日志 2064 B `total_seq=126 boot_cnt=4`：4 次启动 D0 `0x10..0x16` 完整；每次 `raw=aligned=0x11960F000`、`H=0x1195BF000`、`aligned-H=0x50000`、`D8 OK`、`D9 rc=0`；无 `D1/D2`、无 `FB_POOL`；`WAKE_REQ=9 → WAKE_OPEN_OK=9 → WAKE_CLOSE=9`，`restore_err=0`；11 条 `OSD_GUARD` 健康 HB；`S9LOG_PREV` 早期片段同一结果 |
| 长时间睡眠/唤醒、录制并发、完整编码矩阵 | **尚未全面验收** |

## 当前版本画面（Hesperus 0.8.1 仿真，非实机拍摄）

| 中文包 · 主菜单 | English pack · main menu |
| :---: | :---: |
| ![v1.3.1 中文主菜单](previews/v131_hesperus_menu_zh.png) | ![v1.3.1 English main menu](previews/v131_hesperus_menu_en.png) |
| **中文包 · 画质解锁首屏** | **English pack · Quality Unlocks** |
| ![v1.3.1 中文画质解锁](previews/v131_hesperus_quality_zh.png) | ![v1.3.1 English Quality Unlocks](previews/v131_hesperus_quality_en.png) |

另见中文/English 宣传图：[中文](previews/promo_v131_zh_16x9.png) · [English](previews/promo_v131_en_16x9.png)。

## 包内文件（CN / EN 各 8 个，全部复制到 SD 卡根目录）

| 文件 | 作用 |
| --- | --- |
| `S9AUTO.BIN` | SD 自启加载器与单池发布（`0x300000`），SHA-256 `91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318`，1,636 B |
| `S9CORE.BIN` | 中文或英文 OSD 核心：SINGLE_POOL 布局、5 栏界面、R1 行表、R3V2.2 状态机/看门狗、S9 1.3.1 顶栏 |
| `S9MOD.PKG` | ProRes / All-Intra 格式包，与 T2R6/v1.3.0 逐字节相同，SHA-256 `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d`，115,344 B |
| `S9MOD.CFG` | 调制/日志/热键配置；包内为 `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d`（SD LOG 开、`2×Q`） |
| `S9FONT.BIN` | 外置 OSD 字库 `S9F1`，20,088 B |
| `S9GYRA.BIN` | 陀螺仪记录固件模块 |
| `S9GYRO.CFG` | 陀螺仪模式（默认 `MODE=UNIV`；`MODE=OFF` 关闭） |
| `S9GYRO.DAT` | 陀螺仪记录数据/元数据 |

## 部署与回滚

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`../01_state8_base/`](../01_state8_base/README.md) 或 [`../S9_一键刷入工具.bat`](../S9_一键刷入工具.bat)；Android 见 [`../05_android_base_flasher/`](../05_android_base_flasher/README.md)）。需要全功能 TYPE-C 或 USB 3.0 接口与数据线。
2. 备份旧调制文件，把旧 `S9LOG.BIN` / `S9LOG_PREV.BIN` 移出卡根留档。**任选一个**语言包：`v1.3.1/S9_0210_1.3.1_CN.zip` 或 `S9_0210_1.3.1_EN.zip`；把 8 个文件全部解压到卡根。不要混拷 CN/EN、旧版或独立自启包。
3. 核对 `S9CORE.BIN`：CN 47,480 B `d7384861…3314aa`；EN 47,540 B `7d38a638…eaad6d`。拔 USB → 关机 → 建议拆电池 30 秒 → 装回正常开机。
4. 自动镜头冷开机后等稳定，双击 **`2×Q`**（包内 CFG 配置；可在「扩展设置 → 唤醒按键」更改）。中文包主菜单应为“视频模式 / 画质解锁 / 陀螺仪 / 扩展设置 / 系统管理”，顶栏 `S9 1.3.1`。手动镜头可作对照。
5. **启用 ProRes LT**：在「画质解锁」同时开启 `PRORES与ALL-I菜单解锁` 与 `PRORES LT 解锁`（半按快门提交），再到原厂 `Rec. File Format → ProRes LT` 选择画幅。**ProRes LT 与 ProRes RAW 互斥**，由状态机自动切换，不能同时录制。
6. **画幅互斥**：启用 `6K 2.37:1 (S2)` / `4.6K 6:5 (S21)` 前先切回 `MOV` 并关闭 `ProRes LT`；它们共享 6K Open Gate 管线，预检强制互斥。
7. **回滚**：删除卡根上述 8 个文件 → 拆电池 30 秒 → 正常开机；或整套换回已验证的旧版 8 文件，禁止混搭。彻底卸载 Flash State 8 用 PC 工具菜单 `[6]`。

> **排障**：若无法唤醒，先移除卡根 8 个调制文件并断电回滚；仍异常则相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、切到视频 M 档再开机。反馈请附现象、测试镜头、语言包及 `S9LOG.BIN` / `S9LOG_PREV.BIN`。

## 已知边界（摘要，完整见发布说明）

- **新一致的真机结论只覆盖 rev2 的 AF 冷开机 OBS 唤醒及日志闭环**；v1.3.1 未再次上机。长时间睡眠/唤醒浸泡、录制并发、完整编码矩阵与 NLE 兼容仍需另行实测。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定，不在本版内；不含被否决的 5KPROBE 或 R7 格式表/缓存过滤实验。
- **ProRes RAW 机内回放不支持**；RAW 实际输出、曝光/白平衡、NLE 兼容、LT 各档真机录制仍按 T2R6 原始记录单独确认，不在 v1.3.1 新承诺内。
- R3 `tick` 是 worker 节拍非墙钟毫秒，300 tick 阈值需真机校准；`state` 是采样镜像；状态 1/5/7、CRC/滚动校验、generation 绑定回调/完整多控制器锁未实现；覆盖层持有期间的孤立 `REQ` 不熔断；`open_ticks` 是采样值可能为 0。
- 仅 **DC-S9 / FW 0210**；RAM-only；EEPROM 禁区 `0x10F810000..0x10F9163FF`；不覆写原厂 wrapper 控制块 `0x11E5AAA00`。不要绕过 S9CORE 的重叠/范围护栏。

## 历史归档（只读保留，不作当前下载入口）

| 版本 / 目录 | 定位 | 说明 |
| --- | --- | --- |
| [`v1.3.0/`](v1.3.0/README_1.3.0.md) | 上一发布（`c5_r3v22` / R3V2.2） | R1 菜单排序、R2 真重复清理、R3V2.2 稳定性、统一 1.3.0；不含 AF 单池修复与 CN 校正，已被 v1.3.1 取代 |
| [`experimental/test2r6/`](experimental/test2r6/README.md) | T2R6 实验档（`1.2.5test`） | v1.3.0 的冻结基线，历史技术记录与原始验收边界保留 |
| `v1.1.0`：[CN](S9_0210_1.1.0_CN.zip) / [EN](S9_0210_1.1.0_EN.zip) | 历史版本 | 合入 PR #8/#9/#11/#12，5 档 LT + 原厂磁贴 UI + `apcs` 回放 + ARRI VA + `UNIV` + `S9AUTO` v3；[发布说明](RELEASE_NOTES_1.1.0.md) |
| `v1.0.9`：[CN](S9_0210_1.0.9_CN.zip) / [EN](S9_0210_1.0.9_EN.zip) | 历史归档（7 文件） | 不含 ProRes LT、ARRI VA 与 `UNIV`；[发布说明](RELEASE_NOTES_1.0.9.md) |
| `v1.0.6`：[CN](S9_0210_1.0.6_CN.zip) / [EN](S9_0210_1.0.6_EN.zip) | 历史归档（7 文件） | 含 `0x0118/0x011B` NTSC 起录修复；[发布说明](RELEASE_NOTES_1.0.6.md) |
| [`warmboot/`](warmboot/README.md) · [`prores_fullheight/`](prores_fullheight/README.md) | 历史源码与测试 | PR #8 热重启移植 / PR #9 与磁贴 UI 源码 |
| `v1.0.5` / `v1.0.3` / `v1.0.1` / `v1.0-beta` / `RC37` / `RC31` | 历史归档 | 原发布说明与压缩包保持只读：[1.0.5](RELEASE_NOTES_1.0.5.md) · [1.0.3](RELEASE_NOTES_1.0.3.md) · [1.0.1](RELEASE_NOTES_1.0.1.md) · [v1.0-beta](RELEASE_NOTES_STABLE_1.0_BETA.md) · [B_RC37](RELEASE_NOTES_B_RC37.md) |
| [decode_s9log.py](decode_s9log.py) | 旧版日志解码工具 | 解码 v1.3.0 及更早的 `S9LOG.BIN`（`BLACKBOX_PREV`、`OSD_GUARD` 等）；single-pool 诊断事件请用 [v1.3.1/decode_wake_diag_log.py](v1.3.1/decode_wake_diag_log.py) |

历史图片、旧发布说明与旧压缩包保持原样仅作溯源；旧文档中的“最新正式版 / 最新稳定版 / 仅仿真验证候选”等表述均为当时状态，不代表当前版本。

---

## English (brief)

**Current release: `v1.3.1` (behavior baseline `SINGLE_POOL_V1 rev2`)**, carrying the AF autofocus cold-boot single-pool fix, restored Simplified Chinese OBS on the CN pack, and the `S9 1.3.1` version sync. Downloads: [CN `S9_0210_1.3.1_CN.zip`](v1.3.1/S9_0210_1.3.1_CN.zip) (`79,194 B`) · [EN `S9_0210_1.3.1_EN.zip`](v1.3.1/S9_0210_1.3.1_EN.zip) (`79,351 B`). Full release notes, hashes, evidence and limits: **[v1.3.1 README](v1.3.1/README_1.3.1.md)** · [root English overview](../README_EN.md).

- **Runtime fixes**: one S9AUTO-owned `0x300000` pool with the OSD framebuffer at `H+0x50000` and no second vendor pool; CN rebuilt from Chinese sources; title/package version `S9 1.3.1`. rev1 was tested on camera (AF cold boot opens OBS; 4 complete boot chains, 9 `WAKE_OPEN_OK` / 9 `WAKE_CLOSE`, `restore_err=0`). v1.3.1 differs from rev2 by only 5 bytes per language CORE and was verified offline/Hesperus, not flashed again.
- **Verified for v1.3.1**: Unicorn 24/24, Hesperus 0.8.1 CN and EN actual-ZIP boot/menu PASS, checksums 18/18. Long sleep/wake soak, recording concurrency and full RAW/LT hardware matrices are not yet accepted.
- **Boundaries**: plain ProRes 422 5.7K 30p unavailable; ProRes RAW in-camera playback unsupported; R7 experiments excluded; DC-S9 FW 0210 only, RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`.
- **Deploy**: State 8 base on FW 0210 → choose exactly one language ZIP → copy all 8 files to card root → power off → pull battery 30 s → boot. Packaged hotkey is `2×Q`. Enable both `ProRes & All-I` and `ProRes LT`, commit with half-shutter, then choose under stock `Rec. File Format → ProRes LT`. LT and RAW are mutually exclusive. Rollback: delete the eight files and power-cycle.
- **Historical builds** (`v1.3.0/`, `experimental/test2r6/`, `v1.1.0`, older) are read-only archives for provenance, no longer the current download entry.
