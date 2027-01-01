# SINGLE_POOL_V1 rev2 真机日志闭环（2027-01-01）

**结论：卡上确为 rev2 固件，启动分配已从旧版「独立 0x2A0000 池返回与 H 重叠的块」变为「单一 0x300000 池内、H+0x50000 的保留首块」。四次带完整诊断链的启动全部通过，九次唤醒全部 WAKE_OPEN_OK；结合主人报告 AF 冷开机已能看到 OBS，本版真机验收通过。日志本身无镜头标签，不能单靠日志把某次启动标为 AF；它证明的是 rev2 分配/启动/唤醒链路在真机完整成功。**

## 卡上文件（读取 K 盘时逐一计算 SHA-256）

| 文件 | 字节 | SHA-256 | 判定 |
| --- | ---: | --- | --- |
| S9CORE.BIN | 47480 | c3fc45cb1afcdca9067b55286d26d4bdd938d66bb10387108663bc272cdd4e69 | rev2 CN |
| S9AUTO.BIN | 1636 | 91523560c064c8fefebf313cd215475b2a90f6aa358cd808535bded395b75318 | 单池 S9AUTO |
| S9MOD.CFG | 28 | 03239edf2d7bd96edf5b85309f900870e7e6d240e6fe977d20c526f4becf798d | ext B0 / wake 3 |
| S9MOD.PKG | 115344 | cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d | 基线未变 |

## S9LOG.BIN（主日志）

- 2064 B，SHA-256 `447dbdd54d84f4cc35feb8017f2ed679c122f1d4e4c33eea84ed02935c6af05b`；`S9LG v1 cap256 total_seq=126 boot_cnt=4`；未回卷，126 条记录完整。
- 四次启动（#00000/#00046/#00077/#00106）全部有 D0 phase `0x10→0x11→0x12→0x13→0x14→0x15→0x16`；phase 0x15 fb_lo 均为 `0x1960F000`；每次启动只有一组分配诊断。
- 四次分配均为：D5 raw=`0x00011960F000`，D6 aligned=`0x00011960F000`，D7 H=`0x0001195BF000`，`aligned − H = 0x50000`（即 H+0x50000），D8 `mplid=0x0000 alloc_status=OK`，D9 `early_acquire_rc=0x00000000 (OK)`。
- 全文 `D1_OSD_FAIL=0`、`D2_DEGRADE=0`、旧版 `DC/DB` 六尺寸扫描事件=0；无 `FB_POOL`、无 `FB_SMALL`、无分配失败。
- 唤醒统计：`WAKE_REQ=9`（全部 wake=3/hook_seen=1/armed=2）→ `WAKE_OPEN_OK=9`（全部 diag=3）→ `WAKE_CLOSE=9`；`WAKE_OPEN_FAIL=0`；全部 CLOSE `close_reason=1 restore_err=0`；`OSD_GUARD` 11 条均为 HB、attr0A=4、attr9=0xFF、present_err=0、recover=0。
- 分启动：boot1（#0–45）4 次开/关；boot2（#46–76）2 次；boot3（#77–105）2 次；boot4（#106–125）1 次，共 9 次。
- boot4 的早期 hook 首次被调时（#00113）`INIT_DONE=0, HOOK_ON=0, hook_calls=28`，随后 #00114..#00120 正常完成 D9 与 D0 其余相位，#00121 `HOOK_ALIVE`, #00122 `WAKE_REQ`, #00123 `WAKE_OPEN_OK`, #00125 CLOSE 成功。说明 rev2 下早期 key hook 先于 worker 就绪仍存在，但不再妨碍最终初始化与唤醒。

## S9LOG_PREV.BIN（归档早期快照）

- 2064 B，SHA-256 `543df573cd4a6cc76c76d8cc196a58c7d7985deb79b9a5823b0e72879ac21c7d`；`total_seq=8 boot_cnt=1`，仅 #00000..#00007：BOOT、PERSIST、D0 phase 0x10、D5 raw/aligned=`0x11960F000`、D7 H=`0x1195BF000`、D8 OK、D9 rc=0。只是归档的开机早期片段，无唤醒会话，与主日志分配结果一致。

## 附件

- `S9LOG.BIN` / `S9LOG.txt`：主日志原始字节与解码文本
- `S9LOG_PREV.BIN` / `S9LOG_PREV.txt`：归档快照原始字节与解码文本
- `rev2_device_verification.json`：机器可读摘要
- 解码器：`v1.3.0_delivery/c5_single_pool_v1/decode_wake_diag_log.py`
