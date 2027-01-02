# v1.1.0 warm-boot S9AUTO.BIN（修复 #14）/ v1.1.0 warm-boot S9AUTO.BIN (fixes #14)

[中文](#中文) · [English](#english)

## 中文

v1.1.0 正式包的 `S9AUTO.BIN` 没有包含 #7 / PR #8 的热重启修复：拨电源开关重启后，加载器直接复用上次的内存池，`S9CORE` 的帧缓冲与之重叠（`0x53396F17`），按键钩子被卸载，菜单无法唤醒（#14）。

本目录的 `S9AUTO.BIN` = PR #8 加载器 + v1.1.0 尾段（PR #11 ARRI 守卫写、PR #12 S9GYRA 读卡链），行为与 v1.1.0 一致，只是在热重启时先核验任务、清理残留钩子并重新申请内存池。只替换这一个文件，其余 7 个 v1.1.0 文件保持不变。

| 文件 | 大小 | SHA-256 |
| --- | ---: | --- |
| `S9AUTO.BIN` | `1820 B` | `6820ba838b5fd1827e40828817079511e81a3feb95d958e3b84ef6427aedbc7c` |

**上机：** 备份卡上的 `S9AUTO.BIN`，复制本文件并核对 SHA-256，拔电池 30 秒后冷启动，确认菜单可用；再仅拨电源开关重启 3 次，每次确认菜单可唤醒、ARRI View Assist 与陀螺仪记录正常。
**回退：** 换回 v1.1.0 的 `S9AUTO.BIN`（`ee5077be…`），拔电池 30 秒。

## English

The shipped v1.1.0 `S9AUTO.BIN` does not contain the #7 / PR #8 warm-boot fix. After a power-switch restart it reuses the previous boot's memory pool, S9CORE's framebuffer overlaps it (`0x53396F17`), the key hook is removed and the menu never wakes (#14).

This `S9AUTO.BIN` is PR #8's loader plus the v1.1.0 tail (PR #11 ARRI guarded writes, PR #12 S9GYRA loader). It behaves like v1.1.0. The difference is that on a warm boot it first checks the old task, scrubs stale hooks and allocates a fresh pool. Replace only this file and keep the other 7 v1.1.0 files.

| File | Size | SHA-256 |
| --- | ---: | --- |
| `S9AUTO.BIN` | `1820 B` | `6820ba838b5fd1827e40828817079511e81a3feb95d958e3b84ef6427aedbc7c` |

**Install:**
1. Back up the card's `S9AUTO.BIN`.
2. Copy this file and check its SHA-256.
3. Pull the battery for 30 s, cold boot, and check the menu works.
4. Restart 3 times with the power switch only. Each time, check that the menu wakes and that ARRI View Assist and gyro logging work.

**Rollback:** restore the v1.1.0 `S9AUTO.BIN` (`ee5077be…`) and pull the battery for 30 s.

## Build and test

```bash
python src/s9auto_v110_warmboot.py warmboot_v110/S9AUTO.BIN
python tests/test_s9auto_v110_warmboot.py
```

Source: [`src/s9auto_v110_warmboot.py`](../src/s9auto_v110_warmboot.py). The tests run the State 8 chain in the ARM64 rehearsal emulator. They cover: cold boot (identical to the shipped v1.1.0 loader for ARRI, GYRA and S9CORE), the GYRA guards, warm boots with the pool at the same and at a shifted address, same-boot re-entry, recycled task IDs, all error codes, and the real v1.1.0 `S9CORE.BIN` worker (EN and CN) after a warm boot. With the shipped loader, that last run fails exactly as on the camera: 10 framebuffer tries at the stale pool, then `0x53396F17` and the key hook removed. With this loader, the worker reaches its main loop.

Camera status: the PR #8 loader on its own (with the v1.1.0 core) fixed the switch restart on a DC-S9. This combined loader has not yet been tested on a camera.
