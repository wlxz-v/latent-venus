# S9 0210 v1.3.2 — 全量现场黑盒日志包（c7_full_trace）

基于 c6_layer0_fix 的 Layer0 确定性修复（保留 v1.3.2 全部功能与菜单，mode=0 / mask=0 默认不启用任何隐藏画质档），在保留原有 2KB `S9LOG.BIN` 的同时，新增常开独立大容量日志文件 **`A:\S9TRACE.BIN`**：跨多次开关机自动追加、按会话区分，一次刷卡即可覆盖多轮「稳定唤醒 / 2×Q 开关 OBS / 回放与半按快门切换」测试，无需反复导出或换诊断包。

## 1. 全量记录内容（纯只读采集，不改任何原厂行为）

- **双缓冲架构**：按键路径专用无锁 SPSC KeyHook 环形队列（零丢边沿地抓 `0x60..0x65`：`KH_KEY_EDGE / KH_BYPASS / KH_DBL_EVENT / KH_CHORD_Q1 / KH_DRAIN_BOOT / KH_FIRST_REC`）+ 主环形队列（`M3+0x3200`）。按键旁路连按 12 次以上也完整保留，溢出单独计数 `dropped` / `kh_dropped`。
- **完整启动链**：`TR_BOOT_START / TR_BOOT_HW / TR_BOOT_CFG / TR_BOOT_SUBSYS`、早期 `BOOT_STEP D1..D9`、配置来源与 `wake_key / mode / ext / mask`、`P07` 初值与重试次数、各子系统（GYRO / REPLAY 等）初始化状态。
- **唤醒与 OBS 全链路**：`WAKE_REQ / WAKE_GATE1 / WAKE_GATE_CHG / OBS_OPEN / OPEN_FAIL / OPEN_STEP_FAIL / WAKE_PLANE_STALL / WAKE_PLANE_END_RC / OBS_CLOSE / HOOK_HEAL / WAKE_DROP / DRAIN_WD / REQ_WD / OSD_GUARD / MENU_ACTION / R3_EVENT`。
- **Layer0 对称恢复明细**：`RESTORE_DETAIL`（含目标层恢复结果、L0/L1 差异与失败掩码，保留真实 `w0` 返回码）。
- **6 条一组增强现场快照 `0x90..0x95`（`SNAP`）**：替代旧版 10 条 `0x50..0x59`，单组仅 96B 记录，覆盖触发源、`C512` 屏幕号、`UI_MODE_BUSY`、AVIO `comb / mute_cache / hw_mute / hw_effective`、平面 ch0..3 与 `AC`、ISP 状态机 `sm_cur/sm_next/sm_req`、`obs_opens`、`hook_on`、**全部 21 路 L0 + 关键 L1 镜像以及 21 位 `L0 != L1` 精确差异掩码**、GFX 与 `drv_v9` 驱动投票器摘要。解码器会把连续 6 条自动合并打印成一组易读 `SNAP(...)` 块并汇总 `snaps_with_l0_ne_l1`。
- **单调时间戳与心跳**：每条记录带 `cntvct_el0` 派生的单调时间戳，解码后显示相对会话起点的秒数及与上一条的间隔毫秒数 `(Δ ms)`；另有 5 秒空闲心跳 `WORKER_HB`，可判断黑屏/死机时主循环是否仍在跑。
- **线程/上下文保护**：启动阶段、Key 钩子阶段均验证零固件 RAM 误写；记录时不因忙态丢事件。

## 2. 跨开关机追加与落盘安全机制

- **跨重启追加（不覆盖）**：优先通过原生 `__tfc_write`（`CARD_APPEND 0x11CB24620`）追加 32B 头 + 最多 128 条 16B 记录的 `S9T1` 数据块。只要卡上已有 `S9T1` 有效文件，就只追加、**绝不调用覆盖写截断**。
- **误防写/半文件保护**：若 `APPEND` 返回长度异常且本地尚未确认文件存在，会先 `READ` 探测前 4 字节；若读到的正是 `S9T1` 魔数，则置位 `FILE_EXISTS` 并本轮跳过写入——宁可少写一块，也绝不把已有日志冲掉。
- **新文件识别与重启会话号**：每次启动生成 `boot_id`（由开机时 `cntvct` 计时器哈希生成低 24 位，高 8 位叠加日志计数器）。解码器按完整 `boot_id` 自动切分为独立的 `Session`，各自统计 `records / chunk 数 / 丢弃数 / 唤醒与黑屏指标`（本次实测两次冷启动 `boot_id` 分别为 `0x0100cca0` 与 `0x0100ae7f`，精确分为 2 组）。
- **断电保护落盘时机**：挂钩睡眠 tick：
  - 取景态（LiveView）：积压 ≥64 条每 25 tick 落盘一次，<64 条每 125 tick 落盘一次；
  - 非取景/黑屏态：未按住任何按键静止 **180 tick（约 2.6–3 秒）** 后兜底落盘（不要求 `liveview_ok`，因此卡在黑屏时也能写出）；
  - 录影中（`REC==1`）暂停写卡，退出录影后补写。
- **容量上限**：单次开机新写入上限 **4 MiB**（防止死循环无限写卡）。卡上文件可跨多次开机持续增长；建议每轮正式测试前备份/删除旧 `S9TRACE.BIN` 重新建档。

## 3. 真机测试流程（一次刷卡，反复开机测唤醒）

1. **刷卡准备**：拆电池断电 ≥30 秒；备份并删除卡根旧的 `S9LOG.BIN`、`S9TRACE.BIN`、`S9LOG_PREV.BIN`；用本包 `unpacked_CN/` 下全部 8 个文件覆盖 SD 卡根目录（默认 `S9MOD.CFG` 为 `mode=0, mask=0, ext=0xB0, wake=2×Q`）。
2. **正常多轮用机复现**：按平时最容易出问题的方式连续使用（无需每轮清卡）：
   - 多次开关机（或拆电池/睡眠唤醒），测试 **稳定唤醒** 是否偶发不亮/慢/黑屏；
   - 多次 **`2×Q` 唤醒 OBS → 开关菜单/切模式 → 半按快门退出**；
   - 进出回放、回放播放中**直接半按快门**切回取景，连试数次（含唤醒过 OBS 与完全没唤醒 OBS 两组对照）。
3. **抓到异常时的关键动作**：一旦出现唤醒失败、黑屏或画面不恢复，**不要立刻拔电池/长按强制断电**——
   - 停在故障画面**不要碰任何按键，静止等待 5～6 秒**（让非取景兜底落盘与 5 秒心跳落盘执行；黑屏下也可顺手按一下 `DISP` 触发手动快照后再等 2 秒）；
   - 若机器完全无响应，也先等满 6 秒再断电，之后**下次开机不要删文件**，让下次开机的数据继续追加在后面。
4. **回传文件**：测完一轮后取卡，回传卡根 **`S9TRACE.BIN` + `S9LOG.BIN`**（如有 `S9LOG_PREV.BIN` 也一并带上），并简单注明「第几次开机、做了什么操作、是否黑屏/唤醒失败」。

## 4. 本地解码方法

本目录附带 `decode_full_trace.py`（同时兼容新 `S9TRACE.BIN` 与旧 `S9LOG.BIN`）：

```bash
# Windows 中文系统请加 -X utf8，避免重定向到 txt 时时间戳间隔符号 Δ 出现 GBK 乱码
python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt
python -X utf8 decode_full_trace.py S9LOG.BIN  > S9LOG.txt
```

- 输出按 `=== Session #k boot_id=... ===` 分段，含事件名、参数中文解码、相对时间与间隔 `Δ ms`、`SNAP` 合并块。
- 末尾每个 Session 汇总：`records / dropped / wake_reqs / obs_opens / wake_drops / dbl_cancels / kh_bypasses / plane_stalls / open_fails / restore_fails / snaps_with_l0_ne_l1 / r3_trips`。正常全程应满足 `bad_chunks=0`、`trailing_partial_bytes=0`、`max_dropped=0`。

## 5. 离线验证结论

- **Unicorn 二进制级验证 `verify_full_trace.py`**：直接跑真机汇编产物 `S9CORE.BIN`，**CN + EN 共 70 PASS / 0 FAIL**（重跑确认）。覆盖：静态 Capstone 审计（配对投票器 `0x11C759BF0` 5 处、排队平面结束 `0x11D354460` 4 处、`CARD_APPEND 0x11CB24620` 在位、无旧地址 `0x11C7598C0 / 0x11D354530`）、全部 trace 函数**零固件 RAM 写入**、KeyHook 无锁环寄存器保留与 12 连 bypass 无溢出、唤醒步失败/恢复失败返回值不被改写、已有 `S9T1` 文件遇临时写错误时探测保护**绝不截断**、录影延迟落盘、非取景 180 tick 兜底、多块切分与 4 MiB 上限、解码器往返 `0 bad / 0 trailing`。
- **Hesperus 整机仿真 CN**：
  - Boot#1：真冷启动 → 2×Q 唤醒并开关 OBS → 进回放、半按快门切回，`S9TRACE.BIN` = **9984 B**（90 块，单 session，`dropped=0`，`obs_opens=1`，含完整 `TR_BOOT_START → OBS_OPEN → POST_OBS_CLOSE → RESTORE_DETAIL → MANUAL_DISP` 链，Layer0 审计通过：L0==L1、`L0[9]=0xFB`、`L0[10]=0xFF`、`P07=0x2A1303E2`）；
  - 同一台机器状态在退出 Boot#1 后，**Boot#2 重新从闪存真冷启动挂载同一 SD 卡目录**：文件从 9984 B 追加增长至 **15216 B**（+5232 B），Boot#1 前缀字节逐一相等，解码出 **2 个不同 session**：Session#1 `boot_id=0x0100cca0`（90 块 / 444 条）与 Session#2 `boot_id=0x0100ae7f`（45 块 / 237 条），`bad_chunks=0 / trailing=0 / dropped=0`；
  - 测试中曾出现的「Boot#2 9984 → 6032 B 变小」已查明是**仿真测试脚本自身问题**而非固件 bug：旧脚本从 Boot#1 早期（尚未产生日志文件时）保存的快照 `b1_cc1` 恢复，Hesperus `--load-state` 会连同快照保存时的旧空卡镜像一起恢复，SD 卡上等于没有 `S9TRACE.BIN`，相机自然新建文件。改为真冷启动挂载同一张卡后即验证通过。
- **Hesperus 整机仿真 EN**：EN 包完整跑通启动 + 开关 OBS，产出 `S9TRACE.BIN` 6032 B / 49 块 / 1 session，`build=0x01320702 (v1.3.2 c7_full_trace EN)`，`bad_chunks=0 / trailing=0 / dropped=0`；Layer0 审计 L0==L1 且 `L0[9]=0xFB, L0[10]=0xFF`，`P07=0x2A1303E2`。
- **解码器实测**：新 `S9T1`（CN/EN）与旧版含 `0x50..0x59` 快照的 `S9LOG.BIN` 均正确解码（旧 `0x50` 若伴随新 `0x90` 镜像会自动去重单行标注）。

## 6. 文件与 SHA256 校验

完整 19 项哈希见 `SHA256SUMS.txt`（`sha256sum -c SHA256SUMS.txt` 19/19 OK，已修正 10:57 更新后的 `decode_full_trace.py` 条目）。核心文件：

| 文件 | CN | EN |
| --- | --- | --- |
| `S9CORE.BIN` | 56,944 B / `233ec1c68211cd681d040f516c1c6a9642c78c31f0f839cd0098f4fd678b9acd` | 56,988 B / `999b7b298286985df5d85e3d7f017aa20163fbd9c29f3c5e72134197331bd9dc` |
| `S9MOD.PKG` | 115,336 B / `e88c21deb1a2d59bfa6a6ab9f7bcf6da7cb5ec37c582c789376483911c772129` | 同左 |
| `S9AUTO.BIN` | 1,636 B / `91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318` | 同左 |
| `S9_0210_1.3.2_*.zip` | 83,195 B / `3a296e40a2457973eb529406d82b17e4b6fd77357e8dfb5156594c2b64725b91` | 83,302 B / `bbd24163cb22f4e27cbf1c16d8a8e87c50ce7def03e05b710e8e242aa7d91223` |
| `decode_full_trace.py` | 24,256 B / `731615c74d19bedc2a1ade6a977968b76c4aeb7d5d2d58f7a1ef569e93073b66` | 同左 |


## 7. 仓库内证据文件

- `evidence/hesperus_full_trace_CN_multiboot.log`：CN 双次冷启动实测日志（Boot#1 9984 B / 90 块；Boot#2 15216 B，新增 5232 B，2 个 session）。
- `evidence/cn_boot1_trace.txt` · `evidence/cn_boot2_trace.txt` · `evidence/en_boot1_trace.txt`：解码后的完整 trace 文本。
- `evidence/verify_full_trace_rerun.log`：Unicorn 二进制级验证 70 PASS / 0 FAIL。
- `evidence/legacy_s9log_decode_check.txt` · `evidence/en_smoke_decode_check.txt`：解码器对旧 `S9LOG.BIN`（含 `0x50..0x59` 快照去重）与 EN trace 的检查输出。
- `evidence/v132_hesperus_menu_zh.png` · `evidence/v132_hesperus_menu_en.png`：Hesperus 0.8.1 中 v1.3.2 实际 ZIP 的 960×640 仿真截图（非实机）。
- `evidence/v132_evidence_summary.json`：机器可读的哈希、仿真结果与验证边界汇总。

> **验证边界**：v1.3.2（c7_full_trace）只完成了离线 Unicorn 与 Hesperus CN/EN 仿真验证，没有本构建的真机刷入记录。更早的 c6_layer0_fix 真机日志（`mode=0 / mask=0`）显示 OBS 开关正常但回放后直接半按快门仍可复现黑屏；本包不声称已消除黑屏，它提供确定性的 Layer0 修复与全量现场日志用于定位根因。Hesperus 不编码视频，不能替代实机长测。
