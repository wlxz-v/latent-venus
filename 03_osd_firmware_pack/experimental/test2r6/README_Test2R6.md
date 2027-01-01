# S9 固件调制包 Test2R6（版本号仍为 1.2.5test）

> **历史记录**：Test2R6 是 `v1.3.0` 的冻结基线；Test2R6 与 v1.3.0 均已被当前发布 [`v1.3.1`](../../v1.3.1/README_1.3.1.md) 取代（旧的 [`v1.3.0`](../../v1.3.0/README_1.3.0.md) 已归档）。本文原样保留为交付记录，未完成真机验收的条目仍然有效。


基线：v1.2.3test；平台：LUMIX DC-S9，固件 0210，中文/English 两版。

## 本版改动

Test2R6 = Test2R5 + ProRes RAW 原生菜单 hook 精确修复。

### 已确认并修复：ProRes RAW 激活后按原生菜单键重启

旧 `raw.s` 的 9 条对外跳转写成 `open+(原生地址-base)`。`open` 在模块内偏移为 `+0x98`，汇编器按节内符号地址求解后，每条对外 `b/bl` 都多跳了 `+0x98`。例如：

- `open` 返回点应为 `0x11C52A8B0`，旧包实际跳到 `0x11C52A948`。
- `native` 返回点应为 `0x11C8B6470`，旧包实际跳到 `0x11C8B6508`。
- `normal` 返回点应为 `0x11E7EB204`，旧包实际跳到 `0x11E7EB29C`。

R6 在 RAW 模块首条指令前增加 `raw_start:`，9 条对外跳转统一改成 `raw_start+(原生地址-base)`，内部调用仍用 `open+{selector}` / `open+{by_qid}`。

复现与验证：

- 修复前 R5 在 Hesperus 中先开 ProRes 底座、再开 RAW，按一次 `MenuSet` 后进入初始设置画面 “Please set the time zone”，与真机“按任意键自动重启”吻合。
- 修复后 R6 同一路径按 `MenuSet` 正常打开原生菜单（Image Quality 1），继续连续发送 `Right` + 4 次 `Down` 导航到音频页仍稳定，M3 mask 保持 `0x81`，未再回到初始设置。
- `verify_raw_shim.py` 以 Capstone 反汇编 0x11E5B2000 起 728B RAW 对象并逐条核对：10 条内部跳转目标在模块内，9 条对外跳转精确等于上表原生地址；CN/EN 的 RAW image 相同。
- `test_package.py` CN/EN 全过；状态机 80/80；fail_sync 与包运行时测试通过。

### 保留的既有修复

- HUD 动态帧率：`0x011D` LT 文字层按当前 QID 查原生 32 档帧率枚举，不再固定 23.98p。替代旧硬编码方案；仍需真机逐档确认顶部显示与录像帧率。
- 回放 apcs 常驻：R5 修正 R4 的错误返回点和寄存器污染，PB shim 以 `pb_stsd1` 为锚点，9 个分支精确；仅开 ProRes 底座时 Hesperus 已确认常驻区内容与离线一致、P09 三入口精确跳转、LT 临时区全零。

### 尚未修复 / 未验证

- 本版没有修改“激活 ProRes 底座后直接在原生菜单选普通 Apple ProRes，显示规格异常、按录制跳 ProRes 422 5.7K 并冻结”的底层编码路径；该条仍需结合真机短测与原生格式表逐项排查。
- 真机回测仍未完成：请先用 R6 验证 RAW 激活后原生菜单按键不再重启，并复测 LT HUD 帧率及未开 LT 的 LT 文件回放。
- R4 的两个 shim 缺陷已由 R5/R6 替代，R4/R5 归档包不再作为最终候选；所有旧交付目录保持原样。

## 包信息

- PKG：`S9MOD.PKG` 115344 bytes，SHA-256 `cfd70eb492e5691a539326ae555910b5ce46d4ebb870d3611ca2eebf9078105d`（CN/EN 相同）
- CN zip：`S9_0210_Test2R6_CN.zip` 77987 bytes，SHA-256 `2d1043b85222f5bcbedc0855401dfc612fd20058456f206c26949933f57831b9`
- EN zip：`S9_0210_Test2R6_EN.zip` 78152 bytes，SHA-256 `dff707bbb123c3a75ecb245f7755b54453f88b4d7981b21c68f9140b35dde8fd`
- 版本号保持 `1.2.5test`；修订标识 `Test2R6`。

## 真机验收建议

1. 清冷启后仅开启 ProRes 底座，进入原生菜单应无异常。
2. 进入 ProRes RAW 激活后再按原生菜单键、方向键、确认/返回键，确认不再自动重启。
3. LT 开启后切换不同帧率，核对顶部文字帧率；不要仅凭离线 HUD 断言全部真机模式。
4. 保留旧 R5/R4 包和原厂恢复路径，出现编码异常先记录当前菜单规格与最后操作序列。
