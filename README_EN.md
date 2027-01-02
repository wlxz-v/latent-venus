# latent-venus — LUMIX DC-S9 · FW 0210 Firmware Research

**State 8 persistence base · SD-card autostart packs · Universal 5-tab multilingual OSD**

> **Current release: `v1.4.0` — systematic refactor and switch/recovery fixes (CN / EN candidate packs).** Scoped cross-boot cleanup, snapshot freshness, read-only checks and atomic rollback. `S9AUTO.BIN` now clears both video carrier hooks before DMA in addition to the key hook. Both ZIPs carry the defaults `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`. Each language is a complete, independent 8-file SD pack. Real-camera regression is still pending.

[中文](README.md) · [v1.4.0 full release notes / verification](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [Version index](03_osd_firmware_pack/README.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) · [v1.3.4 archive](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)

> **Verification boundary first:** v1.4.0 passed **14 offline suites, 808 PASS / 0 FAIL**, package checksums **19 / 19**, and Hesperus v0.8.1 runs of the actual ZIPs. The CN run covers repeated cold boots, switching and recovery; the EN run covers cold boot, OBS and return, not the same stress matrix. **No real-camera regression has been recorded for this build.** Simulation does not establish real recording compatibility, long soak or hardware recovery. The new recovery logic does not cover arbitrary corrupted software state.

---

**Latent Venus** researches Panasonic LUMIX DC-S9 (FW 0210) / Venus Engine. The project is named for the photographic latent image — capabilities already present in the camera, waiting to be developed. This repository hosts the **State 8 persistence base, SD autostart packs and universal 5-tab multilingual OSD firmware**. [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) is the sibling runtime-modification project. Base flashing requires a fully wired Type-C / USB 3.0 cable and port.

## Current release: `v1.4.0`
| Item | Chinese pack | English pack |
| --- | --- | --- |
| Independent 8-file SD ZIP | [S9_0210_1.4.0_CN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip) · 87,930 B | [S9_0210_1.4.0_EN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip) · 88,086 B |
| `S9CORE.BIN`: size · build tag | `57,988 B` · `0x01400101` | `58,032 B` · `0x01400102` |
| `S9CORE.BIN` SHA-256 | `a5b9d349963a169507f5585e3144565f2cd8c320630023d98368e3a58c6ec414` | `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| ZIP SHA-256 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| Shared `S9AUTO.BIN` | `1,912 B` · three-site cleanup · `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` | Same bytes |
| Supporting files | [Release notes](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [Package checksums](03_osd_firmware_pack/v1.4.0/SHA256SUMS.txt) · [Manifest](03_osd_firmware_pack/v1.4.0/v140_manifest.json) · [Trace decoder](03_osd_firmware_pack/v1.4.0/decode_full_trace.py) | [Release v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · shared decoder and checksum list |

### New simulation screens (Hesperus v0.8.1, not real-camera photos)
| Chinese · OBS menu | English · OBS menu |
| :---: | :---: |
| ![v1.4.0 simulated Chinese OBS menu](03_osd_firmware_pack/previews/v140_hesperus_menu_zh.png) | ![v1.4.0 simulated English OBS menu](03_osd_firmware_pack/previews/v140_hesperus_menu_en.png) |
[v1.4.0 full release notes / verification](03_osd_firmware_pack/v1.4.0/README_1.4.0.md). See also the [archived v1.3.4 Chinese overview](03_osd_firmware_pack/README_v1.3.4_HISTORY.md). Historical screenshots and evidence do not constitute new hardware validation.

### What changes
- **Cross-boot cleanup, snapshots and read-only checks.** Version-gated `M3_AREA` cleanup, freshness gating for coordinated snapshots, and isolation of hook/cleanup checks from live configuration.
- **Switch and recovery discipline.** Rollback covers configuration, carriers and outer hooks; busy paths reject changes, and same-carrier edits wait for convergence. `RESTORE_ALL` also scans leftover carriers when `active_mode_id=0`.
- **Separate `S9AUTO.BIN` loader.** Pre-DMA cleanup restores the key hook and both video carrier hooks. Use with the matching new CORE, not with older components.
- **Inherited capabilities.** Existing OSD, logging and experimental entries are retained. Predecessor hardware results do not automatically certify this build. ProRes RAW remains experimental and mutually exclusive with LT; complete mode coding, NLE compatibility and long soak require further validation.

### Verification and boundaries
| Check | Evidence from this build |
| --- | --- |
| Offline Unicorn | **14 suites / 808 PASS / 0 FAIL**, including state-machine, pool cleanup, switch, recovery and load-budget suites. |
| Package integrity | Both ZIPs pass their 8-file integrity checks and match their unpacked directories and corresponding CORE builds byte-for-byte; 19 listed checks include both ZIPs and the decoder. |
| Hesperus | CN two cold boots with append, mode switching and stock/recovery PASS; EN cold-boot/OBS/return PASS; this emulation group leaves its Flash image hash unchanged. The EN check is not equivalent to the CN stress matrix. |
| **Real camera** | **No recorded v1.4.0 hardware regression.** Warm boot, repeated switch/recovery, playback → half-shutter, recording and long-duration logging remain to be checked on hardware. |

### Install, log and roll back
1. Confirm **FW 0210 / State 8** on a DC-S9. Back up the SD root; move old OSD files and logs away. Choose **one** v1.4.0 ZIP and copy its 8 files into the SD root: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`. Check the CORE size/hash. Do not mix languages or versions.
2. Unplug USB, power off, remove the battery for at least 30 s, then reinstall and boot normally. Double-press `2×Q` to wake OBS and start with defaults. Preserve the on-card logs and your action timeline if a fault occurs; repeated forced shutdowns can erase the evidence.
3. `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt`; the same decoder accepts legacy `S9LOG.BIN`. Review each session's build, events and `bad_chunks / trailing_partial_bytes / max_dropped`, not just file size.
4. OSD rollback: remove the 8 files, remove the battery for 30 s, and boot. Restore any older build as a complete 8-file set, as in the [v1.3.4 archive](03_osd_firmware_pack/v1.3.4/README_1.3.4.md). These OSD packs only modify RAM and do not themselves flash or remove State 8; see [PC tools and docs](01_state8_base/README.md) and [Android Base Flasher](05_android_base_flasher/README.md) for the separate base workflow.
Detailed changes, validation scope and file roles: [v1.4.0 release notes](03_osd_firmware_pack/v1.4.0/README_1.4.0.md).

## Archives and credits
Use **v1.4.0** for the current candidate. [v1.3.4](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) and earlier builds stay independently archived in [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases); see [the version index](03_osd_firmware_pack/README.md) and [historical v1.3.4 overview](03_osd_firmware_pack/README_v1.3.4_HISTORY.md).
Credits: [@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9) (ProRes LT and tests), [@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11) (ARRI LogC3 and MakerNote), [@yshui1](https://github.com/wlxz-v/latent-venus/pull/12) (UNIV and more), [@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8), [@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2), and [hesperus-emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1 (GPL-3.0-or-later) plus the upstream module authors. Maintainer: [@wlxz-v](https://github.com/wlxz-v).
