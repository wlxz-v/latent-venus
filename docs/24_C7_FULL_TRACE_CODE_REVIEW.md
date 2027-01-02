# 24 — v1.3.2 c7_full_trace 代码复核（只读）

日期：2027-01-02  |  对象：D:/DSH/work/session-repair-67cb/v132_full_trace/CN/candidate_b.py（EN 同构）、decode_full_trace.py、verify_full_trace.py  |  固件未改、未打包 v1.3.3。

## 结论
v1.3.2 c7_full_trace 当前**没有发现会导致死机/黑屏的功能性 bug**：CN/EN CORE 可复现构建（CN sha256 233ec1c68211cd681d040f516c1c6a9642c78c31f0f839cd0098f4fd678b9acd，EN 999b7b298286985df5d85e3d7f017aa20163fbd9c29f3c5e72134197331bd9dc），既有 Unicorn 验证 70/70 通过；真机 S9TRACE.BIN（8 chunks / 207 records / 12 组 SNAP、10 组 legacy，双写并存）解码完整。
但复核发现 **6 个真问题**（解码器 3 个、固件侧 3 个），另有 4 个可选优化。它们不改变现有故障结论，但会**让 trace 数据误导排查**或损失可恢复的数据。

## 一、高优先级（建议 v1.3.3 修）

### H1 解码器：同一 boot_id 被当同一 Session 合并，且只保留首个 build_tag
- 位置：decode_full_trace.py `decode_trace()` 的 `session_meta.setdefault(boot_id, {...})`。
- 触发：boot_id 由 `__trace_init`（candidate_b.py:10964-10985）取 `cntvct_el0/2400` 低 24 位再 `xor>>8`，开机 8 位 boot_cnt 只混进高 8 位。真机停止→启动间隔很短时 cntvct 相同/低位碰撞，两次真实开机可生成相同 boot_id；或 CN/EN 两套固件交替启动时 build_tag 不同而 boot_id 碰撞。
- 后果：解码输出把两个 Session 的 records 混在同一 banner 下，且只打印第一次出现的 `build_tag`（实测 [COLLIDE] 2 chunks→1 session、首 build_tag 遮蔽第二个 0x01329999）。
- 修复：session key 用 `(boot_id, build_tag)` 或引入 chunk 级 `session_seq`；同一 boot_id 出现多个 build_tag 时告警并拆 Session。

### H2 解码器：seq 缺号被静默接受，无任何告警
- 位置：decode_full_trace.py:415-417 直接 `sessions[boot_id].append((seq_start + k, ...))`，从不检查 `seq_start == 上一 chunk 末 seq + 1`。
- 后果：实测 [GAP] seq 1→50 缺 48 条被当合法记录拼接，输出无 gap/missing 提示（summary 里 dropped 仍为 0），排查时会把中间状态误当连续。
- 修复：记录 `expected_seq`，不等则 `sess['gaps'].append((expected, seq_start))` 并在 banner 与 summary 打印。

### H3 解码器：单个 chunk XOR 校验失败即 break，后续所有有效 chunk 全丢
- 位置：decode_full_trace.py:408-410 `if xor_acc != chunk_xor: bad_chunks += 1; break`。
- 后果：实测 [CORRUPT] 第一 chunk 有效、第二 chunk 损坏、第三 chunk 有效 → 仅 valid_chunks=1、records=1，第三 chunk 丢失且总字节只算 trailing。SD 掉电/部分写场景正是最需要看最后一段数据的时候。
- 修复：校验失败时只跳过当前 `clen`（或按 magic 扫描下一个 `S9T1` 重新对齐），并输出 `corrupt_offsets`；至少不要终止整个文件。

### H4 固件：legacy 0x50..0x59 诊断 emitter 仍每 tick 运行并与新 0x90..0x95 SNAP 重复写
- 位置：candidate_b.py:9989 `bl __diag_pb_tick`；emitter `__diag_pb_emit` 在 10676/10685/10694/10729/10746 被调用；新 SNAP 在 12039-12112 由 `__trace_flush_tick` 的 `__trace_snap_emit` 发出（同一函数 9152 附近）。
- 实测：真机 S9TRACE 207 records 中 0x50-0x59 = **100 条**、0x90-0x95 = 72 条；解码输出成对出现 `LEGACY_SNAP50(BOOT_BASE) [mirrored; see SNAP]` + 6 行 SNAP。每组多写 10×16B=160B（10 组共 1600B），且同一事件被两套语义（legacy 5 种 trigger 名 vs SNAP 的 1..11）各写一遍；反向则多出 2 组纯 SNAP：实测 SNAP trig 分布为 BOOT_BASE(6)×2、STATE_CHG(1)×7、POST_PB(2/3/4) 各 1，共 12 组；legacy 侧有启动 1 次、手动最多 6 次（`__dpt_chk_disp` 10729 行 MANCNT 上限 6）、自动 12 次（10746 行 AUTO 上限 12）的独立路径与 40 tick 冷却（`M3_DIAG_PB_COOL`），SNAP 侧有 30 tick 冷却与独立状态机——两组触发器节奏不同，不是逐组镜像。
- 后果：4 MB 单次开机上限被双倍消耗；日志可读性和回放信息密度下降；与本 README「6 条 0x90..0x95 替代旧 10 条 0x50..0x59」不一致。
- 修复：`__diag_pb_tick` 仅在 `M3_TRACE_EN==0`（即旧版本/禁用 trace）时运行，或直接删除 legacy 0x50..0x59 发射；解码器对应删除 mirrored 分支。

### H5 固件：__trace_flush_chunk 遇到短写/失败时只记 LAST_SD_RC，不重试、不记偏移；FILE_EXISTS 探测命中后该 chunk 静默丢失
- 位置：candidate_b.py:11622 起 `__trace_flush_chunk`：CARD_APPEND 返回 != size 时写 LAST_SD_RC；若 FILE_EXISTS==0 再 CARD_READ 头 16B 看是否 S9T1，命中则置 FILE_EXISTS=1、SD_ERRS++ 并返回 0（该 chunk 不重试）。
- 现有测试只覆盖 APPEND 直接失败（返回错误码）；未覆盖「APPEND 写了一半返回短写」的路径。
- 后果：一次短写后后续 chunk 继续 append 到半截 chunk 之后，文件出现一个不会被读回的头；因为不记偏移，事后无法知道丢了多少字节在哪个 seq。
- 修复：记录 `TR_O_LAST_FAIL_SEQ` 与 `TR_O_LAST_FAIL_OFF`；短写时在本 chunk 之前补一个 S9T1 边界或截断（需评估 SD 接口是否支持）；至少在 summary 暴露 lasts_sd_rc 与 fail_seq。

### H6 固件：__trace_push 主环非单写者风险（并发下 MAIN_W/MAIN_R 竞态）
- 位置：`__trace_push`（11005 起）注释写 «Worker-thread 16B record push»，但多处调用点不在 worker 上下文：`__m3_try_hw` 启动阶段 1464-1622、`__menu_loop` 内 `__ml_set/__ml_close`（3920/4118）、`__hw_layer_restore`（8909）、`__hw_poll_event`/`__hw_osd_close` 等。
- 这些路径若与 `__trace_flush_tick` 的 worker 并发（例如菜单按键走另一线程、或 wake 路径独立上下文），`ldr w10,[MAIN_W]; add; str` 与 `MAIN_R+=rec_cnt` 无原子/锁保护，可能出现丢记录或同一记录被读两次。
- KeyHook 路径已用独立 KH ring（SPSC，128 条，dmb ishst/ishld）是正确做法；问题是主环本身仍被多入口写。
- 修复：要么把非 worker 入口也改为写 KH ring/专用 ring，要么 `__trace_push` 入口加轻量自旋锁（仅保护 W/R 更新），或改为单生产者 + 每生产者独立 ring。

## 二、中优先级（优化空间）

### M1 解码器：KH 记录时间戳、主环顺序导致负 Δ（真实机已出现）
- 真机 trace 记录 22 `HOOK_ALIVE +0.6867s` 后紧跟记录 23 `KH_FIRST_REC +0.6793s (Δ -7.4ms)`；共 2 处逆序。根因：KH 线程写小时间戳（cntvct 采样更早），drain 到主环时插在 worker 刚写的 HOOK_ALIVE 之后。
- `fmt_ts` 只在差值超过 0x80000000 才判负，忠实输出负值但没有解释。
- 建议：解码时对同一 Session 输出按 ts 稳定排序（或标 `source=KH/MAIN` 并保留 arrival order 字段）；至少输出 `ts_regressions=N` 到 summary，避免排查时误判时间轴。

### M2 中：__trace_flush_tick 的 DISP 上升沿 emit trig5 后直接 `b __tft_chk_flush`，跳过 `__tft_s0/s1/s2` 倒计时递减 与 `__tft_sig` 签名判定
- candidate_b.py:12059-12068：DISP 触发立刻 b __tft_chk_flush，`__tft_sig` 中的 LAST_SIG 更新/BOOT_BASE_DONE/冷却计时在该 tick 全部跳过；POST_PB 的 0.5/1.4/3.4s 倒计时也冻结一拍。
- 影响：手动 DISP 快照后，紧随的 post-playback 定时快照与状态变化快照延迟至少 1 tick；频繁 DISP 可能让 `__tft_sig` 长期不运行。
- 修复：emit 后 `b __tft_s0` 或 `b __tft_sig` 而非 `b __tft_chk_flush`；或把 emit 移到公共路径末尾。

### M3 中：单次 tick 内 SNAP/HB 对 L0/L1 重复读取
- `__trace_snap_emit` 内 L0==L1 比较（21 字节逐字节）与 `__trace_flush_tick` 的 HB 段各自独立读 L0/L1；同一 tick 里先算 HB 再 emit SNAP 时，SNAP 又读一遍 L0/L1（HB 里还单独读了 L0[9]/L0[10]），属重复读。
- 建议：把 HB 与 SNAP 共享同一份缓存快照；或至少省掉 HB 的 L0==L1 循环（SNAP 里已有 diff mask）。

### M4 低：__trace_init 仅在 __m3_try_hw 被调用，启动软件菜单路径的 __m3_persist_load 在它之前，早期 diag 事件不进入 S9TRACE
- 调用顺序：`__m3_worker_auto` 先 `bl __m3_persist_load`（candidate_b.py:1407）→ `__osd_acquire` → `__menu_loop`（1407-1423），只有进入 `__m3_try_hw`（1425 `bl __trace_init`）才初始化 trace。`__trace_init` 全文件唯一调用点是 1425。
- 后果：软件菜单/`__m3_persist_load` 路径里的 `__diag_emit`/`__diag_flush_sync` 发生在 `M3_TRACE_EN` 仍为 0 之前，不进 S9TRACE（只进 S9LOG）。这是设计取舍不是 bug；建议 README 明确说明，避免看解码结果时误以为丢了记录；若希望 boot 早期也有 trace，可在 `__m3_worker_auto` 入口更早调 __trace_init（需评估该阶段 `x21/x28` 是否已就绪）。

## 三、已核实无问题项（复核通过）
- CARD_WRITE / CARD_APPEND / CARD_READ 参数顺序与缓冲区（x0 path, x1 buf, w2 len）在 11622-11730 与 verify 的 stub 一致；APPEND 失败时不截断已有 S9T1 文件（NO-TRUNCATION guard 生效）。
- 4 MB per-boot cap、REC==1 延迟、非 LV 空闲 180 tick 兜底、pending>=64 → 25 ticks / <64 → 125 ticks 的节流数值与 README 一致（verify 7e/7f 通过）。
- KH ring 满丢新（KH_DROPPED）、主环满丢旧（MAIN_R+=1、DROPPED+=1）行为符合设计，verify 计数准确（CN/EN 各 PASS）。
- `__trace_init` 清零 0x100 字节控制块后写 magic/boot_id/LAST_HB_TS，顺序正确，不会留下陈旧 PREV_* 状态。

## 四、证据与复现
- 解码器缺陷自动复现：`D:/DSH/work/session-repair-67cb/v132_full_trace/review/repro_decoder.py`（合成 S9T1 chunk 调既有 `decode_full_trace.decode_trace`），输出：
```
[COLLIDE] total_bytes=96 valid_chunks=2 sessions=1 bad_chunks=0
GAP 1->50: 'gap' mentioned: False  'missing' mentioned: False
[CORRUPT] valid_chunks=1 bad_chunks=1 records=1
[TS_INVERT] records=2, negative delta shown: True
```
- 真机 trace 统计：`S9TRACE.BIN` 3568B；8 chunks；207 records；0x50..0x59=100 条，0x90..0x95=72 条（12 组 SNAP）；逆序 2 处。
- 构建：`python D:/DSH/work/session-repair-67cb/v132_full_trace/build_core.py` 的 `build('CN'/'EN')` 复现上述 sha256；`verify_rerun.log` 70/70 PASS。

## 五、建议优先级
1. v1.3.3 先修 H1-H3（解码器三处，纯 Python，不影响固件包）——让现有真机 trace 解读不再被误导。
2. 同版修 H4（禁用 legacy emitter 或 gate 到 M3_TRACE_EN==0）、M2（DISP 分支跳转目标），收益高、改动小。
3. H5/H6 属数据完整性加固，建议在下一版 trace 协议里加 fail offset 字段或改用单生产者 ring，随 v1.3.3 或 v1.3.4 一起上。
4. M1 排序/告警可在解码器层先做，无风险。

