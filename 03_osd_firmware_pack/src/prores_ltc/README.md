# ProRes LTC for DC-S9 firmware 0210

From `03_osd_firmware_pack`, use Python 3, Unicorn for the tests and AArch64
LLVM tools (`clang`, `ld.lld`, `llvm-nm`, `llvm-objcopy`).

```sh
python -B tests/test_prores_ltc.py
python -B src/build_osd_packs.py --prores-ltc
```

Use all eight files from one EN or CN ZIP in `dist/ltc131/`. The builder
checks the 1.3.1 archive hashes and changes only `S9MOD.PKG` and `S9CORE.BIN`.
See [camera setup and test limits](../../../README_EN.md#optional-prores-ltc-build-experimental).

## Firmware assumptions

- The new QUALITY row uses index 25 and bit 8 at core offset `0x18320`.
  Bit 0 enables ProRes. The worker starts at `0xBA00` in the 64 KiB core.
  Recheck the linker symbols, menu flags and patch sites for any other release.
- While idle, the worker reads the right channel of the 48 kHz monitor ring.
  It checks 12 consecutive non-drop frames at 2002 samples per frame for
  23.98p or 2000 for 24.00p. The receiver must match the selected rate.
  It estimates phase over 32 observations, using a 192-sample empirical
  correction, and verifies both live and preset writes before routing.
- The two recorder calls at `0x11F118564` and `0x11F11B008` forward to
  `0x11C7149E0`. Setup at `0x11F0EF290` can move the rings on each take.
  Validate the tagged handle at `0x121680318`, ring geometry, cursors and
  hook ownership before cache invalidation and again before copying.
- The recorder never adjusts the clock. Each page needs carrier evidence.
  After signal loss, 12 fresh frames are required to resume. Roughly half
  a second of tone can pass through during recovery. Previously submitted
  audio cannot be repaired. Emulation cannot verify physical DMA timing.
