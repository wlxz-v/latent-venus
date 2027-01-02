# latent-venus — LUMIX DC-S9 · FW 0210 Firmware Research

**State 8 persistence base · SD-card autostart packs · Universal 5-tab multilingual OSD**

> **Current release: `v1.4.0` — systematic refactor and switch/recovery fixes (CN / EN candidate packs).** Scoped cross-boot cleanup, snapshot freshness, read-only checks and atomic rollback. `S9AUTO.BIN` now clears both video carrier hooks before DMA in addition to the key hook. Both ZIPs carry the defaults `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`. Each language is a complete, independent 8-file SD pack. Real-camera regression is still pending.

[中文](README.md) · [v1.4.0 full release notes / verification](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [Version index](03_osd_firmware_pack/README.md) · [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases) · [v1.3.4 archive](03_osd_firmware_pack/v1.3.4/README_1.3.4.md)

> **Verification boundary first:** v1.4.0 passed **14 offline suites, 808 PASS / 0 FAIL**, package checksums **19 / 19**, and Hesperus v0.8.1 runs of the actual ZIPs. The CN run covers repeated cold boots, switching and recovery; the EN run covers cold boot, OBS and return, not the same stress matrix. **No real-camera regression has been recorded for this build.** Simulation does not establish real recording compatibility, long soak or hardware recovery. The new recovery logic does not cover arbitrary corrupted software state.

## Why Latent Venus

**Latent Venus** is a firmware research project for the Panasonic LUMIX DC-S9 (FW 0210) and the Venus Engine. Its name comes from the photograph's *latent image*: something is already recorded and waits to be developed. We investigate the camera's own firmware, state and stock procedures, then add accessible, reversible controls where the hardware and observed behavior support them. The aim is to make useful imaging tools and an approachable camera interface available without turning the menu into an undisclosed promise about every recording mode.

Our editorial priorities are simple: **a more expressive creative tool, engineering that can be inspected, and evidence that can be used when something goes wrong.** For shooters this means discovering the camera on their own terms in a familiar language and keeping useful setting and research entries within reach. For developers and beta testers it means preserving repeatable traces, scoped conclusions and a way back. A mature capability, an experimental path, a simulated check and a hardware result are different things; the introduction should make that distinction visible rather than erase it.

---

## v1.4.0 highlights: switching, recovery and diagnosis

The central work in v1.4.0 is infrastructure, not an unrelated headline feature. A reused boot can inherit a hook or runtime value from an earlier session; a failed switch can leave a profile, scratch value and original video setting out of step; a snapshot can look fresh while describing a screen you have already left. This release makes those boundaries explicit:

- **State, snapshots and checks are separate jobs.** Cold and warm boots normalize `M3_AREA` under a version gate, preserving only fields the layout permits, including legitimate gestures and worker state. Shared diagnostic snapshots honour a freshness gate and are invalidated at the end of a path or on sleep. Checking hooks is read-only and no longer changes live configuration.
- **Applying and restoring a profile are symmetrical objectives.** A switch validates the actual carrier, active mode, memory budget and conflicts. Same-carrier updates wait for commits and asynchronous convergence; busy paths reject further mutation. Failures roll back the selected profile, scratch settings and persisted choice. `RESTORE_ALL` also scans carrier leftovers when no logical mode is active and addresses configuration, carrier and outer hooks together. Clearing metadata does not prove that stock code has been restored; failure paths retain evidence.
- **The companion loader is part of the path.** The new `S9AUTO.BIN` restores the key-scan hook and both video carrier sites (`SET_QUAL`, `GET_QUAL_MIRROR`) before DMA. The prior shutdown-unhook and warm-boot fallback remain part of the design. It belongs with this release's CORE, not an older loader or another language's files.
- **A useful trace survives the process.** `A:\S9TRACE.BIN` is cross-boot and append-oriented; a separate lock-free key ring and a main trace ring capture boot, wake, OBS and view changes. The decoder reports sessions, build tags, dropped events and snapshot mismatches. Existing `S9LOG.BIN`, `S9LOG_PREV.BIN` protection and archived v1.3.3 hardware traces remain historical references, not new recordings of this build.

---

## What the pack provides: choose a workflow, then its verified scope

### Capture, monitoring and post

| Capability | What it unlocks | Practical boundaries |
| --- | --- | --- |
| **Five full-height ProRes LT profiles** | Enable the ProRes/All-I and ProRes LT menu entries, then select `6K`, `6:5`, `C4K`, `4:3` or `UHD` in the stock UI. Native vector tiles, frames-per-second HUD lookup by QID and the `apcs` playback path are retained from community work. | LT shares the 6K Open Gate pipeline with `6K 2.37:1 (S2)` and `4.6K 6:5 (S21)`; disable LT and return to a safe MOV setting before switching. LT and RAW are mutually exclusive. Historical recordings do not automatically verify every v1.4.0 combination. |
| **Experimental ProRes RAW entry** | Explore the ProRes RAW path through the configuration-driven shared carrier; the two modes do not need to be active simultaneously. | **Experimental; in-camera playback is not supported.** Check actual output, exposure/WB and NLE compatibility against the original evidence. Ordinary ProRes 422 5.7K 30p recording remains unavailable. |
| **ARRI LogC3 live monitoring** | Retains Live Log View Assist for monitoring on location and the MakerNote `0x89` identification researched for playback. | Monitoring and metadata are not a replacement sensor or ARRI sensor mode. Judge the camera view and actual footage independently. |
| **UNIV gyro / IBIS data** | The existing gyro logger was extended toward MOV, MP4 and MP4 Lite, full-frame, APS-C and pixel-to-pixel, with entries and exits to match. It is a data path for stabilization work such as Gyroflow, not a claim of new in-body stabilization. | Disable electronic stabilization and live crop while recording data, or set `MODE=OFF` when data is not needed. Experimental S&Q and per-mode capture/post compatibility are separate checks. |
| **Other capture entries** | Retains 100/120p high frame rate, UHS-I SDR104 by default, `1/16000s` electronic shutter, the T43 framing-ratio repair and the community 14-bit RAW still-readout reference. | These are inherited entries and research routes, not a guarantee for every body, lens or shooting combination. Move to a known safe mode before diagnosing conflicts. |

### Interface, reliability and evidence

| Capability | What it unlocks | Practical boundaries |
| --- | --- | --- |
| **Bilingual five-tab OBS and external font** | Separate CN and EN interfaces with menu, diagnostic and shortcut entries; a 20088-byte `S9FONT.BIN` keeps the read-only font outside CORE. Double-press `2×Q`, commit with a half-shutter press and return to the stock HUD. | DC-S9 / FW 0210 and the matching release only. Do not mix languages, old versions or loose loaders with CORE. |
| **Cold-start AF and wake resilience** | Retains `SINGLE_POOL_V1` AF shared-pool repair and Chinese prompts. Earlier v1.3.3 hardware traces informed the auto-unhook and residual-state work. | A previous AF rev2 hardware check does not certify every new composition. Record repeated power/sleep cycles and retain logs. |
| **R3 automatic recovery and degradation** | Retains the R3V2.2 watchdog and latched fail-open behavior from v1.3.0: stop retrying a failed synthetic reopen while retaining the stock OBS window; recovery can still be inspected. | Fail-open is a deliberate fallback, not a guarantee of waking. Preserve context and inspect the decoded events. |
| **Trace-backed troubleshooting** | The on-card trace covers boot, key events, OBS and view changes; `S9LOG.BIN` remains alongside it. Session boundaries separate boots and enhanced snapshots make layer disagreements visible. | Check build, sequence and dropped events; an older hardware trace does not establish a new-build live run. |
| **Reproducible build and delivery** | One process checks frozen inputs, assembles the bidirectional asset set and builds the CN/EN packages, decoder, manifest and checksum list. | Hash checks establish payload integrity, not camera reliability. Current validation and open hardware checks follow below. |

**Repository boundaries and the two routes.** This repository hosts the State 8 Flash persistence base, SD autostart packs, five-tab multilingual OSD, Android/PC tooling and release material. The OSD path modifies RAM only; installing or uninstalling the persistent base is a separate documented workflow using a fully wired USB-C cable and suitable port. [lumix-s9-mod](https://github.com/wlxz-v/lumix-s9-mod) is the sibling project for selecting firmware functions at runtime. The SD playback fix, ARRI LogC3 and gyro work remain credited in the release archive. Keep an intentionally narrow entry, label experiments, assert the scope actually tested and leave a way back: that is how the project turns an idea into something a creator can use.

---

## Current release: `v1.4.0`

| Item | Chinese pack | English pack |
| --- | --- | --- |
| Independent 8-file SD ZIP | [S9_0210_1.4.0_CN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip) · 87,930 B | [S9_0210_1.4.0_EN.zip](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip) · 88,086 B |
| `S9CORE.BIN`: size · build tag | `57,988 B` · `0x01400101` | `58,032 B` · `0x01400102` |
| `S9CORE.BIN` SHA-256 | `a5b9d349963a169507f5585e3144565f2cd8c320630023d98368e3a58c6ec414` | `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| ZIP SHA-256 | `0ca758156e3d877dde05ea2f6676fd85b611de60bf80d543d8560b74809efe88` | `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| Shared `S9AUTO.BIN` | `1,912 B` · three-site cleanup · `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` | Same bytes |
| Supporting files | [Release notes](03_osd_firmware_pack/v1.4.0/README_1.4.0.md) · [Package checksums](03_osd_firmware_pack/v1.4.0/SHA256SUMS.txt) · [Manifest](03_osd_firmware_pack/v1.4.0/v140_manifest.json) · [Trace decoder](03_osd_firmware_pack/v1.4.0/decode_full_trace.py) | [Release v1.4.0](https://github.com/wlxz-v/latent-venus/releases/tag/v1.4.0) · shared decoder and checksum list |

## User guide and first tests

- **Want a different interface? Start with the visible menu.** Check the base and firmware version first. Choose one language pack and put all eight files in the SD root. Boot with defaults, double-press `2×Q`, and find the stock picture-format menu before the research entries. The menu is a control surface, not a way to keep mutually exclusive modes active at once.
- **Trying a format? Change one group at a time.** LT, experimental RAW, HFR and framing-ratio fixes have different conflicts. Return to a safe setting before testing the next. LT and RAW are mutually exclusive; the unresolved ordinary ProRes 422 5.7K 30p recording issue is independent of whether an LT tile exists.
- **Using data for post? Check the capture conditions.** For gyro capture, check format, sensor area and that electronic stabilization and live crop are disabled. Turn data capture off when it is not needed. Whether a tool reads the stream or the stabilization looks right in post is a separate check on actual footage.
- **Investigating a fault? Bring back the whole sequence.** A repeatable action sequence with its corresponding trace is more useful than “sometimes black”. Preserve the evidence first; do not immediately reset, erase traces or force power off repeatedly.

## Where to begin

| What you get | Download |
| --- | --- |
| Chinese five-tab OSD for menus and diagnostics in Chinese | [Chinese SD pack · 87,930 B](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_CN.zip) |
| English five-tab OSD with an English workspace for the same workflow | [English SD pack · 88,086 B](https://github.com/wlxz-v/latent-venus/releases/download/v1.4.0/S9_0210_1.4.0_EN.zip) |

| Route | What you do | When to choose it |
| --- | --- | --- |
| **Persistent SD pack: Latent Venus OSD** | On a working State 8 base, pick one ZIP, place the eight runtime files on the card and double-press `2×Q`. | You want one bilingual interface with diagnostic and research entries. |
| **Selected runtime modifications: lumix-s9-mod** | Choose individual features using the sibling project's separate entry and documentation. | You want a narrower runtime feature selection. |

**The persistent base is a separate step.** State 8 is a Flash persistence base; OSD itself modifies only RAM. Its installation and removal have their own workflows in the [PC base tools and documentation](01_state8_base/README.md) and [Android Base Flasher](05_android_base_flasher/README.md). Before flashing the base, back up and use a fully wired USB-C / USB 3.0 cable and a supported port. A working base does not need reinstalling whenever you change OSD. Removing the eight SD files is not uninstalling State 8.

**Original archive results and maintainer-reported hardware scope are listed separately.** The archive records 14 offline Unicorn suites / 808 checks, byte-for-byte verification of the packaged CN/EN ZIPs, 19/19 checksum entries, and Hesperus v0.8.1 runs with both languages. v1.3.3 hardware traces remain evidence for that build. Reports confirm the R3V2.2 fail-open observation after latch and the single-pool AF cold-start repair; the playback-to-half-shutter black screen has a separately reproduced and repaired hardware record. The [verification section](#verification-and-boundaries) gives the more recent hardware scope without extending it to every new format or soak run.

**Contributions and thanks.** Credit to @vetmiker (ProRes LT profiles and tests), @andrewkng (ARRI LogC3 and MakerNote research), @yshui1 (gyro / UNIV and format matrix), @YlmfGo (warm boot), @JimiZhou (fast-card playback), @blink1xxxx1 (RAW still readout) and other upstream authors. Hesperus v0.8.1 (GPL-3.0-or-later) makes state and recovery checks repeatable. @wlxz-v maintains the current integration. Reports should include the build, concrete steps and the matching decoded trace; distinguish which observations came from which camera when reporting experimental formats.

## Archives and credits

Use **v1.4.0** for the current candidate. [v1.3.4](03_osd_firmware_pack/v1.3.4/README_1.3.4.md) and earlier builds stay independently archived in [GitHub Releases](https://github.com/wlxz-v/latent-venus/releases); see [the version index](03_osd_firmware_pack/README.md) and [historical v1.3.4 overview](03_osd_firmware_pack/README_v1.3.4_HISTORY.md).
Credits: [@vetmiker](https://github.com/wlxz-v/latent-venus/pull/9) (ProRes LT and tests), [@andrewkng](https://github.com/wlxz-v/latent-venus/pull/11) (ARRI LogC3 and MakerNote), [@yshui1](https://github.com/wlxz-v/latent-venus/pull/12) (UNIV and more), [@YlmfGo](https://github.com/wlxz-v/latent-venus/pull/8), [@JimiZhou](https://github.com/wlxz-v/latent-venus/pull/2), and [hesperus-emulator](https://github.com/hesperus-project/hesperus-emulator) v0.8.1 (GPL-3.0-or-later) plus the upstream module authors. Maintainer: [@wlxz-v](https://github.com/wlxz-v).
