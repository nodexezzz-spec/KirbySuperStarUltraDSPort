# Roadmap — Kirby Super Star Ultra native recompilation

## Current verified repository state

- [x] Android Gradle + NDK project builds a development-shell APK.
- [x] Read-only NDS header inspector and its unit tests.
- [x] Pin upstream ndsrecomp v0.6.12 by tag and commit.
- [x] GitHub Actions checks out ndsrecomp with its submodules, builds the Linux-host compiler, runs upstream tests, and uploads the compiler artifact.
- [ ] Generate Kirby-specific ARM9 and ARM7 banks from the exact user-owned ROM.
- [ ] Create and validate the title-specific configuration, function maps and required data inputs.
- [ ] Integrate the recompiled title with the DS runtime.
- [ ] Port/adapt the runtime presentation, touch input and audio path to Android.
- [ ] Verify on a physical Android device that the original Kirby title reaches its own menu.

## Important distinction

The current ndsrecomp CI job is a **Linux host-toolchain build**. It does not cross-compile the Nintendo DS runtime for Android, does not consume the user's ROM, and does not create game-specific banks. The current Android APK is still only a shell. Neither artifact should be described as a playable Kirby port.

## Next engineering stages

1. **Title analysis:** calculate and record the exact ROM identity locally; establish whether the current upstream title-generation pipeline supports the binary layout and code patterns in this ROM. Keep ROM contents and generated ROM-derived banks out of public commits and artifacts.
2. **Recompiler coverage:** create a Kirby-specific config and function map only after validating the ROM layout and the required upstream tools. Check ARM9 and ARM7 output independently.
3. **Runtime bring-up:** use upstream firmware/menu traversal as a separate test, then test the Kirby cartridge path. Reaching the DS firmware menu is not the same as reaching Kirby's own menu.
4. **Android backend:** investigate the SDL/runtime platform boundary and required native dependencies. The desktop runner must not be assumed to work on Android just because the compiler builds for Linux.
5. **Device validation:** test startup, graphics, touch, audio, stability and the exact in-game menu on real ARM64 Android hardware.

## Legal and distribution boundary

Only use ROM, BIOS and firmware data that the user is legally entitled to use. Keep those inputs local. Do not publish ROMs, Nintendo assets, firmware dumps, or generated banks containing code derived from a commercial ROM. Respect the licenses of ndsrecomp and every submodule.
