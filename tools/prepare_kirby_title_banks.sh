#!/usr/bin/env bash
# Stage locally generated Kirby ARM9/ARM7 and ARM9 overlay banks for the
# upstream ndsrecomp NDS_TITLE_BANK_DIR glob. ROM-derived C/H files stay local.
set -euo pipefail

: "${KIRBY_WORK_DIR:?Set KIRBY_WORK_DIR to the local kirby-work directory}"
DEST="${KIRBY_TITLE_BANK_DIR:-$PWD/build/kirby-title-banks}"
WORK="$KIRBY_WORK_DIR"

# Current generator layout. Keep support for the older flat layout too.
if [[ -d "$WORK/kirby-title-banks/generated_arm9" && -d "$WORK/kirby-title-banks/generated_arm7" ]]; then
  ARM9="$WORK/kirby-title-banks/generated_arm9"
  ARM7="$WORK/kirby-title-banks/generated_arm7"
  OVERLAYS="$WORK/overlay-generated"
  ARM9_BODY="$ARM9/kirby_arm9.c"
  ARM7_BODY="$ARM7/kirby_arm7.c"
  ARM9_HEADER="$ARM9/kirby_arm9.h"
  ARM7_HEADER="$ARM7/kirby_arm7.h"
  ARM9_DISPATCH="$ARM9/kirby_arm9_dispatch.c"
  ARM7_DISPATCH="$ARM7/kirby_arm7_dispatch.c"
elif [[ -d "$WORK/generated" ]]; then
  ARM9="$WORK/generated"
  ARM7="$WORK/generated"
  OVERLAYS="$WORK/generated_overlays_ptr"
  ARM9_BODY="$ARM9/arm9.c"
  ARM7_BODY="$ARM7/arm7.c"
  ARM9_HEADER="$ARM9/arm9.h"
  ARM7_HEADER="$ARM7/arm7.h"
  ARM9_DISPATCH="$ARM9/arm9_dispatch.c"
  ARM7_DISPATCH="$ARM7/arm7_dispatch.c"
else
  echo "No generated ARM9/ARM7 banks found under $WORK" >&2
  exit 2
fi

for f in "$ARM9_BODY" "$ARM7_BODY" "$ARM9_HEADER" "$ARM7_HEADER" "$ARM9_DISPATCH" "$ARM7_DISPATCH"; do
  [[ -s "$f" ]] || { echo "Missing generated main bank: $f" >&2; exit 2; }
done
[[ -d "$OVERLAYS" ]] || { echo "Missing generated overlay directory: $OVERLAYS" >&2; exit 2; }

rm -rf "$DEST"
mkdir -p "$DEST"

# The runner CMake glob requires body names ending in _NN.c.
cp "$ARM9_BODY" "$DEST/kirby_arm9_00.c"
cp "$ARM7_BODY" "$DEST/kirby_arm7_00.c"
cp "$ARM9_DISPATCH" "$DEST/kirby_arm9_dispatch.c"
cp "$ARM7_DISPATCH" "$DEST/kirby_arm7_dispatch.c"
cp "$ARM9_HEADER" "$DEST/kirby_arm9.h"
cp "$ARM7_HEADER" "$DEST/kirby_arm7.h"

overlay_count=0
for dir in "$OVERLAYS"/overlay_[0-9][0-9][0-9]; do
  [[ -d "$dir" ]] || continue
  id="${dir##*overlay_}"
  header="$dir/kirby_arm9_ovl_${id}.h"
  dispatch="$dir/kirby_arm9_ovl_${id}_dispatch.c"

  # Older runs emitted a single overlay_NNN.c; current runs emit up to
  # eight named shards (kirby_arm9_ovl_NNN_00.c ... _07.c).
  shopt -s nullglob
  shards=("$dir"/kirby_arm9_ovl_"${id}"_[0-9][0-9].c)
  if (( ${#shards[@]} == 0 )) && [[ -s "$dir/overlay_${id}.c" ]]; then
    shards=("$dir/overlay_${id}.c")
  fi
  shopt -u nullglob

  [[ -s "$header" && -s "$dispatch" && ${#shards[@]} -gt 0 ]] || {
    echo "Incomplete overlay bank $id in $dir" >&2; exit 3;
  }

  for body in "${shards[@]}"; do
    base="$(basename "$body")"
    if [[ "$base" == overlay_*.c ]]; then
      cp "$body" "$DEST/kirby_arm9_ovl_${id}_00.c"
    else
      cp "$body" "$DEST/$base"
    fi
  done
  cp "$dispatch" "$DEST/kirby_arm9_ovl_${id}_dispatch.c"
  cp "$header" "$DEST/kirby_arm9_ovl_${id}.h"
  ((overlay_count+=1))
done

body_count="$(find "$DEST" -maxdepth 1 -type f -name '*_[0-9][0-9].c' | wc -l)"
dispatch_count="$(find "$DEST" -maxdepth 1 -type f -name '*_dispatch.c' | wc -l)"
if (( overlay_count == 0 || body_count < overlay_count + 2 || dispatch_count != overlay_count + 2 )); then
  echo "Unexpected bank inventory: overlays=$overlay_count bodies=$body_count dispatch=$dispatch_count" >&2
  exit 4
fi

cat > "$DEST/README.generated.txt" <<EOF
Kirby Super Star Ultra generated title banks
ROM SHA-1: ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34
Main CPU bodies: 2
Generated ARM9 overlay banks: $overlay_count
Body translation units (including shards): $body_count
Dispatch tables: $dispatch_count
Generated C/H files are ROM-derived and must remain local/private.
EOF

echo "Staged $body_count body translation units and $dispatch_count dispatch tables ($overlay_count overlays) in $DEST"
