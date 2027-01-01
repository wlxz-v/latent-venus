# latent-venus — LUMIX DC-S9 · FW 0210 固件研究

**State 8 持久化底座 · SD 卡自启功能包 · 通用 5 栏多语言 OSD**

> **当前发布：`v1.3.1`（行为基线 `SINGLE_POOL_V1 rev2`）** — 修复 AF 自动镜头冷开机无法唤出 OBS 菜单的问题，恢复标注 CN 包的中文界面，并把版本号统一到 `S9 1.3.1`。CN / EN 各一个 8 文件 SD 卡包，100% RAM-only。

[English](README_EN.md) · [v1.3.1 发布说明与完整校验](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) · [v1.3.0 历史归档](03_osd_firmware_pack/v1.3.0/README_1.3.0.md)

| 中文宣传图 | English banner |
| :---: | :---: |
| [![Latent Venus v1.3.1 中文宣传图](03_osd_firmware_pack/previews/promo_v131_zh_16x9.png)](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) | [![Latent Venus v1.3.1 English banner](03_osd_firmware_pack/previews/promo_v131_en_16x9.png)](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) |

> **验证状态先读这一段**：`v1.3.1` 本身通过了离线 Unicorn、Hesperus 0.8.1 真实打包启动与 CN/EN 界面核对，`sha256sum -c` 18/18。`v1.3.1` 与已上机验证的 `SINGLE_POOL_V1 rev2` 只有版本标题及随内容变化的头校验字不同——**AF 冷启动修复、CN 中文化、4 次真机完整启动链与 9 次开/关的真实硬件证据属于 rev2**；`v1.3.1` 没有再次刷机。长时间睡眠/唤醒浸泡、录制并发、全模式 RAW/LT 编码与 NLE 兼容等仍未全面验收。

---

**Latent Venus** 是一个 LUMIX DC-S9（FW 0210）/ Venus Engine 固件研究项目。名字取自摄影中的「潜影」（latent image）——能力早已存在于机器之中，只是等待显影。

> **兄弟项目**：[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) 专注 100% RAM-only 运行期固件调制；本仓库 **latent-venus** 负责 **State 8 Flash 持久化底座、SD 卡自启功能包，以及通用 5 栏多语言 OSD 固件包**。

> **刷写底座前请注意**：需要全功能 TYPE-C 或 USB 3.0 接口及数据线；接口或线材不全会导致无法刷入。

## 当前发布：`v1.3.1`

| 语言 / 组件 | 压缩包或文件 | 大小 / 核心 | SHA-256 |
| --- | --- | ---: | --- |
| **中文界面 · `v1.3.1`** | [`S9_0210_1.3.1_CN.zip`](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_CN.zip)（8 文件） | ZIP `79,194 B` / `S9CORE.BIN` `47,480 B` | ZIP `8b5ce12edbda0817c6fe0d1d526cb25b6fa15d1bbd7c1957a76e7c3ace1727e0` |
| **English UI · `v1.3.1`** | [`S9_0210_1.3.1_EN.zip`](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_EN.zip)（8 files） | ZIP `79,351 B` / `S9CORE.BIN` `47,540 B` | ZIP `f9d068a809a88109bdd97d0fe3cfe336a485dfc622267e5347238d12fff698b6` |
| **发布说明 / 校验 / 证据** | [`README_1.3.1.md`](03_osd_firmware_pack/v1.3.1/README_1.3.1.md) · [`SHA256SUMS.txt`](03_osd_firmware_pack/v1.3.1/SHA256SUMS.txt) · [`v131_manifest.json`](03_osd_firmware_pack/v1.3.1/v131_manifest.json) | 18 项包校验；Hesperus CN/EN 运行记录；rev2 真机日志 | `S9MOD.PKG` 与 T2R6/v1.3.0 逐字节相同：`cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d` |
| **Android 手机端底座刷写 App（`v2.2.1` · 双语）** | [`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) | `117,967 B`（内置 `lv-plan/1`） | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |

核心 CORE SHA-256：CN `d73848611c7c2f7bf645b25a7c14a7f073ea0670db830cfd2e1554d8003314aa`；EN `7d38a638c232ffdc333b3b0b31463f3f46f06c2af11645aafd1485b3d2eaad6d`。

### v1.3.1 实跑画面（Hesperus 0.8.1 仿真，不是实机拍摄）

| 中文包 · 主菜单（真 · 中文，顶栏 `S9 1.3.1`） | English pack · main menu |
| :---: | :---: |
| ![v1.3.1 中文主菜单](03_osd_firmware_pack/previews/v131_hesperus_menu_zh.png) | ![v1.3.1 English main menu](03_osd_firmware_pack/previews/v131_hesperus_menu_en.png) |
| **中文包 · 画质解锁首屏** | **English pack · Quality Unlocks** |
| ![v1.3.1 中文画质解锁](03_osd_firmware_pack/previews/v131_hesperus_quality_zh.png) | ![v1.3.1 English Quality Unlocks](03_osd_firmware_pack/previews/v131_hesperus_quality_en.png) |

> 四张图都是 `v1.3.1` 实际 ZIP 在 Hesperus 0.8.1 中的 960×640 渲染。CN 包的菜单为简体中文，EN 包为英文；两边首屏前三项都是 ProRes & All-I、ProRes RAW、ProRes LT。仿真画面不代表真机编码或长时间唤醒测试。

### v1.3.1 更新重点

| 项目 | 结果 |
| --- | --- |
| **AF 自动镜头冷开机修复（SINGLE_POOL_V1）** | 旧版 AF 冷启时，厂商分配器返回的第二块 OSD 大池会落入 S9AUTO 自持的 `H` 池范围，被 `FB_POOL` 护栏拒绝并降级。现在只保留 S9AUTO 发布的一块 **`0x300000` 单池**，OSD 帧缓冲固定为池内 **`H+0x50000`** 保留首块，S9CORE 不再创建第二块 mpl。控制器结构：`POOL_RECORD.magic=0x53395058`、`mplid=0x100001a`、`H==base`、`fb_slot=H+0x50000`、`conflict=0`；原范围/重叠护栏保留。**rev2 真机 AF 冷开可见 OBS，MF 正常。** |
| **CN 包中文化修复** | 首版 single-pool 打包时 CN 源码与 UI JSON 被英文文件覆盖，导致“包名 CN、界面英文”。**rev2** 从中文源恢复 `CN/candidate_b.py`、`CN/osd_ui_rc9.json`、`CN/osd_rc9.json` 后重建；Hesperus 实跑核对 CN 菜单为中文，EN 包保持英文。 |
| **版本同步 `v1.3.1`** | CN / EN `osd_ui_rc9.json` 的 `text.title` 统一为 **`S9 1.3.1`**，包名、目录、manifest 同步。相对 rev2 每语言 CORE 仅 5 字节不同：`0x08..0x0B` 头校验字 + `0x9EB3` ASCII `'0'→'1'`；`S9MOD.PKG`、`S9AUTO.BIN`、`S9FONT.BIN` 等零改动。 |
| **继承 v1.3.0 的菜单与稳定性** | R1 画质解锁前三项排序；R2 只从 25 行枚举中排除同指纹重复项 `0x010C`；R3V2.2 看门狗熔断锁存后原生 OBS **fail-open**，新增 `diag_marker` / `overlay_exempt_ticks` / `open_ticks` / `trip_pass_count` 可观测字段。 |

**继承自 T2R6 基线的画质能力仍在**：ProRes LT 五档满高（`6K` / `6:5` / `C4K` / `4:3` / `UHD`，原厂 3 格矢量磁贴、按 QID 查询帧率的 HUD、`apcs` 机内回放放行）；实验性 ProRes RAW 解锁菜单（与 LT 互斥、共享底座 `0x000B` 自动切换）；ARRI LogC3 实时 Log View Assist；全格式 `UNIV` 陀螺仪 / IBIS 记录；HFR 100/120p；UHS-I SDR104；`1/16000s` 电子快门；外置 `S9FONT.BIN`；T43 取景比例修复；`S9LOG.BIN` / `S9LOG_PREV.BIN` 黑匣子。完整归因见[贡献者与致谢](#贡献者与致谢)。

### 验证状态（2027-01-01）

| 项目 | v1.3.1 结果 |
| --- | --- |
| 离线 Unicorn `verify_single_pool_v1.py` | **24 / 24 PASS**（CN/EN 各 12；真实生成代码的单池/门禁/地址/降级验证） |
| 与真机验证版 rev2 的 CORE 差异 | CN、EN 各 **5 字节**：4 字节头校验字 + 1 字节标题 `'0'→'1'`；其余全部相同 |
| Hesperus 0.8.1 · CN 实际 ZIP | **PASS**：171.2 s 冷启；`mode_cnt=16 indep_cnt=8 rowcount=25 conflict=0 hw_open=1`；`POOL_RECORD` 单池/`H==base true`/`slot=H+0x50000`；截图确认中文菜单与 `S9 1.3.1` |
| Hesperus 0.8.1 · EN 实际 ZIP | **PASS**：171.2 s 冷启；相同单池/M3 数据；截图确认英文菜单与 `S9 1.3.1`；进入画质解锁页 `level=1 tab=1 cursor=0` |
| `sha256sum -c SHA256SUMS.txt` | **18 / 18 OK** |
| **真机 AF 冷启动（对象：SINGLE_POOL_V1 rev2）** | 主人确认 AF 自动镜头冷开机 OBS 可见、MF 正常。主日志 `S9LG v1 cap256 seq=126 boot_cnt=4`：四次 D0 `0x10..0x16` 完整；四次 `D5 raw=D6 aligned=0x11960F000`、`D7 H=0x1195BF000`、`aligned-H=0x50000`、`D8 OK`、`D9 rc=0`；无 `D1/D2`、无 `FB_POOL`；`WAKE_REQ=9 → WAKE_OPEN_OK=9 → WAKE_CLOSE=9`，`restore_err=0`；11 条 `OSD_GUARD` 全为健康 HB |
| 长时间睡眠/唤醒、录制并发、完整编码矩阵 | **尚未全面验收**（Hesperus 不编码，不能替代实机长测） |

真机证据、解码日志与 Hesperus 输出见 [`v1.3.1/evidence/`](03_osd_firmware_pack/v1.3.1/evidence/v131_evidence_summary.json)。

### 已知边界（请勿外推）

- **本轮的实机结论仅覆盖 rev2 的 AF 冷开机唤醒与日志闭环**；`v1.3.1` 是仅版本号字节变更的同步包，离线与 Hesperus 通过，未再次上机。历史 T2R6/v1.3.0 的其他真机记录仍按各自版本边界理解。
- R3 的 `tick` 是 worker 节拍不是墙钟毫秒；`state` 是采样镜像，状态 1/5/7、CRC/滚动校验、generation 绑定回调与完整多控制器锁未实现；覆盖层持有期间的孤立 `REQ` 仍不熔断；`open_ticks` 可能因采样时机为 0。
- **普通 ProRes 422 5.7K 30p 录制不可用**，根因未定，不在本版承诺内；不含被真机否决的 5KPROBE 或 R7 格式表/缓存过滤实验。
- **ProRes RAW 机内回放不支持**；RAW 实际输出、曝光/白平衡、NLE 兼容、LT 各模式真机录制仍以 T2R6 原始记录为准，不在本版新承诺内。
- 仅支持 **DC-S9 / FW 0210**。100% RAM-only，不写 Flash / eMMC / EEPROM；EEPROM 禁区 `0x10F810000..0x10F9163FF`。不要绕过 S9CORE 的重叠/范围护栏，不要把不同版本、语言包或独立 `S9AUTO.BIN` 混搭。

### 快速开始（`v1.3.1`）

1. 确认相机为 **FW 0210** 且已安装 **State 8** 底座（PC 见 [`01_state8_base/`](01_state8_base/README.md) 或 [`S9_一键刷入工具.bat`](S9_一键刷入工具.bat)；Android 见 [`05_android_base_flasher/`](05_android_base_flasher/README.md)）。
2. 备份并清除 SD 卡根目录旧版调制文件；旧 `S9LOG.BIN` / `S9LOG_PREV.BIN` 先移走留档。**任选一个**语言包解压：`S9_0210_1.3.1_CN.zip` 或 `S9_0210_1.3.1_EN.zip`；把全部 **8 个文件**复制到卡根：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG`、`S9MOD.PKG`。
3. 核对卡根 `S9CORE.BIN`：CN 47,480 B `d7384861…3314aa`；EN 47,540 B `7d38a638…eaad6d`。不要混拷 CN/EN，也不要与旧版或其他自启包混用。包内预置的 `S9MOD.CFG`（`03239edf…f798d`）带 SD LOG 与 `2×Q` 热键配置；若不想覆盖自定义设置，请先备份核对。
4. 拔 USB → 关机 → 建议拆下电池静置 30 秒 → 装回电池正常开机。
5. 包内配置的唤醒手势是双击 **`2×Q`**（`扩展设置 → 唤醒按键` 可改）。自动镜头冷开机后等系统稳定，双击 Q；中文包应出现中文界面，顶栏 `S9 1.3.1`。
6. **启用 ProRes LT**：在「画质解锁」同时开启 `PRORES与ALL-I菜单解锁` 与 `PRORES LT 解锁`（半按快门提交），再到原厂 `Rec. File Format → ProRes LT` 选画幅。**ProRes LT 与 ProRes RAW 互斥**；RAW 为实验路径，先读发布说明。
7. **画幅互斥**：`ProRes LT` 与 `6K 2.37:1 (S2)`、`4.6K 6:5 (S21)` 共享 6K Open Gate 管线；启用那两个模式前先切回 `MOV` 并关闭 `ProRes LT`。
8. **回退**：删除卡根上述 8 个文件 → 拆电池 30 秒 → 正常开机；或整套换回已验证的旧版 8 文件（不要混搭）。彻底卸载 Flash State 8 用 PC 工具菜单 `[6]`。

> **排障**：若关机后无法唤醒，先移除 SD 卡 8 个调制文件并断电回滚；仍异常时在相机菜单恢复出厂设置 → 关机断开数据线、拔卡、拆电池静置约 30 秒 → 无卡开机一次 → 关机插卡、拨盘切到视频 M 档再开机。反馈请附复现条件、所用语言包与 `S9LOG.BIN` / `S9LOG_PREV.BIN`。日志解码：`python -X utf8 decode_wake_diag_log.py S9LOG.BIN > S9LOG.txt`（解码器随 v1.3.1 包提供）。

### 可选 ProRes LTC 构建（实验性）

[可选 1.3.1 构建](03_osd_firmware_pack/src/prores_ltc/README.md)中的 **QUALITY → ProRes LTC 24p** 默认关闭。开启后，相机在待机时读取右声道 LTC 并同步 FREE RUN 时钟，直接将时间码写入 ProRes MOV 的 `tmcd` 轨道。锁定后，左右声道均录制左声道的双麦混音。未锁定时保留原始立体声。此功能不影响 HEVC。

将 **RØDE Wireless PRO** 设为 TC1 23.98，用 3.5 mm TRS 立体声线连接 MIC，关闭插入式供电。选择 59.94 Hz、ProRes 23.98p、FREE RUN、非丢帧时间码和 48 kHz 立体声。启用 ProRes & All-I、ProRes LTC 24p 和所需的 LT 选项，等待约十秒再录制。**检查前请静音播放**，失锁时右声道可能录入高音量 LTC。需要独立音轨时请保留发射器 WAV 文件。

DC-S9 固件 2.1 配合 Wireless PRO 实测，23.98p 422、HQ 和 LT 短片的时间码连续，未检测到 LTC 音调，拔线后保留立体声。其他右声道 LTC 发生器可能兼容，尚未实测。24.00p 仅通过模拟测试，未测量精确同步误差或长期漂移。

### 目录结构

```text
latent-venus/
├── README.md / README_EN.md                中英总览（当前发布 v1.3.1）
├── S9_一键刷入工具.bat                      Windows 底座刷入 / 探测 / SD 部署 / 卸载
├── 01_state8_base/                          State 8 Flash 持久化底座（独立备份，不随 OSD 包分发）
├── 02_sd_autostart_packs/                   独立 SD 自启功能包（ARRI VA / 陀螺仪 / ProRes All-I / 回放修复）
├── 03_osd_firmware_pack/
│   ├── README.md                            OSD 固件包总索引（当前 v1.3.1 + 历史归档）
│   ├── v1.3.1/                              ★ 当前发布：CN/EN ZIP、unpacked、校验、manifest、发布说明、evidence/
│   ├── v1.3.0/                              历史发布归档（R1/R2/R3V2.2，不参与 AF 修复）
│   ├── previews/                            v1.3.1 宣传图与 Hesperus 实跑截图 + 历史图片
│   ├── experimental/test2r6/                历史实验基线 T2R6（1.2.5test）
│   ├── prores_fullheight/ warmboot/         历史源码与测试（PR #9 / #8）
│   ├── RELEASE_NOTES_*.md                   各历史版本发布说明
│   └── S9_0210_<旧版本>_*.zip               历史归档（1.1.0 / 1.0.9 / 1.2.x / …），保持只读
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
| `03_osd_firmware_pack/v1.3.1/` | **当前发布 v1.3.1**：单池 AF 冷启修复 + CN 中文化 + S9 1.3.1 + 继承 v1.3.0/T2R6 能力 | **离线 24/24、Hesperus CN/EN PASS；行为基线 rev2 已真机验证 AF 冷启/9 次开通；长测待做** |
| `03_osd_firmware_pack/v1.3.0/` | 历史发布（R1/R2/R3V2.2；c5_r3v22） | 历史归档，不含 AF 单池修复与 CN 校正 |
| `03_osd_firmware_pack/experimental/test2r6/` | T2R6 实验档（`1.2.5test`，历史冻结基线） | 历史归档 |
| `05_android_base_flasher/` | Android 手机端底座刷写与串口开关 App（`v2.2.1` 双语） | 离线构建与校验通过；OTG 持续适配中 |

### 安全红线

- 只支持 **Panasonic LUMIX DC-S9，FW 0210**；写入前校验固件指纹与全站点预检，不符则零字节写入并退出。
- 100% RAM-only：不写 Flash / eMMC / EEPROM；EEPROM 禁区 `0x10F810000..0x10F9163FF`。
- 不覆写原厂 wrapper 控制块 `0x11E5AAA00` 及服务模式非零区 `0x11E5B4000..0x11E5B6000`。
- 交付不可变：旧阶段包只作历史归档；当前唯一对外入口为 `03_osd_firmware_pack/v1.3.1/`。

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
| **`@wlxz-v`** | 项目维护者 | State 8 底座、`prores_alli`、OSD 各版本集成、CN/EN 包、Android Base Flasher v2.2.1；v1.3.0 的 R1/R2/R3V2.2/R4 与 v1.3.1 SINGLE_POOL 发布同步 |

### 可移植性约定

仓库内的说明文档、链接、命令示例均以**仓库根目录**为基准，使用相对路径；clone 到 Windows / macOS / Linux 任意位置即可按相对路径使用。

---

## English summary

**Latent Venus** is a LUMIX DC-S9 (FW 0210) / Venus Engine firmware research project. The current release is **v1.3.1**, carrying the behavior of **SINGLE_POOL_V1 rev2** with the UI version synchronized to `S9 1.3.1`. Read the full English overview in **[README_EN.md](README_EN.md)** and the complete release notes, checksums and evidence in the **[v1.3.1 release notes](03_osd_firmware_pack/v1.3.1/README_1.3.1.md)**.

- **AF cold-boot fix**: one `0x300000` pool published by S9AUTO; the OSD framebuffer is the reserved first block at `H+0x50000`, with no second vendor pool to overlap `H`. Real-camera rev2 feedback and logs confirm AF cold boot opens OBS and 9 open/close cycles complete with `restore_err=0`.
- **Localization fix**: the earlier CN single-pool pack accidentally ran English UI sources. rev2 rebuilt CN from its Chinese sources; Hesperus v1.3.1 screenshots show a Simplified Chinese OBS on the CN pack and English on the EN pack.
- **v1.3.1**: title and package version only. Each CORE differs from the hardware-tested rev2 by 5 bytes (4 header checksum bytes + one title digit); `S9MOD.PKG`, `S9AUTO.BIN`, `S9FONT.BIN` are unchanged. Downloads: [CN ZIP](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_CN.zip) (`79,194 B`) · [EN ZIP](03_osd_firmware_pack/v1.3.1/S9_0210_1.3.1_EN.zip) (`79,351 B`).
- **Verified scope**: offline Unicorn 24/24, Hesperus CN/EN cold boot PASS, checksums 18/18. Real-camera validation belongs to rev2; v1.3.1 was not separately flashed. Long sleep/wake soak, recording concurrency and full RAW/LT hardware matrices remain open acceptance items.
- **Safety**: DC-S9 FW 0210 only, 100% RAM-only, never touch EEPROM `0x10F810000..0x10F9163FF`. Historical `v1.3.0`, `Test2R6` and earlier packs are read-only archives.
