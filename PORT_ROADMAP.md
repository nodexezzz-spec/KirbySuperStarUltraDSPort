# Roadmap — Kirby Super Star Ultra native recompilation

## Android runtime link-in (2026-12-15)

- [x] Add a reproducible preparation script for the pinned ndsrecomp v0.6.12 runner.
- [x] Convert the upstream desktop `nds_runner` executable target into a static runtime archive for Android builds and exclude its command-line `main.cpp`.
- [x] Disable the desktop live-overlay child-process launcher when compiling for Android; the runtime itself remains present.
- [x] Add an Android JNI bridge that calls the upstream `nds_dispatch_bind_thread()` runtime ABI.
- [x] Wire Gradle/CMake and GitHub Actions to check out the pinned `ndsrecomp` and `recomp-ui` sources and link the runtime archive into `libkirby_engine.so`.
- [ ] Verify the Android ARM64 shared-library link in GitHub Actions.
- [ ] Add a runtime initialization API that loads the cartridge, memory map, firmware and title dispatch banks.
- [ ] Link the locally generated Kirby ARM9/ARM7/overlay banks; these remain outside Git and are not yet available to the CI build.
- [ ] Implement Android display/audio/input and verify the original Kirby menu on device.

**Scope of this integration:** the JNI library now has a concrete link path to the upstream DS runtime and invokes its dispatch-thread binding function. This is not yet a bootable game: it does not initialize the DS scheduler, load the ROM or register Kirby's generated banks. The build workflow is the next verification gate; do not describe the runtime as successfully linked until that workflow passes.

## Verified local progress

- [x] Android Gradle + NDK project builds a development-shell APK.
- [x] NDS header inspector and its unit tests.
- [x] Pin upstream ndsrecomp v0.6.12 by tag and commit.
- [x] CI builds the Linux-host compiler and runs upstream tests.
- [x] Verify the supplied European ROM revision and extract the main ARM9/ARM7 images.
- [x] Audit and emit the main ARM9/ARM7 C banks locally.
- [x] Extract all 157 ARM9 overlays locally and verify each by SHA-1.
- [x] Find main-image pointer candidates for 155 overlays and audit them with ndsrecomp.
- [x] Find 80 cross-overlay pointer candidates for overlay 7, audit 191 candidate functions and decode 20,623 instructions with no undefined encodings reported.
- [x] Classify overlay 145 as a 32-byte all-zero data block, not executable code.
- [x] Emit local C banks for 156 overlays; keep ROM-derived binaries and C banks outside Git.
- [x] Add an automated helper test suite for overlay manifest formats and pointer scanning.
- [x] Recheck the 72 audit logs with a second method: 5,014 aligned occurrences of the reported byte patterns were found, but zero were located at an emitted instruction PC in the matching ARM/Thumb mode.
- [x] Investigate apparent same-overlay branch hits: nine Thumb-mode source labels were at addresses congruent to 2 mod 4 and their bytes decode as aligned ARM words, indicating mode confusion; the remaining hit originated in all-ones filler. These are not accepted as confirmed control-flow references.
- [ ] Validate that pointer candidates are actual executable functions and separate code from data.
- [ ] Resolve remaining indirect targets and validate overlay-to-overlay calls.
- [ ] Compile and link the title banks with the exact dual-CPU runtime ABI.
- [ ] Integrate overlay load/unload, memory mapping, cartridge and firmware/BIOS startup.
- [ ] Build an Android ARM64 backend for graphics, touch and audio.
- [ ] Verify that the original game reaches its own menu on a physical Android device.

## Runtime source discovery (2026-12-15)

The pinned upstream tag `ndsrecomp v0.6.12` contains a substantial DS runtime under `runner/src`; it is not merely a code generator. Its source set includes the dual-CPU scheduler and ARM runtime, bus and CP15, cartridge I/O and backup saves, firmware/direct-boot support, VRAM, 2D/3D GPU, SPU/audio, and vendored melonDS GPU/Wi-Fi device components. This is the intended runtime candidate for the native-recompilation path.

The current project CI does **not** build this runner: it builds only the Linux-host recompiler and the small Android JNI shell. The upstream runner is currently declared as an executable and includes its desktop `main.cpp` and frontend. Its CMake defaults to SDL3, but exposes `NDS_SDL_BACKEND=NONE` as a headless compatibility configuration; this also requires disabling the compute renderer. The runner CMake additionally requires a separate `recomp-ui` checkout, which is not listed as a submodule in the pinned tag. Its sources therefore cannot simply be dropped into the present Android CMake file.

### Updated integration path

1. Add the exact `recomp-ui` dependency and configure a headless runner build with `NDS_SDL_BACKEND=NONE`, compute renderer off, and bootstrap firmware mode where appropriate. First prove that the upstream runtime sources compile for a host target.
2. Refactor the runner target into a reusable runtime library plus a thin platform entry point, excluding desktop `main.cpp` and SDL-only presentation code from the Android target.
3. Add an Android JNI lifecycle/API around the runtime scheduler, then implement Android-native presentation, touch input, audio output, and lifecycle/pause handling.
4. Generate the title-specific ARM9/ARM7/overlay dispatch banks locally, register them against the exact ROM SHA-1, and compile/link them with the runtime ABI. Do not publish ROM-derived banks.
5. Validate startup on a physical Android device and confirm the original Kirby menu.

This discovery identifies a concrete runtime candidate; it does not mean the runner already builds for Android or that the title banks are linked. The Android port remains unplayable until those steps pass.

## Exact ROM analysis

The supplied European ROM has game code `YKWP` and SHA-1 `ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34`.

| Image | Load address | Entry point | Size | Extracted SHA-1 |
|---|---:|---:|---:|---|
| ARM9 | `0x02000000` | `0x02000800` | 298,904 | `7f5ec49f303af03d455f941d5b0bf406d8c5ae4e` |
| ARM7 | `0x02380000` | `0x02380000` | 160,048 | `a64c309486c205043dcefbeca3183334d827bd0d` |

The main-image pass found 3,065 ARM9 functions and 1,416 ARM7 functions. It emitted local C banks, but the main images still contain unresolved indirect targets and ARM9 undefined encodings.

The 157 ARM9 overlays total 5,162,656 extracted bytes. Their static-initializer ranges are four bytes containing zero, so those fields cannot be treated as function entry points.

The first pass scanned aligned 32-bit words in the main ARM9 image. It found candidates in 155 overlays and the compiler audit reported 51,668 candidate functions across 8,251,862 decoded instructions. 72 of those audits printed an “UNDEFINED encodings” histogram. That histogram lists raw values and counts, not source addresses.

The second review scanned the corresponding raw bytes and compared each occurrence against the actual ARM/Thumb instruction PCs emitted into the C banks. It found 5,014 aligned occurrences of the histogram values and zero occurrences at an emitted instruction PC in the matching mode. A further branch-reference check initially found ten same-overlay hits; nine were false hits caused by interpreting halfwords inside aligned ARM instructions as Thumb instructions, and one came from all-ones filler. The reported values are therefore not currently evidence of executable unsupported instructions. They remain candidates for code/data and mode validation; the review does not prove runtime reachability or completeness.

A second pass examined cross-overlay references for the two overlays with no main-image candidates:
- Overlay 7 is 3,200 bytes. Other overlays contain 80 pointer-shaped references into its address range. Its audit reported 191 candidate functions and 20,623 decoded instructions, with zero undefined encodings reported.
- Overlay 145 is 32 bytes and contains only zero bytes. It is retained in the manifest as data and is not emitted as executable C.

C banks were emitted locally for the 155 main-image-seeded overlays and overlay 7: 156 overlay banks total. These banks have not been compiled or linked with the dual-CPU runtime. The ROM-derived binaries, configs, logs and C banks remain outside the public repository.

## Important distinction

The current CI job builds the Linux-host recompiler and runs unit tests; it does not build a playable Android title. Emitted C is not a game-ready Android port. The existing APK is only a development shell, not a playable Kirby port.

## Next engineering stages

1. **Validate the banks:** verify code/data boundaries and candidate entries, resolve remaining indirect targets, and confirm overlay cross-references.
2. **Runtime integration:** compile the banks with ndsrecomp's exact runtime ABI, configure the title SHA-1 and overlay dispatch, and bring up memory, cartridge and firmware.
3. **Android backend:** port/build the runtime and dependencies for Android ARM64, including rendering, touch input and audio.
4. **Device validation:** test startup and confirm the original Kirby title menu on real Android hardware.

## Legal and distribution boundary

Only use ROM, BIOS and firmware data that the user is legally entitled to use. Keep those inputs and all generated ROM-derived banks local. Do not publish ROMs, Nintendo assets, firmware dumps, or generated banks containing code derived from a commercial ROM. Respect the licenses of ndsrecomp and every submodule.
