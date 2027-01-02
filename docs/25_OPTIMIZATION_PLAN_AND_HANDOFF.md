# latent-venus S9 固件 · 六个优化方向复核结论、最终方案与交接文档

版本：v1.3.4 WARMUNHOOK_L0B0 之后的下一阶段（工作代号 **v1.4.0_refactor**）
日期：2027-01-02
基线：CN `S9CORE.BIN` 58,524 B（sha256 `16b09b20…e4f75b37b`），EN 58,568 B；源 `D:/DSH/work/session-repair-67cb/v134_warmunhook_l0b0/{CN,EN}/candidate_b.py`（约 14,700 行，由 `apply_v134.py` 生成）。
硬约束（不可协商）：DC-S9 / FW 0210；100% RAM-only；运行期只改函数入口 4 字节；S9AUTO/S9CORE 成对；CN/EN 独立 CORE；禁区 `0x10F810000..0x10F9163FF` 不写。

---

## 0. 结论

六个方向**全部成立**，但有两条需要修正表述，并调整顺序：

| # | 方向 | 复核结论 | 调整 |
| --- | --- | --- | --- |
| 1 | 合并成单一基线源码 | 成立。当前是 `apply_full_trace → apply_layer0_fix → apply_pb_diag → apply_v133 → apply_v134` 五级字符串锚点补丁，每级各复制一棵目录树（session-repair-67cb 下已有 37 个 v13x_* 目录）。 | **先做**，作为其余方向的地基 |
| 2 | 统一每 tick 状态采样 | 成立。`__hm_sleep` 顺序调用 `__diag_pb_tick`(552 B) → `__log_flush_tick`(840 B) → `__l0b0_guard_tick`(744 B) → `__trace_flush_tick`(1040 B) + `__trace_snap_emit`(2076 B)，四处各自重读 UI_STATE / L0 / L1 / busy / REC。 | 放在 1 之后、3 之前 |
| 3 | 删除 legacy 0x50..0x59 | 成立但**不是 bug**：v1.3.3 已加 `M3_TRACE_EN` 抑制（`__diag_pb_tick` 首句 `cbnz w9, __dpt_ret`），真机 v1.3.3+ 不再双写；剩余成本是 **1,388 B 死代码**（pb_tick 552 + pb_emit 836）。 | 直接做，零风险 |
| 4 | 钩子/状态生命周期契约 | 成立，且是三次同类缺陷（M3_AREA 脏值、暖启残留钩子、S9LOG_PREV 覆写）的共同根因。 | 与 2 合并成一个工作包 |
| 5 | 测试补洞 | 成立。离线 665/0 全绿而真机抓到 3 个问题，缺口是"脏池 / 暖启残留 / 真机序列回放"三类场景。 | 随 2/4 一起交付 |
| 6 | 日志分层 | 部分成立。S9LOG（2 KB 环 + PREV 黑匣子）与 S9TRACE（4 MB 追加）**已经分层**；真正可做的是降采样与 tick 开销，收益小。 | 降为可选，最后做 |

### 复核中发现的额外事实（交接方必须知道）

- 体积：CN CORE 58,524 B，软上限 60,000 B（`apply_v134.py:49`），硬上限 65,536 B。距软上限 **1,476 B**，距硬上限 7,012 B。任何新增功能都必须先做方向 3 腾空间。
- `verify_pb_diag.py`（44 项）测的就是 legacy 0x50..0x59 发射器；删除 legacy 必须同版改写该脚本对照 0x90..0x95，否则 665 PASS 基线会掉 44。
- `__trace_snap_emit` 有多个调用点（`__hw_layer_restore` / `__hw_osd_close` / DISP 上升沿 / POST_PB / BOOT_BASE / STATE_CHG），它们都在 worker 线程；`__trace_push` 主环 MAIN_W/MAIN_R 无锁（docs/24 H6）。统一采样时顺手把主环改成 SPSC 或加自旋锁。
- `__trace_flush_tick` 的 DISP 上升沿分支 `b __tft_chk_flush` 跳过 `__tft_s0/s1/s2` 与 `__tft_sig`（docs/24 M2），合并采样时一并修。
- Hesperus 不编码视频；真机 v1.3.4 尚无刷入记录。方向 2/4 改的是运行期行为，**必须真机回归**后才能发版。

---

## 1. 最终方案（按执行顺序）

### 工作包 A —— 单一基线源码 + 删除 legacy（方向 1 + 3）

**目标**：一棵源码树、一个 `build.py`、一个 `verify_all.py`；回收 ≥1.3 KB。

步骤：
1. 新建 `D:/DSH/work/latent-venus-s9/s9core/`（或仓库内 `firmware/s9core/`），把 `v134_warmunhook_l0b0/CN/candidate_b.py` 与 `EN/candidate_b.py` 做逐行 diff，确认两者只差字库/字符串常量；抽出 `strings_cn.py` / `strings_en.py`，主体合成一份 `core.py`。
2. 把 `apply_*.py` 里的"锚点替换"改写成 `core.py` 内的 `if FEATURE[...]:` 分支；特性表至少包含：`FULL_TRACE`、`LAYER0_FIX`、`PB_LEGACY`、`L0B0_GUARD`、`WARM_UNHOOK`、`PREV_PROTECT`。默认全部 True，`PB_LEGACY=False`。
3. 删除 `__diag_pb_tick` 与 `__diag_pb_emit` 两个标签体及 `__hm_sleep` 内的 `bl __diag_pb_tick`；保留 `M3_DIAG_PB_TICKS` 槽位不重编（避免偏移漂移）。
4. 改写 `verify_pb_diag.py`：输入改为 0x90..0x95 SNAP 记录，断言 UI/L0/comb/drv_v9 字段与旧 0x50..0x59 等价项一致；保留 44 项计数。
5. `build.py <CN|EN>`：读特性表 → 生成 → `assemble` → 输出 `S9CORE.BIN` + `build_tag`；`verify_all.py` 顺序跑 10 套并汇总 PASS/FAIL。
6. 验收：CN/EN CORE 均比 v1.3.4 小 ≥1,300 B；`verify_all` 665/0（改写后口径）；Unicorn 下 `S9TRACE` 解码与 v1.3.4 Hesperus 记录逐字节一致（除 build_tag 与 boot_id）。

### 工作包 B —— 统一每 tick 状态快照 + 生命周期契约（方向 2 + 4）

**目标**：每 tick 只读一次硬件/UI 状态；钩子与 M3_AREA 的 install / verify / remove 在四条路径上对称。

步骤：
1. 在 `__hm_sleep` 开头新增 `__state_sample`：一次读取 UI_STATE[0..3]、`0x116333FAC`、L0[0..20]、L1[0..20]、COMB[0]、de0/df0/e00[0]、HW_EFF、HW_MUTE、REC_FLAG、busy/req/armed/open/drain、C512，写入 M3_AREA 末尾一个 `STATE_SNAP` 结构（约 0x60 B，放在 `0x2A00` KH 环之前或 TR_CTL 块 `0x80..0xFF` 空闲段，先核对 `TR_CTL` 0x100 字节实际占用）。
2. `__l0b0_guard_tick`、`__trace_flush_tick`、`__trace_snap_emit`、`__log_flush_tick` 全部改为只读 `STATE_SNAP`；删除各自的 `ldr` 重读序列。
3. 门控集中：L0[00] 防护判据只在 `__l0b0_guard_tick` 定义一次（`UI_STATE==(1,1,0)`、`L0[0]==0 && COMB[0]==0 && AND(L0[1..20])!=0`、`PB_ARM`、`STABLE=20`、`COOL=350`），`__tft_sig` 通过一个 guard 状态字得知"正在防护"，不再自行判定。
4. 修 M2：DISP 上升沿分支改为 `b __tft_s0`，让 POST_PB 计时与签名判定继续。
5. 生命周期契约：
   - 钩子：`__hw_install_hook_own` / `__hw_remove_hook` / 新增 `__hook_verify`；调用矩阵 = {正常启动, 关机/睡眠, 降级(池不可用), S9AUTO 预 DMA} × {install, verify, remove}，每格都要有测试。
   - M3_AREA：头部加版本魔数 `M3_MAGIC_V14`；启动时若魔数不符或 `BOOT_FROM_POWERON` 则整块清零，再用显式白名单拷回需要跨启动保留的字段（`M3_BB_STATE`、persist 槽、字体缓存标志）。
6. 主环 `__trace_push`：改为与 KH 环同构的 SPSC（非 worker 上下文一律进 KH 环），或用 `ldaxr/stlxr` 自旋锁保护 MAIN_W/MAIN_R。
7. 验收：每 tick 的 `ldr` 数量比 v1.3.4 少 ≥30%（用 Unicorn 指令计数器统计 `__hm_sleep` 区段）；`L0[00]` 防护在回放真机序列时 0 次漏判；暖启路径残留钩子 = 0。

### 工作包 C —— 测试补洞（方向 5）

1. **脏池测试**：Unicorn 进入 `__entry` 前用随机字节填充整个池（含伪魔数），断言 `M3_MAGIC_V14` 校验后所有运行态字段为 0，且白名单字段保留。
2. **真机序列回放**：把 `D:/DSH/work/layer0-field-20270102/S9TRACE_decoded.txt`（v1.3.2 真机，含 425 ms 黑屏）与 v1.3.3 真机 trace 转成 `(tick, UI_STATE, L0[], COMB)` 回放表，喂给 `__l0b0_guard_tick`，断言在 `L0[00]==0` 后 20 tick 内触发补写。
3. **暖启残留钩子**：模拟 `__hw_install_hook_own` 已安装但不经过 `__hw_remove_hook` 直接进入 S9AUTO 预 DMA 路径，断言 `0x97FCC734` 被恢复。
4. **解码器健壮性**（docs/24 H1–H3）：同 boot_id 多 build 分 session、seq 缺号告警、XOR 失败不 break 跳过该 chunk 继续。纯 Python，可独立先做。
5. 以上全部纳入 `verify_all.py`，目标 **PASS ≥ 720 / FAIL 0**。

### 工作包 D（可选）—— 日志降采样（方向 6）

- 默认档位：HB 间隔 625 tick 保持；STATE_CHG 冷却从 30 tick 提到 60；POST_PB 三张快照改为两张（0.5 s / 3.4 s）。
- 预计每 boot 写入减少 ~25%。真机回归后再决定是否默认开启。

---

## 2. 风险与回归要求

| 工作包 | 风险 | 必需回归 |
| --- | --- | --- |
| A | 低。纯结构重排，产物应与 v1.3.4 行为等价 | Unicorn 10 套 + Hesperus 双语双启 |
| B | **中高**。改运行期路径、M3_AREA 布局 | A 的全部 + **真机**：冷启、暖启 2×Q、进回放半按快门 ×10、关机再开 ×10、REC 期间不写卡 |
| C | 低 | 随 A/B |
| D | 低 | 真机日志体积对比 |

发布门槛：真机 v1.4.0 至少 3 次冷启 + 10 次暖启无重启；回放半按快门 0 次黑屏；S9TRACE `dropped=0 bad_chunks=0`。

---

## 3. 交接清单（给执行 AI）

**必须先读**：
- `docs/23_PB_HALFSHUTTER_L0B0_ROOT_CAUSE.md`（L0[00] 根因）
- `docs/24_C7_FULL_TRACE_CODE_REVIEW.md`（H1–H6 / M1–M4 已知问题）
- `03_osd_firmware_pack/v1.3.4/README_1.3.4.md`（当前版行为与边界）
- skill `lumix-s9-firmware-mod`（铁律）

**源码与工具位置**：
- 当前基线源：`D:/DSH/work/session-repair-67cb/v134_warmunhook_l0b0/{CN,EN}/candidate_b.py`
- 补丁链：同目录 `apply_v133.py`、`apply_v134.py`；上游 `v132_full_trace/apply_full_trace.py`、`apply_layer0_fix.py`、`apply_pb_diag.py`
- 构建与校验：`build_core.py`（需 `sys.path` 含 `D:/DSH/work/lumix-s9-end` 的 kit 根）、`assemble_v134.py`、`build_s9auto_v134.py`、`verify_*.py` ×11
- Hesperus：`v134_hesperus/`
- 真机日志：`D:/DSH/work/layer0-field-20270102/`（v1.3.2）；v1.3.3 真机三件套位置见 `apply_v134.py` 头注释
- 固件基址：P06 unpacked base `0x11C336000`；反汇编 `D:/DSH/tmp/layer0_disasm.py <VA> <n>`

**关键地址速查**：L0 行基址 `0x116331280`（21 B/行）；COMB 表 `0x1163312F0`；`0x116333FAC` = AVIO_ChangeVFmt 临时标志（**不可作门控**）；原生写入 `0x11C7598C0`（L0 描述符）/ `0x11C759790`（comb）；`CARD_WRITE 0x11CB245C0` / `CARD_APPEND 0x11CB24620` / `CARD_READ`；stock 入口 `0x97FCC734`。

**M3_AREA 关键偏移**（`M3_AREA_OFF=0x18000` 起）：`TRACE_EN 0x5E8`、`TRACE_CFG_OK 0x5F4`、`TRACE_PLANE_STALL 0x5F8`、`TRACE_RESTORE_MASK 0x5FC`、`TR_CTL 0x2900`(0x100 B)、`KH 环 0x2A00`、`MAIN 环 0x3200`、`STAGE 0x7200`。TR_CTL 内偏移见 docs/24。

**不要做**：不要改函数体；不要把 CN/EN 合成一个 CORE；不要在 `S9AUTO` 不配套的情况下改 `S9CORE` 的池布局；不要在真机未回归前发版。

**交付物**：`s9core/core.py` + `strings_cn.py` + `strings_en.py` + `build.py` + `verify_all.py`；v1.4.0 CN/EN zip + SHA256SUMS + manifest；更新后的 `decode_full_trace.py`；`docs/25_V140_REFACTOR.md` 记录每一步的 before/after 体积与 PASS 数；Hesperus 与真机证据放 `evidence/`。
