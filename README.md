# Kirby Super Star Ultra DS — Android player

This project builds an Android Nintendo DS player based on the open-source melonDS Android project (GPL-3.0). The first milestone is deliberately small: get the user's Kirby Super Star Ultra DS ROM to boot and reach its title/menu screen.

## Build

GitHub Actions builds a debug APK:
1. Open the Actions tab.
2. Select Build Kirby DS Android player.
3. Open the latest successful run.
4. Download the artifact Kirby-Super-Star-Ultra-Android-APK.

## Load the game

The APK does not include Nintendo's copyrighted game ROM or proprietary BIOS/firmware files. Transfer your own game file to your Android device, install the APK, open the player, and select the .nds file from the ROM picker. If the emulator requests DS BIOS/firmware, provide dumps from hardware you own.

## Scope of this first milestone

- Use the original game data from the user's own ROM.
- Prioritize booting the game and reaching its title/menu screen.
- No extra features or a native reimplementation in this first test.

## Upstream project and license

The emulator source is fetched during CI from https://github.com/rafaelvcaetano/melonDS-android and its recursive submodules. melonDS Android is licensed under GPL-3.0. This repository's workflow builds that upstream app; the small Java screen from the initial scaffold is not the emulator.
