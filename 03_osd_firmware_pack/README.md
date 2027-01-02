# 03_osd_firmware_pack — S9 通用 5 栏多语言 OSD 固件包

> **当前发布：`v1.4.0` · 系统化重构与切换 / 恢复修复（CN / EN 候选包）。** 中英文各自 8 文件、独立 CORE、共用新版 `S9AUTO`。离线 **14 套 / 808 PASS / 0 FAIL**、校验 19 项和 Hesperus 仿真已归档；**尚无本构建真机回归记录**。

| 项目 | 中文 / English |
| --- | --- |
| 当前版本 | [v1.4.0 发布说明与完整校验](v1.4.0/README_1.4.0.md) · [Release v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) |
| 下载 | [中文包](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip)（87,930 B） · [English pack](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip)（88,086 B） |
| 文件核对 | [19 项 SHA-256 清单](v1.4.0/SHA256SUMS.txt) · [v140_manifest.json](v1.4.0/v140_manifest.json) · [独立日志解码器](v1.4.0/decode_full_trace.py) |
| 总览 | [中文项目总览](../README.md) · [English overview](../README_EN.md) · [v1.4.0 架构与验证记录](v1.4.0/source_docs/docs/25_V140_REFACTOR.md) |

## v1.4.0 仿真预览（非实机拍摄）
| 中文菜单 | English menu |
| :---: | :---: |
| ![v1.4.0 中文菜单仿真](previews/v140_hesperus_menu_zh.png) | ![v1.4.0 English menu](previews/v140_hesperus_menu_en.png) |

部署任选一个 ZIP，核对全部 8 文件。两个 ZIP 的未压缩对应文件分别位于 `v1.4.0/unpacked_CN/` 与 `v1.4.0/unpacked_EN/`，这些解包副本是核验来源；核对用 [SHA256SUMS.txt](v1.4.0/SHA256SUMS.txt)，无需把资料与解包目录一起搬上卡。历史证据应保留原样，不混用接口。

## 版本总索引与历史归档
| 版本 | 仓库位置 / ZIP | GitHub Release | 定位 |
| --- | --- | --- | --- |
| **`v1.4.0`（当前候选）** | [`v1.4.0/`](v1.4.0/README_1.4.0.md) · [CN](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip) / [EN](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip) | [Release v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) | 系统化重构与切换 / 恢复修复；离线 808/0、Hesperus 成品仿真；真机回归待测 |
| `v1.3.4` | [`v1.3.4/`](v1.3.4/README_1.3.4.md) · [CN](v1.3.4/S9_0210_1.3.4_CN.zip) / [EN](v1.3.4/S9_0210_1.3.4_EN.zip) | [Release v1.3.4](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.4) | `WARMUNHOOK_L0B0`（c1_warmunhook_l0b0）：关机/DMA 前自动摘钩、修正 `L0[00]` 防护门控、运行态清零、`S9LOG_PREV` 保护；离线 665/0 与 Hesperus 验证 |
| `v1.3.2` | [`v1.3.2/`](v1.3.2/README_1.3.2.md) · [CN](v1.3.2/S9_0210_1.3.2_CN.zip) / [EN](v1.3.2/S9_0210_1.3.2_EN.zip) | [Release v1.3.2](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.2) | `FULL_TRACE`（c7_full_trace），Layer0 修复 + 跨启动全量 `S9TRACE.BIN`；离线与 Hesperus 验证 |
| `v1.3.1` | [`v1.3.1/`](v1.3.1/README_1.3.1.md) · [CN](v1.3.1/S9_0210_1.3.1_CN.zip) / [EN](v1.3.1/S9_0210_1.3.1_EN.zip) | [Release v1.3.1](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.1) | SINGLE_POOL_V1 rev2 行为基线 + 中文 OBS + `S9 1.3.1` |
| `v1.3.0` | [`v1.3.0/`](v1.3.0/README_1.3.0.md) · [CN](v1.3.0/S9_0210_1.3.0_CN.zip) / [EN](v1.3.0/S9_0210_1.3.0_EN.zip) | [Release v1.3.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.3.0) | R1 菜单排序、R2 真重复清理、R3V2.2 稳定性（`c5_r3v22`） |
| T2R6 实验基线 | [`experimental/test2r6/`](experimental/test2r6/README.md) | 随 v1.3.0 源码历史 | `1.2.5test` 冻结基线，v1.3.0 的前身 |
| `v1.1.0` | [CN](S9_0210_1.1.0_CN.zip) / [EN](S9_0210_1.1.0_EN.zip) · [发布说明](RELEASE_NOTES_1.1.0.md) | [Release v1.1.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.1.0) | 合入 PR #8/#9/#11/#12：5 档 LT + 原厂磁贴 UI + `apcs` + ARRI VA + `UNIV` + `S9AUTO` v3 |
| `v1.0.9` | [CN](S9_0210_1.0.9_CN.zip) / [EN](S9_0210_1.0.9_EN.zip) · [发布说明](RELEASE_NOTES_1.0.9.md) | [Release v1.0.9](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.9) | 历史 7 文件归档；不含 ProRes LT、ARRI VA 与 `UNIV` |
| `v1.0.6` | [CN](S9_0210_1.0.6_CN.zip) / [EN](S9_0210_1.0.6_EN.zip) · [发布说明](RELEASE_NOTES_1.0.6.md) | [Release v1.0.6](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.6) | 含 `0x0118/0x011B` NTSC 起录修复 |
| `v1.0.5` | [CN](S9_0210_1.0.5_CN.zip) / [EN](S9_0210_1.0.5_EN.zip) · [发布说明](RELEASE_NOTES_1.0.5.md) | [Release v1.0.5](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.5) | 唤醒热路径优化与快门上限工作 |
| `v1.0.3` | [CN](S9_0210_1.0.3_CN.zip) / [EN](S9_0210_1.0.3_EN.zip) · [发布说明](RELEASE_NOTES_1.0.3.md) | [Release v1.0.3](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.3) | 17 点位电子快门 `1/16000s` 解锁 |
| `v1.0.1` | [CN](S9_0210_1.0.1_CN.zip) / [EN](S9_0210_1.0.1_EN.zip) · [发布说明](RELEASE_NOTES_1.0.1.md) | [Release v1.0.1](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0.1) | 首个正式 1.0.x 双语版（由公测 1.0 迭代） |
| `v1.0-beta` | [CN](S9_0210_STABLE_1.0_BETA_CN.zip) / [EN](S9_0210_STABLE_1.0_BETA_EN.zip) · [发布说明](RELEASE_NOTES_STABLE_1.0_BETA.md) | [Release v1.0-beta](https://github.com/wlxz-v/latent-venus/releases/tag/v1.0-beta) | 稳定版公测 1.0；更早的 RC27/31/37 归档仍在仓库根目录保留 |
| 历史源码与工具 | [`warmboot/`](warmboot/README.md) · [`prores_fullheight/`](prores_fullheight/README.md) · [decode_s9log.py](decode_s9log.py) | — | PR #8/#9 历史源码；旧 `S9LOG.BIN` 解码工具 |

历史图片、旧发布说明与旧压缩包保持原样仅作溯源；旧文档中的“最新正式版 / 最新稳定版 / 仅仿真验证候选”等表述均为当时状态，不代表当前版本。

---

## 上游贡献与技术支持
上游模块和测试从既有 v1.3.x 基线继承；原贡献者在 [v1.3.4 归档](v1.3.4/README_1.3.4.md) 和 [项目总览](../README.md) 中列名。[v1.3.4 历史总览](README_v1.3.4_HISTORY.md) 保留旧版说明用于追溯，历史测试不视为本轮验收。
