# S9 0210 v1.3.1 — SINGLE_POOL_V1 rev2 正式发布说明

> **发布标识：`v1.3.1` · `SINGLE_POOL_V1 rev2` 行为基线 · CN / EN 双语言 8 文件 SD 卡包 · 100% RAM-only · 仅限 LUMIX DC-S9 FW 0210。**
>
> `v1.3.1` 是把已经通过真机 AF 冷开机验证的 **rev2** 的用户可见版本号从 `S9 1.3.0` 升至 `S9 1.3.1` 的正式同步包；CN / EN 两个语言包均从本地化源重新构建并已在 Hesperus 实跑核对。

## 这一版解决的两件事

| 项目 | 根因 | 修复与结果 |
| --- | --- | --- |
| **AF 自动镜头冷开机看不到 OBS 菜单** | AF 冷开机时原厂内存分配器把 OSD 的第二块独立大池放到 S9AUTO 自持池 `H` 的地址范围内；旧版 `__osd_acquire` 检测到帧缓冲区间与 `[H, H+0x50000)` 重叠，返回 `ST_M3_FB_POOL (0x53396F17)`；换池尺寸只是换返回地址，不能根治 | **SINGLE_POOL_V1**：只保留一块由 S9AUTO 创建并发布的 `0x300000` 单池，S9CORE 不再创建第二块 mpl；OSD 帧缓冲作为单池内的保留首块固定位于发布基址 `+0x50000`（HUD/字体区随其后），池尾由 S9CORE 自用。保留原重叠/边界门禁，但新布局从结构上不再与 H 重叠。控制器在 Hesperus 中报告 `H=0x1195be000`、帧槽 `0x11960e000=H+0x50000`、`POOL_RECORD.magic=0x53395058`、`mplid=0x100001a`、`conflict=0`。 |
| **标注 CN 的包实际显示英文 OBS** | 首版 single-pool 打包过程中，中文 `candidate_b.py` 被英文副本覆盖，CN 的 `osd_ui_rc9.json` / `osd_rc9.json` 也是英文文案，因此包名与 SHA 校验都“正确”，但运行的是英文界面 | **rev2**：从中文源恢复 `CN/candidate_b.py`、`CN/osd_ui_rc9.json`（及 CN 字体/UI 资源），与 EN 对称重建。`v1.3.1` 在 rev2 源码上把 CN / EN 的 `text.title` 同步为 `S9 1.3.1`。Hesperus 实跑截图确认 CN 包显示中文菜单（视频模式 / 画质解锁 / 陀螺仪 / 扩展设置 / 系统管理），EN 包显示英文菜单。 |

> 发布包本身没有“运行时自动猜语言”，而是 **CN 与 EN 是两个独立 CORE**。请只解压一个语言包，不要把两套文件混拷到卡根目录。

## 与真机验证版 rev2 的字节关系

`SINGLE_POOL_V1 rev2` 的 CN CORE 已在真机上运行并通过 AF 冷开机检查。`v1.3.1` **未再次刷机做第二遍真机实验**，它的产品代码与 rev2 完全相同，仅每个语言的 UI 标题从 `3→1` 的数字变化，以及模块头内随内容变化的校验字：

| 语言 | `S9CORE.BIN` 字节 | rev2 CORE SHA-256 | v1.3.1 CORE SHA-256 | 与 rev2 差异 |
| --- | ---: | --- | --- | --- |
| CN | 47,480 | `c3fc45cb1afcdca9067b55286d26d4bdd938d66bb10387108663bc272cdd4e69` | `d73848611c7c2f7bf645b25a7c14a7f073ea0670db830cfd2e1554d8003314aa` | 5 B：偏移 `0x08..0x0B` 为随内容变化的头校验字；`0x9EB3` 为 ASCII `'0'→'1'` |
| EN | 47,540 | `266cdf27696c38fe92feb478e3c19659c225be3b7b0777cb3f551c5fe50b4f3b` | `7d38a638c232ffdc333b3b0b31463f3f46f06c2af11645aafd1485b3d2eaad6d` | 同上：`0x08..0x0B` 校验字 + `0x9EB3` ASCII `'0'→'1'` |

`S9AUTO.BIN`、`S9MOD.PKG`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG` 与 rev2 逐字节相同，且 CN / EN 之间也相同。未改动 PKG、原生格式表、S9FONT 或 S9AUTO 机器码。

## 交付文件与 SHA-256

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| `S9_0210_1.3.1_CN.zip` | 79,194 | `8b5ce12edbda0817c6fe0d1d526cb25b6fa15d1bbd7c1957a76e7c3ace1727e0` |
| `S9_0210_1.3.1_EN.zip` | 79,351 | `f9d068a809a88109bdd97d0fe3cfe336a485dfc622267e5347238d12fff698b6` |
| `unpacked_CN/S9CORE.BIN` | 47,480 | `d73848611c7c2f7bf645b25a7c14a7f073ea0670db830cfd2e1554d8003314aa` |
| `unpacked_EN/S9CORE.BIN` | 47,540 | `7d38a638c232ffdc333b3b0b31463f3f46f06c2af11645aafd1485b3d2eaad6d` |
| `unpacked_CN/S9AUTO.BIN` = `unpacked_EN/S9AUTO.BIN` | 1,636 | `91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318` |
| `unpacked_{CN,EN}/S9MOD.PKG` | 115,344 | `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d` |
| `unpacked_{CN,EN}/S9MOD.CFG` | 28 | `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d` |

`SHA256SUMS.txt` 覆盖 **18 项**（2 个 ZIP + 16 个解包文件），全部校验通过。目录内 `v131_manifest.json`、本说明、`decode_wake_diag_log.py` 与 `evidence/` 为随附文档/证据，不属于卡根文件。

## 验证记录（2027-01-01）

### 1. v1.3.1 离线验证

- `verify_single_pool_v1.py`（Unicorn 执行真实生成的 CN / EN 代码）：**TOTAL 24 PASS 24 FAIL 0**；覆盖单池分配、帧槽/HUD 地址、无第二块 `CRE_MPL`、溢出/重叠门禁、日志/降级、ELF 结构等。日志见 `evidence/diag_verify_v131.out`。
- 版本差异以二进制逐字节比较验证，仅上述 5 字节/语言；所有共享模块与 rev2 / 对方语言一致。

### 2. v1.3.1 Hesperus 0.8.1 仿真启动（实际 ZIP）

| 检查 | CN | EN |
| --- | --- | --- |
| 冷启动进入扩展菜单 | PASS，171.2 s | PASS，171.2 s |
| 资源/PKG | `level=1 tab=0 mask=0 mode_cnt=16 indep_cnt=8 rowcount=25 hw_open=1 conflict=0` | 同左 |
| 单池发布/帧槽 | `POOL_RECORD magic=0x53395058 mplid=0x100001a base=0x1195be000`；`H==base true`；`slot=0x11960e000`；`conflict=0` | 同左 |
| 顶栏/语言 | 视觉核对顶栏 **`S9 1.3.1`**，主菜单为简体中文（视频模式 / 画质解锁 / 陀螺仪 / 扩展设置 / 系统管理） | 视觉核对顶栏 **`S9 1.3.1`**，菜单为英文 |
| 进入「画质解锁」页 | `level=1 tab=1 cursor=0`；前三行 PRORES 与 ALL-I 菜单解锁 → PRORES RAW 解锁 → PRORES LT 解锁（画面实际可见） | `QUALITY UNLOCKS` 前三行 PRORES & ALL-I MENU → PRORES RAW UNLOCK → PRORES LT UNLOCK |

截图：`evidence/v131_hesperus_menu_zh.png`、`..._menu_en.png`、`..._quality_zh.png`、`..._quality_en.png`。日志：`evidence/hesperus_smoke_{CN,EN}.out`、`hesperus_tab1_{CN,EN}.out`。机器可读摘要：`evidence/v131_evidence_summary.json`。

> Hesperus 是仿真器，不编码视频，也不等同于真实镜头/电源时序；上表只证明 v1.3.1 打包、加载、界面与单池数据结构在本机仿真下正常。

### 3. 真机证据（SINGLE_POOL_V1 rev2）

真机验证的对象是 **rev2**（UI 顶栏当时为 `S9 1.3.0`，CN 修复版）。主人反馈：AF 自动镜头冷开机按 `2×Q` 已能显示 OBS 菜单，MF 正常。对应卡根 `S9LOG.BIN` / `S9LOG_PREV.BIN` 解码与核验结果：

- 卡上 `S9CORE.BIN` 为 rev2 CN，SHA-256 `c3fc45cb…dd4e69`；`S9AUTO.BIN` 单池哈希 `91523560…b75318`；PKG 未变。
- 主日志 `S9LG v1 cap256 total_seq=126 boot_cnt=4`，未回卷。四次带完整诊断链的启动：D0 相位 `0x10→0x11→0x12→0x13→0x14→0x15→0x16` 全部出现。
- 四次分配均为 `D5 raw=0x00011960F000`、`D6 aligned=0x00011960F000`、`D7 H=0x0001195BF000`、`aligned−H=0x50000`、`D8 mplid=0x0000 alloc_status=OK`、`D9 early_acquire_rc=0`。无 `D1_OSD_FAIL`、无 `D2_DEGRADE`、无旧版 `DC/DB` 六尺寸扫描、无 `FB_POOL`。
- `WAKE_REQ=9`（全部 `wake=3`、`hook_seen=1`、`armed=2`）→ `WAKE_OPEN_OK=9` → `WAKE_CLOSE=9`；`WAKE_OPEN_FAIL=0`；全部关闭 `restore_err=0`。`OSD_GUARD` 的 11 条均健康 HB。
- 归档早期快照 `S9LOG_PREV.BIN`：`total_seq=8 boot_cnt=1`，同一单池分配 `raw/aligned=0x11960F000`、`H=0x1195BF000`、`D8 OK`、`D9 rc=0`。
- 日志本身不带镜头标签，不能单凭文本把某次 boot 标注为 AF；AF 成功由主人现场观察确认，日志证明的是 rev2 的真机分配、启动、九次开通/关闭链完整闭合。

原始/解码日志、报告与机读 JSON 位于 `evidence/real_device_rev2/`；日志解码器为随附 `decode_wake_diag_log.py`（支持 `D0..D9`、`DB/DC`、`WAKE_*` 等事件）。

## 真机使用步骤

1. 确认相机为 **DC-S9 / FW 0210**，备份卡上旧调制文件与日志。如之前留下旧 `S9LOG.BIN`，先移到电脑留档或改名，避免混淆新日志。
2. **只选一个**语言包：中文用 `S9_0210_1.3.1_CN.zip`（或 `unpacked_CN/`），英文用 `S9_0210_1.3.1_EN.zip`（或 `unpacked_EN/`）。将包内 **8 个文件**全部解压覆盖到 SD 卡根目录：`S9AUTO.BIN`、`S9CORE.BIN`、`S9FONT.BIN`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`、`S9MOD.CFG`、`S9MOD.PKG`。不要混用不同版本或 CN/EN 文件。
3. 核对卡根 `S9CORE.BIN`：CN 应为 47,480 B、`d7384861…3314aa`；EN 应为 47,540 B、`7d38a638…eaad6d`。`S9MOD.CFG` 为包内预置的 `03239edf…f798d`（含 SD LOG 与 `2×Q` 热键配置）。
4. 拔 USB → 关机，必要时拆电池静置约 30 秒 → 装回正常开机。自动镜头冷开机后按一次 `2×Q`，确认扩展菜单出现且文案为所选语言（中文包应显示“视频模式 / 画质解锁 / …”，顶栏 `S9 1.3.1`）。手动镜头可作对照。
5. 如需回传日志：保持 SD LOG 开启，正常关机后立刻复制卡根 `S9LOG.BIN` / `S9LOG_PREV.BIN`，不要用旧文件覆盖。解码命令：`python -X utf8 decode_wake_diag_log.py S9LOG.BIN > S9LOG.txt`。

**回退**：用之前已验证的 SINGLE_POOL_V1 rev2 或更早可启动包整套覆盖 8 个文件（不要混用），或删除这 8 个调制文件后断电回原厂。旧版本交付目录保持只读。

## 继承能力与已知边界

- 行为基线继承 v1.3.0：ProRes & All-I、ProRes RAW（实验）、ProRes LT 五档满高、HUD、`apcs` 回放放行、ARRI LogC3 Live View Assist、`UNIV` 陀螺仪/IBIS、HFR、外部字库、S9LOG 等；`S9MOD.PKG` 与 T2R6/v1.3.0 相同，未重新生成。
- **真机结论仅限本轮验证范围**：AF 自动镜头冷开机 OBS 可见、唤醒/关闭日志闭环。`v1.3.1` 本身仅做了版本号字节变更，在离线与仿真验证通过，未另行上机重复实验。
- **未因本次发布变为已验证的项目**：长时间睡眠/唤醒浸泡、录制并发、全部 RAW/LT 模式的实际编码与 NLE 兼容、普通 ProRes 422 5.7K 30p（仍不可用）、RAW 机内回放（仍不支持）。Hesperus 不编码，不能替代这些测试。
- 仅支持 FW 0210；100% RAM-only，不写 Flash / eMMC / EEPROM，EEPROM 禁区 `0x10F810000..0x10F9163FF`。不要绕过 S9CORE 的重叠/范围护栏，不要修改源包的 `S9AUTO.BIN` / `S9CORE.BIN` 后再混用。
