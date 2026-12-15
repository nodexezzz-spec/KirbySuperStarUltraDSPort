# Kirby Super Star Ultra DS — Native Android port

This repository is a **native-port development project**, not a Nintendo DS emulator.
The current milestone creates an Android app that loads a C++ library through JNI
and includes a read-only NDS header inspector for development.

**Important:** this is not yet Kirby Super Star Ultra, and it does not reach the
original game's menu. The ROM contains compiled DS code, not the original source
project. A native port requires a substantial independent implementation of the
game engine, rendering, input, audio, data formats, and game logic.

## Build APK

GitHub Actions runs the Android Gradle + NDK/CMake build on pushes to `main`.
Open the Actions tab, select **Build native Kirby Android foundation**, then
download the artifact **Kirby-Native-Android-foundation** from a successful run.

## Development tools

- `tools/nds_inspect.py`: read-only ROM header and ARM section-range inspector.
- `app/src/main/cpp/`: native C++ library and CMake project.
- `PORT_ROADMAP.md`: components and milestones still required.

Run local tool tests with:

```bash
python3 -m unittest discover -s tools -p 'test_*.py'
```

Inspect a ROM without adding it to GitHub:

```bash
python3 tools/nds_inspect.py "/path/to/your-own-copy.nds" --json
```

The ROM is not included in this repository or APK. The inspector reports metadata
only; it does not extract or redistribute game code, graphics, music, or other assets.
