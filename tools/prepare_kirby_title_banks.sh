#!/usr/bin/env bash
# Stage the locally generated Kirby ARM9/ARM7 and overlay banks into the
# filename layout expected by ndsrecomp runner's NDS_TITLE_BANK_DIR glob.
# ROM-derived C/H files are intentionally kept outside Git.
set -euo pipefail

: "${KIRBY_WORK_DIR:?Set KIRBY_WORK_DIR to the local kirby-work directory}"
DEST="${KIRBY_TITLE_BANK_DIR:-$PWD/build/kirby-title-banks}"
MAIN="$KIRBY_WORK_DIR/generated"
OVERLAYS="$KIRBY_WORK_DIR/generated_overlays_ptr"

for f in arm9.c arm7.c arm9.h arm7.h arm9_dispatch.c arm7_dispatch.c; do
  [[ -s "$MAIN/$f" ]] || { echo "Missing generated main bank: $MAIN/$f" >&2; exit 2; }
done
[[ -d "$OVERLAYS" ]] || { echo "Missing pointer-audited overlay directory: $OVERLAYS" >&2; exit 2; }

rm -rf "$DEST"
mkdir -p "$DEST"

# Main images are emitted as one body per CPU; add a two-digit bank suffix
# because the upstream title-bank CMake glob is '*_[0-9][0-9].c'.
cp "$MAIN/arm9.c" "$DEST/kirby_arm9_00.c"
cp "$MAIN/arm7.c" "$DEST/kirby_arm7_00.c"
cp "$MAIN/arm9_dispatch.c" "$DEST/kirby_arm9_dispatch.c"
cp "$MAIN/arm7_dispatch.c" "$DEST/kirby_arm7_dispatch.c"
cp "$MAIN/arm9.h" "$DEST/arm9.h"
cp "$MAIN/arm7.h" "$DEST/arm7.h"

overlay_count=0
for body in "$OVERLAYS"/overlay_[0-9][0-9][0-9].c; do
  [[ -f "$body" ]] || continue
  name="$(basename "$body" .c)"
  [[ -s "$OVERLAYS/$name.h" && -s "$OVERLAYS/${name}_dispatch.c" ]] || {
    echo "Incomplete overlay bank: $name" >&2; exit 3;
  }
  cp "$body" "$DEST/kirby_${name}_00.c"
  cp "$OVERLAYS/${name}_dispatch.c" "$DEST/kirby_${name}_dispatch.c"
  cp "$OVERLAYS/$name.h" "$DEST/$name.h"
  ((overlay_count+=1))
done

body_count="$(find "$DEST" -maxdepth 1 -type f -name '*_[0-9][0-9].c' | wc -l)"
dispatch_count="$(find "$DEST" -maxdepth 1 -type f -name '*_dispatch.c' | wc -l)"
if (( overlay_count == 0 || body_count != overlay_count + 2 || dispatch_count != overlay_count + 2 )); then
  echo "Unexpected bank inventory: overlays=$overlay_count bodies=$body_count dispatch=$dispatch_count" >&2
  exit 4
fi

cat > "$DEST/README.generated.txt" <<EOF
Kirby Super Star Ultra generated title banks
ROM SHA-1: ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34
Main CPU bodies: 2
Pointer-audited overlay bodies: $overlay_count
Body files: $body_count
Dispatch files: $dispatch_count
Generated C/H files are ROM-derived and must remain local/private.
EOF

echo "Staged $body_count bodies and $dispatch_count dispatch tables ($overlay_count overlays) in $DEST"
