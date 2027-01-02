# v1.4.0 · Systematic refactor and switch/recovery fixes (English SD pack)

2027-01-02 · DC-S9 / **FW 0210** · **Simulation-tested candidate; real-camera regression pending.** This release is decoupled from the v1.3.x archive tree. The 8-file English pack uses the shared `S9AUTO.BIN` and `S9MOD.PKG` from the same v1.4.0 build, with its own English `S9CORE.BIN`, `mode=0 / mask=0 / ext=0xB0 / wake=2×Q`.

## Project purpose and what this update changes

**Latent Venus** is firmware research for the Panasonic LUMIX DC-S9 (FW 0210) / Venus Engine. The name refers to a latent image: capability already present inside the camera, waiting to be developed. We study the stock behavior and expose a usable, inspectable and reversible entry for capabilities worth keeping. For a shooter, the pack brings capture, monitoring and post-production options together; for a researcher, it preserves the state behind an experiment so the next trace can be understood. **The aim is a practical toolkit with visible evidence, not a promise that every supported-looking option has been tested in every mode.**

The main work in v1.4.0 is the boundary between switching and restoring. Cold and warm boots reset only permitted runtime areas, keeping legal persisted values and active workers; read-only hook checks no longer mutate configuration. Coordinated snapshots can expire after a path ends or the camera sleeps. A switch validates the actual carrier and stock settings, waits for busy transitions and rolls back profile, scratch and video settings on failure. `RESTORE_ALL` continues scanning for old carrier writes even when no logical mode is active. The companion `S9AUTO.BIN` restores the key-scan hook and both video carrier sites before DMA; use it with the matching CORE. Existing logs and hardware results belong to their own builds.

## v1.4.0 highlights and existing capabilities

- **Boot state, snapshots and checks.** Version-gated cleanup of `M3_AREA` separates persistent, worker and stage-specific fields. Shared evidence uses `SS_VALID` freshness gating and expires when a path ends or sleep begins. Inspecting mounted hooks has a read-only path separate from changing configuration.
- **Switch and recovery as one workflow.** Same-carrier operations wait for `UI_MODE_BUSY` to settle and reject mutation during busy transitions. An apply failure rolls back atomically. Recovery looks beyond an active-mode flag to cover leftover carriers, outer hooks and saved stock choices; carrier readback distinguishes a real stock value from a zeroed in-memory copy.
- **Pre-DMA cleanup of three sites.** `S9AUTO.BIN` restores the key hook plus `SET_QUAL` and `GET_QUAL_MIRROR`. Shutdown unhook and the former warm-boot fallback remain relevant to the launch path.
- **On-camera evidence.** `A:\S9TRACE.BIN` appends boot/key/OBS/view sessions, alongside the 2 KB `S9LOG.BIN` black box and previous-log protection. Separate rings, enhanced snapshots and the decoder help distinguish missing events from disagreeing display-layer state.
- **Interface and capture infrastructure.** Retains the double-`2×Q` five-tab CN/EN OBS, external `S9FONT.BIN`, `SINGLE_POOL_V1` AF pool repair and the R3V2.2 latch/fail-open behavior. The State 8 base, SD autostart packs and PC/Android tooling are separate from a normal OSD deployment.
- **Research and format entries.** ProRes LT full-height `6K/6:5/C4K/4:3/UHD` with native tiles, QID frame-rate lookup and `apcs` playback; experimental ProRes RAW (exclusive with LT, no in-camera playback); ARRI LogC3 live monitoring and MakerNote `0x89`; UNIV gyro/IBIS data across the documented MOV/MP4/Lite configurations and on/off transitions; plus inherited HFR 100/120p, UHS-I SDR104, `1/16000s`, T43 and 14-bit RAW still readout. **An existing entry, an earlier capture test and validation of the new CORE are distinct scopes.** The ordinary ProRes 422 5.7K 30p issue and the limits of new-build soak, NLE and experimental S&Q checks remain as documented. The separate release tables below are the reference for actual checks and boundaries.

## English download
| Item | Identity |
| --- | --- |
| [S9_0210_1.4.0_EN.zip](S9_0210_1.4.0_EN.zip) | 88,086 B · 8 files · `64bb1f173006e3e3f4337b6380601f43ea6de9182714bc6d64dcbab90a18890c` |
| `S9CORE.BIN` | 58,032 B · build `0x01400102` · `d79286b1a9aa6d1c6a356891d451e9a1e5969b0b8d44b501199a315de9a2377f` |
| Shared `S9AUTO.BIN` | 1,912 B · `eb02db93625d20bd3d8f3338889861944d2e1ddb3ecd90a9e966112bc28459dd` |
| Companion files | [v140_manifest.json](v140_manifest.json) · [SHA256SUMS.txt](SHA256SUMS.txt) · [decode_full_trace.py](decode_full_trace.py) |

## What changed

- **Boot and snapshot layers.** Version-gated cleanup of `M3_AREA` permits only the persisted fields and legal hardware/worker state; read-only hook checks stay separate from live configuration. Coordinated snapshots share a four-flag freshness gate which is invalidated when paths end or the camera sleeps.
- **Switching and recovery.** Apply/restore respects active carrier commits and busy transitions; atomic rollback handles old profile, scratch and carrier restoration. `RESTORE_ALL` can clear leftover carriers even when no logical mode is active and restores hooks/configuration as a group. Original factory readback and failure paths remain part of the design.
- **Early cleanup in `S9AUTO.BIN`.** Before DMA it restores the key-scanning hook and `SET_QUAL` / `GET_QUAL_MIRROR` (three sites). It is a new companion loader, not interchangeable with v1.3.4.
- **Retained functionality, not new hardware claims.** The menu, log decoder, external font and experimental format entries continue from the v1.3.x baseline. New-build recording/NLE and long-duration reliability remain unverified.

## Verification from this archive

Offline verification: **14 suites / 808 PASS / 0 FAIL**. Both ZIPs pass their 8-member integrity check; each packs the same bytes as the matching unpacked folder and its CORE build. The [integrity list](SHA256SUMS.txt) covers 19 files including the ZIPs and decoder.

Hesperus v0.8.1 ran the actual CN and EN ZIPs. The **CN** check covers two cold boots, trace append (8,240 → 12,704 B), switching, factory and wedged-state recovery. The **EN** check covers cold boot, OBS and return: `S9TRACE.BIN` 4,448 B, 46 chunks, 186 records, one session. The CN and EN validation procedures are not identical. The emulator Flash image digest before and after the group is `a6527773b12b928e1eb25066f3915a40607f729263c3672d3cd1682537441f43`. See [step-by-step evidence](evidence/HESPERUS_V140_AUDIT.json) and [English decoded trace](evidence/en_boot1_trace.txt). These recordings do not prove zero failures in every possible hardware state, nor do they constitute a real-camera soak.

**The original verification archive covers simulation and offline checks. Maintainer-reported hardware results are now listed below and are distinct from the original per-test archive.** The latest hardware-report scope confirms the R3V2.2 fail-open behavior after latch and single-pool cold-start AF, with separate hardware reproduction and repair records for playback → half-shutter black screen. It does not provide a new individual hardware trace for each recovery path or verify every payload, recording format and post workflow.

| Hardware scope reported by the maintainer | Original evidence and limits |
| --- | --- |
| R3V2.2 watchdog-latched fail-open and single-pool AF cold-start repair | Earlier field results, not a blanket certification of this release. |
| Playback → half-shutter black screen | A separately reproduced hardware defect with a documented fix; do not infer that this verifies every combined mode transition. |


## Deploy, capture and roll back

1. Confirm the camera is FW 0210 on the working State 8 base. Back up the card. Move old OSD files and existing trace archives off the SD root. Do not mix language packs or old and new loaders.
2. Unzip this single archive. Copy **all eight files** into the **SD card root**: `S9AUTO.BIN`, `S9CORE.BIN`, `S9FONT.BIN`, `S9MOD.PKG`, `S9MOD.CFG`, `S9GYRA.BIN`, `S9GYRO.CFG`, `S9GYRO.DAT`. Verify the English CORE size and SHA-256. Retain only the eight runtime files on the card, not the unpacked directory or the documentation.
3. Remove USB power/data, switch off the camera, remove the battery for at least 30 seconds, replace it and boot normally. Double-press `2×Q` for OBS, starting with the defaults. Leave sufficient time between steps and record the action sequence.
4. On a fault, preserve the on-card logs: wait 5–6 seconds untouched on the failed view or press `DISP` once and wait at least two seconds, then use normal power-off. Copy `S9TRACE.BIN`, `S9LOG.BIN` and `S9LOG_PREV.BIN` when present; don't delete the trace between tests.
5. Decode with `python -X utf8 decode_full_trace.py S9TRACE.BIN > S9TRACE.txt` (the same tool reads legacy `S9LOG.BIN`). Review each session's build, action records and `bad_chunks / trailing_partial_bytes / max_dropped`. A growing file alone is not sufficient.
6. To roll back, remove the eight mod files from the SD root, disconnect and remove the battery for at least 30 seconds, then boot. To reinstate prior OSD behavior, use a complete older 8-file set; never mix versions. This OSD pack does not flash or uninstall State 8 by itself. Restoring the base is a separate documented process. Material in `source_docs/` and `evidence/` is documentation, not card input.

The CN/EN language labels in [the full notes](README_1.4.0.md) or the [main English overview](../../README_EN.md) explain the broader release and archive. Do not infer strong EN stress coverage from the CN records; see the linked language-specific evidence.
