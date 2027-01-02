# latent-venus（潜影） — LUMIX DC-S9 · FW 0210 Firmware Research / 固件研究

### 🌐 语言选择 / Language（当前 README 页内原生切换，不跳转文件）

- 🇨🇳 **中文**：默认在下方完整展开（[定位到中文区](#lv-zh)）
- 🇬🇧 **English**：**[点击定位到 English 折叠栏（打开即整页展开英文全文）](#lv-english)** — 也可以直接点击页面中任何位置出现的 `🇬🇧 English (Click to expand...)` 标题栏。

<details open>
<summary><b>🇨🇳 中文说明（当前已展开 · 点击此栏可收起）</b></summary>
<a id="lv-zh"></a>

**State 8 Flash 持久化底座 · SD 卡自启运行包 · 5 栏中英双语常驻 OSD · 16 视频 + 8 画质扩展 + UNIV 陀螺仪**

> **当前发布：`v1.4.0`（CN / EN 双包）** — 系统化重构跨启状态、快照新鲜度与视频模式切换 / 一键还原链路，配套三站点预清理 `S9AUTO.BIN`。默认 `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`。

🌐 **在线双语网站**：[中文 / English 整页切换主页](https://wlxz-v.github.io/latent-venus/)　｜　[下载 v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · [v1.4.0 发布说明](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [历史版本索引](03_osd_firmware_pack/README.md)

> 若更喜欢网页版一键切换，也可打开上方在线双语主页点右上角按钮切换。

| 直接下载成品 SD 包 | 大小 | 解压 / 完整性 |
| --- | --- | --- |
| **[中文 SD 包 `S9_0210_1.4.0_CN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip)** | 87,930 B · 8 个文件 | `SHA-256` `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` |
| **[English SD pack `S9_0210_1.4.0_EN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip)** | 88,086 B · 8 files | `SHA-256` `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |

> **验证范围先说清楚**：v1.4.0 已通过 **14 套离线 Unicorn 测试（808 PASS / 0 FAIL）**、**19/19** 包清单 SHA-256 校验以及 **Hesperus v0.8.1 成品 ZIP 仿真**（中文包两次冷启、连续视频切换与卡死恢复压测通过；英文包冷启 / OBS 打开 / 返回取景流程通过）。作者补充报告了单池冷开 AF、R3V2.2 熔断 fail-open 与回放半按快门黑屏修复的真机证据；**新构建尚未完成全部规格的长时录制与逐台真机回归**。下列画面均为 Hesperus 仿真截图，不是实机拍摄。

<!-- QUICKSTART-ACTIVATE-ZH:START -->
### 从「激活」开始：6 步简要使用说明

> 这里的「激活」分两层：**底座激活**（State 8 开机链挂进 RAM）只做一次；日常用的是**卡上运行包自启**，不写 Flash、随卡走。

1. **确认底座已装并激活（没装过才需要做）**：本包要求 **LUMIX DC-S9 固件 FW 0210 + State 8 持久化底座**，刷底座有 **安卓手机 App** 和 **电脑 PC 工具** 两条路（二选一）：
   - **方式 A：安卓手机 App 刷底座（免电脑，推荐手机 OTG 用户）** — 安装官方 **Android Base Flasher `v2.2.1`**（包名 `io.wlxz.lvflasher`，安卓 7.0+，中英双语界面）：[下载 APK（`LatentVenus-BaseFlasher-2.2.1.apk`，117,967 B）](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk)（SHA-256 `f762d3ee…20e202f5`） · [App 图文说明](05_android_base_flasher/README.md)。手机上四步走完：**①** 相机关机后按住 **回放 + AF-ON + ↓** 开机进入服务模式（屏幕/枚举为 `04DA:2370`），用**全功能 Type-C / USB 3.0 数据线（或 OTG 转接头 + 数据线）**连手机并授予 USB 权限（线材不全功能会直接刷失败）；**②** 在「连接」页点 **「打开串口」**（写 RAM `9340=1`，不写 EEPROM），保持开机**拔插一次 USB**，让相机重枚举为 CDC 串口 `04DA:FFFE`；**③** 切到底部 **「底座」** 页 → 点 **「探测状态」** → 点 **「刷入底座 → State 8」**（想退回原厂选「还原原厂 → State 0」，内置载荷自动 SHA-256 校验、写前备份与回读核对）；**④** 回到「连接」页点 **「关闭串口」**（`9340=0`）并拔插 USB 恢复正常连接，然后**关机拆电池静置 30 秒**再正常开机。
   - **方式 B：电脑 PC 工具**：运行仓库根目录 `S9_一键刷入工具.bat`（或 `01_state8_base/` 下 `_install.py --chain install --steps 8 --resume --verify`，配合 `tools/exit_service.py` 清零 `9340`，详见 [PC 底座说明](01_state8_base/README.md)）。
   - **激活生效判据（两条路共通）**：底座「激活」的本质是让 `HOOK (0x11CA5E4C4) → WRAPPER → LOADER` 三段链在 RAM 中挂好，由 LOADER 校验并读取卡根 `S9AUTO.BIN`。只拨电源开关**不算**完成激活——必须完成一次**拆电池静置 30 秒彻底断电后的正常开机**（平时正常开机不要按 `回放 + AF-ON + ↓` 服务模式组合键）。
2. **把 8 个文件摆到 SD 卡根目录**：下载上面的 CN 或 EN ZIP，解压后把 **8 个文件原样放进卡根**（不要套子文件夹，CN/EN 二选一不混放）。**必须连本版 `S9AUTO.BIN` 一起整套替换**，不要沿用 v1.3.4 的旧 AUTO。
3. **冷启动加载运行包**：插回相机正常开机。底座在冷启时自动装载 `S9AUTO.BIN`（三站点预清理）→ `S9CORE.BIN` 与外部字库 `S9FONT.BIN`。默认 `mode=0`：菜单核心就绪，但**开机不会自动帮你挂载扩展视频档**。
4. **呼出菜单与按键**：默认**快速双击 `Q`（2×Q，约 84 ms 间隔）**打开 OSD。方向键 **上下**移动光标、**左右**切换 5 个栏目（视频模式 / 画质解锁 / 陀螺仪 / 扩展设置 / 系统管理）或调整选项，**SET** 执行确认，**BACK / Q** 关闭返回取景；**半按快门或按录像键**会立即收起菜单并放行原厂拍摄。唤醒键不顺手可在「扩展设置 → 唤醒按键」换成单按 Q、BACK+Q 等。
5. **选功能与生效确认**：在「视频模式」选需要的载体档（每页 6 行共 3 页），或在「画质解锁」独立开关 ProRes 422 / LT / RAW / All-I / 零降噪 / 高快门等（**LT 与 ProRes RAW 互斥**；RAW 依赖 `0x000B` ProRes 底座且无机内回放）。选择会写入 `A:\S9MOD.CFG`，但正式开拍前请退出菜单，到**原生拍摄界面确认实际分辨率/编码与 V-Log/LUT** 符合预期。
6. **恢复原厂与排障**：栏内「恢复完全原厂」或「系统管理 → 一键还原原厂」会把配置、载体、外层钩子成套还原；再断电 30 秒冷启最稳妥。**删掉卡上 8 个文件 ≠ 卸载 State 8 底座**（底座卸载另有 `uninstall` 流程）。遇到异常先保留卡上 `S9TRACE.BIN` / `S9LOG.BIN`，用 `03_osd_firmware_pack/v1.4.0/decode_full_trace.py` 解码定位，不要反复强断电或先删日志。
<!-- QUICKSTART-ACTIVATE-ZH:END -->

![v1.4.0 中文 OSD 仿真画面](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_cn.png)
![v1.4.0 English OSD simulation](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_en.png)

---

## 一、整体介绍：这台相机里还藏着什么？

**Latent Venus（潜影）** 是一个围绕松下 **LUMIX DC-S9（固件 FW 0210）** 与 **Venus Engine** 处理器的开源固件研究项目。

「潜影」（Latent Image）是胶片曝光后、显影前已经存在于底片上的影像。我们借这个名字表达一件朴素的事：**S9 这台机器本身的传感器和处理器已经具备不少能力，只是原厂菜单把它们藏起来了，或者没有给创作者顺手的入口。** 与其从零造一个外置魔法，我们更愿意把机器里已有的东西找出来、接上可复现的操作界面，并老老实实写清每一条边界。

于是这个项目做成了**两层结构**，权责分明：

| 层级 | 名称 | 放在哪里 | 干什么 |
| --- | --- | --- | --- |
| **持久化底座层** | State 8 Base（Flash 底座） | 机身 Flash（一次性安装，配套 PC 工具 `01_state8_base` 与 Android 刷机工具） | 给 Venus Engine 一个稳定、可锚定的启动与执行环境。日常换 OSD 包不需要重刷底座。 |
| **运行与交互层** | SD 卡自启包（`S9CORE.BIN` + `S9AUTO.BIN` + `S9MOD.PKG` + `S9FONT.BIN` 等） | SD 卡根目录，纯 **RAM 运行期**生效 | 提供 5 栏图形菜单、16 个自定义视频载体档、ProRes / All-I / LT / RAW 解锁、全量零降噪、14-bit 静态 RAW、ARRI Log Curve 调参、1/16000s 快门、UNIV 陀螺仪记录与黑盒诊断。 |

**为什么强调「SD 卡 + RAM」**：功能包跟着卡走，写入 RAM 运行；把卡上功能文件按说明移除/还原（或使用菜单内「一键还原原厂」）即可回到未挂载状态，底座（State 8 Flash 部分）是否卸载是另一个独立流程，不要混为一谈。这样做的好处是探索门槛和试错成本都比反复刷机低得多。

项目里有两条互补路线，按需求选：
- **常驻 OSD（本仓库）**：适合想要一套随卡携带的中文 / 英文图形界面、在相机屏幕上直接切档、调设置、看状态和一键还原的用户。社区大量上游 PR（ProRes LT、ARRI LogC3、UNIV 陀螺仪、1/16,000 快门、14-bit RAW 等）在这里被统一编排、解决互斥并打包验证。
- **按需调制（同门项目 [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod)）**：如果你只想要某几个特定功能、倾向模块化按需启用，可以去看姊妹项目。两者共享底层研究，但交付形态不同。

![v1.4.0 中文返回取景与状态 HUD](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_hud_cn.png)

---

## 二、v1.4.0 为什么值得升级：不只是加菜单，而是把「切档和恢复」做对

很多探索固件的问题不在「能不能打开」，而在「切了十几次之后还能不能回到干净状态」。v1.4.0 集中解决切换残留、暖启串状态、一键还原清不干净和现场日志难查这四个老问题：

- **一键还原真的能还原干净**：旧版在 `active_mode_id=0`（临时模式未成功挂载）时可能漏掉扫描。v1.4.0 的 `RESTORE_ALL` 不依赖「当前活动档位」判断，而是主动扫描所有已写入的载体与外层钩子，把**配置、载体、外层代码**成套恢复，并在恢复前读取真实出厂值，失败路径留下可查证据。
- **状态与快照不再互相污染**：跨冷 / 暖启的 `M3_AREA` 统一走版本门控清理（校验 `M3_MAGIC_V14` 后再调入口计数，保护合法 `KIND=3` 入口），只保留允许的持久化字段、硬件手势与 0 化非持久状态。核心、守护、日志共享的快照加入 **`SS_VALID` 新鲜度标记**，路径结束或休眠立即失效，杜绝拿上一画面的旧状态做判断。
- **切换保护前置到动手之前**：切档先检查真实载体是否存在、当前是否繁忙、内存预算是否够、与已开功能是否冲突；同一载体连续改档时先等提交与异步状态收敛，主流程忙碌期间拒绝硬写。一旦应用失败，档位、临时状态和目标配置**原子回滚**。
- **只读校验与幂等**：`__hook_verify` 只做 `OWN_INSTALLED / STOCK / CROSS_S9A2 / FOREIGN` 四类只读判断，不再因为验证动作本身改写钩子。
- **配套的 `S9AUTO.BIN` 三站点预清理**：新版自动加载器在 DMA 复制前同时还原按键扫描钩子、视频载体钩子 `SET_QUAL` 与 `GET_QUAL_MIRROR`（**三站点**）；v1.3.4 只覆盖按键路径。**新 `S9CORE.BIN` 必须搭配新 `S9AUTO.BIN` 使用，不要混用 v1.3.4 的 AUTO 文件。**
- **更小的体积、更大的余量**：重构后 CN / EN 两版 `S9CORE.BIN`均为 `57,988 B / 58,032 B`，比 v1.3.4 **缩小 536 B**（软上限 60,000 B，余量 2,012 / 1,968 B）。
- **现场黑盒日志 `S9TRACE.BIN`**：2 KB 的 `S9LOG.BIN`（可在设置里开关）之外，保留跨启动追加写入的 `A:\S9TRACE.BIN`：采用按键独立无锁环 + 主事件环，记录每次开机的 `boot_id`、丢弃计数与状态快照，拿回家后用包内 `decode_full_trace.py` 离线解码，看到底卡在哪一步。
- **继承的成熟体验**：关机自动摘钩与暖回放半按修复、T43 画幅取景比例修正、开机关闭 EIS/记录状态保留、外置 `S9FONT.BIN` 点阵字库（释放约 **19.1 KiB** 内部内存，让 OSD 用字更清晰且不占代码段预算）。

---

## 三、5 栏 OSD 全景：24 个配置逐项说明

系统页「已加载配置数」明确显示 **24**（**视频 16 + 画质解锁 8**），底层 `S9MOD.PKG` 还包含 1 个不单独占行的隐藏合成档 `0x010C`。五栏标签依次为：**视频模式 · 画质解锁 · 陀螺仪 · 扩展设置 · 系统管理**。以下 ID、名称与规格均直接取自 v1.4.0 成品 `osd_ui_rc9.json` 与 `S9MOD.PKG`。

### 第 1 栏 · 视频模式（UNIV 全格式）——16 个自定义视频档

这一栏集中管理 16 个编码 / 画幅 / 帧率扩展档位，每页 6 行、分 3 页浏览，每行右侧有状态徽章，底部附参数说明。标题中的 **UNIV（全格式）** 指这一栏的模式都在全格式陀螺仪 / IBIS 数据记录的适配范围内（使用前关闭电子防抖 EIS 与 Live Cropping）。栏内另设「恢复完全原厂」动作，可一键关掉全部扩展功能并回到出厂默认。

| 菜单名称 | Profile ID | 分辨率与画幅 | 帧率范围 | 定位与画面特点 |
| --- | --- | --- | --- | --- |
| **6K 2.37:1 25p** | `0x0102` (S2) | `5952×2512` · 2.37:1 超宽银幕 | 24–30p（随系统频率自动选 6K24/25/30 载体） | 接近电影宽银幕的极宽视野，适合大场景风光、建筑与氛围镜头；横向视角拉满，纵向构图需要预留天地留白。与 ProRes LT 存在 ISP 站点冲突。 |
| **4.6K 6:5 30p** | `0x0115` (S21) | `4608×3840` · 6:5 近方形 | 24–30p | 大底高像素近方形读出，竖向信息充裕，为横竖双版本二次裁切、稳定后期留足余量；同样与 ProRes LT 的 ISP 站点冲突。 |
| **4K OG 4:2:2 50/60p** | `0x010E` (S14) | `3840×2160` · H.264 4:2:2 | 50 / 60p | 菜单标签保留内部 `OG` 代号，固件描述为 `3840×2160 H264 422`：相比 8-bit 420，4:2:2 色度采样在后期抠像、肤色过渡与 Log 调色时更耐折腾，兼顾 50/60p 流畅度。 |
| **4K 2.4:1 24-60p** | `0x0104` (S4，合并 S3) | `3840×1600` 或 `4096×1728` | 24–60p | 由 S3 / S4 合并而来的宽银幕档，支持 4K / C4K 宽度、48–60p（载波含 C4K60/50/48）以及 23.98/24/25/29.97p 低速帧率，标准 2.4:1 电影遮幅无需后期再加黑边。 |
| **4K 8:3 60p** | `0x0105` (S5) | `3840×1440` · 8:3（约 2.67:1） | 48–60p | 比 2.39:1 更扁的宽银幕比例，适合横向空间感极强的风光、运动跟拍与音乐现场横幅构图。 |
| **3K OG 2976 24-60p** | `0x0107` (S7) | `2976×1984` · 3:2 原生画幅 | 24–60p | 3:2 比例贴合全画幅传感器原生形状，单机横拍构图自然，后期可自由裁成 16:9 或竖幅。 |
| **3K OG 2880 24-60p** | `0x0106` (S6) | `2880×1920` · 3:2 画幅 | 24–60p | 略紧凑的 3:2 读出档，兼顾全画幅视角感与文件体积 / 带宽压力。 |
| **HFR 3K OG 2880 120p** | `0x0118` | `2880×1920` · 3:2 高帧率 | 100 / 120p（NTSC `0x0177` / PAL `0x00FB`） | 3K 3:2 画幅的高帧率版本，5 倍慢放（25p 时间线）依然有充裕解析力，适合人物动态、液体、运动镜头。 |
| **3K 5:2 24-60p** | `0x0109` (S9) | `2880×1152` · 5:2 超宽比 | 24–60p | 2.5:1 超宽画幅，比 16:9 多出一整条横向叙事空间，适合旅行短片与电影感空镜。 |
| **HFR 3K 5:2 120p** | `0x0119` | `2880×1152` · 5:2 高帧率 | 100 / 120p | 超宽银幕与 120fps 高帧率叠加，直接拍出宽画幅慢动作。 |
| **3K 3:1 24-60p** | `0x010A` (S10) | `2880×960` · 3:1 极宽比 | 24–60p | 极具风格化的 3 倍宽银幕比例，适合长条横向构图、多主体并排场景与创意分屏。 |
| **HFR 3K 3:1 120p** | `0x011A` | `2880×960` · 3:1 高帧率 | 100 / 120p | 3:1 极宽画幅的 100/120p 版本。 |
| **2.3K 6:5 24-60p** | `0x0116` (S22) | `2304×1920` · 6:5 | 24–60p | 6:5 方正比例的 60p 版本，兼顾竖向余量与更流畅的快门/运动表现。 |
| **HFR 2.3K 6:5 120p** | `0x011B` | `2304×1920` · 6:5 高帧率 | 100 / 120p | 6:5 近方形画幅慢动作，适合手持记录与人物特写升格。 |
| **2K OG 120p** | `0x0108` (S8) | `1920×1280` · 3:2 | 100 / 120p | 轻巧的 3:2 100/120p 高帧率档，传感器读取压力相对更小，适合日常升格素材。 |
| **1.5K 6:5 120p** | `0x0117` (S23) | `1536×1280` · 6:5 | 100 / 120p | 轻量 6:5 高帧率档，以较小的码率换取 120p 慢动作与更灵活的构图。 |

**这一栏背后的机制**：每种分辨率并非简单改菜单字串，而是绑定底层传感器 / ISP 载体（Carrier），切换时同步处理外层钩子、`SET_QUAL` / `GET_QUAL_MIRROR` 载体镜像与互斥关系。4 个独立 HFR 档与宽画幅档共用 UNIV 陀螺仪元数据，录制完成后可直接为 Gyroflow 等后期稳定流程提供数据条件。

### 第 2 栏 · 画质解锁（8 个独立档位 + 恢复完全原厂）

画质栏的 8 个档位不占用视频模式列表名额，主要扩展编码格式、传感器位深、色彩科学或快门上限。动作项 **恢复完全原厂（RESTORE ALL STOCK）** 会关闭全部扩展功能并恢复出厂设置。

#### 1. `0x000B` · ProRes与All-I菜单解锁（`PRORES & ALL-I MENU`）
原厂菜单隐藏的编码能力总开关，也是 ProRes 生态的底座档位。它保留 MP4 Lite 的可用性，在 **17 个补丁点**（5 处代码门控 + 12 处指针/表项）上放行菜单过滤，把 **Apple ProRes 422** 与 **43 行高码率 All-Intra（All-I）** 写入选项表。ProRes 422 的 I 帧帧内压缩为调色与抠像提供比长 GOP 更高的余量；All-I 则让不支持 ProRes 的后期环节也能直接吃下高码率帧内编码素材。

#### 2. `0x011D` · ProRes LT 解锁（`ProRes LT Unlock`）——32 档 ProRes 422 LT
向相机注入 **32 个完整验证过的 ProRes 422 LT 档**，用比 ProRes 422 更低的码率换取帧内编码的工作流优势：

| LT 分组 | 画幅 / 分辨率级别 | 帧率 | 档位数 |
| --- | --- | --- | --- |
| 满高读出组 | 6K 3:2（6K OG）、6:5、4:3、C4K、UHD | 23.98 / 24 / 25 / 29.97p | **20 档**（5 种画幅 × 4 档帧率） |
| 高帧率补充组 | C4K 17:9、FHD 16:9 | 23.98–59.94p（含 50 / 59.94p） | **12 档**（2 种画幅 × 6 档帧率） |

技术上这一档做得非常细，值得单独说明：
- **原厂磁贴与格式入口**：在格式选择菜单 1036 中按 59.94 / 50 / 24 Hz 系统频率广播 LT 格式项（`0x4000a`），格式卡片、摘要标签与录制质量磁贴显示独立 ProRes LT 样式，并沿用原厂 ProRes 警告确认页。
- **保留原生 ProRes 422 不被误转**：编码与元数据钩子先检查 `og_selected()`，只有选中自定义满高 LT 档位时才把编码参数切到 LT（FourCC 写入 `apcs`），**原厂 C4K / FHD ProRes 422（`apcn`）绝不走 LT 分支**。普通非 LT 分支照旧返回标准编码器路径。
- **V-Log / ARRI / LUT 完整保留**：`is_raw` 钩子主动清除这 32 个 LT QID 在原厂表里携带的 ProRes RAW 标志（其中不少 QID 与 RAW 复用，如 `0x15F`、`0x165`、`0x168`、`0x222..0x231`），因此这些档位保持完整的 V-Log、ARRI LogC3 与 LUT 能力。
- **机内回放 `apcs` 放行**：文件写入标准 LT FourCC `apcs`，常驻的 3 个解复用补丁（`pb_stsd1` / `pb_qual` / `pb_stsd2`）在机内回放时把 `apcs` 视同 `apcn` 处理——拍完当场就能在相机里看回放，不必拷到电脑验货。
- **缓存环与 HUD 帧率修正**：6K OG（Tier 1）使用实测稳定的 **128 MiB** 输出环形缓存（其他档为 254 MiB）；顶栏 HUD 用 LT 自带的 QID→帧率枚举表替代原厂查表，修正了合成 23.98p QID 与 30/60p 别名查不到时硬编码显示 23.98p 的问题。取景预览针对 6:5（宽基准 4768）与 4:3（宽基准 5280）档位重算缩放比例、裁切宽度与构图辅助线。
- **互斥与已知边界**：ProRes LT 与 ProRes RAW（`0x011E`）互斥；与 6K 2.37:1（`0x0102`）/ 4.6K 6:5（`0x0115`）存在 ISP 站点冲突；常规 ProRes 422 5.7K 30p 的底层问题并未因 LT 解锁而消失，长稳与特定编码组合仍需单独验证。

#### 3. `0x011E` · ProRes RAW 解锁（`ProRes RAW Unlock`）——18 个 RAW / RAW HQ 档
开放 18 个原生 ProRes RAW 质量 ID（RAW 与 RAW HQ 成对），覆盖 C4K 与 5.7K。它使用格式 ID **12（`0x4000c`）** 挂在菜单里，刻意**不 Hook 原厂的 `is_prores_raw_qid()`（`0x11C99E680`）**——让 `0x22B` 等 QID 的原生 RAW 属性原样存活，不伪造任何返回值。

| 分辨率 | 帧率 | ProRes RAW QID | ProRes RAW HQ QID |
| --- | --- | --- | --- |
| C4K `4096×2160` | 59.94p | `0x222` | `0x223` |
| C4K `4096×2160` | 50p | `0x22C` | `0x22D` |
| C4K `4096×2160` | 29.97p | `0x228` | `0x229` |
| C4K `4096×2160` | 25p | `0x22E` | `0x22F` |
| C4K `4096×2160` | 24p | `0x230` | `0x231` |
| C4K `4096×2160` | 23.98p | `0x22A` | `0x22B` |
| 5.7K | 29.97p | `0x224` | `0x15F` |
| 5.7K | 25p | `0x226` | `0x165` |
| 5.7K | 24p | `0x227` | `0x168` |

注意：5.7K 23.98p（`0x225` / `0x160`）不在上游 v1.3.1 的 OG 列表中，因此有意不列入。由于这 18 个 QID 全部与 LT 的 QID 池重叠，而 LT 激活时会清掉它们的 RAW 标志，所以 **RAW 与 LT 严格互斥**（检测逻辑用原生 `is_prores_raw_qid()` 判定，两者同时加载时 RAW 自动让位）。**这是实验性入口：不支持机内回放，外录 / 后期解码链路与长时录制稳定性都需要使用者自行评估。**

#### 4. `0x001A` · 全量零降噪（仅视频）（`ZERO NR (VIDEO ONLY)`）
在视频录制链路中把降噪（NR）与机内锐化彻底归零，但**只作用于视频，不改动照片降噪**。它的价值在于把传感器直出的原始纹理还给你：原厂降噪为了画面“干净”会涂抹暗部细节、磨平皮肤与织物纹理，锐化则留下白边光晕；关掉之后，画面细节由你后期用降噪软件精确掌控。相应地，暗光画面噪点会更明显、直出锐度更柔和，适合光线充足或本来就要进达芬奇等软件做降噪的工作流。

#### 5. `0x0112` · 真14bit RAW 照片（`TRUE 14BIT RAW PHOTO`）
解锁静态拍照的 **14-bit RAW 传感器读出（S18）**，突破常规读出位深的限制，为高光拉回和暗部宽容度保留更多原始数据。菜单提示明确：**切换照片风格后再拍摄**，让相机重新走一遍静态读出配置。

#### 6. `0x0113` · ARRI LogC3 K1 标准原厂（`ARRI LOGC3 K1 (STD)`）
写入标准原厂参数的 **LogC3 V3 曲线（参数 `OFF97, 71Q`）**，对应 Photo Style 中的 ARRI LogC3 配置。配合底座内置的 **ARRI Live Log View Assist（实时 Log 监看）** 一起使用——View Assist 通过两处带守卫的原厂写入（`0x11C56AC84` NOP + `0x11C8D8EC0` 跳转至原厂 `isLogOrARRI` 判定），使 Photo Style `0x25` 在实时取景时也能套上正常还原的监看画面，而不是灰蒙蒙的 Log 原片直看；同时还包含 MakerNote `0x89` 回放标记研究支持。

#### 7. `0x0114` · ARRI LogC3 SOFT 实测特化（`ARRI LOGC3 SOFT (ALT)`）
同为 LogC3 V3 曲线的另一组实测调校参数（`K560 C703, 71Q`）。K1 偏标准原厂基准，SOFT 是社区实拍后调校的版本，两者构成**互斥对**：开启 SOFT 会自动还原/退出 K1，避免两组参数同时覆写。实拍对比时建议同机位、同曝光固定光源各拍一段灰卡与肤色，挑出更合你口味的一条曲线。

#### 8. `0x011C` · 照片快门 1/16000（`Photo 1/16000s`）
把机械/电子快门前电子快门最高速从原厂 **1/8000s 推到 1/16000s**。这不是改一个 UI 显示数字，而是经过 **17 个点位**的根因级解锁（含曝光计时、快门速度表与上限校验），并且修复了 NTSC 制式下 `0x0118` / `0x011B` 等档位的起始记录边界问题。强光下开大光圈、或拍摄高速飞溅/运动瞬间时，多出来的两档快门速度非常实用。

### 第 3 栏 · 陀螺仪（UNIV 全格式）——给 Gyroflow 的原始稳定数据

这一栏控制由上游 `@yshui1` 引入并持续集成的 **UNIV 陀螺仪 / IBIS 数据记录器**，不改画面本身，而是把后期增稳需要的运动数据完整保存下来：

- **采集内容**：同时记录陀螺仪角速度（gyro）、机身防抖（IBIS）与镜头数据，采样率可达 **500 Hz**；IBIS 关闭时支持 GCSV 回退与 **IBS 250 Hz** 原始数据回退。SD 卡根目录的 `S9GYRO.CFG` 用来配置采集参数，`S9GYRO.TXT` 记录当前工作状态。
- **全格式覆盖（UNIV）**：覆盖 **100 个画质 ID**（78 个 MOV、14 个 MP4、8 个 MP4 Lite），包含 **236 个实时录制组合 + 158 个 MOV S&Q 组合 = 394 种组合**，共享 179 个元数据 Profile。第 1 栏那 16 个自定义视频模式同样在此覆盖范围内，因此栏目标题叫「陀螺仪(UNIV全格式)」。
- **裁切与后期对齐**：内置 **80 秒环形缓冲**，并采样机内 ISP 矩形框，区分 FULL / APS-C / Pixel-to-Pixel 等裁切条件，方便 Gyroflow 把位移补偿精确对回画面视角。
- **输出形式**：默认以 Gyroflow 可读取的 **JSONL sidecar（.jsonl）** 随视频一同写出（视频同目录配套文件）。
- **开关与资源占用**：`MODE=OFF` 时走早期干净退出路径，**0 个钩子挂载、0 额外内存占用**；「开机开关」独立切换并保留所选模式，OSD 里可实时看到「已录数 / 已写数」计数。使用陀螺仪记录时请务必关闭机内 **EIS（电子防抖）** 与 **Live Cropping**，否则画面已被机内裁切防抖过一次，后期无法对齐。
- **S&Q 高分辨率读出实验（不进默认包）**：源码仓库 `02_sd_autostart_packs/gyro_ibis_logger/experiments/s35` 下保留了 S35 实验包装（B443 `4096×3072` 4:3、B465 `3680×3072` 6:5 等，12-bit 传感器读出记录为 10-bit HEVC；B465 满高读出参考 4768×3968，含 PR18 固定 12 行条纹从 4.6 降到 0.1 电平及底边暗带修复、可选 B465-USB960 USB 监看）。这些属于独立实验分支，**不包含在默认 8 文件 ZIP 内，也不默认启用**。

### 第 4 栏 · 扩展设置（界面、唤醒与安全护栏）

| 菜单项（EN 标签） | 可选值 | 作用 |
| --- | --- | --- |
| 背景风格（BG STYLE） | 深色半透 / 纯黑实底 / 通透悬浮（DARK / BLACK / GLASS） | 切换 944×624 面板的底色与整体配色风格。 |
| 状态显示（STATUS BAR） | 精简状态 / 十六进制（SHORT / HEX） | 切换页脚运行状态的显示格式，普通用户看精简，调试时看 HEX 原始码。 |
| 唤醒按键（WAKE KEY） | `BACK+Q` / `单按Q` / `2xBACK` / `2xQ`（默认 `2×Q`） | 自定义打开 OBS 菜单的组合键；默认双击 Q 唤醒速度约 **84ms**（相比早期版本约 10× 提速），并带录制防误触保护。 |
| 开机自启（AUTO LOAD） | 自动加载 / 手动触发（AUTO / MANUAL） | 决定开机后自动应用上次配置，还是等你进菜单手动触发。 |
| SD LOG 开关（SD LOG） | 关闭 / 开启（OFF / ON） | 控制向 SD 卡写入 2 KB 黑匣子日志 `S9LOG.BIN`（跨启动全量日志 `A:\S9TRACE.BIN` 独立常开）。 |
| 安全护栏（SAFE GUARD） | 严格拦截（STRICT，只读） | 写入预检与内存预算护栏常开，不允许用户误关。 |
| 固件锚点（FW ANCHOR） | 零冲突（OK，只读） | 实时显示固件序言/锚点校验状态，非 FW 0210 或锚点不符时拒绝乱写。 |
| 模式状态码（HEX BADGE） | 关闭 / 开启（OFF / ON） | 在面板顶部状态栏直接显示当前模式码与画质码，方便排查档位是否真正挂上。 |

### 第 5 栏 · 系统管理（系统与一键还原）

这一栏面向日常维护，提供 5 个条目：**一键还原原厂**（`RESTORE STOCK`，扫描并还原全部视频档与增强档，即便某临时档 `active_mode_id=0` 未成功挂上也会清理遗留补丁）、**关闭扩展菜单**（`CLOSE MENU`，退出 OSD 并保持当前档位）、**目标固件版本**（`0210`）、**已加载配置数**（`24`，视频 16 + 画质解锁 8）以及**免责声明**（开源项目、严禁商用、使用风险自担）。注：早期 RC5 之前的闪光灯栏已在正式代码中移除，v1.4.0 不存在三级闪光灯菜单。

---

## 四、包内 8 个文件与安装 / 回滚

两个语言 ZIP 各自都是完整、独立、可直接拷入 **FAT32 / exFAT 格式 SD 卡根目录** 的 8 文件包（不要把 CN 和 EN 混拷在同一目录）：

| 文件 | CN 大小 / 标记 | 说明 |
| --- | --- | --- |
| `S9CORE.BIN` | CN `57,988 B`（tag `0x01400101`） / EN `58,032 B`（tag `0x01400102`） | 核心常驻 OSD、钩子与恢复逻辑 |
| `S9AUTO.BIN` | `1,912 B`（CN / EN 完全相同） | 开机自启与 DMA 前按键 / 载体三站点预清理 |
| `S9MOD.PKG` | 25 条记录（24 显示 + 隐藏合并载体） | 模式与画质参数包（中英参数一致） |
| `S9MOD.CFG` | 配置槽位 | 各档位默认配置与开关状态 |
| `S9FONT.BIN` | 双语共用（哈希一致） | 外置点阵字库（`S9F1` 格式） |
| `S9GYRA.BIN` / `S9GYRO.CFG` / `S9GYRO.DAT` | 双语共用（哈希一致） | UNIV 陀螺仪记录器程序、配置与数据表 |

**上手三步**：
1. **确认底座与固件**：相机固件为 **FW 0210**，并已安装 State 8 底座。底座刷入/还原支持两种工具：① 安卓手机 App **Android Base Flasher v2.2.1**（[`LatentVenus-BaseFlasher-2.2.1.apk`](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk)，用法与四步流程见 [`05_android_base_flasher/README.md`](05_android_base_flasher/README.md)）；② PC 端 `S9_一键刷入工具.bat`（[`01_state8_base/README.md`](01_state8_base/README.md)）。两条路都必须用**全功能 Type-C / USB 3.0 数据线**，并在刷完后拆电池 30 秒冷启动生效。
2. **整包解压到卡根**：选一个语言 ZIP，解压后确认 8 个文件平铺在 SD 卡**根目录**（不要多套一层文件夹），插入相机开机。
3. **双击 Q（`2×Q`）唤醒菜单**：默认设置已自动加载核心；按右 / SET 进入「视频模式」或「画质解锁」，挑一档切过去，看状态徽章与顶栏确认挂载。想恢复时按「恢复完全原厂」或第 5 栏「一键还原原厂」，再执行一次彻底断电（拆电池约 30 秒）后冷启动做最终验收。

**回滚与排障**：遇到异常档位不要连续狂按切换——先执行「一键还原原厂」，必要时关机断电重启。日志 `S9TRACE.BIN` 保留在 SD 卡根目录，配合 `python decode_full_trace.py` 解码（解码器在 `03_osd_firmware_pack/v1.4.0/decode_full_trace.py` 对应发布包内 `decode_full_trace.py`）。详细步骤与已知边界见 [v1.4.0 完整发布说明](03_osd_firmware_pack/v1.4.0/README_1.4.0.md)。

---

## 五、验证证据与已知边界（不夸大）

| 验证项 | 已取得的结果 |
| --- | --- |
| 离线 Unicorn 测试 | **14 / 14 套件通过，808 PASS / 0 FAIL**：含 139 项核心与快照、58 项池清理、32 项只读钩子校验、52 项模式切换与恢复、12 项加载预算。 |
| 成品包完整性 | 两个 ZIP 自检通过；清单 **19 / 19** 哈希匹配，ZIP 内 8 个文件与解包目录逐字节一致。 |
| Hesperus v0.8.1 仿真 · CN | 加载真实成品 ZIP：两次冷启会话记录正常追加（`S9TRACE.BIN` 8,240 → 12,704 B，旧前缀完整保留），连续视频切换、恢复原厂与卡死次态恢复 PASS（`HESPERUS_EMU_PASS`）。仿真结束后 Flash 镜像 SHA-256 与初始完全一致（`a6527773…41f43`）。 |
| Hesperus 仿真 · EN | 英文 ZIP 冷启 / OBS 打开 / 返回取景流程 PASS（4,448 B、46 块、186 条事件、1 个会话）；不把它夸大为与 CN 完全相同的压力测试。 |
| 已报告的真机验证范围 | 单池冷开机 AF 共享池修复（v1.3.1 rev2 已有实测，v1.4.0 沿用）；R3V2.2 熔断后的自动重开走原生 OBS 保留窗口（有意的 fail-open 降级）；v1.3.3 实机追踪定位 `L0[00]` 修复回放退出后半按快门永久黑屏（仍保留约 0.6–0.9s 原厂切换黑场）。 |
| 尚未覆盖 / 需要使用者自验 | v1.4.0 新 CORE 的**全模式长时录制、睡眠唤醒长稳、ProRes RAW 外部记录与 NLE 解码、全部镜头组合的 AF、ProRes 422 5.7K 30p 原生问题**均未做全量真机背书。仿真中的 4 GiB FAT32 镜像因拒绝 10.3 非 8.3 文件名而未落盘 `S9LOG_PREV.BIN`，该项如实记录、不写成已通过。 |

**兼容性铁律**：只适配 **LUMIX DC-S9 · FW 0210**。不要刷入或拷入其他机型 / 其他固件版本；底座分区序言锚点校验不通过时，核心会自动拒绝写入以保护相机。

---

## 六、目录导览、上游与致谢

```text
01_state8_base/                  State 8 Flash 持久化底座与 PC 工具说明
02_sd_autostart_packs/           SD 自启包演进源码、UNIV 陀螺仪与实验分支（含 s35）
03_osd_firmware_pack/           各版本成品 ZIP、5 栏 OSD 源码、发布说明与预览图
03_osd_firmware_pack/v1.4.0/     当前 v1.4.0 CN/EN ZIP、SHA256SUMS、Hesperus 证据与重构文档
04_osd_developer_docs/           OSD 开发说明、内存地图与调试资料
05_android_base_flasher/         Android 端 State 8 底座安装/卸载工具
```

**开源与使用声明**：开源项目，作者 **[@wlxz-v](https://github.com/wlxz-v)**，严禁商用；刷机与运行固件研究代码存在风险，使用者风险自担。请尊重各上游贡献者的原始许可协议。

感谢所有把研究成果回馈社区的人：
- [@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9)（ProRes LT 档位与测试）、[@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11)（ARRI LogC3 与 MakerNote）、[@yshui1](https://github.com/wlxz-v/latent-venus/pull/12)（UNIV 陀螺仪 / IBIS 记录）、[@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8)（暖启动研究）、[@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2)（高速卡回放修复）、`@blink1xxxx1`（静态 RAW 读出研究）以及各上游 PR 作者。
- 模拟验证依赖 [Hesperus Emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1（GPL-3.0-or-later）。兄弟项目：[lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod)。
- 历史版本（v1.3.4、v1.3.x、v1.2.x 等）均保留在 [`03_osd_firmware_pack/`](03_osd_firmware_pack/README.md) 和 [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) 中，可随时回取对比。

</details>

<a id="lv-english"></a>
<details>
<summary><b>🇬🇧 English (Click to expand the full English README · 点击展开完整英文版)</b></summary>

**State 8 Flash persistence base · SD-card RAM-only packs · 5-tab CN/EN OSD · 16 video + 8 quality profiles + UNIV gyro logging**

> **Current release: `v1.4.0` (CN / EN packs).** A systematic rework of cross-boot state, snapshot freshness, profile switching and one-touch factory restore, paired with a three-site preclean `S9AUTO.BIN`. Defaults: `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`.

🌐 **Bilingual website**：[English / 中文 Website](https://wlxz-v.github.io/latent-venus/?lang=en)　｜　[Download v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · [v1.4.0 release notes](03_osd_firmware_pack/v1.4.0/README_1.4.0_EN.md) · [Version archive](03_osd_firmware_pack/README.md)

> Prefer a web-style one-click switch? Open the online bilingual site above and use the header **English / 中文** button.

| Ready-to-copy SD packs | Size | SHA-256 |
| --- | --- | --- |
| **[English SD pack `S9_0210_1.4.0_EN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip)** | 88,086 B · 8 files | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| **[中文 SD 包 `S9_0210_1.4.0_CN.zip`](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip)** | 87,930 B · 8 个文件 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` |

> **Verification scope up front:** v1.4.0 passes **14 offline Unicorn suites (808 PASS / 0 FAIL)**, **19/19** manifest SHA-256 checks and **Hesperus v0.8.1 runs of the actual ZIPs** (CN: two cold boots, continuous video switching and stuck-state recovery; EN: cold boot, OBS open and return to viewfinder). The maintainer has additionally reported hardware results for the single-pool cold-boot AF fix, R3V2.2 post-fuse fail-open and the half-press playback black-screen fix. **The new build has not undergone full real-camera, all-mode long-record regression.** Screenshots below are from Hesperus simulation, not camera photos.

<!-- QUICKSTART-ACTIVATE-EN:START -->
### From activation to first shot: 6-step quick start

> Two different meanings of "activation": **base activation** (the State 8 boot chain latching into RAM) happens once after flashing the base; day-to-day operation is just **the SD-card RAM pack autostarting** with the card, without writing flash.

1. **Confirm State 8 base is installed and activated (skip if already done):** requires **LUMIX DC-S9 on FW 0210 + State 8 persistent base**. You can flash the base either from an **Android phone app** or a **PC** — pick one:
   - **Option A: Android Base Flasher app (no PC needed, via USB OTG)** — install **Android Base Flasher `v2.2.1`** (`io.wlxz.lvflasher`, Android 7.0+, bilingual CN/EN UI): [Download APK (`LatentVenus-BaseFlasher-2.2.1.apk`, 117,967 B)](05_android_base_flasher/LatentVenus-BaseFlasher-2.2.1.apk) (SHA-256 `f762d3ee…20e202f5`) · [App guide](05_android_base_flasher/README.md). Four steps on the phone: **①** Power the camera OFF, hold **Playback + AF-ON + ↓** while switching ON to enter service mode (`04DA:2370`), connect with a **full-featured Type-C / USB 3.0 data cable** (or OTG adapter + data cable) and grant USB permission (charge-only cables fail); **②** on the **Connect** tab tap **Enable Serial / 打开串口** (sets volatile RAM `9340=1`, never writes EEPROM), keep the camera ON and **replug USB once** so it re-enumerates as CDC serial `04DA:FFFE`; **③** open the **Base / 底座** tab → **Probe State / 探测状态** → **Flash Base → State 8** (or *Restore Stock → State 0* to roll back; embedded payload SHA-256 verified, pre-write backup and read-back checks); **④** return to **Connect** and tap **Disable Serial / 关闭串口** (`9340=0`), replug USB to restore normal USB, then **remove the battery for 30 seconds** before a normal boot.
   - **Option B: PC tool:** run `S9_一键刷入工具.bat` in the repo root (or `_install.py --chain install --steps 8 --resume --verify` under `01_state8_base/`, with `tools/exit_service.py` to reset `9340`; see the [PC base guide](01_state8_base/README.md)).
   - **How activation actually takes effect (both routes):** base "activation" means the three-stage chain `HOOK (0x11CA5E4C4) → WRAPPER → LOADER` is latched in RAM so LOADER can verify and read `S9AUTO.BIN` from the card root. Flipping the power switch alone is **not** enough — you must complete one **30-second battery-out cold boot** into a normal power-on (do **not** hold the `Playback + AF-ON + Down` service-mode combo on normal boots).
2. **Copy all 8 files to the SD card root:** unzip either the CN or EN pack and copy all **8 files directly to the card root** (no subfolder, do not mix CN and EN files). Replace `S9AUTO.BIN` as part of the full set — never reuse a v1.3.4 `S9AUTO.BIN` with the new `S9CORE.BIN`.
3. **Cold boot to load the runtime pack:** insert the card and power on normally. The base runs `S9AUTO.BIN` (three-site preclean), then loads `S9CORE.BIN` and `S9FONT.BIN`. Default state is `mode=0`: the menu core is live, but **extended video profiles are not auto-applied at boot**.
4. **Open the menu & controls:** by default, **double-press `Q` quickly (`2×Q`, ~84 ms window)** to open the OSD. D-pad **Up/Down** moves the cursor, **Left/Right** switches the 5 tabs (Video Mode / Quality Unlock / Gyro / Extended Settings / System) or adjusts values, **SET** confirms, and **BACK / Q** closes back to the viewfinder. **Half-pressing the shutter or pressing REC** immediately closes the OSD and passes through to stock shooting. Change the wake gesture under *Extended Settings → Wake Key* (single `Q`, `BACK+Q`, etc.).
5. **Pick profiles and verify in the native UI:** choose from the 16 video carrier profiles (6 rows per page, 3 pages) or toggle Quality Unlock items (ProRes 422 / LT / RAW / All-I / zero NR / high shutter). **ProRes LT and ProRes RAW are mutually exclusive**; RAW depends on the `0x000B` ProRes base and has no in-camera playback. Selections are saved to `A:\S9MOD.CFG`, but before shooting always exit the OSD and **confirm actual resolution, codec and V-Log/LUT in the native camera UI**.
6. **Restore & troubleshooting:** *Restore Full Stock* in the Video tab or *Factory Restore* in System Management restores config, carriers and outer hooks together — followed by a 30-second battery-out cold boot for a clean state. **Deleting the 8 card files is NOT uninstalling the State 8 base** (base uninstall is a separate `uninstall` procedure). If anything misbehaves, keep `S9TRACE.BIN` / `S9LOG.BIN` on the card and decode them with `03_osd_firmware_pack/v1.4.0/decode_full_trace.py` rather than deleting logs or power-cycling repeatedly.
<!-- QUICKSTART-ACTIVATE-EN:END -->

![v1.4.0 English OSD simulation](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_en.png)
![v1.4.0 CN menu](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_menu_cn.png)

---

## 1. What Latent Venus is

**Latent Venus** is an open-source firmware research project for the **Panasonic LUMIX DC-S9 (FW 0210)** and its **Venus Engine**.

In photography, a *latent image* is the picture already formed on film at exposure, waiting for development. We chose the name because the S9 already holds imaging capabilities inside its silicon — the manufacturer simply hid them behind menu gates, or never shipped a convenient way to reach them. Rather than pretending to turn the camera into another model, we find what the hardware can already do, put a bilingual interface on top of it, and document exactly where each feature is and isn't proven.

The project is deliberately split into two layers:

| Layer | Component | Where it lives | Role |
| --- | --- | --- | --- |
| **Persistence base** | State 8 Base (Flash) | Camera flash, installed once via PC tools or the Android flasher | Gives Venus Engine a stable, verifiable anchor and boot environment. Changing SD packs does **not** require reflashing the base. |
| **Runtime & UI** | SD autostart pack (`S9CORE.BIN`, `S9AUTO.BIN`, `S9MOD.PKG`, `S9FONT.BIN`, etc.) | SD card root, **RAM-only at runtime** | Runs the 5-tab OSD, 16 custom video carriers, ProRes / All-I / LT / RAW unlocks, zero video NR, 14-bit still readout, ARRI LogC3 curves, 1/16000s shutter, UNIV gyro logger and trace logging. |

**Why RAM-on-SD matters:** features live on the card and execute in RAM. Reverting to stock from the OSD or switching off card autostart removes the runtime state without touching the State 8 flash base (uninstalling the base itself is a separate, documented procedure). That keeps experimentation reversible and auditable.

Two complementary ways to use this work:
- **Resident 5-tab OSD (this repo):** best if you want a polished Chinese or English menu system on the camera screen, one-tap profile switching, settings, gyro logging and one-touch restore — with major community pull requests integrated, conflict-checked and verified as one bundle.
- **On-demand modulation ([lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod)):** our sibling project for enabling selected RAM-time modifications in a more modular, per-feature way.

![v1.4.0 English HUD back to viewfinder](03_osd_firmware_pack/v1.4.0/evidence/v140_hesperus_hud_en.png)

---

## 2. What v1.4.0 fixes

Unlocked features are only half the story — the other half is whether switching between them twenty times still leaves a clean camera. v1.4.0 focuses on four failure modes:

- **Factory restore that actually restores.** When a temporary mode never finished mounting (`active_mode_id=0`), older restore logic could skip cleaning its patches. `RESTORE_ALL` now scans all written carrier/patch sites and restores **config, carrier and outer hooks as one set**, reading real stock values and recording evidence on failure paths.
- **State and snapshots are layered cleanly.** Cold and warm boots share a version-gated `M3_AREA` cleanup path (`M3_MAGIC_V14` checked before entry counters are adjusted, preserving valid `KIND=3` entries), zeroing non-persistent state while keeping allowed persistent fields and hardware wake gestures. Shared snapshots between core, guard and logger carry a **`SS_VALID` freshness gate** that invalidates on path exit or sleep.
- **Preflight checks and atomic rollback.** Profile switches validate the real carrier, busy flags, memory budget and feature conflicts before writing. Same-carrier changes wait for commit and async convergence; main-flow busy states refuse further writes. Failed applications roll back profile ID, scratch state and target config atomically. Hook verification (`__hook_verify`) is strictly read-only (`OWN_INSTALLED / STOCK / CROSS_S9A2 / FOREIGN`).
- **Matching `S9AUTO.BIN` with three-site preclean.** Before DMA copy, the loader restores the key-scan hook **plus** the two video-carrier hooks `SET_QUAL` and `GET_QUAL_MIRROR`. v1.3.4 only covered the key path — **always pair the v1.4.0 CORE with the v1.4.0 AUTO file from the same ZIP.**
- **Smaller cores, bigger margins.** CN and EN `S9CORE.BIN` shrink by **536 B** versus v1.3.4 (`57,988 B` CN / `58,032 B` EN against a 60,000 B soft cap, leaving 2,012 / 1,968 B free).
- **Black-box tracing you can decode.** Beyond the 2 KB `S9LOG.BIN` (toggleable in SETUP), `A:\S9TRACE.BIN` appends across boots using a lock-free SPSC key ring plus a main event ring with per-boot `boot_id` and drop counters. Decode it on PC with the bundled `decode_full_trace.py`.
- **Carried-over quality-of-life:** shutdown unhook and warm-restart key handling, external bitmap font `S9FONT.BIN` freeing roughly **19.1 KiB** of internal RAM, T43 aspect-ratio fixes, ProRes `apcs`/`apcn` playback support, HFR NTSC/PAL start-record fixes, and a ~84 ms double-Q menu wake with recording guards.

---

## The 5-tab OSD in full: every one of the 24 profiles explained

The SYSTEM tab reports **24 loaded profiles** (**16 video + 8 quality unlocks**); the underlying `S9MOD.PKG` also carries one hidden merged carrier entry (`0x010C`) that does not occupy its own row. The five sidebar tabs are **VIDEO · QUALITY · GYRO · SETUP · SYSTEM**. Every ID, label and spec below is read directly from the shipping v1.4.0 `osd_ui_rc9.json` and `S9MOD.PKG`.

### Tab 1 — VIDEO (UNIV ALL FORMATS): 16 custom video modes

Sixteen extended resolution / aspect / frame-rate modes, paged **6 rows per page across 3 pages**, with status badges and a bottom parameter strip. **UNIV** means these custom video profiles sit inside the universal gyro / IBIS logging matrix (turn off EIS and Live Cropping first). The tab also includes the **RESTORE ALL STOCK** action row to disable all extended features and return to factory defaults.

| Menu label | Profile ID | Resolution & aspect | Frame rates | What it is for |
| --- | --- | --- | --- | --- |
| **6K 2.37:1 25p** | `0x0102` (S2) | `5952×2512` · 2.37:1 scope | 24–30p (carrier auto-picks 6K24/25/30 to system freq) | A true widescreen scope frame straight from the sensor. Great for landscapes, architecture and cinematic establishing shots; leaves you wide horizontal field of view with no post letterboxing. Shares an ISP site conflict with ProRes LT. |
| **4.6K 6:5 30p** | `0x0115` (S21) | `4608×3840` · 6:5 near-square | 24–30p | A tall, high-pixel-count 6:5 readout that leaves generous headroom for reframing into both 16:9 and vertical 9:16 deliverables, or extra room for stabilization. Also shares the LT ISP site conflict. |
| **4K OG 4:2:2 50/60p** | `0x010E` (S14) | `3840×2160` · H.264 4:2:2 | 50 / 60p | The label keeps its internal `OG` tag while the firmware spec reads `3840×2160 H264 422`: 4:2:2 chroma sampling holds up much better in chroma key, skin-tone gradients and heavy grading than 8-bit 4:2:0, at full 50/60p motion. |
| **4K 2.4:1 24-60p** | `0x0104` (S4, merges S3) | `3840×1600` or `4096×1728` | 24–60p | Merged S3/S4 widescreen tier spanning C4K/4K widths and 48–60p carriers (including C4K60/50/48) down through 23.98/24/25/29.97p. Standard 2.4:1 cinema aspect in-camera. |
| **4K 8:3 60p** | `0x0105` (S5) | `3840×1440` · 8:3 (~2.67:1) | 48–60p | Even wider than 2.39:1 scope; a striking panoramic frame for landscapes, action and music-stage wides. |
| **3K OG 2976 24-60p** | `0x0107` (S7) | `2976×1984` · native 3:2 | 24–60p | Matches the 3:2 shape of the full-frame sensor, making it easy to extract either 16:9 or vertical crops in post. |
| **3K OG 2880 24-60p** | `0x0106` (S6) | `2880×1920` · 3:2 | 24–60p | A slightly tighter 3:2 Open-Gate readout balancing full-frame feel against data rate and file size. |
| **HFR 3K OG 2880 120p** | `0x0118` | `2880×1920` · 3:2 high frame rate | 100 / 120p (NTSC `0x0177` / PAL `0x00FB`) | High-frame-rate 3K 3:2: up to 5× slow motion on a 25p timeline while retaining 3K resolution — ideal for people in motion, splashes and sports. |
| **3K 5:2 24-60p** | `0x0109` (S9) | `2880×1152` · 5:2 ultrawide | 24–60p | A 2.5:1 cinematic strip that adds extra horizontal breathing room over 16:9. |
| **HFR 3K 5:2 120p** | `0x0119` | `2880×1152` · 5:2 HFR | 100 / 120p | Ultrawide 5:2 framing combined with 120fps slow motion. |
| **3K 3:1 24-60p** | `0x010A` (S10) | `2880×960` · 3:1 extreme scope | 24–60p | A stylized 3:1 ratio for multi-subject horizontal blocking, creative banners and split-screen layouts. |
| **HFR 3K 3:1 120p** | `0x011A` | `2880×960` · 3:1 HFR | 100 / 120p | The 3:1 extreme-widescreen look at 100/120fps. |
| **2.3K 6:5 24-60p** | `0x0116` (S22) | `2304×1920` · 6:5 | 24–60p | A 6:5 square-ish readout at up to 60p for smoother motion with vertical framing margin. |
| **HFR 2.3K 6:5 120p** | `0x011B` | `2304×1920` · 6:5 HFR | 100 / 120p | 6:5 near-square slow motion, handy for handheld and portrait slow-mo. |
| **2K OG 120p** | `0x0108` (S8) | `1920×1280` · 3:2 | 100 / 120p | A lighter 3:2 100/120p tier with a smaller sensor-readout footprint for everyday B-roll slow motion. |
| **1.5K 6:5 120p** | `0x0117` (S23) | `1536×1280` · 6:5 | 100 / 120p | Compact 6:5 high-frame-rate capture trading raw resolution for lighter 120p files. |

**Under the hood:** these are not cosmetic menu strings. Each profile is bound to a real sensor/ISP **carrier**, and switching drives outer hooks, `SET_QUAL` / `GET_QUAL_MIRROR` carrier mirrors and mutual-exclusion rules together. The four standalone HFR modes and the widescreen tiers all participate in the UNIV gyro metadata matrix for downstream stabilization in tools such as Gyroflow.

### Tab 2 — QUALITY UNLOCKS (8 independent profiles + RESTORE ALL STOCK)

These eight toggles live outside the 16-row video carrier list and unlock codec menus, sensor bit depth, color science or shutter limits. **RESTORE ALL STOCK** turns off all extended features and restores factory settings.

#### 1. `0x000B` — PRORES & ALL-I MENU
The master codec-menu unlock and the foundation for all ProRes profiles. It **preserves MP4 Lite** while patching **17 sites** (5 code gates + 12 table/pointer entries) to expose **Apple ProRes 422** and **43 rows of high-bitrate All-Intra (All-I)** in the native Rec Quality menu. ProRes 422's intra-frame coding gives much more grading and keying latitude than long-GOP interframe codecs, while All-I gives an intra-only option for NLEs that do not ingest ProRes natively.

#### 2. `0x011D` — ProRes LT Unlock (32 ProRes 422 LT tiers)
Injects **32 fully validated ProRes 422 LT tiers**, trading bitrate below ProRes 422 for an intra-frame post pipeline:

| LT group | Aspect / size tier | Frame rates | Count |
| --- | --- | --- | --- |
| Full-height group | 6K 3:2 (6K OG), 6:5, 4:3, C4K, UHD | 23.98 / 24 / 25 / 29.97p | **20 tiers** (5 geometries × 4 rates) |
| High-rate group | C4K 17:9, FHD 16:9 | 23.98–59.94p (incl. 50 / 59.94p) | **12 tiers** (2 geometries × 6 rates) |

Implementation details worth knowing:
- **Native tiles and format entry:** menu 1036 advertises the LT format entry (`0x4000a`) across 59.94 / 50 / 24 Hz system frequencies. Format cards, summary strings and Rec Quality tiles use dedicated ProRes LT labels and keep Panasonic's stock ProRes warning dialog.
- **Stock ProRes 422 is never hijacked:** both the encoder and metadata hooks check `og_selected()` first, so only custom full-height LT selections switch into LT (writing FourCC `apcs`); **stock C4K / FHD ProRes 422 (`apcn`) never takes the LT branch**.
- **Full V-Log / ARRI / LUT support:** an `is_raw` hook clears the stock ProRes RAW flag on all 32 LT QIDs (many reuse RAW IDs such as `0x15F`, `0x165`, `0x168` and `0x222..0x231`), keeping V-Log, ARRI LogC3 and LUT support intact on those quality rows.
- **In-camera playback of `apcs`:** files are written with the standard LT FourCC `apcs`, and three resident demuxer patches (`pb_stsd1`, `pb_qual`, `pb_stsd2`) treat `apcs` as `apcn` during playback — so you can review LT clips right on the camera screen.
- **Buffer rings and HUD frame-rate fix:** 6K OG (Tier 1) uses a tested **128 MiB** output ring (other tiers use 254 MiB). The top-bar HUD resolves frame rate through a dedicated QID→rate table instead of the stock lookup, fixing synthetic 23.98p QIDs and 30/60p aliases that otherwise fall back to a hardcoded 23.98p label. Preview hooks recompute ratio, crop width (4768 reference for 6:5, 5280 for 4:3) and framing guides.
- **Mutual exclusions and caveats:** ProRes LT is mutually exclusive with ProRes RAW (`0x011E`) and conflicts on ISP sites with 6K 2.37:1 (`0x0102`) and 4.6K 6:5 (`0x0115`). Unlocking LT does not fix the unresolved stock ProRes 422 5.7K 30p issue; long-duration recording and specific codec combinations still require your own verification.

#### 3. `0x011E` — ProRes RAW Unlock (18 RAW / RAW HQ QIDs)
Exposes **18 native ProRes RAW quality IDs** (RAW and RAW HQ pairs) across C4K and 5.7K. It uses format ID **12 (`0x4000c`)** and deliberately **does not hook stock `is_prores_raw_qid()` (`0x11C99E680`)**, leaving native RAW flags (such as `0x22B`) authentic and never synthesizing return values.

| Resolution | Frame rate | ProRes RAW QID | ProRes RAW HQ QID |
| --- | --- | --- | --- |
| C4K `4096×2160` | 59.94p | `0x222` | `0x223` |
| C4K `4096×2160` | 50p | `0x22C` | `0x22D` |
| C4K `4096×2160` | 29.97p | `0x228` | `0x229` |
| C4K `4096×2160` | 25p | `0x22E` | `0x22F` |
| C4K `4096×2160` | 24p | `0x230` | `0x231` |
| C4K `4096×2160` | 23.98p | `0x22A` | `0x22B` |
| 5.7K | 29.97p | `0x224` | `0x15F` |
| 5.7K | 25p | `0x226` | `0x165` |
| 5.7K | 24p | `0x227` | `0x168` |

5.7K 23.98p (`0x225` / `0x160`) is intentionally omitted because it is not in the upstream v1.3.1 OG list. All 18 QIDs overlap the LT QID pool, and LT clears their RAW flag while active — so **RAW and LT are strictly mutually exclusive** (RAW detection queries native `is_prores_raw_qid()`, making RAW yield cleanly when both profiles are loaded). **Experimental only: no in-camera playback; external recording, NLE decoding and long-record stability are on you to test.**

#### 4. `0x001A` — ZERO NR (VIDEO ONLY)
Drops in-camera **noise reduction and sharpening to true 0% during video recording only**, leaving photo NR untouched. Stock NR smears fine texture, fabric and skin pores to make shadows look "clean," and stock sharpening adds halos; zero NR returns the sensor's raw texture so you can apply modern temporal/spatial denoise in post on your own terms. Low-light clips will show real grain/noise and softer straight-out sharpness — best suited to well-lit scenes or a proper post workflow (e.g., DaVinci Resolve).

#### 5. `0x0112` — TRUE 14BIT RAW PHOTO
Unlocks **14-bit RAW sensor readout (S18)** for still photography, retaining more highlight recovery and shadow latitude in the RAW file. As the on-screen hint notes, **switch Photo Style once before shooting** so the camera re-applies its still readout configuration.

#### 6. `0x0113` — ARRI LOGC3 K1 (STD)
Loads the **standard official-parameter LogC3 V3 curve (`OFF97, 71Q`)** as an ARRI LogC3 Photo Style. Works together with the base layer's built-in **ARRI Live Log View Assist**: two guarded writes (`0x11C56AC84` NOP and `0x11C8D8EC0` branching to stock `isLogOrARRI`) let Photo Style `0x25` preview a normally graded image while shooting Log instead of looking at a flat log image, alongside MakerNote `0x89` playback-tag research.

#### 7. `0x0114` — ARRI LOGC3 SOFT (ALT)
A second, community-tested **LogC3 V3 parameter set (`K560 C703, 71Q`)** tuned from real-world captures. K1 stays close to the official reference; SOFT is the tuned alternative. The pair is **mutually exclusive** — enabling SOFT restores/backs out K1 automatically so the two curves never overwrite each other. For comparison, shoot the same grey card and skin tone under fixed light and exposure and keep the curve you prefer.

#### 8. `0x011C` — Photo 1/16000s
Raises the electronic shutter ceiling from stock **1/8000s to 1/16000s**. This is not a label edit: it is a **17-site** root-cause unlock covering exposure timing, shutter tables and limit checks, plus NTSC start-recording fixes covering profiles such as `0x0118` and `0x011B`. Two extra stops of shutter speed make shooting wide open in harsh daylight or freezing fast motion far easier.

### Tab 3 — GYRO (UNIV): motion data for Gyroflow post stabilization

Managed by the UNIV gyro / IBIS logger contributed by `@yshui1`. It does not alter the image itself; it records the motion telemetry that post-stabilization tools need:

- **What it logs:** gyro angular rate plus IBIS and lens data at up to **500 Hz**, with GCSV fallback when IBIS is off and **IBS 250 Hz** raw fallback. `S9GYRO.CFG` on the SD root holds logger settings and `S9GYRO.TXT` reports runtime status.
- **UNIV full-format coverage:** **100 quality IDs** (78 MOV, 14 MP4, 8 MP4 Lite), spanning **236 real-time combinations + 158 MOV S&Q combinations = 394 combinations** across 179 shared metadata profiles — including the 16 custom video profiles on Tab 1.
- **Crop-aware alignment:** an **80-second ring buffer** and sampled ISP rectangles distinguish FULL / APS-C / Pixel-to-Pixel crops so post stabilization maps the motion back to the actual field of view.
- **Output format:** a **Gyroflow-compatible JSONL sidecar** alongside each clip.
- **Clean OFF state and counters:** setting `MODE=OFF` takes an early clean exit with **zero hooks and zero memory footprint**; a separate boot toggle remembers your selected mode, and the menu shows live recorded / written counters. Always turn off in-camera **EIS and Live Cropping** before recording gyro clips, since the footage must reach Gyroflow un-cropped and unstabilized.
- **Experimental S&Q readout packs (not in the default ZIP):** experimental packs live in the source tree under `02_sd_autostart_packs/gyro_ibis_logger/experiments/s35` (B443 `4096×3072` 4:3, B465 `3680×3072` 6:5 recording 12-bit sensor readout as 10-bit HEVC; B465 full-height 4768×3968 readout with PR18 fixed 12-row banding reduced from 4.6 to 0.1 levels, bottom-edge fix and optional B465-USB960 USB live view). They are **separate experiments, not shipped or enabled in the default 8-file ZIP**.

### Tab 4 — EXTENDED SETUP (interface, wake and safety rails)

| Setting (EN label) | Options | Function |
| --- | --- | --- |
| BG STYLE | DARK / BLACK / GLASS (深色半透 / 纯黑实底 / 通透悬浮) | Switches the 944×624 panel's background and color scheme. |
| STATUS BAR | SHORT / HEX (精简状态 / 十六进制) | Sets the footer status display to plain text or raw hex codes. |
| WAKE KEY | `BACK+Q` / `Q` (单按) / `2xBACK` / `2xQ` (default `2×Q`) | Chooses the OBS hotkey; default double-tap Q wakes in roughly **84 ms** (~10× faster than early builds) with recording guards. |
| AUTO LOAD | AUTO / MANUAL (自动加载 / 手动触发) | Applies the remembered profile at boot automatically, or waits for manual trigger. |
| SD LOG | OFF / ON | Toggles the 2 KB `S9LOG.BIN` card log (the larger cross-boot `A:\S9TRACE.BIN` trace stays independent and always on). |
| SAFE GUARD | STRICT (严格拦截, read-only) | Write preflight and memory-budget guards are permanently on and cannot be disabled by accident. |
| FW ANCHOR | OK (零冲突, read-only) | Live firmware prologue/anchor verification status; refuses unsafe writes on non-FW 0210 or mismatched anchors. |
| HEX BADGE | OFF / ON | Overlays the active mode and quality codes on the top bar so you can confirm what is actually mounted. |

### Tab 5 — SYSTEM & RESET (maintenance and one-touch restore)

Five entries: **RESTORE STOCK** (`一键还原原厂` — scans and restores all video and quality profiles, including leftover patches when `active_mode_id=0` never mounted a temporary profile), **CLOSE MENU** (`关闭扩展菜单` — exits the OSD while keeping the active profile), **TARGET FW** (`0210`), **PROFILES** (`24` — 16 video + 8 quality unlocks) and **DISCLAIMER** (open-source project, commercial use prohibited, use at your own risk). Note that the flash/TTL submenu from pre-RC5 development builds was removed; v1.4.0 has no third-level flash menu.

---

## 3. The 8 files on your card, install and rollback

Each language ZIP is a complete 8-file set for the **root of a FAT32 / exFAT SD card** (do not mix CN and EN files in the same card folder):

| File | Build / hash note | Purpose |
| --- | --- | --- |
| `S9CORE.BIN` | EN `58,032 B` (tag `0x01400102`) / CN `57,988 B` (tag `0x01400101`) | Main resident OSD, hooks and recovery engine |
| `S9AUTO.BIN` | `1,912 B` · SHA-256 `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` (identical on CN & EN) | Boot autostart + three-site pre-DMA unhook |
| `S9MOD.PKG` / `S9MOD.CFG` | 25 PKG records (24 visible + hidden merged carrier); shared hashes | Profile parameters and saved slot config |
| `S9FONT.BIN` | Shared across languages | External bitmap font |
| `S9GYRA.BIN` / `S9GYRO.CFG` / `S9GYRO.DAT` | Shared across languages | UNIV gyro logger binary, config and lookup tables |

**Getting started in three steps:**
1. **Confirm firmware and base:** your camera must run **FW 0210** with the **State 8** base installed. Base install/uninstall is documented in [`01_state8_base/README.md`](01_state8_base/README.md) and [`05_android_base_flasher/README.md`](05_android_base_flasher/README.md) — use a full-data USB-C cable for any base operation.
2. **Extract all 8 files flat to the SD root:** unpack **one** language ZIP straight into the card root (no nested folder).
3. **Double-tap Q (`2×Q`) to open OBS:** auto-load is on by default. Enter **VIDEO** or **QUALITY**, apply one profile, and check the status badge to confirm it mounted. To revert, run **RESTORE ALL STOCK** (or SYSTEM → RESTORE STOCK), then power off completely (remove the battery for ~30 seconds) and cold-boot to verify.

**Recovery:** if anything behaves oddly, avoid rapid repeated switching — run one-touch restore, reboot from power-off, and keep `S9TRACE.BIN` on the card so you can decode what happened with `decode_full_trace.py` from the v1.4.0 archive.

---

## 4. Verification evidence and limits

| Area | Evidence on record |
| --- | --- |
| Offline Unicorn suites | **14/14 suites, 808 PASS / 0 FAIL** — including 139 core/snapshot tests, 58 pool-cleanup tests, 32 read-only hook checks, 52 switching/restore tests and 12 memory-budget checks. |
| Package integrity | Both ZIPs self-check; **19/19** manifest hashes match and unpacked files match byte-for-byte. |
| Hesperus · CN pack | Real shipping CN ZIP run: two cold boots append cleanly to `S9TRACE.BIN` (8,240 → 12,704 B, prior prefix intact); continuous video switching, stock restore and stuck-state recovery PASS. Simulated Flash image SHA-256 unchanged (`a6527773…41f43`). |
| Hesperus · EN pack | Cold boot / OBS / return flow PASS (4,448 B trace, 46 blocks, 186 events, 1 session) — reported on its own terms, not overstated as the CN stress run. |
| Reported hardware-verified items | Single-pool cold-boot AF fix (verified on earlier rev2 and carried in); R3V2.2 fuse threshold triggers intentional native-OBS fail-open window; v1.3.3 trace isolated `L0[00]` for the post-playback half-press permanent black screen (fixed there, leaving the stock ~0.6–0.9 s transition blank). |
| Not yet proven on hardware | Full long-record tests on the new v1.4.0 core, extended sleep/wake cycles, ProRes RAW external recording and NLE decoding across the board, every lens combination, and stock ProRes 422 5.7K 30p. Also in simulation, `S9LOG_PREV.BIN` was rejected by the 4 GiB FAT32 image due to its non-8.3 name — we record that plainly rather than claiming it was written. |

**Strict compatibility:** LUMIX **DC-S9** on **FW 0210 only**. Anchor and prologue checks refuse writes on mismatched firmware.

---

## 5. Repository map, license and credits

```text
01_state8_base/            State 8 flash base and PC tool documentation
02_sd_autostart_packs/     SD autostart source lineage, UNIV gyro logger and s35 experiments
03_osd_firmware_pack/      All release ZIPs, 5-tab OSD source, release notes and previews
  └── v1.4.0/              Current CN/EN ZIPs, SHA256SUMS, Hesperus evidence and refactor docs
04_osd_developer_docs/     OSD developer notes, memory map and debugging guides
05_android_base_flasher/   Android State 8 base installer/uninstaller
```

**License and disclaimer:** Open-source research project by **[@wlxz-v](https://github.com/wlxz-v)**. **Commercial use is strictly prohibited.** Flashing or running firmware research carries inherent risk; you use it at your own risk. Please respect the original licenses of upstream contributions.

Credits to the contributors whose work makes this pack possible: [@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9) (ProRes LT tiers and tests), [@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11) (ARRI LogC3 and MakerNote), [@yshui1](https://github.com/wlxz-v/latent-venus/pull/12) (UNIV gyro / IBIS logger), [@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8) (warm boot), [@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2) (fast-card playback), `@blink1xxxx1` (RAW still readout), all upstream PR authors, and [Hesperus Emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1 (GPL-3.0-or-later). Sibling project: [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod). Older builds stay archived in [`03_osd_firmware_pack/`](03_osd_firmware_pack/README.md) and [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases).

</details>
