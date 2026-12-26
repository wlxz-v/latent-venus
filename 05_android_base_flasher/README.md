# Android Base Flasher App — Latent Venus 底座 (v2.2.1)

> ⚠️ **重要提示：需要全功能 TYPE-C 或 USB 3.0 接口及数据线，否则会导致无法刷入。**

[中文](#中文) · [English](#english)

---

## 中文

**Latent Venus 底座 Android App**（包名 `io.wlxz.lvflasher`，版本 `v2.2.1` / `versionCode 7`）是面向 **LUMIX DC-S9（FW 0210）** 的手机端 USB OTG 工具，专注两项核心能力：**独立串口开关（RAM `0x9340`）** 与 **State 8 持久化底座刷写/还原**，无需电脑与第三方驱动。

### 下载与校验

| 项目 | 值 |
| --- | --- |
| **安装包** | [LatentVenus-BaseFlasher-2.2.1.apk](LatentVenus-BaseFlasher-2.2.1.apk) (`117,967 B`) |
| **SHA-256** | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |
| **支持系统** | Android 7.0+ (`minSdk 24`, `targetSdk 34`, USB Host / OTG) |
| **界面语言** | 中英双语（自动跟随系统语言，顶栏支持一键 `中 / EN` 实时切换） |
| **设计规范** | 标准 Google Material Design 3（Material You），自动适配深浅色模式 |

### 核心特性

1. **标准 Google Material Design 3 界面**
   - 三页式 M3 底部导航栏：**连接（Connect）**、**底座（Base）**、**日志（Logs）**。
   - **三节点 USB 模式拓扑图**（`服务模式 04DA:2370 ⇄ CDC 串口 04DA:FFFE ⇄ 正常 USB`）与动态高亮的四步操作引导（含相机三键键帽提示）。
   - **九节点 State 0 → State 8 进度轨道**，刷写过程随日志实时更新。
   - 全屏语义着色运行日志（支持一键复制、清空、自动滚动开关及日志路径复制）。
2. **独立 RAM 串口开关（不依赖刷写计划）**
   - 在服务模式（`04DA:2370`）或串口模式（`04DA:FFFE`）下可独立执行 **打开串口（`9340=1`）** 与 **关闭串口（`9340=0`，拔插 USB 即恢复正常连接）**。
   - 仅修改易失性 RAM 选择子，严禁写入 EEPROM；支持全双工后台预读、多配置接口轮询与 DTR/RTS 脉冲恢复。
3. **底座刷写与安全闸门**
   - 载荷（`plan.json`、`S9PERS.BIN`、`handoff.bin`、`fnv.bin` 及 17 个扇区镜像）全内置于 APK，启动时逐一校验 SHA-256。
   - 仅操作七个白名单扇区（`0x02CC0000`、`0x0308DC00`、`0x03ABB200–0x03ABBA00`）；写前自动备份至应用私有目录，每步写后整页逐字节回读并复核三块持久区 FNV-1a 三元组，任何失配立即中止。

### 四步使用流程

1. **相机进入服务模式**：相机关机 → 同时按住 **回放 + AF-ON + ↓** 拨至开机 → 用全功能 TYPE-C 或 USB 3.0 数据线（或全功能数据线 + OTG 转接头）连接手机，点「授予 USB 权限」。
2. **打开串口**：点「打开串口」（写入 `9340=1` 并回读确认）→ 保持相机开机，拔插一次 USB 线 → 相机重枚举为 `04DA:FFFE`。
3. **探测与刷入底座**：切至底部「底座」页 → 先点「探测状态」确认当前 State → 点「刷入底座 → State 8」（或点「还原原厂 → State 0」回滚）。
4. **恢复正常 USB**：切回「连接」页点「关闭串口」（写入 `9340=0`）→ 拔插 USB 线即恢复正常连接；**若刚刷入底座，请先拆电池静置 30 秒再正常开机生效**。

### 源码与构建

源码位于 [android_src/](android_src/)（纯 Android Framework Java 实现，零外部依赖，Gradle 8.9 / AGP 8.5.2 / JDK 17）。

```bash
cd 05_android_base_flasher/android_src
gradle assembleDebug
```

> **说明**：安装包使用标准调试证书签名，离线构建、签名校验、中英双语资源及全部 20 个内置载荷的 SHA-256 均已通过验证；部分手机的 USB OTG 线缆/PD 协商存在差异，建议优先使用 OTG 转接头配合数据线，并在「日志」页导出完整诊断日志以便排障。

---

## English

> ⚠️ **Important: requires a full-featured Type-C or USB 3.0 port and a data cable; otherwise flashing will fail.**

**Latent Venus Base Flasher for Android** (`io.wlxz.lvflasher`, `v2.2.1` / `versionCode 7`) is a standalone USB OTG companion app for **LUMIX DC-S9 (FW 0210)**. It provides two focused capabilities directly from an Android phone with no PC required: **volatile RAM serial switching (`0x9340`)** and **persistent State 8 base flashing / stock restore**.

### Download & Checksum

| Field | Value |
| --- | --- |
| **APK** | [LatentVenus-BaseFlasher-2.2.1.apk](LatentVenus-BaseFlasher-2.2.1.apk) (`117,967 B`) |
| **SHA-256** | `f762d3eec30b01b22fe66f83276c5f05212db1c4307e48a733494d7920e202f5` |
| **Requirements** | Android 7.0+ (`minSdk 24`, `targetSdk 34`, USB Host / OTG) |
| **Languages** | Bilingual English & Chinese (follows system locale + instant `中 / EN` top-bar toggle) |
| **Design** | Standard Google Material Design 3 (Material You), Light & Dark themes |

### Key Features

1. **Material Design 3 Interface**: 3-tab Navigation Bar (**Connect**, **Base**, **Logs**), live 3-node USB mode topology (`Service 04DA:2370 ⇄ CDC Serial 04DA:FFFE ⇄ Normal USB`), interactive 4-step checklist with camera keycaps, 9-node `State 0 → 8` flash progress track, and color-coded full-screen logs.
2. **Standalone RAM Serial Switch (`0x9340`)**: Enable (`9340=1`) or disable (`9340=0`, restoring normal USB on replug) from either Service Mode (`04DA:2370`) or CDC Serial (`04DA:FFFE`) without touching EEPROM. Full-duplex background CDC reader with multi-configuration probing and DTR/RTS pulse recovery.
3. **Strict Base Flashing Safety**: Embedded `lv-plan/1` payload verified by SHA-256 at startup; strictly limited to 7 whitelisted sectors (`0x02CC0000`, `0x0308DC00`, `0x03ABB200–0x03ABBA00`); automatic pre-write backup, full byte-for-byte read-back, and 3-block FNV-1a verification at every step.

### Quick Start

1. Power OFF camera → hold **Playback + AF-ON + Down** while switching ON → connect via a full-featured Type-C / USB 3.0 data cable (or OTG adapter) and grant USB permission.
2. Tap **Enable Serial** (`9340=1`) → keep camera ON and replug USB to enumerate CDC serial (`04DA:FFFE`).
3. Switch to **Base** tab → tap **Probe State** → tap **Flash Base → State 8** (or **Restore Stock → State 0** to roll back).
4. Return to **Connect** tab → tap **Disable Serial** (`9340=0`) and replug USB. **After flashing State 8, remove the battery for 30 seconds before normal boot.**

### Source & Build

Zero-dependency pure Android Framework Java source is included in [android_src/](android_src/) (AGP 8.5.2 / JDK 17).

---

## v2.2.1 修复说明 / Fix Notes

> 2.2.0 在真机上执行 **读状态 / 刷入底座** 会让相机直接崩溃（执行到未定义指令）。2.2.1 修掉根因。

### 1. 交接蹦床从未写入（崩溃根因）

`loadModule()` 先 `clearScratch()` 把 `0x11F502240…0x11F503200` 整片清零，然后只把模块镜像写到 `0x11F502600`，**从没把 `handoff.bin` 写到 `plan.handoff.load = 0x11F502240`**。随后 `requestPage()` 把分派指针（`0x11F60B908`）指向 `0x11F502240` 并触发 `avio_lut_read_test` —— 相机跳进一片 0（`udf #0`）执行，必崩。

修复：`loadModule()` 在清零之后、装载模块之前先 `writeTramp(plan.handoff)` 并整段回读比对。

### 2. FNV 参数块写到了状态码常量上（第二个崩溃点）

`runChunk()` 原来把 40 字节 FNV 参数块写到 `plan.STATE`。而 `plan.STATE` 来自 `constants.STATE = 0x53394E50`，那是**状态码常量**，不是地址；FNV 蹦床实际从 `0x11E5AAA00`（`constants.RECORD_STATE`）取参数。等于把参数写到随机地址、蹦床读到陈旧数据再去读 Flash。

修复：`Plan` 新增 `RECORD_STATE`（缺省回退 `MODULE_CTX`）并做 RAM 窗口校验；`runChunk()` 改用它，且写入后立即回读比对。

### 3. 蹦床放行状态不再被吞掉

`requestPage()` 原来只看模块回执。现在额外读交接蹦床见证区（`0x11E5AA840`）与 `echo ${_STAT}`，放行失败时直接报出是哪一道门挂了：

| 状态 | 含义 |
| --- | --- |
| `0x53396D00` | 已放行 |
| `0x53396D03` | 模块魔数不符（非 `S9C1`） |
| `0x53396D04` | 模块固件门不符（非 FW `0210`） |
| `0x53396D05` | 模块体长非法 |
| `0x53396D06` | 模块 FNV-1a32 与头不符 |
| `0` | 蹦床根本没执行（见证区仍全零） |

### 4. 手机端预检 + 提速

- `Plan.load()` 新增模块镜像自洽预检（魔数 / 固件门 / 体长 / FNV-1a32），坏资产在手机上就拦下，不再把相机拖下水。
- FNV 蹦床由「每个 16 KiB 分片重写一遍」改为「一次流程只写一次」（清暂存区后自动失效重写），整块指纹明显变快。

### English summary

v2.2.0 crashed the camera on **Probe / Flash Base**: the handoff trampoline was never written to `0x11F502240` (the scratch area had just been zeroed), so the dispatch pointer jumped into `udf #0`. v2.2.1 writes `handoff.bin` before loading the module, moves the FNV parameter block to the correct `RECORD_STATE` (`0x11E5AAA00`) with a read-back check, surfaces the trampoline gate status (`S9M0` / `S9M3..S9M6`) instead of swallowing it, validates the module image header on the phone, and writes the FNV trampoline once per run.
