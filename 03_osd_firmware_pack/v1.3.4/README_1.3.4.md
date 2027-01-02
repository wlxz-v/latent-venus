# S9 0210 v1.3.4 — `c1_warmunhook_l0b0`（CN + EN）

基于 v1.3.3 `c1_l0b0_trace`（100% RAM-only，DC-S9 FW 0210，默认 `mode=0 / mask=0 / ext=0xB0 / wake=3`），针对 2027-01-02 真机 v1.3.3 现场日志（归档于 `D:/DSH/work/layer0-field-20270102-v133/`）暴露的 4 项问题完成根治修复。

## 核心改动

1. **暖启按键重启双保险（关机摘钩 + S9AUTO DMA 前兜底摘钩）**
   - `S9CORE.BIN`：`__hm_wait` 检测到关机/休眠态 `UI_STATE[0x1C] != 0` 且 `M3_HW_OPEN | M3_HW_FORCE == 0` 时，自动调用 `__hw_remove_hook` 还原 `0x11C9E6D90`（及 carrier 钩子）并同步 I-cache，关机期间禁止钩子自愈重装，输出事件 `0x89 TR_SHUTDOWN_UNHOOK`；若用户取消关机回到 `UI_STATE[0x1C] == 0`，下一拍自动重新挂钩。
   - `S9AUTO.BIN`（`S9AUTO_v134.BIN`，body `0x728` ≤ `0x7E0`）：零偏移尾补丁挂在 `0x1E8`（`dc civac` + DMA `CARD_READ("A:\\S9CORE.BIN", H)` 之前）。若 `0x11C9E6D90` 是 `BL` 且目标落在 `[H, H+0x10000)`（含旧池已被固件堆覆写为 `"ionR"`、魔数被冲掉的 Session #2 现场）或迁移后的任意存活 `S9A2 (tag=0x210)` 模块内，立即还原为原厂 `0x97FCC734` 并刷新 I-cache，彻底消除暖启 2.5s 竞态窗口。
2. **修复 `L0[00]` 黑屏防护门控与快照冷却吞事件**
   - 从 `__l0b0_guard_tick` 移除误门控 `([0x116333FAC] & 3) == 1`（P06 `avio_vfmt.c` 证实其仅是 `AVIO_ChangeVFmt` 临时回调字节，Session #1 全程为 0 导致漏拦一次 425 ms 卡黑）。保留 `UI_STATE==(1,1,0)`、`busy==0`、`LAYER0_STATE==1`、`GFX1_EN!=0`、`L0[0]==0 && COMB[0]==0 && AND(L0[1..20])!=0`、`PB_ARM`、`WIN`、`STABLE_TICKS=20`、`COOL_TICKS=350` 与只读 `3FAC` 采样。
   - 修复 `__tft_sig`：仅在真正发射 `SNAP(STATE_CHG)` 时更新 `TR_O_LAST_SIG`；且 `L0[0]` 在 `0 ↔ 非0` 跳变时绕过 `SNAP_COOL`（不跳过 `snapped_this_tick` 延后一拍发射），精确测量原生恢复耗时。
3. **非持久化 `M3_AREA` 全量清零、冷启 `R3` 净化与冷启 `S9LOG` 环清零**
   - `_render_m3_entry` 清零 `M3_HW_ACT_BUSY`、`M3_AUTO_READY/TICKS`、`M3_REQ_SEQ/ARMED`、`M3_CLOSE_REASON`、`M3_HW_HOOK_CALLS`、`M3_HW_WAKE_ARMED`、`M3_HW_FORCE`、`M3_HW_DBL_*`、`M3_CHORD_*`、`M3_HW_HELD*/PRESS*`、`M3_GUARD_*`、`M3_BB_*`、`M3_LOG_*`、`M3_FONT_*`，置 `M3_PENDING_ROW = 0xFFFFFFFF`（保留 `M3_PERSIST`、`M3_HW_BOOT_GESTURE`、`M3_ENTRY_*` 与 `M3_LOG_BUF_OFF`）。
   - 冷启时若 `M3+0x2000` 魔数非 `R3V2`/`R3V1` 则清零头部，消除 Session #1 假 `r3_trip=1`；`__trace_snap_emit` 同步校验 `R3V2` 魔数。
   - `__log_init` 冷启清零 2,048 B 日志体，杜绝 `widx` 后方残留 DRAM 垃圾。
4. **保护 `S9LOG_PREV.BIN` 黑匣子归档**
   - `__diag_flush_sync` 在 `M3_BB_STATE == 1` 时跳过写入 `A:\S9LOG.BIN`（仍照常早期刷新 `A:\S9TRACE.BIN`），避免 `D9_PREOSD_RC` 提前冲掉上一轮 `S9LOG.BIN`；终态降级退出前清零 `M3_BB_STATE` 以确保故障日志落盘。

## 解码器升级

- `decode_full_trace.py` 新增 build tag：`0x01340101` (`v1.3.4 c1_warmunhook_l0b0 CN`) / `0x01340102` (`v1.3.4 c1_warmunhook_l0b0 EN`)。
- 新增事件 `0x89 TR_SHUTDOWN_UNHOOK` 解码与会话统计字段 `shutdown_unhooks`，完全向后兼容 v1.3.2 / v1.3.3 日志。

## 使用提醒

- **务必将本包内 `S9AUTO.BIN` 与 `S9CORE.BIN` 成对拷入 SD 卡根目录**（勿混用旧版 `S9AUTO.BIN`）。
- 若要验证 `S9LOG_PREV.BIN` 归档，请保持 `S9MOD.CFG` 开启 SD 日志位（包内默认 `ext=0xB0` 已开启）。

## 文件与校验（CN / EN 各 8 文件，SHA256SUMS.txt 共 19 项全部 OK）

| 文件 | CN | EN |
| --- | --- | --- |
| `S9_0210_1.3.4_*.zip` | 84,152 B · `74fd419f74dffb58918c174eb252218436b3e3c95247dff8abf2f5d1a4fc75be` | 84,266 B · `b8f85d44c5857d11277727e42f39cb61714575397fede3ace45e5b67de392767` |
| `S9CORE.BIN` | 58,524 B · `16b09b20d401eb5e231f62ec5f98fd070a3a46bf339a42e506e8495e4f75b37b` | 58,568 B · `8737a0ca91e1661e05c1939bd3bc64018226f835b07bf1ef0bd84979fc9e14a5` |
| `S9AUTO.BIN`（CN/EN 相同） | 1,848 B · `2ab2b9d35e05e596693a164bbed6f5deeca18f6bad371383bcd994ed5f53a7dd` | 同左 |
| `S9MOD.PKG`（CN/EN 相同，与 v1.3.2 一致） | 115,336 B · `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129` | 同左 |
| `S9MOD.CFG` | 28 B · `03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d`（`mode=0, mask=0, ext=0xB0`） | 同左 |
| `decode_full_trace.py` | 34,453 B · `20fef4c8439d4ae2bb31334807553c7f4c24c8ff33acda3b85b99df40b122455` | 同左 |

对比 v1.3.2 同语言 ZIP，8 个文件中仅 `S9CORE.BIN` 与 `S9AUTO.BIN` 变化。

## 验证结果（2027-01-02，日志见 `evidence/verify_v134_rerun.log`）

| 套件 | 结果 |
| --- | --- |
| `verify_v134.py`（关机摘钩 / DMA 前摘钩 / L0 门控 / 清零 / PREV 保护） | **115 PASS / 0 FAIL** |
| `verify_full_trace.py`（继承） | **70 / 0** |
| `verify_layer0_fix.py`（继承） | **50 / 0** |
| `verify_pb_diag.py` | **44 / 0** |
| `verify_raw18.py` | **57 / 0** |
| `verify_single_pool_v1.py` | **24 / 0** |
| `verify_state_machine.py` | **80 / 0** |
| `verify_v130_r1.py` | R1 矩阵 **0 FAIL** |
| `verify_v130_r3.py` | **126 / 0** |
| `wd_support` | exit 0 |
| **合计** | **665 PASS / 0 FAIL（10 套）** |

### Hesperus 0.8.1 实跑（解包后的实际 ZIP）

| 项目 | 结果 |
| --- | --- |
| CN ZIP · Boot#1 | 真冷启 → 2×Q 唤醒开关 OBS → 进回放 → 半按快门切回 → DISP 手动快照。Session#1 `boot_id=0x017c767f`，90 块 / 337 条，`dropped=0 seq_gaps=0 r3_trips=0 snaps_L0!=L1=0`，legacy 双写 0；回放半按快门 `+244.0641 s` 时 `L0[00]=0x00`，`+244.1091 s` 回写 `0xBF`（Δ 45.0 ms），`comb/de0` 270 ms 后恢复 |
| CN ZIP · Boot#2（同一卡目录，从闪存重新冷启动） | 纯追加至 **12,704 B / 136 块 / 2 sessions**，Boot#1 前缀字节完全一致；Session#2 `boot_id=0x0166ea4f` 46 块 / 185 条，`bad_chunks=0 trailing=0 dropped=0` |
| EN ZIP | `S9TRACE.BIN` 5,120 B / 51 块 / 218 条 / 1 session，`build=0x01340102`，`bad_chunks=0 trailing=0 dropped=0` |
| Layer0 审计 | 全部 `L0==L1`、`diffs=[]`、`L0[09]=0xFB`、`L0[0A]=0xFF`、`P07=0x2A1303E2` |

证据文件：`evidence/cn_multiboot_trace.txt`、`evidence/en_boot1_trace.txt`、`evidence/hesperus_CN_boot1.log`、`evidence/hesperus_CN_boot2.log`、`evidence/hesperus_EN_boot1.log`、`evidence/v134_hesperus_menu_zh.png`、`evidence/v134_hesperus_menu_en.png`、`evidence/v134_hesperus_playback_zh.png`。

## 边界与真机状态

- **v1.3.4 本身没有真机刷入记录**；四项修复的直接依据是 v1.3.3 真机回传的 `S9TRACE.BIN` / `S9LOG.BIN` / `S9LOG_PREV.BIN`。离线与 Hesperus 通过不等于真机已验收。
- 根因分析见仓库 `docs/23_PB_HALFSHUTTER_L0B0_ROOT_CAUSE.md`，v1.3.2 全量追踪代码复核见 `docs/24_C7_FULL_TRACE_CODE_REVIEW.md`。
- Hesperus 不编码视频；长时间睡眠/唤醒浸泡、录制并发、完整 RAW/LT 编码矩阵与 NLE 兼容仍未验收。
- 普通 ProRes 422 5.7K 30p 录制不可用；ProRes RAW 为实验路径且不支持机内回放；LT 与 RAW 互斥。
- 仅支持 DC-S9 / FW 0210；100% RAM-only，不写 Flash / eMMC / EEPROM（禁区 `0x10F810000..0x10F9163FF`）。

## 部署与回滚

1. 确认 FW 0210 与 State 8 底座；备份并移除卡根旧调制文件与旧日志。
2. 任选一个语言包解压，把 8 个文件全部复制到卡根；**`S9AUTO.BIN` 与 `S9CORE.BIN` 必须成套使用**。
3. 核对 `S9CORE.BIN` 与 `S9AUTO.BIN` 哈希（见上表）→ 拔 USB → 关机 → 拆电池至少 30 秒 → 开机。
4. 回滚：删除卡根 8 个文件 → 拆电池 30 秒 → 开机；或整套换回旧版 8 文件，禁止混搭。
