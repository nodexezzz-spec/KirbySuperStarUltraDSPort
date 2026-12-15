# Kirby Super Star Ultra DS — native recompilation experiment

This repository is being developed as a **native recompilation project**, not as a Nintendo DS emulator. It has two build tracks:

1. An Android NDK application foundation.
2. A pinned Linux-host build of [RetroPortingToolKit/ndsrecomp](https://github.com/RetroPortingToolKit/ndsrecomp) v0.6.12.

## Current status — read this first

The GitHub Actions workflow builds the ndsrecomp compiler on Linux and runs its upstream tests. It also builds the existing Android foundation APK.

The supplied European ROM was inspected locally (game code `YKWP`, ROM SHA-1 `ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34`). The main ARM9 and ARM7 images have been audited and emitted as local C banks. All 157 ARM9 overlays have also been extracted and SHA-1 checked.

Overlay progress:
- 155 overlays had aligned-word pointer candidates in the main ARM9 image and passed the compiler's audit command.
- Overlay 7 had no direct main-image pointer, but 80 candidate references were found in other overlays; its audit found 191 candidate functions and 20,623 instructions with no undefined encodings reported.
- Overlay 145 is a 32-byte all-zero block. It is catalogued as data, not treated as executable code.
- C banks were emitted locally for 156 overlays.
- A second review checked the 72 audit logs that reported “UNDEFINED encodings”. It found 5,014 aligned raw-byte occurrences of those values, but **zero occurrences at an emitted instruction PC in the matching ARM/Thumb mode**. The report is a histogram of byte values, not a list of unsupported instruction addresses. Some apparent branch references were also traced to wrong-mode disassembly of ARM words as Thumb, or to filler bytes. These 72 reports are therefore not currently evidence of 72 broken code overlays. They remain a code/data-classification item, not confirmed missing instructions.

**This does not yet mean Kirby runs on Android.** The generated main-code and overlay banks are local only and are not committed. The current Android APK remains a development shell: it does not contain Kirby, the generated banks, a DS runtime, or the original game menu.

## Reproduce the local main-bank analysis

Keep your legally obtained ROM outside Git. Build or obtain the pinned `nds_recompile` v0.6.12 host executable, then run:

```bash
python3 tools/prepare_kirby_recomp.py "/path/to/Kirby Super Star Ultra (Europe).nds" \
  --recompiler "/path/to/nds_recompile" \
  --out "./kirby-local-build"
```

This verifies the exact ROM SHA-1, extracts the main ARM9/ARM7 images locally, writes per-image TOML identity configs, and emits validated C banks. For a faster audit without code emission, add `--audit-only`. `--skip-reloc-scan` is only for quick experiments; it skips detection of copied code and is not the full analysis.

## Reproduce overlay extraction and audit

After extracting the 157 overlays with `tools/extract_nds_overlays.py`, use the ARM9 binary produced by the main-bank preparation step:

```bash
python3 tools/extract_nds_overlays.py "/path/to/Kirby Super Star Ultra (Europe).nds" \
  --out "./kirby-local-build/overlays"

python3 tools/audit_kirby_overlays.py \
  --recompiler "/path/to/nds_recompile" \
  --overlays "./kirby-local-build/overlays" \
  --main-arm9 "./kirby-local-build/kirby_arm9.bin" \
  --out "./kirby-local-build/overlay-audit"

python3 tools/review_overlay_undefined.py \
  --overlays "./kirby-local-build/overlays" \
  --audit-dir "./kirby-local-build/overlay-audit" \
  --generated "./kirby-local-build/overlay-generated" \
  --out "./kirby-local-build/undefined-review.json"
```

The audit script records pointer-shaped candidates from the main ARM9 image, and only searches other overlays when the main image has no candidate for a target overlay. Candidate references are not proof of function boundaries. The review script checks whether histogram byte values occur at instruction PCs actually emitted by the compiler, in the same mode. A zero match is evidence against treating a histogram value as a decoded instruction, but it does not prove that every unmatched byte is data.

The scripts keep all ROM-derived configs, logs and reports in the chosen local output directory.

Do not commit the ROM, extracted binaries, generated C banks, firmware, or BIOS dumps. The `.gitignore` protects common local inputs and outputs.

## Pinned toolchain

- Project: https://github.com/RetroPortingToolKit/ndsrecomp
- Version: `v0.6.12`
- Tag commit: `b6873bbc83f65ce3159927405375f7e0b82d0d52`
- CI target: Linux-host compiler and upstream tests
- CI artifact: `ndsrecomp-v0.6.12-linux-host-toolchain`

The upstream project is experimental/pre-alpha and has no turnkey clean-clone game build. Its runner currently uses a desktop SDL presentation path. A successful host compiler build or emitted C bank is only a toolchain milestone, not proof of game compatibility.

## What remains before a playable Android port

Nintendo DS has two CPUs, shared memory, hardware registers, DMA, timers, graphics engines, audio, touch and cartridge services. This title also has a large ARM9 overlay table. A working port still needs validated code/data boundaries, remaining indirect-target analysis, title-specific runtime configuration, firmware/runtime bring-up, and an Android-compatible presentation/input/audio backend.

See [PORT_ROADMAP.md](PORT_ROADMAP.md) for the remaining work.

## Existing tools

- `tools/nds_inspect.py`: read-only NDS header and section-range inspector.
- `tools/prepare_kirby_recomp.py`: local ARM9/ARM7 extraction and ndsrecomp bank-generation driver for the exact tested ROM revision.
- `tools/extract_nds_overlays.py`: local extraction and hash validation for ARM9 overlays.
- `tools/audit_kirby_overlays.py`: local pointer-candidate scan and ndsrecomp overlay audit.
- `tools/review_overlay_undefined.py`: cross-checks audit histogram values against emitted instruction PCs and ARM/Thumb mode.
- `app/src/main/cpp/`: current Android JNI/CMake foundation.

Run the Python tests with:

```bash
python3 -m unittest discover -s tools -p 'test_*.py'
```
