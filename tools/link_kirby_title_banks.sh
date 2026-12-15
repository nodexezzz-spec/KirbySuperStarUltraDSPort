#!/usr/bin/env bash
# Build the upstream ndsrecomp host runner with locally generated Kirby title banks.
# ROM-derived C files stay outside Git; pass their directory explicitly.
set -euo pipefail

: "${NDSRECOMP_ROOT:?Set NDSRECOMP_ROOT to the checked-out ndsrecomp v0.6.12 source tree}"
: "${RECOMP_UI_ROOT:?Set RECOMP_UI_ROOT to the matching recomp-ui checkout}"
: "${KIRBY_TITLE_BANK_DIR:?Set KIRBY_TITLE_BANK_DIR to the local directory containing generated Kirby C banks}"

ROM_SHA1="${KIRBY_ROM_SHA1:-ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34}"
BUILD_DIR="${KIRBY_BUILD_DIR:-$PWD/build/kirby-title-runner}"

if [[ ! -d "$NDSRECOMP_ROOT/runner" || ! -f "$NDSRECOMP_ROOT/runner/CMakeLists.txt" ]]; then
  echo "NDSRECOMP_ROOT must point to the ndsrecomp source root (tag v0.6.12)." >&2
  exit 2
fi
if [[ ! -d "$RECOMP_UI_ROOT/src/common" ]]; then
  echo "RECOMP_UI_ROOT must point to the matching recomp-ui source root." >&2
  exit 2
fi
if [[ ! -d "$KIRBY_TITLE_BANK_DIR" ]]; then
  echo "Kirby title-bank directory does not exist: $KIRBY_TITLE_BANK_DIR" >&2
  exit 2
fi

mapfile -t bodies < <(find "$KIRBY_TITLE_BANK_DIR" -maxdepth 1 -type f -name '*_[0-9][0-9].c' | sort)
mapfile -t dispatch < <(find "$KIRBY_TITLE_BANK_DIR" -maxdepth 1 -type f -name '*_dispatch.c' | sort)
if (( ${#bodies[@]} == 0 || ${#dispatch[@]} == 0 )); then
  echo "Expected generated bank bodies (*_[0-9][0-9].c) and dispatch tables (*_dispatch.c)." >&2
  exit 3
fi

if [[ ! "$ROM_SHA1" =~ ^[0-9a-f]{40}$ ]]; then
  echo "KIRBY_ROM_SHA1 must be 40 lowercase hexadecimal characters." >&2
  exit 2
fi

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
echo "Linked nds_runner with ${#bodies[@]} Kirby bank body files and ${#dispatch[@]} dispatch tables."
echo "This is a host runtime link test, not an Android APK or a verified game boot."
