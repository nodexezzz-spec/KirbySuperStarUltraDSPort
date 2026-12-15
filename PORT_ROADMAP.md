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
- [x] Extract all 157 uncompressed ARM9 overlays locally and verify each by SHA-1.
- [x] Run exploratory ndsrecomp audit and C-bank emission for all 157 overlays locally; 157/157 commands completed successfully.
- [ ] Replace the provisional overlay-load-address seeds with verified real function entry points and validate code/data boundaries.
- [ ] Resolve remaining indirect targets and the undefined instruction encodings in the main images and overlays.
- [ ] Integrate validated title-specific banks and configuration with the DS runtime.
- [ ] Build and validate the firmware/BIOS path needed to launch the cartridge.
- [ ] Port/adapt the runtime presentation, touch input and audio path to Android ARM64.
- [ ] Verify on a physical Android device that the original Kirby title reaches its own menu.

## Exact ROM analysis

The locally supplied European ROM has game code `YKWP` and SHA-1 `ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34`.

| Image | Load address | Entry point | Size | Extracted SHA-1 |
|---|---:|---:|---:|---|
| ARM9 | `0x02000000` | `0x02000800` | 298,904 | `7f5ec49f303af03d455f941d5b0bf406d8c5ae4e` |
| ARM7 | `0x02380000` | `0x02380000` | 160,048 | `a64c309486c205043dcefbeca3183334d827bd0d` |

The main-image pass found 3,065 ARM9 functions and 1,416 ARM7 functions. It emitted local C banks, but the main images still contain unresolved indirect targets and ARM9 undefined encodings.

The 157 ARM9 overlays total 5,162,656 extracted bytes. An exploratory pass seeded the function finder at each overlay's load address and found 2,219 functions across those banks. All 157 audit and emission commands returned success, producing 314 local C source files (about 37.2 MB). This is **not yet proof of complete or correct overlay coverage**: the load-address seed is provisional, 1,634 indirect call sites remain in the overlay audit, and six overlays report undefined ARM encodings. Real entry points, data ranges, overlay switching and code-copy paths still need validation.

## Important distinction

The current ndsrecomp CI job is a **Linux host-toolchain build**. The 155 overlay C banks were emitted locally, but have not yet been compiled or linked with the DS runtime. The runner's current CMake frontend is SDL2/SDL3 host presentation, not an Android-native backend. It does not cross-compile the title runtime for Android, consume a ROM in CI, or create a playable title APK. The current Android APK remains only a shell. Generated C banks depend on ndsrecomp's runtime ABI and are not standalone. Neither artifact should be described as a playable Kirby port.

## Next engineering stages

1. **Overlay correctness:** discover and verify actual entry points, function boundaries, data ranges, indirect-call targets and overlay load/unload behavior.
2. **Runtime bring-up:** integrate all title banks with the dual-CPU runtime, cartridge configuration, memory map, firmware and BIOS path.
3. **Android backend:** build the runtime and dependencies for Android ARM64; adapt rendering, touch input and audio.
4. **Device validation:** test startup, graphics, touch, audio, stability and the exact in-game menu on real ARM64 Android hardware.

## Legal and distribution boundary

Only use ROM, BIOS and firmware data that the user is legally entitled to use. Keep those inputs and all generated ROM-derived banks local. Do not publish ROMs, Nintendo assets, firmware dumps, or generated banks containing code derived from a commercial ROM. Respect the licenses of ndsrecomp and every submodule.
