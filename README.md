# latent-venus — LUMIX DC-S9 · FW 0210 固件研究

**State 8 持久化底座 · SD 卡自启功能包 · 通用 5 栏多语言 OSD**

> **当前发布：`v1.4.0` · 系统化重构与切换 / 恢复修复（CN / EN 候选包）** — 分层清理跨启状态与快照，加强空闲清理和只读钩子校验；统一配置、载体和钩子的回滚及恢复，并在旧版 `S9AUTO` 的按键预清理中补齐两个视频载体钩子。继续沿用默认 `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`；中英文各是一个独立的 8 文件 SD 包。真机回归待测，详见下方验证范围。

[English](README_EN.md) · [v1.4.0 发布说明](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [版本索引](03_osd_firmware_pack/README.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) · [v1.3.4 历史记录](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)

> **先看验证范围**：`v1.4.0` 已通过 **14 套离线测试，808 PASS / 0 FAIL**、19/19 文件校验和 Hesperus v0.8.1 成品 ZIP 仿真（中文两次冷启与恢复压测；英文冷启 / OBS / 返回）。**此构建没有真机回归记录**；仿真遮挡、长稳、全模式编码与真机恢复结果不能互相替代。恢复逻辑有明确范围，不承诺清除任意软件坏态。

---

**Latent Venus** 是 LUMIX DC-S9（FW 0210）/ Venus Engine 固件研究项目。名字取摄影中的「潜影」（latent image）——能力已存在于相机，等待显影。

本仓库负责 **State 8 Flash 持久化底座、SD 卡自启包与通用 5 栏中英文 OSD 固件**；[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) 是运行期固件调制兄弟项目。底座刷写需要能完整导通的 Type-C / USB 3.0 接口与数据线。

## 当前发布：`v1.4.0`
| 项目 | 中文 | English |
| --- | --- | --- |
| 独立 SD 包（各 8 文件） | [S9_0210_1.4.0_CN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip) · 87,930 B | [S9_0210_1.4.0_EN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip) · 88,086 B |
| `S9CORE.BIN`（大小 / SHA-256） | `57,988 B` · `0x01400101` | `58,032 B` · `0x01400102` |
| `S9CORE.BIN` SHA-256 | `a5b9d349963a169507f5585e3144565f2cd8c320630023d98368e3a58c6ec414` | `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| ZIP SHA-256 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| 双语共用 `S9AUTO.BIN` | `1,912 B` · 三站点预清理 · `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` | 同左 |
| 配套资料 | [发布说明](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [校验列表](03_osd_firmware_pack/v1.4.0/SHA256SUMS.txt) · [构建清单](03_osd_firmware_pack/v1.4.0/v140_manifest.json) · [日志解码器](03_osd_firmware_pack/v1.4.0/decode_full_trace.py) | [Release v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · [ZIP 内的 README](03_osd_firmware_pack/v1.4.0/README_1.4.0.md#english-sd-pack) · 双语共用清单及解码器 |

### 新版仿真画面（Hesperus v0.8.1，非真机拍摄）
| 中文 · OBS 菜单 | English · OBS menu |
| :---: | :---: |
| ![v1.4.0 中文 OBS 菜单仿真](03_osd_firmware_pack/previews/v140_hesperus_menu_zh.png) | ![v1.4.0 English OBS menu simulation](03_osd_firmware_pack/previews/v140_hesperus_menu_en.png) |
[v1.4.0 完整说明 · 校验 · 证据 · 部署 / 回滚](03_osd_firmware_pack/v1.4.0/README_1.4.0.md)。这里只归档实际运行的仿真画面；[v1.3.4 菜单、回放与历史证据](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) 不冒作 v1.4.0 真机结果。

### v1.4.0 更新
- **跨启 / 快照 / 只读校验。** `M3_AREA` 清理与快照新鲜度门控分层，保留规定持久化字段、合法手势与入口；独立验证钩子、池清理等不污染运行态。
- **切换 / 恢复闭环。** 原子回滚、同载体等待、忙碌拒绝、`RESTORE_ALL` 恢复配置 / 载体 / 钩子，保留真实出厂值与失败路径证据。
- **独立 `S9AUTO` 加载器。** 在 DMA 拷贝前同时预清理按键与视频载体钩子；配合本版 CORE 使用，不可搭旧版组件。
- **继承与边界。** 继承公开 v1.3.x 既有 OSD、日志与实验入口；旧版真机和实验证据不转移给本构建。ProRes RAW 为实验入口且与 LT 互斥，完整新编码 / NLE 与长稳未重新验收。

### 验证与边界
| 检查 | 本轮证据 |
| --- | --- |
| 离线 Unicorn | **14 套，808 PASS / 0 FAIL**，含 v1.4.0 的状态、清理、切换、恢复、加载预算测试。 |
| 打包 / 校验 | CN / EN ZIP 各 8 项自检通过，与对应解包与 CORE 输出逐字节一致；`SHA256SUMS.txt` 19 项含双包与解码器。 |
| 仿真 | CN 两次冷启追加、模式切换、原厂 / 卡死恢复 PASS；EN 冷启 / OBS / 返回 PASS；本组仿真前后 Flash 镜像哈希一致。EN 不视同 CN 同等压力回归。 |
| **真机** | **v1.4.0 无实机回归记录，为待验证候选。** 仍要记录实机暖启、连续切换 / 恢复、回放半按、长时日志与录制测试。 |

### 安装、回滚和日志
1. 确认 DC-S9 **FW 0210 / State 8**，先备份 SD 根目录并移走旧 OSD 与旧日志。任选 **一个** v1.4.0 ZIP，把全部 8 文件放卡根：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9MOD.PKG`、`S9MOD.CFG`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`。核对包内 CORE 大小与哈希；不混语言、不跨版本混搭。
2. 拔数据线，关机并拆电池至少 30 秒，再装回正常开机；双击 `2×Q` 唤醒 OBS，先测默认配置。出现异常时保留卡上日志与操作顺序；强制断电和过度复现会丢失现场。
3. `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`；同一解码器可读旧 `S9LOG.BIN`。检查每启动会话的 build、事件、`bad_chunks / trailing_partial_bytes / max_dropped`，不要只看文件大小。
4. 回滚 OSD：移除该套 8 文件，拆电池断电 30 秒，再开机。恢复旧版本须整套替换，见 [v1.3.4 回滚](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)。本 OSD 包只做 RAM 调制，不自行刷写或移除 State 8；底座的独立刷写 / 卸载说明见 [工具与文档](01_state8_base/README.md) 与 [Android 工具](05_android_base_flasher/README.md)。
完整原理、测试计数、日志范围与配套文件清单：[v1.4.0 发布说明](03_osd_firmware_pack/v1.4.0/README_1.4.0.md)。

## 版本归档与致谢
当前先取 **v1.4.0**；[v1.3.4](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) 及更早版本保留为独立归档与 [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases)。完整旧版表在[版本索引](03_osd_firmware_pack/README.md)，[v1.3.4 旧总览与边界](03_osd_firmware_pack/README_v1.3.4_HISTORY.md) 只作历史参考。
贡献：[@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9)（ProRes LT 与测试）、[@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11)（ARRI LogC3 / MakerNote）、[@yshui1](https://github.com/wlxz-v/latent-venus/pull/12)（UNIV 等）、[@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8)、[@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2)，以及 [hesperus-emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1（GPL-3.0-or-later）和上游模块作者。保留者：[@wlxz-v](https://github.com/wlxz-v)。
