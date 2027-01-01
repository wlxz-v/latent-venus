# S9_0210_Test2R6 — 2027 新年礼物 · 实验档 / Experimental Build

> **历史归档 · Historical archive（2027-01-01 注记，后随 v1.3.1 发布更新）**：Test2R6（`1.2.5test`）是 **v1.3.0 的冻结实验基线**，v1.3.0 与 Test2R6 均已被当前发布 [`v1.3.1`](../../v1.3.1/README_1.3.1.md) 取代，不再是当前下载入口。本文保留原始实验记录；“2027 新年礼物”“最新正式版”等表述均属当时语境。Test2R6 的真机回测、RAW 实际录制、NLE 兼容与 LT 逐档 HUD 仍属历史未决边界，v1.3.0/v1.3.1 均未把它们表述为新增真机结论。

[中文](#中文) · [English](#english) · [交付记录](README_Test2R6.md) · [OSD 总索引](../../README.md)

![Test2R6 中文宣传图](../../previews/promo_test2r6_zh_16x9.png)

> **2027 新年礼物 / A 2027 New Year Gift** — **ProRes LT ＋ ProRes RAW 同包登场。**
> 一份提前拆开的新年礼物：五档满高 ProRes LT 的创作自由，加上原生 ProRes RAW 菜单的实验性一步，全部封装进同一份 CN/EN 实验档。

## 中文

### 实验档 · 先读这一段

**这是历史实验档，不是正式版。** 发布当时的最新正式版为 `v1.1.0`；当前发布以 [`v1.3.1`](../../v1.3.1/README_1.3.1.md) 为准，历史版本索引见 [`v1.3.0`](../../v1.3.0/README_1.3.0.md)。Test2R6 版本号保持 `1.2.5test`，修订标识 `Test2R6`。本档面向愿意回滚、愿意上报日志的测试者，不建议作为生产录制或商业交付依赖。

- **平台**：LUMIX DC-S9，FW `0210`；中文 / English 两个语言包。
- **基线**：`v1.2.3test` 分支线；`Test2R6 = Test2R5 + ProRes RAW 原生菜单 hook 精确修复`。
- **已验证**：CN/EN 包测试通过；状态机 **80/80** 通过；RAW shim 10 条内部跳转、9 条对外跳转逐条核对；R6 在 Hesperus 中打开原生菜单并连续导航稳定。
- **尚未验证**：**R6 真机回测未完成**；RAW 实际录制、外部剪辑软件解码兼容、LT 各帧率顶部 HUD 与录像帧率逐档核对均待真机确认。

### 为什么叫「2027 新年礼物」

- **五档满高 ProRes LT**：`6K`（5952×3968）、`6:5`（3840×3200）、`C4K`（4096×2736）、`4:3`（3840×2880）、`UHD`（3840×2560），均设计为 `23.98p`。包内 LT 共 32 档帧率元数据；HUD 动态帧率由当前 QID 查询原厂 32 档枚举，不再硬编码 `23.98p`，但**仍需真机逐档确认**。
- **原生 ProRes RAW 菜单**：`S9MOD.PKG` 在原生菜单中增加「ProRes RAW」入口，实验性打通 QID `0x22B`、格式 ID 格式 11 的单一路径，目标规格 **C4K 4096×2160 23.98p**，预期 FourCC `aprn`，码率预算约 1.1 Gbps（建议 V60 或更快存储卡）。这只是候选工作路径，**不代表已完成真机 RAW 录制或 NLE 兼容性验证**。
- **两档同包，但不能同时开启**：`ProRes LT (0x011D)` 与 `ProRes RAW (0x011E)` 是互斥的兄弟档，共享 ProRes 底座解锁 `0x000B`，选择其中一个时状态机会复位/自动切换另一个。它们不能同时叠加录制；请把它理解为「同一包里的两条创作路径」。
- **社区积累，一并延续**：Test2R6 建立在 `v1.1.0` 社区成果的延长线上：全格式陀螺仪 / IBIS `UNIV`、ARRI LogC3 实时 Log View Assist、热重启 OSD 唤醒修复等，都是这段旅程里同样值得介绍的更新。

### 特别致谢：为后来者铺路的人

> **这份实验档首先要向 PR 的作者与贡献者致意。**开放协作让个人实验有机会变成社区可用的工具。

| 贡献者 | PR / 内容 | 在 Test2R6 故事中的位置 |
| --- | --- | --- |
| **[@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9)** | **PR #9 · 5 档满高 ProRes LT 核心实现与测试套件** | **ProRes LT 的基石贡献**：`6K` / `6:5` / `C4K` / `4:3` / `UHD` 五档满高与验证套件，后续在 `v1.1.0` 升级为原厂磁贴 UI 和 `apcs` 回放放行；Test2R6 的 LT 路线由此受益 |
| **[@yshui1](https://github.com/wlxz-v/latent-venus/pull/5)** | **PR #5 / #12 · `gyro_ibis_logger` v1.7、全格式 `UNIV`、`12-bit S35`** | 陀螺仪 + IBIS 全格式识别与录制支持矩阵；`UNIV` 已合入 `v1.1.0` |
| **[@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11)** | **PR #11 · ARRI LogC3 实时 Log View Assist 双守卫写入** | 带校验守卫的实时监看修复，并完成回放 MakerNote tag `0x89` 根因分析；已合入 `v1.1.0` |
| **[@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8)** | **PR #8 · `S9AUTO.BIN` 热重启 OSD 唤醒 v1.0.6 移植** | 为 `v1.1.0` 的 `S9AUTO.BIN` v3 唤醒链路根治修复提供关键移植基础 |

**归因说明**：ProRes **LT** 直接受益于 `@vetmiker` 的 PR #9；ProRes **视频 RAW** 菜单路径是 Test2R6 在本地实验线继续完成的原生 hook 集成，**不把 RAW 的实现归功于未提交它的贡献者**。另，`@blink1xxxx1` 的 `S18/14-bit RAW` 属于**静态照片** RAW，不是本档的 ProRes 视频 RAW。

### R6 到底修了什么

Test2R5 中，开启 ProRes 底座后再开启 ProRes RAW，按一次原生 `MenuSet` 会进入初始设置画面「Please set the time zone」，与真机按任意键自动重启的现象吻合。

根因是 `raw.s` 的 9 条对外跳转写成 `open+(原生地址-base)`，而 `open` 在模块内偏移 `+0x98`，汇编后每条对外 `b/bl` 都多跳了 `+0x98`。例如旧包 `0x11C52A8B0` 实际跳到 `0x11C52A948`，`0x11C8B6470` 实际跳到 `0x11C8B6508`，`0x11E7EB204` 实际跳到 `0x11E7EB29C`。

R6 在 RAW 模块首条指令前增加 `raw_start:`，9 条对外跳转改为 `raw_start+(原生地址-base)`，内部调用继续使用 `open+{selector}` / `open+{by_qid}`。修复后 Hesperus 中同一路径可正常打开原生菜单（Image Quality 1），继续发送 `Right` 与四次 `Down` 到达音频页仍稳定，M3 mask 保持 `0x81`，未回到初始设置。

| 验证项 | 证据 | 结果 |
| --- | --- | --- |
| shim 反汇编精确性 | [r6_verify_raw_shim.log](evidence/r6_verify_raw_shim.log) | Capstone 逐条核对 RAW 对象 728 B：10 条内部跳转在模块内，9 条对外跳转与原生地址精确相等 |
| 状态机 / 互斥切换 | [r6_state_machine.log](evidence/r6_state_machine.log) | **TOTAL 80 PASS 80 FAIL 0** |
| CN/EN 包测试 | [r6_test_package.log](evidence/r6_test_package.log) | 双语言包测试通过 |
| 包运行时 | [r6_pkg_runtime.log](evidence/r6_pkg_runtime.log) · [out/pkg_runtime_verify.json](evidence/out/pkg_runtime_verify.json) | CN/EN 均 `ok: true`；M3 模式 16、独立项 8、资产行 25 |
| 失败同步语义 | [r6_fail_sync.log](evidence/r6_fail_sync.log) | fail-sync 回归通过 |
| 仿真复现对照 | [R5 复现：按键回到初始设置](evidence/runtime_r5_raw_menuset_reset.png) · [R6：原生菜单正常打开](evidence/runtime_r6_raw_menu_ok.png) · [R6：连续导航稳定](evidence/runtime_r6_raw_nav_ok.png) | **仅 Hesperus 仿真证据，不等同真机录制验证** |

包审计记录见 [CN audit](evidence/out/pkg_audit_CN.json) / [EN audit](evidence/out/pkg_audit_EN.json)：25 个资产行，LT `0x011D` 401 个 ops（32 档），RAW `0x011E` 16 个 ops，共享控制区 10 处重叠且 RAW 侧 `raw_arena_intruders: 0`，**EEPROM 写入 0**。

### 已知问题与真机待办

1. **R6 真机回测未完成**。先确认 RAW 激活后按原生菜单键、方向键、确认/返回键不再自动重启。
2. **普通 Apple ProRes 直选异常未修复**：激活 ProRes 底座后直接在原生菜单选择普通 Apple ProRes，会出现显示规格异常，按录制跳 ProRes 422 5.7K 并冻结。R6 未改这条底层编码路径，仍需结合真机短测和原生格式表排查。
3. **LT HUD 动态帧率待逐档核对**：`0x011D` 按 QID 查询原厂 32 档枚举，仍需真机确认顶部文字与实际录像帧率；不要仅凭离线 HUD 断言全部真机模式。
4. **LT 回放**：R5 修正了 `apcs` 常驻区错误返回点与寄存器污染，仍需复测未开 LT 时 LT 文件的机内回放。
5. **RAW 输出链路未实测**：菜单可见、导航稳定只说明 UI/hook 路径被修正；实际 RAW 录制、`aprn` FourCC 落盘、曝光与白平衡行为、NLE 解码和帧完整性都需要真机样片验证。

### 包、校验值与试用方式

| 语言 | 压缩包 | 大小 | ZIP SHA-256 |
| --- | --- | ---: | --- |
| 中文 | [S9_0210_Test2R6_CN.zip](S9_0210_Test2R6_CN.zip) | 77,987 B | `2d1043b85222f5bcbedc0855401dfc612fd20058456f206c26949933f57831b9` |
| English | [S9_0210_Test2R6_EN.zip](S9_0210_Test2R6_EN.zip) | 78,152 B | `dff707bbb123c3a75ecb245f7755b54453f88b4d7981b21c68f9140b35dde8fd` |

两个语言包各含 8 个文件；`S9MOD.PKG` 均为 115,344 B，SHA-256 `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d`。完整 18 项校验见 [SHA256SUMS.txt](SHA256SUMS.txt)，机器可读元数据见 [test2r6_manifest.json](test2r6_manifest.json)，原始交付记录见 [README_Test2R6.md](README_Test2R6.md)。

**仅建议愿意回滚的测试者试用**：先阅读原始交付记录与 [OSD 总索引](../../README.md)；备份现有 SD 调制文件与原厂恢复路径；**只选一个语言包**，解压全部 8 个文件到 SD 卡根目录，不要混拷 CN/EN，也不要与 `v1.1.0` 或独立自启包混用；彻底断电后重启。出现编码异常先停止录制，记录当前菜单规格与最后操作序列，并恢复旧包 / 原厂路径。

**启用要点**：LT 与 RAW 都依赖 ProRes 底座解锁（`0x000B`）；LT 是兄弟档，选择 RAW 会自动切走 LT，反之亦然。RAW 请先在可控场景只做短时菜单与短片测试，不要用于不可重来的拍摄。

### 构建证据索引

- [assemble_test2r6_delivery.py](evidence/assemble_test2r6_delivery.py) — 交付归档与压缩包组装脚本
- [build_v125_pkg.py](evidence/build_v125_pkg.py) — 1.2.5test PKG 构建脚本
- [verify_raw_shim.py](evidence/verify_raw_shim.py) — RAW shim 反汇编逐条校验
- [verify_pb_shim.py](evidence/verify_pb_shim.py) — `apcs` 回放 shim 锚点校验
- [verify_state_machine.py](evidence/verify_state_machine.py) / [verify_pkg_runtime.py](evidence/verify_pkg_runtime.py) — 状态机与包运行时验证
- [r6_build.log](evidence/r6_build.log) — 构建日志
- `unpacked_CN/` / `unpacked_EN/` — 对应 ZIP 的原始可审计文件

> 归档证据中的脚本与日志来自本地构建环境；机器相关的绝对路径已替换为 `<LOCAL_WORKSPACE>` / `<LOCAL_SESSION_WORK>` 等占位符，二进制与哈希未改动。

---

## English

### Experimental build — read this first

**This is a historical experimental build, not a stable release.** At the time of its release the latest official build was `v1.1.0`; the current release is [`v1.3.1`](../../v1.3.1/README_1.3.1.md), and the earlier [`v1.3.0`](../../v1.3.0/README_1.3.0.md) is also archived. Test2R6 keeps version `1.2.5test` with revision id `Test2R6`. It is for testers who keep a rollback copy and report logs—not for production recording or commercial delivery.

- **Platform**: LUMIX DC-S9, FW `0210`; Chinese and English packages.
- **Baseline**: `v1.2.3test` line; `Test2R6 = Test2R5 + precision fix for ProRes RAW's native-menu hook`.
- **Verified here**: CN/EN package tests; state machine **80/80**; RAW shim disassembly confirms 10 internal and 9 external branches; Hesperus opens the native menu and survives continuous navigation after RAW activation.
- **Not yet verified**: **R6 real-camera retest is incomplete**; actual RAW recording, NLE decode compatibility, and per-rate LT HUD vs recorded frame rate all await hardware confirmation.

### Why call it a 2027 New Year gift?

- **Five full-height ProRes LT modes**: `6K` (5952×3968), `6:5` (3840×3200), `C4K` (4096×2736), `4:3` (3840×2880), and `UHD` (3840×2560), designed for `23.98p`. The package carries metadata for 32 LT rates; the HUD now resolves the frame rate from the active QID through the stock 32-rate enum instead of hard-coding `23.98p`—but **per-rate real-camera confirmation is still pending**.
- **Native ProRes RAW menu entry**: the PKG adds **ProRes RAW** to the stock menu and experimentally wires a single candidate path using QID `0x22B`, format id `11`: **C4K 4096×2160 at 23.98p**, intended FourCC `aprn`, bitrate budget about 1.1 Gbps (V60 or faster recommended). This is a candidate path only—it does **not** establish that RAW recording or NLE compatibility has been verified on hardware.
- **Both in one package, never active together**: `ProRes LT (0x011D)` and `ProRes RAW (0x011E)` are mutually exclusive sibling profiles sharing the ProRes base unlock `0x000B`. Selecting one resets or switches off the other in the state machine. Think of them as two creative paths in one package, not simultaneous recording.
- **Community work carried forward**: Test2R6 sits on the lineage of `v1.1.0`'s community results—full-format gyro/IBIS `UNIV`, ARRI LogC3 live Log View Assist, warm-reboot OSD wake fixes, and more—all part of the update story worth introducing alongside it.

### Special thanks: those who paved the way

> **This experimental build first pays tribute to the PR authors and contributors.** Open collaboration turns individual experiments into tools the community can use.

| Contributor | PR / work | Place in the Test2R6 story |
| --- | --- | --- |
| **[@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9)** | **PR #9 — core implementation and test suite for five full-height ProRes LT modes** | **The foundation of ProRes LT**: `6K` / `6:5` / `C4K` / `4:3` / `UHD` plus test coverage, later upgraded in `v1.1.0` with native vector tiles and `apcs` playback passthrough. Test2R6's LT path builds on this work |
| **[@yshui1](https://github.com/wlxz-v/latent-venus/pull/5)** | **PR #5 / #12 — `gyro_ibis_logger` v1.7, full-format `UNIV`, `12-bit S35`** | Gyro + IBIS full-format detection and recording support matrix; `UNIV` integrated into `v1.1.0` |
| **[@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11)** | **PR #11 — ARRI LogC3 live Log View Assist guarded writes** | Verified live monitoring with dual guards plus playback MakerNote tag `0x89` root-cause analysis; integrated into `v1.1.0` |
| **[@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8)** | **PR #8 — `S9AUTO.BIN` warm-reboot OSD wake v1.0.6 port** | Key porting foundation for the `S9AUTO.BIN` v3 wake-chain fix in `v1.1.0` |

**Attribution note**: ProRes **LT** benefits directly from `@vetmiker`'s PR #9. The ProRes **video RAW** menu path is the native hook integration continued on this local experimental line in Test2R6—**RAW is not credited to a contributor who did not submit it**. Also, `@blink1xxxx1`'s `S14/14-bit RAW` is **still-photo RAW**, not the ProRes video RAW in this package.

### What R6 actually fixes

In Test2R5, enabling the ProRes base and then ProRes RAW and pressing the stock `MenuSet` key dropped into the initial setup screen "Please set the time zone", matching real hardware's reboot-on-any-key symptom.

Root cause: nine external branches in `raw.s` were written as `open+(native-base)`. Since `open` sits at module offset `+0x98`, every assembled external `b/bl` jumped `+0x98` too far. For example, `0x11C52A8B0` became `0x11C52A948`, `0x11C8B6470` became `0x11C8B6508`, and `0x11E7EB204` became `0x11E7EB29C`.

R6 adds `raw_start:` at the first instruction of the RAW module and rewrites all nine external branches as `raw_start+(native-base)`, keeping `open+{selector}` / `open+{by_qid}` for internal calls. In Hesperus the same path now opens the stock menu (Image Quality 1), then remains stable through `Right` and four `Down` presses to the audio page, with M3 mask still `0x81` and no return to initial setup.

| Check | Evidence | Result |
| --- | --- | --- |
| Shim disassembly accuracy | [r6_verify_raw_shim.log](evidence/r6_verify_raw_shim.log) | Capstone checked the 728 B RAW object: 10 internal branches stay inside the module; 9 external branches land on exact native addresses |
| State machine / mutual exclusion | [r6_state_machine.log](evidence/r6_state_machine.log) | **TOTAL 80 PASS 80 FAIL 0** |
| CN/EN package tests | [r6_test_package.log](evidence/r6_test_package.log) | Both language packages pass |
| Package runtime | [r6_pkg_runtime.log](evidence/r6_pkg_runtime.log) · [out/pkg_runtime_verify.json](evidence/out/pkg_runtime_verify.json) | CN and EN `ok: true`; M3 modes 16, independent items 8, asset rows 25 |
| Failure-sync semantics | [r6_fail_sync.log](evidence/r6_fail_sync.log) | Fail-sync regression passes |
| Simulator before/after | [R5: key returns to initial setup](evidence/runtime_r5_raw_menuset_reset.png) · [R6: native menu opens](evidence/runtime_r6_raw_menu_ok.png) · [R6: stable continuous navigation](evidence/runtime_r6_raw_nav_ok.png) | **Hesperus simulation evidence only—not hardware recording validation** |

Package audit records: [CN audit](evidence/out/pkg_audit_CN.json) / [EN audit](evidence/out/pkg_audit_EN.json). They report 25 asset rows, LT `0x011D` with 401 ops (32 rates), RAW `0x011E` with 16 ops, 10 shared-control overlap sites owned by the RAW side, `raw_arena_intruders: 0`, and **0 EEPROM writes**.

### Known issues and hardware checklist

1. **R6 real-camera validation is incomplete.** First confirm that after RAW activation the stock menu key, arrows, confirm and back no longer reboot the camera.
2. **Direct stock Apple ProRes selection issue remains**: with the ProRes base active, choosing stock Apple ProRes in the native menu can show an abnormal format and, on record, jump into ProRes 422 5.7K and freeze. R6 does not change that underlying encoder path; it still needs short hardware tests against the native format table.
3. **Per-rate LT HUD confirmation pending**: `0x011D` looks up the stock 32-rate enum by QID, but the displayed frame rate must be compared with actual recorded frame rate on hardware. Do not treat offline HUD results as proof for every camera mode.
4. **LT playback**: R5 corrected the wrong return point and register clobber in the resident `apcs` shim. In-camera playback of LT clips with LT disabled still needs retesting.
5. **RAW output pipeline untested**: a visible menu and stable navigation only validate the UI/hook path. Actual RAW recording, `aprn` FourCC on card, exposure and white-balance behavior, NLE decode and frame integrity all require camera-recorded samples.

### Packages, checksums, and trying it safely

| UI | Archive | Size | ZIP SHA-256 |
| --- | --- | ---: | --- |
| Chinese | [S9_0210_Test2R6_CN.zip](S9_0210_Test2R6_CN.zip) | 77,987 B | `2d1043b85222f5bcbedc0855401dfc612fd20058456f206c26949933f57831b9` |
| English | [S9_0210_Test2R6_EN.zip](S9_0210_Test2R6_EN.zip) | 78,152 B | `dff707bbb123c3a75ecb245f7755b54453f88b4d7981b21c68f9140b35dde8fd` |

Each archive contains 8 files. `S9MOD.PKG` is 115,344 B in both, SHA-256 `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d`. All 18 entries are in [SHA256SUMS.txt](SHA256SUMS.txt), machine-readable metadata in [test2r6_manifest.json](test2r6_manifest.json), and the original delivery log in [README_Test2R6.md](README_Test2R6.md).

**For rollback-ready testers only**: read the delivery log and the [OSD index](../../README.md); back up your current SD mod files and stock recovery path; choose **one** language package, extract all 8 files to the SD card root, never mix CN/EN or combine with `v1.1.0` or standalone autostart packs, then fully power-cycle. On any encoding anomaly stop recording, note the menu format and last operation sequence, and restore the previous or stock setup.

**Activation**: LT and RAW both require the ProRes base unlock (`0x000B`). LT and RAW are siblings; selecting RAW switches LT off and vice versa. Use RAW only for short, controlled, repeatable menu and clip tests—never for unrepeatable shots.

### Build evidence index

- [assemble_test2r6_delivery.py](evidence/assemble_test2r6_delivery.py) — delivery assembly and archive packer
- [build_v125_pkg.py](evidence/build_v125_pkg.py) — 1.2.5test PKG builder
- [verify_raw_shim.py](evidence/verify_raw_shim.py) — branch-by-branch RAW shim disassembly verifier
- [verify_pb_shim.py](evidence/verify_pb_shim.py) — `apcs` playback shim anchor verifier
- [verify_state_machine.py](evidence/verify_state_machine.py) / [verify_pkg_runtime.py](evidence/verify_pkg_runtime.py) — state-machine and package runtime validation
- [r6_build.log](evidence/r6_build.log) — build log
- `unpacked_CN/` / `unpacked_EN/` — exact unzipped files for audit

> Evidence scripts and logs come from the local build environment; machine-specific absolute paths were replaced with placeholders such as `<LOCAL_WORKSPACE>` / `<LOCAL_SESSION_WORK>`. Binaries and hashes are unchanged.
