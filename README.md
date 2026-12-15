# Kirby Super Star Ultra DS — Android port scaffold

This repository starts a clean Android project and CI build pipeline.

## Important status
This is a **buildable Android scaffold**, not yet a playable port of Kirby Super Star Ultra. A real native port requires a lawful game reimplementation/source code and properly licensed assets. A Nintendo DS ROM by itself is not source code and is not converted into native Android code by this build.

## Build
GitHub Actions runs on pushes to `main` and creates a debug APK artifact:
1. Open the **Actions** tab.
2. Select **Android APK build**.
3. Open the latest successful run.
4. Download **kirby-android-debug-apk**.

## Local build
Requires JDK 17 and Android SDK:
```bash
gradle assembleDebug
```

## Next development milestone
Implement the game engine and input/rendering layer, then add only assets/code that you have the rights to use.
