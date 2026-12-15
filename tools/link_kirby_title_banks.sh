#!/usr/bin/env bash
# Link locally generated Kirby title banks into the upstream ndsrecomp host runner.
# This is a host-link test only; it does not create an Android APK.
set -euo pipefail

: "${NDSRECOMP_ROOT:?Set NDSRECOMP_ROOT to the checked-out ndsrecomp v0.6.12 source tree}"
: "${RECOMP_UI_ROOT:?Set RECOMP_UI_ROOT to the matching recomp-ui checkout}"
ROM_SHA1="${KIRBY_ROM_SHA1:-ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34}"
BUILD_DIR="${KIRBY_BUILD_DIR:-$PWD/build/kirby-title-runner}"

if [[ -n "${KIRBY_WORK_DIR:-}" ]]; then
  export KIRBY_TITLE_BANK_DIR="${KIRBY_TITLE_BANK_DIR:-$PWD/build/kirby-title-banks}"
  "$(dirname "$0")/prepare_kirby_title_banks.sh"
fi
: "${KIRBY_TITLE_BANK_DIR:?Set KIRBY_TITLE_BANK_DIR or KIRBY_WORK_DIR}"
[[ -f "$NDSRECOMP_ROOT/runner/CMakeLists.txt" ]] || { echo "Invalid NDSRECOMP_ROOT" >&2; exit 2; }
[[ -f "$RECOMP_UI_ROOT/src/common/recomp_runtime_ui.c" ]] || { echo "Invalid RECOMP_UI_ROOT" >&2; exit 2; }
[[ -f "$KIRBY_TITLE_BANK_DIR/kirby_arm9_00.c" && -f "$KIRBY_TITLE_BANK_DIR/kirby_arm7_00.c" ]] || {
  echo "Title-bank directory is not staged; set KIRBY_WORK_DIR or stage the files first." >&2; exit 3;
}
[[ "$ROM_SHA1" =~ ^[0-9a-f]{40}$ ]] || { echo "KIRBY_ROM_SHA1 must be 40 lowercase hex characters." >&2; exit 2; }

cmake -S "$NDSRECOMP_ROOT/runner" -B "$BUILD_DIR" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DNDS_RECOMP_UI_ROOT="$RECOMP_UI_ROOT" \
  -DNDS_SDL_BACKEND=NONE \
  -DNDS_ENABLE_COMPUTE_RENDERER=OFF \
  -DNDS_BOOTSTRAP_FIRMWARE=ON \
  -DNDS_ENABLE_PCAP_BACKEND=OFF \
  -DNDS_TITLE_BANK_DIR="$KIRBY_TITLE_BANK_DIR" \
  -DNDS_TITLE_ROM_SHA1="$ROM_SHA1"

cmake --build "$BUILD_DIR" --target nds_runner --parallel "${BUILD_JOBS:-2}"
echo "Linked nds_runner with the Kirby title-bank group for ROM SHA-1 $ROM_SHA1."
echo "This verifies a host runner link only; Android JNI, rendering, audio, input, and game boot remain separate steps."
