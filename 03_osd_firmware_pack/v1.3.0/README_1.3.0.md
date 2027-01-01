# Latent Venus v1.3.0 — `c5_r3v22` / R3V2.2（历史归档）

> **历史归档说明（仓库副本注记）**：`v1.3.0` 是上一发布，已被当前 [`v1.3.1`](../v1.3.1/README_1.3.1.md) 取代。它包含 R1/R2/R3V2.2 与菜单稳定层改进，但不含 AF 自动镜头冷启动的 SINGLE_POOL 单池修复，也不含 CN 包中文化修复；请勿把本页旧状态中的“当前交付候选 / 仅仿真验证”套用到 v1.3.1。原始归档包、校验和本页正文保留为历史记录，未作改写。

**DC-S9 · FW 0210 · CN / EN 8-file SD pack · 100% RAM-only**

- 当前交付候选：**v1.3.0**，构建阶段 `c5_r3v22`（R3 稳定层 **R3V2.2**）。
- 界面顶栏版本标识：`S9 1.3.0`；包名、目录和 `v130_manifest.json` 统一为 `1.3.0`。
- 验证范围：离线 Unicorn、包结构/运行期、状态机与 **Hesperus 0.8.1 DRAM 注入仿真**全部通过；**真机唤醒浸泡尚未执行**。本包是经过仿真验证的当前候选，不宣称已完成实机验收。

## 交付内容

| 项目 | 文件 |
| --- | --- |
| 中文 SD 卡包 | [`S9_0210_1.3.0_CN.zip`](S9_0210_1.3.0_CN.zip)（78,903 B，8 文件） |
| English SD card pack | [`S9_0210_1.3.0_EN.zip`](S9_0210_1.3.0_EN.zip)（79,080 B，8 文件） |
| 可直接拷卡目录 | [`unpacked_CN/`](unpacked_CN/)、[`unpacked_EN/`](unpacked_EN/) |
| 校验清单 | [`SHA256SUMS.txt`](SHA256SUMS.txt)（18 项）、[`v130_manifest.json`](v130_manifest.json) |
| 仿真证据 | [`evidence/`](evidence/)（Hesperus CN/EN 报告、日志与摘要） |

两个语言包各含 8 个文件：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG`、`S9MOD.PKG`。

| 语言 | ZIP 字节数 | ZIP SHA-256 | S9CORE.BIN 字节数 | S9CORE.BIN SHA-256 |
| --- | ---: | --- | ---: | --- |
| 中文 | 78,903 | `dea6c27d8f97b73fbc6db80b71aafefecfb880c352b1e714d11da925cbfb29bd` | 46,712 | `7e7edf350ff942159d45c68e3a81bf331fa1dad032a4fa589567ac526a00b944` |
| English | 79,080 | `269697913341ee59793811a49b928c12b079b8ef6d4394d77616e53b66b369f6` | 46,772 | `c4204ec4229e7c713c8216d3f435b3385ce9417dbf72b5303487941293c8f1bf` |

`S9MOD.PKG` 两个语言包相同，115,344 B，SHA-256 `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d`，与 T2R6 冻结基线逐字节一致；本版没有修改原生格式表 `0x11E5B0000`。

校验方法（在本目录执行）：

```bash
sha256sum -c SHA256SUMS.txt
# 期望：18 项全部 OK
```

## v1.3.0 改了什么

相对 `Test2R6`（`1.2.5test`）冻结基线，v1.3.0 只做四件事：

| 编号 | 目标 | 落地结果 |
| --- | --- | --- |
| **R1** | ProRes 三个入口排到一起 | 「画质解锁」首屏前三项依次为 **ProRes & All-I 菜单解锁 → ProRes RAW 解锁 → ProRes LT 解锁**（EN：`PRORES & ALL-I MENU` → `PRORES RAW UNLOCK` → `PRORES LT UNLOCK`）。 |
| **R2** | 清理完全重复的隐藏菜单 | 枚举表 25 行；只把同 profile、同操作指纹的重复项 `0x010C` 从枚举中排除。`0x0106` 等独立项保留；PKG 格式表与缓存零改动。 |
| **R3** | 菜单 / 唤醒稳定性系统优化 | 看门狗维护 `req_streak`，孤立请求累计到 300 tick 熔断并锁存 `trip`；R3V2.2 在熔断后对原生 OBS 开窗 **fail-open**，并新增 4 个可观测字段。 |
| **R4** | 版本统一 1.3.0 | UI 顶栏显示 `S9 1.3.0`；包名、目录、manifest 全部统一。 |

### 继承自 T2R6 基线的能力

- **ProRes LT 五档满高**：`6K` / `6:5` / `C4K` / `4:3` / `UHD`（设计为 23.98p）及原厂 3 格矢量磁贴 UI；Live 顶栏 HUD 按当前 QID 动态显示帧率；`apcs` 机内回放放行 shim 常驻底座 `0x000B`。
- **ProRes RAW 解锁菜单**：与 ProRes LT 为互斥兄弟档，共享 ProRes 底座 `0x000B`，自动切换，不能同时开启录制。R6 修正了 RAW 模块 9 条对外跳转偏移。
- **ProRes 底座既有能力**：ARRI LogC3 实时 Log View Assist（两处带守卫写入）、全格式 `UNIV` 陀螺仪 / IBIS 记录、`S9AUTO.BIN` v3 唤醒修复、4 档 HFR 100/120p、UHS-I SDR104、`1/16000s` 照片电子快门、外置 `S9FONT.BIN` 字库、`S9LOG` 黑匣子日志。
- 以上均为 **T2R6 已有实现**，v1.3.0 只改菜单数据/排序与 R3 代码，不重写这些模块。具体真机结论以 T2R6 原始记录为准。

## R3V2.2：熔断后 fail-open + 可观测计数器

相对 R3V2.1（`c4_r3v21`），本轮只改 `S9CORE.BIN` 的 R3 子程序；其余卡文件与基线一致。依据计划 S3「超时/未知态 fail-open」与 S4「熔断（OBS 纯放行，重启或显式恢复）」。

### O1 开窗门 `__r3_open_gate` 判定表（按顺序）

| 条件 | 结果 | 计数 / 副作用 |
| --- | --- | --- |
| 块头 magic 非本模块（异己 / 部分零块） | 放行，返回 1 | R3 零写入 |
| magic 为 V1/V2 但 `__r3_hdr` 自检失败（canary/len 不符） | **拒绝**，返回 0 | `deny_count++` |
| `trip != 0`（熔断锁存，**不再检查 REC_FLAG**） | **放行**，原生继续开 OBS | `trip_pass_count(+0x5C)++` → `gen++` → 环事件 `0x21`，返回 1 |
| `trip = 0` 且 `REC_FLAG != 0`（未熔断、录制中） | **拒绝**，返回 0 | `deny_count++`，环事件 arg0=2（录制拒绝） |
| `trip = 0` 且 `REC_FLAG = 0` | 放行 | `gen++`，环允许事件 |

熔断标志保持锁存、不自动清除，`tick` 继续推进。看门狗对孤立 `HW_REQ` 的锁存逻辑不变：`trip=1`、`trip_count=1`、`timeout_count=1`、`trip_reason=3`，不取消、不清 M3 标志。

### O2 可观测字段（`R3+0x50..+0x5F`）

头长仍 `0x100`，magic `0x52335632`、canary `0xC3A55A5A`、len `0x100` 均不变；从 `c3_wake` / `c4_r3v21` 覆盖升级（有效头）时原地补齐字段并保留既有 `gen/trip/tick`；R3V1（`0x52335631`）走冷重初始化。各计数器 32 位回绕。

| 偏移 | 名称 | 写入时机 | 语义 |
| --- | --- | --- | --- |
| `+0x50` | `diag_marker` | 冷初始化；缺 marker 的旧有效头升级 | 常量 `0x52334F50`（ASCII `R3OP`），标识 R3V2.2 字段就绪 |
| `+0x54` | `overlay_exempt_ticks` | `__r3_tick` 覆盖层豁免分支内自增 | 覆盖层豁免期间的 tick 计数（W-A 79；W-C CN 79→351、EN 79→350） |
| `+0x58` | `open_ticks` | `__r3_tick` 主路径，非覆盖层且 `M3_HW_OPEN(+0x340) != 0` | 观察到 OBS 处于打开态的 worker tick 数 |
| `+0x5C` | `trip_pass_count` | 开窗门在 `trip=1` 下放行一次即 +1 | 熔断锁存下仍成功放行的开窗次数 |

## 本轮验证结果（2027-01-01）

| 项目 | 结果 |
| --- | --- |
| 离线 Unicorn `verify_v130_r3.py` | **TOTAL 126 PASS 126 FAIL 0**（fail-open、marker/计数器、旧块原地升级、回绕） |
| 离线 R1 矩阵 `verify_v130_r1.py` | **R1 MATRIX PASS**：25 行，16 可见模式 + 8 独立项 + 还原项；`0x0106` 保留，`0x010C` 仅枚举去除 |
| 状态机 `verify_state_machine.py` | **80/80 PASS** |
| PKG 运行期 `verify_pkg_runtime.py` | CN / EN **PASS** |
| `test2r1` / `verify_pb` / `verify_raw` shim | **PASS** |
| Hesperus CN `run_r322.py CN` | **59/59 checks PASS**，318.4 s，0 失败 |
| Hesperus EN `run_r322.py EN` | **61/61 checks PASS**，321.4 s，0 失败 |
| `sha256sum -c SHA256SUMS.txt` | **18/18 OK** |
| 真机唤醒浸泡 / 录制并发实测 | **尚未执行** |

Hesperus 0.8.1 DRAM 注入关键读数（CN / EN 结论一致）：

- **W-A 覆盖层保持**：`state=6 gen=6 transitions=4 trip=0`；`REQ/WAIT_KEY` 保持，`WAIT_TICKS=PIN_TICKS=79`；`overlay_exempt_ticks` 0→79，`trip_pass=0`。
- **W-B 活跃 pin wait**：CN 8 个采样、EN 9 个采样，`REQ/WAIT_KEY` 保持、`req_streak=0`、无 trip/timeout/cancel/deny；原生菜单随后完成开窗（tick 20060–20061，gen 6）。
- **W-C 长覆盖层**：累计 tick 越过 300（CN 351、EN 350）**不熔断**，`trip_pass=0 deny=0`，`overlay_exempt_ticks` 与覆盖 tick 增量严格相等。
- **W-D 锁存后的被动性**：CN 9 步 / EN 10 步全程 `trip=1 trip_count=0 cancel=timeout=deny=0 state=0`，gen 不变，tick 继续推进。
- **W-E 熔断锁存下开窗**：`hw_open=1 rowcount=25 mode_cnt=16 indep_cnt=8 conflict=0`；`trip=1 trip_count=0 trip_pass 0→1 deny=0`；gen 5→6，`ring_widx 4→5`，tick 20057→21354（CN）/ 21358（EN）。
- **W-F 真实孤立超时后 fail-open**：先触发看门狗（`trip=1 trip_count=1 timeout_count=1 trip_reason=3 req_streak=300 cancel=0 state=0 tick=20062`），随后原生开窗完成：`HW_OPEN=1 REQ=1 WAIT_KEY=1 WAIT_TICKS=4 PIN_TICKS=5`，`hw_open=1 rows=25 mode_cnt=16 indep_cnt=8 conflict=0`，`trip_pass=1 deny=0`，gen 6→8，`ring_widx=8`；窗口末 `trip` 仍为 1，tick 越过干净关闭基线 20057。
- 测试参数：W-F 等待窗口 `+3M` 指令时 EN 停在 pin-wait 中段（`HW_OPEN=0 PIN_TICKS=4 tick=20061`），最终 CN/EN 统一用 `+12M` 指令窗口后两语均完成开窗。这是仿真采样窗口选择，不改变 300 tick 熔断阈值。

证据文件：[`evidence/c3_report_CN.json`](evidence/c3_report_CN.json)、[`evidence/c3_report_EN.json`](evidence/c3_report_EN.json)、[`evidence/hesperus_c5_CN.log`](evidence/hesperus_c5_CN.log)、[`evidence/hesperus_c5_EN.log`](evidence/hesperus_c5_EN.log)、[`evidence/v130_r3v22_hesperus_summary.json`](evidence/v130_r3v22_hesperus_summary.json)。两份报告所有 check 均为 `ok=true`。

## 部署与回滚

1. 确认相机为 **DC-S9 / FW 0210** 且已安装 **State 8** 底座（[`01_state8_base/`](../../01_state8_base/)，Android 可用 [`05_android_base_flasher/`](../../05_android_base_flasher/)）。
2. 备份并移除 SD 卡根目录旧版调制文件；**只选一个**语言包：CN 或 EN。把该包内全部 **8 个文件**复制到 SD 卡根目录，不要混拷两个语言包或独立自启包。
3. 拔掉 USB → 关机 → 拆下电池静置 30 秒 → 装回电池正常开机。
4. 默认同时按 **`BACK + Q`** 唤醒扩展菜单；`扩展设置 → 唤醒按键` 可改其他组合。画质解锁首屏前 3 项即 ProRes & All-I、ProRes RAW、ProRes LT。
5. **回滚**：删除 SD 卡根目录上述 8 个文件 → 拆电池 30 秒 → 正常开机。彻底卸载 State 8 请在 PC 工具菜单选择 `[6]`（见根目录工具说明）。

## 已知边界（请勿外推为已实现）

- **仅仿真验证**：上述全部为离线 Unicorn 与 Hesperus 0.8.1 DRAM 注入结果。Hesperus 不编码、不完整模拟传感器/镜头/电源时序，**不能证明真实录像正常、录制不冻结或长时间睡眠唤醒稳定**。
- **真机待测清单**：按顺序先备份原卡；在短时可控场景下验证睡眠/唤醒多次循环、半按快门、镜头伸缩、原生菜单反复开关、原生录制并发以及长覆盖层（>300 tick 等效负载）；确认 R3 计数器与实机行为后再用于正式拍摄。
- `tick` 是 worker 调用节拍，不是墙钟毫秒；300 tick 阈值需按真机负载校准。R3 `state` 是 worker tick 采样镜像，不是实时硬件状态。
- `open_ticks(+0x58)` 只在 tick 执行当下读取 `HW_OPEN`；若原生开窗完成于两次 tick 之间（如 W-F 窗口末段），`open_ticks` 可能保持 0 而 `trip_pass`/事件环已增长。其自增逻辑由 Unicorn 单测覆盖。
- 覆盖层（`UI_MODE_BUSY` / `REC_FLAG`）持有期间真正孤立的 `REQ` 仍不会熔断（原有设计，未改）。
- 状态 1/5/7、CRC/滚动校验（仍仅 magic+canary+len）、generation 绑定回调/输入仲裁、完整多控制器锁定均未实现。
- R3V2.2 的 fail-open 只指「看门狗熔断锁存后放行 OBS（即使 `REC_FLAG` 置位）」与「异己/不可信块放行」；未熔断（`trip=0`）且录制中的开窗拒绝、以及自身头损坏拒绝保持不变。
- **ProRes RAW**：沿用 T2R6 的实验性解锁与互斥切换，不承诺所有真机录制规格或 NLE 解码；实际 RAW 输出、帧完整性与 NLE 兼容性需按 T2R6 原始记录单独验证。
- **普通 ProRes 422 5.7K 30p 录制**不可用，根因未定，不在 v1.3.0 承诺内；不要合并已否决的 5KPROBE。
- **ProRes RAW 机内回放**不支持（无缩略图/时长/不显示），外部解码生态另行验证。
- R7 系列的格式表/缓存过滤实验已证伪（破坏原生下拉或仍绘灰 RAW 行），本包不包含。
- 严禁写入 EEPROM 禁区 `0x10F810000..0x10F9163FF`；本包 100% RAM-only，不写 Flash / eMMC / EEPROM。

## 交付谱系

`c1_r1`（仅 R1 行表）→ `c2_r3`（R3 初版，已被取代）→ `c3_wake`（R3-WAKE-V2）→ `c4_r3v21`（R3V2.1）→ **`c5_r3v22`（R3V2.2，本包）**。历史阶段只作构建留痕，不再作为对外下载入口；旧版 `vTest2R6_delivery` 与既有归档保持只读。

[返回 OSD 固件包索引](../README.md) · [项目总览](../../README.md)
