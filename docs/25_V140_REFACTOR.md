# latent-venus S9 固件 · v1.4.0 系统化重构与审计修复记录

> **状态提示**：离线验证已全部通过（**14/14** 套件，**808 PASS / 0 FAIL**），Hesperus v0.8.1 双语双启 + 连续视频模式切换与卡死恢复全机仿真已通过（**`HESPERUS_EMU_PASS`**），交付包已生成并自校验 **19/19**。**真机回归尚未完成，禁止在真机回归通过前执行 GitHub Release 或推送发布。**

- 版本：`v1.4.0`（工作代号 `s9-fw-v140`，目标机型 Panasonic LUMIX DC-S9 / FW 0210）
- 独立源码根：`<local-build>\`（与旧目录 `<local-build>\`、`<local-build>\` 完全解耦）
- 日期：2027-01-02
- 硬约束：100% RAM-only；运行时 Hook 严格 4 字节函数入口；EEPROM 禁区 `0x10F810000..0x10F9163FF` 零接触；CN/EN 独立产出 `S9CORE.BIN`。

---

## 1. 构建产物与 SHA-256（锁定基线）

| 文件 | 大小 | 关键偏移 / Tag | SHA-256 |
| --- | ---: | --- | --- |
| `S9CORE_CN.BIN` | 57,988 B | `osd_code=0xD618`, tag `0x01400101` | `a5b9d349963a169507f5585e3144565f2cd8c320630023d98368e3a58c6ec414` |
| `S9CORE_EN.BIN` | 58,032 B | `osd_code=0xD644`, tag `0x01400102` | `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| `S9AUTO.BIN` | 1,912 B | body `0x768 <= 0x7E0` (3-site unhook) | `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` |
| `S9FONT.BIN` | 20,088 B | 26×26 CJK `S9F1` | `ee72c799b5e25b86f0e9169e95160292ecfec36c862549fbc5b1159d3bc28f5e` |
| `S9MOD.CFG` | 28 B | `0xB0 / 3` 默认配置 | `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d` |

预算余量（相对软上限 `60,000 B` / 代码体硬上限 `65,472 B` = `0xFFC0`）：
- CN：软余量 `2,012 B`，较 v1.3.4（`58,524 B`）缩小 **`-536 B`**。
- EN：软余量 `1,968 B`，较 v1.3.4（`58,568 B`）缩小 **`-536 B`**。
- `PB_LEGACY=True` 内存参考构建：CN `59,560 B`（`5e073f93dc9830d8...`）、EN `59,604 B`（`8f203544b97706c5...`）。**注意**：v1.4.0 的 `PB_LEGACY=True` 仅用于对比传统 `0x50..0x59` 分支体积，**不再与 v1.3.4 `S9CORE.BIN` 字节一致**（因 v1.4.0 增加了 `STATE_SNAP`、`SS_VALID`、无条件洗池、`__hook_verify` 与视频模式切换/恢复原子化修复）。

---

## 2. 阶段 0：独立源码根与上游资产闭合

- 在 `<local-build>\` 建立完全独立工程，`sdk/` 原样收录最小闭包（无任何补丁、不依赖 `<local-build>\`）。
- `assets/` 收录 5 个冻结上游二进制（`S9AUTO_base_v133.BIN`、`S9MOD.PKG`、`S9GYRA.BIN`、`S9GYRO.CFG`、`S9GYRO.DAT`），由 `assets/SHA256SUMS.txt` 每次构建前强制校验 5/5。
- `firmware/s9core/i18n/` 合并去重 `osd_cjk_font_rc28.json` 与 `s9font_ext.py`，统一由 `osd_compiler.py` 输出字库与 CN/EN 菜单表。
- `firmware/s9auto/build_s9auto.py` 临时目录固定在 ASCII 路径 `out/` 内（规避 Windows LLVM `clang.exe` 非 ASCII 用户名路径权限问题）。

---

## 3. 阶段 1：审计 Bug 修复与两级 `STATE_SNAP` 体系

### 3.1 缺陷修复清单（P0 / P1 / P2）

| 级别 | 问题 | 修复与验证 |
| --- | --- | --- |
| **P0-1** | 冷启清零抹掉 `__entry` 写入的 `M3_WORKER_PRI (0x408)`，可导致 Stage-1 重入并发拉起第二个 worker；冷启 `M3_ENTRY_COUNT` 递增未初始化内存；`__already_stale` 误跳 `__fresh_entry` 将 `KIND=3` 改写为 `1` 并双增计数 | `_render_m3_entry` 改为 **5 项白名单**无条件洗池（`M3_PERSIST` `0x480..0x49F`、`M3_HW_BOOT_GESTURE` `0x508`、`M3_WORKER_PRI` `0x408`、`M3_ENTRY_KIND` `0x5EC`、`M3_ENTRY_COUNT` `0x5F0`）；`__fresh_entry`/`__already_stale` 先校验 `M3_AREA_VER_OFF == M3_MAGIC_V14` 再递增，`__already_stale` 跳 `__fresh_entry_init` 保留 `KIND=3`（`test_dirty_pool.py` 58/0） |
| **P0-2** | 13 处 `__trace_snap_emit` 调用点中有 6 处（`SNAP(12/9/10/7/11/8)`）可能输出过期或撕裂的 `STATE_SNAP` | 新增 `SS_VALID`（`0x70`，**4 位**新鲜度掩码）并在 `__trace_snap_emit` 入口校验 `bit 0..2 == 7` 与 `bit 3`；在 `LAYER0_BYTE0_SET(0, 0xBF)` 后及 `__hm_sleep` 末尾清零 `SS_VALID`（`test_v140_core.py` `SNAP(7/9/12)` 全部刷新通过） |
| **P1-1** | 暖启跳过清池导致 32 个 `[0x000, 0x700)` 槽位残留（含 `M3_GYRO_DATMAGIC`） | 移除 `b.eq __m3_pool_clean` 暖启跳过分支，使用 `sub sp, sp, #0x30` 保存白名单、`0xD2` 次 8B `str xzr` 清零 `[0x000, 0x690)` 后恢复并写入 `M3_MAGIC_V14` 与 `M3_PENDING_ROW=0xFFFFFFFF` |
| **P1-2** | 回放脚本按 8 而非 80（`cntvct_el0/2400` 单位为 0.1 ms，8 ms = 80 单位）步进，且未拆分多启动 `S9TRACE.BIN` 会话，漏报黑屏段 | 重写 `tests/test_replay.py` 按 `boot_id`/时间回退拆会话并校验 chunk XOR，按 80 单位回放真实 `S9TRACE.BIN`：**v1.3.2 `1/1`、v1.3.3 `7/7` 已武装 + `1` 未武装忽略，0 漏报，全部精确在第 20 tick 恢复** |
| **P1-3** | `verify_wd_support.py` 伪套件、`verify_v130_r1.py` 未计数、`verify_ldr_budget.py` 受 HB 误触发影响，以及旧草稿 5 处事实错误 | `wd_support.py` 降级为辅助模块；13 套测试全部接入 `verify_all.py` 严格计数；`test_ldr_budget.py` 在 `__trace_flush_tick` 前即时同步 `cntvct_el0` 并校验 `hb_ticks == 1`；修正全部 5 处文档错误 |
| **P1-4** | 两级 `__state_sample` 首版在回放退出首拍（`UI0: 2→1`）因 `M3_L0B0_WIN==0` 跳过 Tier 3 导致 `SS_AND_L0` 仍为 0，丢掉 1 tick（21 tick 恢复） | 将 `SS_VALID` 细化为 4 位（`bit0` 核心、`bit1` guard、`bit2` trace、`bit3` 全量 L0/L1+DIFFMASK）；`__l0b0_guard_tick` 第 9 步改用对齐字级 `AND(L0[1..20])`（`ldr`+`ldp`+`ldrb` 移位规约），消除 1 tick 延迟并省去普通拍 42B 拷贝 |
| **P2** | `a64sim` `_store()` 不支持后索引写回 | 所有新增/修改汇编严格禁止后索引 `str`/`strb`/`strh`（静态 Capstone 审计 0 命中）；KeyHook（`__log_push_s9log_only`）为无锁写入 `S9LOG` 环，而 `S9TRACE` 主环严格仅由 worker 写入 |

### 3.2 新增只读钩子校验 `__hook_verify` 与 Feature 接线

- 新增纯只读 `__hook_verify`（0 写入，保持 callee-saved 与 `sp`）：返回 `0=OWN_INSTALLED`、`1=STOCK`、`2=CROSS_S9A2`、`3=FOREIGN`；`tests/test_warm_residual_hooks.py` 32/0 全绿。
- 完整接线 `FEATURES["WARM_UNHOOK"]`、`FEATURES["L0B0_GUARD"]`、`FEATURES["FULL_TRACE"]`、`FEATURES["PREV_PROTECT"]`。
- 在 `__trace_snap_emit` 与 `__tft_sig` 中使用基址对齐的 `ldp w` 成对读取，保持 `0x90..0x95` 输出逐位一致。

### 3.3 实测 `ldr/ldp` 负载预算（CN 与 EN 完全一致）

| 场景 | v1.3.4 总 load | v1.4.0 总 load | 细分与说明 |
| --- | ---: | ---: | --- |
| `trace_en=1` 普通拍（`win=200`, `L0[0]=0`, `COMB0=0`） | `85` | **`78`** (`-7`) | `sample=16, guard=18, log=2, tf=42`（`ins: 344 -> 299`，`hb_ticks==1`） |
| `__l0b0_guard_tick`（活动 `WIN` 防抖） | `40` | **`18`** (`-55%`) | 字级 `AND(L0[1..20])` + `STATE_SNAP` 复用 |
| `__trace_snap_emit`（1 块 `0x90..0x95`） | `198` | **`186`** (`-12`) | 普通拍 `186`；HB 后 `L0/L1` 已缓存仅 **`143`** |
| `trace_en=1` 健康 LV 空闲（`win=0`） | `50` | `62` (`+12`) | `sample=13, guard=5, log=2, tf=42`（`hb_ticks==1`） |
| `trace_en=1` HB 拍（每 625 拍 / 5 s） | `114` | `148` (`+34`) | 低频懒加载 21B `L0/L1` + `SS_DIFFMASK` |
| `trace_en=0` 空闲拍 | `11` | **`18`** (`<= 25`) | 较早期 v1.4.0（`71`）下降 `-74.6%` |

---

## 4. 阶段 2：零漂移模块化拆分

将 15,260 行单文件 `core.py` 拆分为职责清晰的包结构（保持与阶段 1 黄金 SHA-256 **0 字节漂移**）：
- `firmware/s9core/core.py`：精简门面（**293 行** `< 400`），保留全部对外 API 与 `__all__`。
- `firmware/s9core/addresses.py`：FW 0210 地址、原厂指令字、键位掩码、PKG/CB/STAGES/STATUS、UI 几何、`HIDDEN_VIDEO_PROFILE_IDS`。
- `firmware/s9core/layout.py`：声明式 `M3_SLOTS`（160）、`TR_CTL_SLOTS`（38）、`STATE_SNAP_SLOTS`（19），import 时自动执行 `validate_layout()`（校验 0 重叠、4B 对齐、`m3_tail=31,264 <= m3_cap=32,768`、5 项白名单一致性）。
- `firmware/s9core/asm_utils.py`：`_mov`、`_mov_u32_fixed`、`_mov_add`、`_label_offset_in_source`。
- `firmware/s9core/ui_context.py`：按语言构建菜单表、字符串池、`data_blobs()` 与显式 `_CTX`。
- `firmware/s9core/asm/`：按原黄金输出顺序拆分 10 个子模块（`boot_entry.py`、`profiles_carrier.py`、`hooks.py`、`osd_menu.py`、`gyro.py`、`hw_display.py`、`log_trace.py`、`state_snap.py`、`layer0_guard.py`、`sdfix.py`）。

---

## 5. 阶段 3：统一构建 CLI、交付包与文档一致性守卫

- `tools/build.py`（`--all` / `--core-only` / `--package`）：先校验 `assets/SHA256SUMS.txt` 5/5，构建 `S9AUTO.BIN`、`S9FONT.BIN`、`S9MOD.CFG` 与 CN/EN `S9CORE_*.BIN`，写入 `out/budget_report.json`，组装确定性时间戳 `out/delivery/`（`unpacked_CN/`、`unpacked_EN/`、`S9_0210_1.4.0_{CN,EN}.zip`、`decode_full_trace.py`、`SHA256SUMS.txt` 自校验 **19/19**、`v140_manifest.json`）。
- `tools/doc_sync_check.py`：读取 `out/delivery/v140_manifest.json`、`out/budget_report.json`、`out/verify_report.json`，强制校验主文档与两份同步副本字节一致、尺寸/偏移/SHA-256 前缀、`14/14` 与 `808` PASS 计数及 0 条过期错误表述。
- 旧草稿 5 处错误已全部修正：
  1. 明确回放输入文件为 **`S9TRACE.BIN`**（而非 `S9LOG.BIN`）；
  2. 统一为无条件洗池策略，移除矛盾描述；
  3. 移除 `PB_LEGACY=True` 与 v1.3.4 字节相同的失实表述；
  4. 准确说明 `SS_DIFFMASK` 仅在 HB / `SNAP` 懒加载，普通拍 `AND(L0[1..20])` 采用字级规约；
  5. 准确记录洗池栈帧为 `sub sp, sp, #0x30`（保存 `0x480..0x49F` 8 字 + 4 个标量槽 `0x508/0x408/0x5EC/0x5F0`）。

---

## 6. 视频模式连续切换 / 恢复原厂 / 暖启死锁修复

修复了导致连续切换视频模式（`kind==2`）后状态异常、卡死在单个模式、`"恢复完全原厂"` 失效、关机重启无法恢复（仅抠电池断电清 DRAM 可恢复）的 **7 个耦合缺陷**：

1. **`__m3_switch` 原子化与前置校验**（`profiles_carrier.py`）：
   - `__m3_act_guard` 在硬件模式下 `UI_MODE_BUSY_VA != 0` 时返回 `1`（忙碌），禁止切换期间写入；
   - Phase 0 在销毁旧模式 A 之前完成 24Hz HFR、ProRes LT 重叠站点（`0x11CA8E054 == 0x146C9834` 与 `S2/S21` 冲突）、`__m3_act_guard`、`__carrier_gate`、**无条件 `FW_MOV_KIND == 6`**（即使 `M3_CARRIER_ORIG != 0`）检查；
   - Phase 2 precheck 失败时调用 `__m3_scrub_all_k2(preserve_lt=1, force_zero_scratch=1)` 自愈孤立 `kind==2` 补丁并重试一次；
   - `__sw_apply_fail` 与 `__sw_carrier_fail` 原子回滚目标档位、清 `SCRATCH_MODE`、置 `active_mode_id=0`、调用 `__carrier_restore` 并持久化 `S9MOD.CFG`。
2. **`__m3_restore_all` 无条件彻底恢复**：取消开机重放，调用 `__m3_scrub_all_k2(1, 1)`（即使 `active_mode_id == 0` 也全扫恢复全部脏 `kind==2` 补丁并清 `SCRATCH_MODE`），无条件调用 `__carrier_restore`（不因非 MOV / `ORIG==0` / `MODE_RELOAD` 失败中止 `kind==1` 与 `S9MOD.CFG` 恢复）。
3. **`__carrier_restore` 尽力还原 + 无条件解除挂钩与清状态**：在 `ORIG==0 && FW_MOV_KIND==6` 时通过 `__carrier_read_stock_orig` 检测暖启漂移；无论还原是否执行成功，均清零 `ORIG/TARGET/PREV_KIND/ERR` 并移除 `0x11C973550` / `0x11C8B65B0` 钩子，返回 `0`。
4. **同载体 bounce 异步收敛与并发门禁**：新增 `__ca_wait_settle`（bounce 后 `40 ms` + 最多 `30×10 ms` 轮询 `UI_MODE_BUSY==0`；提交后 `24 ms` + 最多 `20×10 ms`）；`__carrier_apply` 入口拒绝 `UI_MODE_BUSY != 0`；`__carrier_tick` 增加 `__hw_liveview_ok` 门禁。
5. **`__m3_persist_save` 与开机重放取消**：`__ps_early` 显式返回 `w0=0`；新增 `__m3_cancel_boot_replay`，在 `__mas_fire`、`__msdr_write`、`__mra_soft`、`__mvr_soft`、`__m3_restore_all` 清除 `M3_CFG_SOURCE/REPLAY_PEND/REPLAY_TICKS/SD_RETRY_CNT`。
6. **暖启清理、真出厂载体读取与 `S9AUTO.BIN` 3 站点预清理**：
   - 新增 `__carrier_read_stock_orig` 经由既有固件指针槽 `[0x11C9736E8]+0xFBAC` 读取真出厂 MOV 档位（`S9CORE.BIN` 代码与数据区零新增 EEPROM 字面量），回退至 `[FW_MOV_QUAL_VA]`；
   - `__hm_boot_replay` 与 `__m3_resume_saved`（`M3_CFG_MODE==0` / 手动模式 / 24Hz 丢弃）调用 `__m3_scrub_all_k2(1, 0)` + `__carrier_unhook_if_live`（干净冷启 **0 写入**）；
   - `firmware/s9auto/build_s9auto.py` 升级为 3 项表驱动循环，DMA 前同时还原 `KEY_SCAN_CALL_VA` (`0x11C9E6D90`)、`FW_FN_GET_QUAL_MIRROR` (`0x11C973550`)、`FW_FN_SET_QUAL` (`0x11C8B65B0`)（`1,912 B`，`body=0x768 <= 0x7E0`，余量 `120 B`）。
7. **`__sw_same` 退出路径修正**：关闭当前模式时不再误落 `__sw_ret`（记失败 `0x30` 并透传 SD 错误码），改为共用 `__sw_after_carrier` 记成功 `0x31` 并返回 `0`。

---

## 7. 离线验证汇总（`tests/verify_all.py --full --jobs 4`）

总计：**`14/14` 套件全绿，`808 PASS / 0 FAIL`**。

| 套件 | PASS | FAIL |
| --- | ---: | ---: |
| `test_raw18.py` | 57 | 0 |
| `test_single_pool_v1.py` | 24 | 0 |
| `test_pb_diag.py` | 50 | 0 |
| `test_full_trace.py` | 70 | 0 |
| `test_layer0_fix.py` | 50 | 0 |
| `test_state_machine.py` | 80 | 0 |
| `test_v130_r1.py` | 48 | 0 |
| `test_v130_r3.py` | 126 | 0 |
| `test_dirty_pool.py` | 58 | 0 |
| `test_warm_residual_hooks.py` | 32 | 0 |
| `test_replay.py` | 10 | 0 |
| `test_v140_core.py` | 139 | 0 |
| `test_ldr_budget.py` | 12 | 0 |
| `test_mode_switch_recovery.py` | 52 | 0 |
| **合计** | **808** | **0** |

---

## 8. Hesperus v0.8.1 全机仿真验证（`HESPERUS_EMU_PASS`）

使用独立脚本 `tests/hesperus_e2e.py` 直接对 `out/delivery/S9_0210_1.4.0_{CN,EN}.zip` 执行全机仿真，审计报告归档于 `out/hesperus/HESPERUS_V140_AUDIT.json`；仿真前后 `flash_fw0210_state8.bin` SHA-256 保持不变（`a6527773b12b928e1eb25066f3915a40607f729263c3672d3cd1682537441f43`），结束后已自动清理 21 个临时 `.hesperus-state` 快照。

- **交付包**：`S9_0210_1.4.0_CN.zip`（`87,930 B`，`0ca758156e3d877d...`）、`S9_0210_1.4.0_EN.zip`（`88,086 B`，`64bb1f173006e3e3...`）。
- **在线 DRAM 审计（`CN_b1_closed` / `CN_b1_retpb` / `CN_b2_closed` / `CN_ms_ready` / `EN_b1_closed` 全部一致通过）**：
  - `L0==L1`（`diffs=[]`），`attr09=fb/fb`，`attr0A=ff/ff`，`P07=0x2A1303E2`（原厂未留脏）；
  - `POOL_SLOT H=0x1195BE000`（`S9A2=0x32413953`），`M3_AREA_VER_OFF=0x53313430`（`S140`），`M3_WORKER_PRI=0x6F`（未被清零），`M3_ENTRY_COUNT=1`，`SS_VALID=0`，`M3_L0B0_RECOVER_CNT=0`，4B 按键入口钩子 `0x972F77E0` 与预期 `BL` 完全匹配。
- **CN 连续视频模式切换与死锁恢复实测（`CN_mode_switch`）**：
  - `S2 (0x102, qual=0x138)` → `S21 (0x115, 同载体 bounce+settle, qual=0x138)` → `S4 (0x104, qual=0x91)` → `S5 (0x105, 同载体 bounce+settle, qual=0x91)`：每步均满足 `st=0x0`、`orig=0xb9`、`hooks=(True,True)`、`cfg_mode==active_mode_id`。
  - `RESTORE_ALL`：`act=0x0`、`st=0x0`、`qual=0xb9`、`orig=0x0`、`tgt=0x0`、`hooks=(False,False)`、`dirty_k2=[]`、`cfg_mode=0x0`。
  - **死锁态恢复**（注入 `act=0`、`orig=0`、`FW_MOV_KIND=4 (MP4)`，保留 `S5` 补丁、`tgt=0x91` 与双载体钩子）：执行 OBS `RESTORE_ALL` 后 `dirty_k2=[]`、`hooks=(False,False)`、`orig=0x0`、`tgt=0x0`、`cfg_mode=0x0`、`st=0x0`。
- **`S9TRACE.BIN` 与 `S9LOG.BIN` 实测**：

| 场景 | `S9TRACE.BIN` | `chunks` / `sessions` | `records` / `obs_opens` | 异常计数 | `POST_OBS_CLOSE` `L0[0]` | `S9LOG.BIN` |
| --- | ---: | --- | --- | --- | :---: | --- |
| CN Boot #1（`0x01400101`） | `8,240 B` | `89` / `1`（`0x017c7668`） | `337` / `1` | 全 `0` | `0xbf` | `2,064 B`（`widx=54`） |
| CN Boot #2（`0x01400101`） | `12,704 B`（`+4,464 B`，前缀逐字节保留） | `135` / `2`（新 `0x0166eaa2`：`46`） | `187` / `1` | 全 `0` | `0xbf` | `2,064 B`（`widx=66`） |
| EN Boot #1（`0x01400102`） | `4,448 B` | `46` / `1`（`0x017bb9eb`） | `186` / `1` | 全 `0` | `0xbf` | — |

  - 以上全部会话均满足：`bad_chunks=0`、`trailing_bytes=0`、`dropped=0`、`seq_gaps=0`、`l0b0_recovers=0`、`r3_trips=0`、`snaps_with_l0_ne_l1=0`、legacy `0x50..0x59` 记录 `0` 条；CN Boot #1 9 类必需事件齐全。
- **CN Boot #2 `PREV_PROTECT` / `S9LOG_PREV.BIN` 说明**：
  - DRAM 实测 `M3_BB_BUF`（`2,064 B`，`widx=54`）与 Boot #1 `S9LOG.BIN` 逐字节完全一致，`M3_BB_STATE=3`、`M3_BB_RETRIES=8`；证明 `PREV_PROTECT` 成功延迟覆写且 `CARD_READ("A:\S9LOG.BIN")` 读回准确。
  - Hesperus v0.8.1 挂载 4 GiB FAT32 虚拟卡（`card_image.rs:64`），FW 0210 `CARD_WRITE` 拒绝 10.3 非 8.3 文件名 `A:\S9LOG_PREV.BIN`（与 v1.3.4 Hesperus 行为完全一致）；优雅放弃后 Boot #2 正常写出自身 8.3 `S9LOG.BIN` 并追加 `S9TRACE.BIN`。真实 DC-S9 exFAT 卡原生支持写出 `S9LOG_PREV.BIN`（参见归档实机样本 `layer0-field-20270102-v133/S9LOG_PREV.BIN`，`2,064 B`）。
- **LCD 截图人工目检**：
  - `cn_b1.9600000000.png` / `en_b1.9600000000.png`：双语均正确显示 `S9 1.4.0` 标题、侧栏/主列表字形清晰、`W/P/S` 状态条正常、无乱码与溢出。
  - `cn_b1.13400000000.png` / `en_b1.13400000000.png`：关闭菜单后干净返回原厂 LiveView HUD，无残影或花屏。

---

## 9. 后续真机回归待办（发布前置门）

1. 冷启/暖启各 3 次：确认 `M3_ENTRY_COUNT` 递增正常、无重复 worker、`S9AUTO.BIN` 3 站点预清理残余钩子有效。
2. 连续切换视频模式（含同载体 `S2↔S21`、`S4↔S5`）+ `"恢复完全原厂"` + 开关机重启：确认无卡死/状态异常、载体与 `S9MOD.CFG` 同步归零。
3. 回放→半按快门→取景切换 10 次：验证 `L0[00]==0` 守卫在 ~160 ms（20 tick）恢复且 `SNAP(12)` 记录新鲜 `L0[0]=0xBF / COMB0=0xB9`。
4. 关机→取消关机→重新关机：验证 `UI_STATE[0x1C]` 自动卸载/重装钩子与单次 `0x89` 事件。
5. 取景空闲与录影期间导出 `S9TRACE.BIN`，用 `decode_full_trace.py` 解码确认 `0 bad chunks` 且无帧率/响应劣化。
6. 上述真机证据归档后再决定是否 `git commit` / `git push` / 创建 GitHub Release。
