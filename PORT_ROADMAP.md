# Roadmap — Kirby Super Star Ultra native recompilation

## Verified local progress

- [x] Android Gradle + NDK project builds a development-shell APK.
- [x] NDS header inspector and its unit tests.
- [x] Pin upstream ndsrecomp v0.6.12 by tag and commit.
- [x] CI builds the Linux-host compiler and runs upstream tests.
- [x] Verify the supplied European ROM revision and extract the main ARM9/ARM7 images.
- [x] Audit and emit the main ARM9/ARM7 C banks locally.
- [x] Extract all 157 uncompressed ARM9 overlays locally and verify each by SHA-1.
- [x] Scan aligned words in the main ARM9 image for candidate pointers into overlays.
- [x] Audit 155 overlays with candidate pointer seeds: 51,668 candidate functions and 8,251,862 decoded instructions.
- [x] Emit 155 sharded overlay C banks and sharded main ARM9/ARM7 banks locally.
- [x] Assemble a local CMake-compatible title-bank directory: 1,193 body shards and 157 dispatch files.
- [x] Add local extractor, audit and emitter scripts. ROM-derived binaries and C banks remain outside Git.
- [ ] Verify candidate pointer seeds are actual executable functions; separate code/data and recover missing seeds for overlays 7 and 145.
- [ ] Resolve remaining indirect targets and undefined instruction encodings.
- [ ] Compile and link the title banks with the exact dual-CPU runtime ABI.
- [ ] Integrate overlay load/unload, memory mapping, cartridge and firmware/BIOS startup.
- [ ] Build an Android ARM64 backend for graphics, touch and audio.
- [ ] Verify that the original game reaches its own menu on a physical Android device.

## Exact ROM analysis

The supplied European ROM has game code `YKWP` and SHA-1 `ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34`.

| Image | Load address | Entry point | Size | Extracted SHA-1 |
|---|---:|---:|---:|---|
| ARM9 | `0x02000000` | `0x02000800` | 298,904 | `7f5ec49f303af03d455f941d5b0bf406d8c5ae4e` |
| ARM7 | `0x02380000` | `0x02380000` | 160,048 | `a64c309486c205043dcefbeca3183334d827bd0d` |

The main-image pass found 3,065 ARM9 functions and 1,416 ARM7 functions. It emitted local C banks, but the main images still contain unresolved indirect targets and ARM9 undefined encodings.

The 157 ARM9 overlays total 5,162,656 extracted bytes. Their static-initializer ranges are four bytes containing zero, so those fields cannot be treated as function entry points. Instead, a scan of aligned words in the main ARM9 image found candidate pointers into 155 overlays; overlays 7 and 145 had no main-image pointer seed. The 155 seeded overlays audited successfully and produced 51,668 candidate functions across 8,251,862 decoded instructions. 72 of those overlay audits still report undefined encodings, and the total indirect-call count remains high (30,138). Pointer-shaped data may also create false-positive seeds, so these numbers describe discovery/audit output, not proven complete code coverage.

The emitter produced a combined, CMake-compatible title-bank directory locally: 1,193 body shards, 157 dispatch files and 157 headers (155 overlay banks plus the main ARM9 and ARM7 banks). The C sources total about 501.2 MiB. The filenames identify ARM9/ARM7 as required by the upstream runner's CMake rules. These ROM-derived files are intentionally not committed to the public repository.

## Important distinction

The current CI job builds the Linux-host recompiler; it does not build a playable Android title. The upstream runner CMake supports title-bank directories keyed to the exact ROM SHA-1, and the local generated files now follow its bank naming/sharding conventions. However, the title banks have **not yet been compiled or linked** with the dual-CPU runtime. The runner's current frontend is SDL2/SDL3 host presentation, not an already-working Android-native backend. The existing APK is only a development shell, not a playable Kirby port.

## Next engineering stages

1. **Validate the banks:** verify code/data boundaries and candidate entries, recover missing overlay seeds, and resolve undefined encodings and indirect branches.
2. **Runtime integration:** compile the banks with ndsrecomp's exact runtime ABI, configure the title SHA-1 and overlay dispatch, and bring up memory, cartridge and firmware.
3. **Android backend:** port/build the runtime and dependencies for Android ARM64, including rendering, touch input and audio.
4. **Device validation:** test startup and confirm the original Kirby title menu on real Android hardware.

## Legal and distribution boundary

Only use ROM, BIOS and firmware data that the user is legally entitled to use. Keep those inputs and all generated ROM-derived banks local. Do not publish ROMs, Nintendo assets, firmware dumps, or generated banks containing code derived from a commercial ROM. Respect the licenses of ndsrecomp and every submodule.
