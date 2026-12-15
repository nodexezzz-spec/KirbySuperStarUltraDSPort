#!/usr/bin/env python3
"""Extract uncompressed ARM9 overlays from the verified Kirby USDX ROM.

ROM-derived binaries are written only to a local output directory; this tool
never uploads or commits the ROM or extracted overlays.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

EXPECTED_ROM_SHA1 = "ee9243bb2fbf8d1b002a0a6686aca3eba28b9a34"


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def extract(rom: bytes, output: Path) -> list[dict]:
    digest = hashlib.sha1(rom).hexdigest()
    if digest != EXPECTED_ROM_SHA1:
        raise ValueError(f"ROM no coincide: {digest}")

    overlay_offset, overlay_size = struct.unpack_from("<II", rom, 0x50)
    fat_offset, fat_size = struct.unpack_from("<II", rom, 0x48)
    if overlay_size % 32 or fat_size % 8:
        raise ValueError("Tablas NDS inválidas")
    if overlay_offset + overlay_size > len(rom) or fat_offset + fat_size > len(rom):
        raise ValueError("Tabla fuera de la ROM")

    output.mkdir(parents=True, exist_ok=True)
    records = []
    for index in range(overlay_size // 32):
        fields = struct.unpack_from("<8I", rom, overlay_offset + index * 32)
        overlay_id, ram, size, bss, init_start, init_end, file_id, compressed_size = fields
        flags = u32(rom, overlay_offset + index * 32 + 28)
        if file_id >= fat_size // 8:
            raise ValueError(f"file_id inválido en overlay {overlay_id}")
        start, end = struct.unpack_from("<II", rom, fat_offset + file_id * 8)
        if start > end or end > len(rom):
            raise ValueError(f"Entrada FAT inválida en overlay {overlay_id}")
        if flags & 1:
            raise ValueError(
                f"Overlay {overlay_id} comprimido: la descompresión BLZ aún no está implementada"
            )
        binary = rom[start:end]
        if len(binary) != size:
            raise ValueError(
                f"Overlay {overlay_id}: tamaño FAT {len(binary)} != tamaño RAM {size}"
            )

        filename = f"overlay_{overlay_id:03}.bin"
        (output / filename).write_bytes(binary)
        records.append({
            "overlay_id": overlay_id,
            "ram_address": ram,
            "ram_size": size,
            "bss_size": bss,
            "static_init_start": init_start,
            "static_init_end": init_end,
            "file_id": file_id,
            "compressed_size": compressed_size,
            "flags": flags,
            "rom_offset": start,
            "rom_end": end,
            "sha1": hashlib.sha1(binary).hexdigest(),
            "file": filename,
        })

    manifest = {"rom_sha1": digest, "count": len(records), "overlays": records}
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path, help="ROM NDS local")
    parser.add_argument("--out", type=Path, required=True, help="directorio local de salida")
    args = parser.parse_args()
    records = extract(args.rom.read_bytes(), args.out)
    total = sum(item["ram_size"] for item in records)
    print(f"Overlays ARM9 extraídos: {len(records)}")
    print(f"Datos binarios: {total:,} bytes")
    print(f"Hashes distintos: {len({item['sha1'] for item in records})}")
    print(f"Manifiesto: {args.out / 'manifest.json'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, struct.error) as error:
        raise SystemExit(f"ERROR: {error}")
