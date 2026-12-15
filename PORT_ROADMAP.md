# Roadmap — Kirby Super Star Ultra native recompilation

## Verified local progress

- [x] Android Gradle + NDK project builds a development-shell APK.
- [x] Read-only NDS header inspector and its unit tests.
- [x] Pin upstream ndsrecomp v0.6.12 by tag and commit.
- [x] GitHub Actions checks out ndsrecomp with submodules, builds the Linux-host compiler, runs upstream tests, and uploads the compiler artifact.
- [x] Inspect the exact European ROM revision locally and verify its ROM SHA-1.
- [x] Extract and identity-check the main ARM9 and ARM7 images.
- [x] Run ndsrecomp audit and emit the main ARM9/ARM7 C banks locally with live-byte validation.
- [x] Add a reproducible local preparation script and unit tests; copyrighted inputs and generated banks remain outside Git.
- [x] Add a local extractor and extract all 157 uncompressed ARM9 overlays with per-file SHA-1 manifest; binaries remain local.
- [ ] Analyze and map all 157 ARM9 overlays, including real function entry points and data ranges.
- [ ] Resolve remaining indirect targets and validate runtime-copied code paths.
- [ ] Integrate title-specific banks and configuration with the DS runtime.
- [ ] Build and validate the firmware/BIOS path needed to launch the cartridge.
- [ ] Port/adapt the runtime presentation, touch input and audio path to Android ARM64.
- [ ] Verify on a physical Android device that the original Kirby title reaches its own menu.

## Exact ROM analysis

The locally supplied European ROM has game code `YKWP` and SHA-1 `ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34`.

| Image | Load address | Entry point | Size | Extracted SHA-1 |
|---|---:|---:|---:|---|
| ARM9 | `0x02000000` | `0x02000800` | 298,904 | `7f5ec49f303af03d455f941d5b0bf406d8c5ae4e` |
| ARM7 | `0x02380000` | `0x02380000` | 160,048 | `a64c309486c205043dcefbeca3183334d827bd0d` |

The initial main-image pass found 3,065 ARM9 functions and 1,416 ARM7 functions. It emitted local C banks, but the ARM9 image still has unresolved indirect targets and six undefined encodings; the ARM7 image has unresolved indirect targets. The ROM declares 157 ARM9 overlays. All 157 were confirmed uncompressed, extracted locally (5,162,656 bytes total), and hashed individually. Extraction is not the same as identifying executable entry points or compiling those overlays.

## Important distinction

The current ndsrecomp CI job is a **Linux host-toolchain build**. It does not cross-compile the Nintendo DS runtime for Android, consume a ROM in CI, or create a playable title APK. The current Android APK remains only a shell. Neither artifact should be described as a playable Kirby port.

## Next engineering stages

1. **Overlay analysis:** identify code and data regions and real entry points for the 157 overlays. Do not assume every overlay starts with a function.
2. **Recompiler coverage:** resolve remaining indirect targets and verify all emitted banks against the exact ROM revision.
3. **Runtime bring-up:** build the dual-CPU runtime, firmware path and title-specific cartridge configuration. Reaching the DS firmware menu is not the same as reaching Kirby's own menu.
4. **Android backend:** adapt SDL/runtime dependencies, rendering, touch input and audio for Android ARM64. Desktop SDL success is not proof of Android support.
5. **Device validation:** test startup, graphics, touch, audio, stability and the exact in-game menu on real ARM64 Android hardware.

## Legal and distribution boundary

Only use ROM, BIOS and firmware data that the user is legally entitled to use. Keep those inputs and all generated ROM-derived banks local. Do not publish ROMs, Nintendo assets, firmware dumps, or generated banks containing code derived from a commercial ROM. Respect the licenses of ndsrecomp and every submodule.
