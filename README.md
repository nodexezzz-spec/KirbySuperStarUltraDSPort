# Kirby Super Star Ultra DS — native recompilation experiment

This repository is being developed as a **native recompilation project**, not as a Nintendo DS emulator. It now has two separate build tracks:

1. An Android NDK application foundation.
2. A pinned Linux-host build of [RetroPortingToolKit/ndsrecomp](https://github.com/RetroPortingToolKit/ndsrecomp) v0.6.12, including its compiler tests.

## Current status — read this first

The GitHub Actions workflow builds the ndsrecomp compiler on Linux and runs its upstream tests. It also builds the existing Android foundation APK.

**This does not yet mean Kirby Super Star Ultra runs on Android.** The upstream recompiler is experimental/pre-alpha and has no turnkey clean-clone game build. Its demonstrated runner uses a desktop SDL presentation path; the current CI job only builds the host-side compiler, not an Android runner or a Kirby title build.

The current Android APK remains a development shell. It does not contain Kirby, generated ARM9/ARM7 game banks, or the original game menu.

## Pinned toolchain

- Project: https://github.com/RetroPortingToolKit/ndsrecomp
- Version: `v0.6.12`
- Tag commit: `b6873bbc83f65ce3159927405375f7e0b82d0d52`
- Build target in CI: `nds_recompile` and upstream recompiler tests
- CI artifact: `ndsrecomp-v0.6.12-linux-host-toolchain`

The upstream source and its submodules are checked out by GitHub Actions at the pinned tag. The upstream project and its third-party components retain their own licenses; review its license and attribution files before redistribution.

## Why this is not yet an Android APK of Kirby

Nintendo DS has two CPUs (ARM9 and ARM7), shared memory, hardware registers, DMA, timers, graphics engines, audio, touch and cartridge services. Static recompilation translates guest ARM code, but a working title still needs generated banks, runtime hardware services, title-specific configuration and a compatible presentation/input/audio backend.

The upstream project documents its pre-alpha status and says that game-specific generated banks and local BIOS/firmware/ROM inputs are not included in the framework. Its standard interactive runner is not an Android runner. Therefore, a successful host compiler build is only a toolchain milestone.

## Build artifacts

Open the repository's **Actions** tab and select a successful workflow run:

- `Kirby-Native-Android-foundation`: current Android development shell (not playable Kirby).
- `ndsrecomp-v0.6.12-linux-host-toolchain`: Linux host compiler executable, not an Android APK.

## Local ROM handling

Keep your legally obtained ROM and any firmware/BIOS dumps on your own machine. Do not commit them, upload them as public workflow artifacts, or put generated ROM-derived code into this repository. The included `tools/nds_inspect.py` only reads header metadata and section bounds; it does not generate a playable port.

## Existing tools

- `tools/nds_inspect.py`: read-only NDS header and ARM section-range inspector.
- `app/src/main/cpp/`: current Android JNI/CMake foundation.
- `PORT_ROADMAP.md`: remaining technical work and milestones.

Run the inspector tests with:

```bash
python3 -m unittest discover -s tools -p 'test_*.py'
```
